import base64
import json

from conftest import PASSWORD, unique


def test_security_headers_present(client):
  r = client.get('/cert/ca')

  assert r.headers.get('x-content-type-options') == 'nosniff'
  assert r.headers.get('x-frame-options') == 'DENY'


def test_admin_scopes_on_users(client, make_user):
  admin_headers, _, _ = make_user(role='admin')
  headers, user_id, _ = make_user()

  # firmante no lista ni lee ajenos; admin sí
  assert client.get('/users/', headers=headers).status_code == 403
  assert client.get('/users/', headers=admin_headers).status_code == 200
  assert client.get(f'/users/{user_id}', headers=admin_headers).status_code == 200


def test_role_management(client, make_user):
  admin_headers, _, _ = make_user(role='admin')
  headers, user_id, username = make_user()

  # solo admin cambia roles, y solo a roles válidos
  assert client.patch(f'/users/{user_id}/role', json={'role': 'admin'}, headers=headers).status_code == 403
  assert client.patch(f'/users/{user_id}/role', json={'role': 'superuser'}, headers=admin_headers).status_code == 422

  r = client.patch(f'/users/{user_id}/role', json={'role': 'admin'}, headers=admin_headers)
  assert r.status_code == 200 and r.json()['role'] == 'admin'

  # el claim se actualiza en el siguiente login
  r = client.post('/auth/', json={'username': username, 'password': PASSWORD})
  payload = json.loads(base64.urlsafe_b64decode(r.json()['access_token'].split('.')[1] + '=='))
  assert payload['role'] == 'admin'


def test_refresh_rereads_role_from_db(client, make_user):
  admin_headers, _, _ = make_user(role='admin')
  _, user_id, username = make_user()

  r = client.post('/auth/', json={'username': username, 'password': PASSWORD})
  refresh = r.json()['refresh_token']

  client.patch(f'/users/{user_id}/role', json={'role': 'admin'}, headers=admin_headers)

  r = client.post('/auth/refresh', json={'refresh_token': refresh})
  payload = json.loads(base64.urlsafe_b64decode(r.json()['access_token'].split('.')[1] + '=='))
  assert payload['role'] == 'admin'


def test_admin_any_scopes_on_certs_and_documents(client, make_cert, make_user):
  admin_headers, _, _ = make_user(role='admin')
  ctx = make_cert()

  name = unique('doc')
  client.post('/document/upload', files={'file': (f'{name}.pdf', b'%PDF-1.4 x', 'application/pdf')},
              headers=ctx['headers'])

  # admin lee cert y documento ajenos
  assert client.get(f'/cert/{ctx["serial"]}', headers=admin_headers).status_code == 200
  assert client.get(f'/document/{name}.pdf?meta=1', headers=admin_headers).status_code == 200

  # admin NO firma documentos ajenos (sign es own-only en la matriz)
  r = client.post(f'/document/{name}/sign',
                  json={'private_key': ctx['private_key'], 'certificate_serial': ctx['serial']},
                  headers=admin_headers)
  assert r.status_code == 403

  # admin revoca y elimina ajenos
  assert client.delete(f'/cert/{ctx["serial"]}?reason=admin', headers=admin_headers).status_code == 200
  assert client.delete(f'/document/{name}.pdf', headers=admin_headers).status_code == 200


def test_audit_scopes_and_content(client, make_cert, make_user):
  admin_headers, _, _ = make_user(role='admin')
  ctx = make_cert()

  # evento de fallo auditado
  client.post('/auth/', json={'username': ctx['username'], 'password': 'incorrecta'})

  # la auditoría es exclusiva de admin: el firmante no la ve
  assert client.get('/audit/', headers=ctx['headers']).status_code == 403

  r = client.get('/audit/', headers=admin_headers)
  assert r.status_code == 200
  logs = r.json()

  actions = {e['action'] for e in logs}
  assert {'login', 'create:user', 'issue:cert'} <= actions
  assert any(e['action'] == 'login' and e['outcome'] == 'failure' for e in logs)

  # ?user_id= acota la bitácora a un usuario concreto
  r = client.get(f'/audit/?user_id={ctx["user_id"]}', headers=admin_headers)
  assert r.status_code == 200 and len(r.json()) > 0
  assert all(e['user_id'] == ctx['user_id'] for e in r.json())


def test_rate_limit_on_auth(client):
  codes = [
    client.post('/auth/', json={'username': 'x', 'password': 'y'}).status_code
    for _ in range(25)
  ]

  assert 429 in codes
