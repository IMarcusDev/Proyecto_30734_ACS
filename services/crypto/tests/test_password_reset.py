import os
import re
from datetime import datetime, timedelta, timezone

from conftest import PASSWORD, STORAGE

import src.db.conn as conn

NEW_PASSWORD = 'nueva-clave-456'
GENERIC_MESSAGE = 'Si el correo está registrado, recibirá un enlace de recuperación'

OUTBOX = f'{STORAGE}/outbox'


def outbox_files() -> list[str]:
  if not os.path.isdir(OUTBOX):
    return []

  return sorted(os.path.join(OUTBOX, f) for f in os.listdir(OUTBOX))


def latest_token_for(email: str) -> str:
  """Lee el "correo" simulado más reciente enviado a email y extrae el token."""
  for path in reversed(outbox_files()):
    with open(path, encoding='utf-8') as f:
      content = f.read()

    if f'To: {email}' in content:
      match = re.search(r'token=([A-Za-z0-9_-]+)', content)
      assert match, f'correo sin token: {path}'

      return match.group(1)

  raise AssertionError(f'no hay correo para {email}')


def request_reset(client, email: str) -> str:
  r = client.post('/auth/forgot-password', json={'email': email})
  assert r.status_code == 200, r.text

  return latest_token_for(email)


def test_forgot_password_anti_enumeration(client, make_user):
  _, _, username = make_user()

  before = len(outbox_files())

  known = client.post('/auth/forgot-password', json={'email': f'{username}@test.local'})
  unknown = client.post('/auth/forgot-password', json={'email': 'nadie@test.local'})

  # misma respuesta exista o no la cuenta
  assert known.status_code == unknown.status_code == 200
  assert known.json() == unknown.json() == {'message': GENERIC_MESSAGE}

  # pero solo la cuenta real recibe correo
  assert len(outbox_files()) == before + 1


def test_forgot_password_invalid_email_format(client):
  r = client.post('/auth/forgot-password', json={'email': 'no-es-un-email'})
  assert r.status_code == 422


def test_reset_flow_end_to_end(client, make_user):
  _, _, username = make_user()
  email = f'{username}@test.local'

  token = request_reset(client, email)

  r = client.post('/auth/reset-password', json={'token': token, 'new_password': NEW_PASSWORD})
  assert r.status_code == 200, r.text

  # la contraseña anterior deja de servir; la nueva permite ingresar
  assert client.post('/auth/', json={'username': username, 'password': PASSWORD}).status_code == 401
  assert client.post('/auth/', json={'username': username, 'password': NEW_PASSWORD}).status_code == 200


def test_reset_token_single_use(client, make_user):
  _, _, username = make_user()

  token = request_reset(client, f'{username}@test.local')

  assert client.post('/auth/reset-password',
                     json={'token': token, 'new_password': NEW_PASSWORD}).status_code == 200

  # reutilizar el token consumido falla con mensaje genérico
  r = client.post('/auth/reset-password', json={'token': token, 'new_password': 'otra-clave-789'})
  assert r.status_code == 400
  assert r.json()['detail'] == 'Token inválido o expirado'


def test_new_request_invalidates_previous_token(client, make_user):
  _, _, username = make_user()
  email = f'{username}@test.local'

  first = request_reset(client, email)
  second = request_reset(client, email)

  assert client.post('/auth/reset-password',
                     json={'token': first, 'new_password': NEW_PASSWORD}).status_code == 400
  assert client.post('/auth/reset-password',
                     json={'token': second, 'new_password': NEW_PASSWORD}).status_code == 200


def test_reset_rejects_invalid_and_expired_tokens(client, make_user):
  _, _, username = make_user()

  # token inexistente
  r = client.post('/auth/reset-password', json={'token': 'x' * 43, 'new_password': NEW_PASSWORD})
  assert r.status_code == 400

  # token real pero expirado (se vence directamente en la BD)
  token = request_reset(client, f'{username}@test.local')

  from src.models.password_reset_token import PasswordResetToken

  db = conn.SessionLocal()
  db.query(PasswordResetToken).update(
    {PasswordResetToken.expires_at: datetime.now(timezone.utc) - timedelta(minutes=1)}
  )
  db.commit()
  db.close()

  r = client.post('/auth/reset-password', json={'token': token, 'new_password': NEW_PASSWORD})
  assert r.status_code == 400


def test_reset_password_min_length(client, make_user):
  _, _, username = make_user()

  token = request_reset(client, f'{username}@test.local')

  r = client.post('/auth/reset-password', json={'token': token, 'new_password': 'corta'})
  assert r.status_code == 422


def test_mail_service_smtp_mode(monkeypatch):
  """Con SMTP_HOST el correo sale por smtplib como multipart texto+HTML
  (Mailpit en desarrollo, relay real en producción)."""
  import smtplib

  from src.services.mail_service import MailService

  sent = {}

  class FakeSMTP:
    def __init__(self, host, port, timeout=None):
      sent['endpoint'] = (host, port)

    def __enter__(self):
      return self

    def __exit__(self, *args):
      return False

    def send_message(self, message):
      sent['message'] = message

  monkeypatch.setattr(smtplib, 'SMTP', FakeSMTP)

  mail = MailService(f'{STORAGE}/outbox', smtp_host='mailpit', smtp_port=1025)
  mail.send('a@test.local', 'Asunto', 'cuerpo texto', html='<p>cuerpo html</p>')

  assert sent['endpoint'] == ('mailpit', 1025)

  message = sent['message']
  assert message['To'] == 'a@test.local'
  assert message.get_body(('html',)) is not None
  assert 'cuerpo texto' in message.get_body(('plain',)).get_content()
