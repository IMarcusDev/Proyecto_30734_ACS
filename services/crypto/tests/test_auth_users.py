from conftest import PASSWORD, unique


def register_body(username: str, **overrides) -> dict:
  return {
    'username': username,
    'email': f'{username}@test.local',
    'password': PASSWORD,
    'name': 'X',
    **overrides,
  }


def test_register_validations(client, make_user):
  _, _, username = make_user()

  r = client.post('/users/', json=register_body(username, email=f'{unique("u")}@test.local'))
  assert r.status_code == 409

  # email duplicado también se rechaza
  r = client.post('/users/', json=register_body(unique('u'), email=f'{username}@test.local'))
  assert r.status_code == 409

  r = client.post('/users/', json=register_body(unique('u'), password='corta'))
  assert r.status_code == 422

  # email con formato inválido
  r = client.post('/users/', json=register_body(unique('u'), email='no-es-un-email'))
  assert r.status_code == 422

  # la respuesta de registro nunca incluye la contraseña
  r = client.post('/users/', json=register_body(unique('u')))
  assert r.status_code == 201
  assert 'password' not in r.json()
  assert r.json()['role'] == 'firmante'


def test_login_invalid_credentials(client, make_user):
  _, _, username = make_user()

  r = client.post('/auth/', json={'username': username, 'password': 'incorrecta'})
  assert r.status_code == 401

  r = client.post('/auth/', json={'username': 'no-existe', 'password': PASSWORD})
  assert r.status_code == 401


def test_protected_routes_require_token(client, make_user):
  _, user_id, _ = make_user()

  assert client.get(f'/users/{user_id}').status_code == 401
  assert client.get(f'/users/{user_id}', headers={'Authorization': 'Bearer basura'}).status_code == 401


def test_user_crud_own_scope(client, make_user):
  headers, user_id, _ = make_user()
  other_headers, other_id, _ = make_user()

  r = client.get(f'/users/{user_id}', headers=headers)
  assert r.status_code == 200

  r = client.put(f'/users/{user_id}', json={'name': 'Renombrado'}, headers=headers)
  assert r.status_code == 200 and r.json()['name'] == 'Renombrado'

  # un firmante no toca cuentas ajenas
  assert client.put(f'/users/{other_id}', json={'name': 'x'}, headers=headers).status_code == 403
  assert client.delete(f'/users/{other_id}', headers=headers).status_code == 403

  r = client.delete(f'/users/{user_id}', headers=headers)
  assert r.status_code == 200


def test_delete_user_invalidates_login(client, make_user):
  headers, user_id, username = make_user()

  client.delete(f'/users/{user_id}', headers=headers)

  r = client.post('/auth/', json={'username': username, 'password': PASSWORD})
  assert r.status_code == 401


def test_refresh_rotation(client, make_user):
  _, _, username = make_user()

  r = client.post('/auth/', json={'username': username, 'password': PASSWORD})
  refresh = r.json()['refresh_token']

  r = client.post('/auth/refresh', json={'refresh_token': refresh})
  assert r.status_code == 200
  access2 = r.json()['access_token']

  # el refresh usado queda revocado (rotación)
  assert client.post('/auth/refresh', json={'refresh_token': refresh}).status_code == 401

  # un access token no sirve como refresh
  assert client.post('/auth/refresh', json={'refresh_token': access2}).status_code == 401


def test_logout_denylists_token(client, make_user):
  headers, user_id, _ = make_user()

  assert client.post('/auth/logout', headers=headers).status_code == 200
  assert client.get(f'/users/{user_id}', headers=headers).status_code == 401
