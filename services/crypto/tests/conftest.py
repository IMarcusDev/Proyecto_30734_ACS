import os
import tempfile
import uuid

import pytest

# El entorno debe existir antes de importar src (Env falla en import)
_base = tempfile.mkdtemp(prefix='crypto-tests-')
os.makedirs(f'{_base}/docs')
os.makedirs(f'{_base}/certs')

os.environ.update({
  'DB_HOST': 'x', 'DB_PORT': '5432', 'DB_NAME': 'x', 'DB_USER': 'x', 'DB_PASSWORD': 'x',
  'JWT_SECRET': 'a' * 64,
  'CA_KEY_PASSWORD': 'clave-ca-de-prueba-larga',
  'CA_DIR': f'{_base}/ca',
  'DOCUMENTS_DIR': f'{_base}/docs',
  'CERTS_DIR': f'{_base}/certs',
  'OUTBOX_DIR': f'{_base}/outbox',
})

from sqlalchemy import create_engine, event  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import src.db.conn as conn  # noqa: E402

engine = create_engine(f'sqlite:///{_base}/test.db')
event.listen(engine, 'connect', lambda c, _: c.execute('PRAGMA foreign_keys=ON'))
conn.engine = engine
conn.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from src.db.base import Base  # noqa: E402
import src.models.audit_log  # noqa: E402, F401
import src.models.certificate  # noqa: E402, F401
import src.models.document  # noqa: E402, F401
import src.models.password_reset_token  # noqa: E402, F401
import src.models.revocation  # noqa: E402, F401
import src.models.revoked_token  # noqa: E402, F401
import src.models.user  # noqa: E402, F401

Base.metadata.create_all(bind=engine)

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402

STORAGE = _base
PASSWORD = 'clave-segura-123'


@pytest.fixture(autouse=True)
def reset_rate_limit():
  # El limitador de /auth es en memoria por proceso: se limpia entre tests
  main._rate_buckets.clear()

  yield

  main._rate_buckets.clear()


@pytest.fixture(scope='session')
def client():
  return TestClient(main.app)


def unique(prefix: str) -> str:
  return f'{prefix}-{uuid.uuid4().hex[:8]}'


@pytest.fixture()
def make_user(client):
  """Factory: crea un usuario y devuelve (headers, id, username)."""

  def _make(role: str = 'firmante'):
    username = unique('user')

    r = client.post('/users/', json={
      'username': username,
      'email': f'{username}@test.local',
      'password': PASSWORD,
      'name': 'Test'
    })
    assert r.status_code == 201, r.text
    user_id = r.json()['id']

    if role != 'firmante':
      from src.models.user import User

      db = conn.SessionLocal()
      db.query(User).filter(User.id == user_id).first().role = role
      db.commit()
      db.close()

    r = client.post('/auth/', json={'username': username, 'password': PASSWORD})
    assert r.status_code == 200, r.text

    headers = {'Authorization': f'Bearer {r.json()["access_token"]}'}

    return headers, user_id, username

  return _make


@pytest.fixture()
def make_cert(client, make_user):
  """Factory: usuario + certificado emitido; devuelve dict con todo el contexto."""

  def _make(user=None):
    headers, user_id, username = user or make_user()

    r = client.post('/cert/', json={'common_name': username, 'organization': 'ESPE'}, headers=headers)
    assert r.status_code == 201, r.text
    data = r.json()

    return {
      'headers': headers,
      'user_id': user_id,
      'username': username,
      'serial': data['serial_number'],
      'private_key': data['private_key'],
      'certificate': data['certificate'],
      'ca_certificate': data['ca_certificate'],
    }

  return _make
