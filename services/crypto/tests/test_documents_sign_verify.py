import hashlib
import os

from conftest import STORAGE, unique

PDF = b'%PDF-1.4 contenido de prueba'


def upload(client, ctx, name=None):
  name = name or unique('doc')

  r = client.post(
    '/document/upload',
    files={'file': (f'{name}.pdf', PDF, 'application/pdf')},
    headers=ctx['headers'],
  )
  assert r.status_code == 201, r.text

  return name, r.json()['id']


def test_upload_registers_hash_and_owner(client, make_cert):
  ctx = make_cert()
  name, _ = upload(client, ctx)

  r = client.get(f'/document/{name}.pdf?meta=1', headers=ctx['headers'])
  assert r.status_code == 200
  assert r.json()['sha256'] == hashlib.sha256(PDF).hexdigest()

  # nombre duplicado
  r = client.post(
    '/document/upload',
    files={'file': (f'{name}.pdf', PDF, 'application/pdf')},
    headers=ctx['headers'],
  )
  assert r.status_code == 409


def test_document_ownership(client, make_cert, make_user):
  ctx = make_cert()
  name, _ = upload(client, ctx)
  other_headers, _, _ = make_user()

  assert client.get(f'/document/{name}.pdf', headers=other_headers).status_code == 403
  assert client.delete(f'/document/{name}.pdf', headers=other_headers).status_code == 403


def test_path_traversal_is_rejected(client, make_cert):
  ctx = make_cert()

  r = client.get('/document/..%2f..%2fetc%2fpasswd', headers=ctx['headers'])
  assert r.status_code in (400, 404)


def test_sign_requires_matching_key_and_own_valid_cert(client, make_cert):
  ctx = make_cert()
  other = make_cert()
  name, _ = upload(client, ctx)

  # certificado ajeno
  r = client.post(
    f'/document/{name}/sign',
    json={'private_key': ctx['private_key'], 'certificate_serial': other['serial']},
    headers=ctx['headers'],
  )
  assert r.status_code == 403

  # clave que no corresponde al certificado: rechaza y no deja .sig huérfano
  r = client.post(
    f'/document/{name}/sign',
    json={'private_key': other['private_key'], 'certificate_serial': ctx['serial']},
    headers=ctx['headers'],
  )
  assert r.status_code == 400
  assert not os.path.exists(f'{STORAGE}/docs/{name}.sig')

  # certificado revocado
  client.delete(f'/cert/{ctx["serial"]}', headers=ctx['headers'])
  r = client.post(
    f'/document/{name}/sign',
    json={'private_key': ctx['private_key'], 'certificate_serial': ctx['serial']},
    headers=ctx['headers'],
  )
  assert r.status_code == 409


def test_sign_and_public_verification(client, make_cert):
  ctx = make_cert()
  name, doc_id = upload(client, ctx)

  # sin firmar
  r = client.get(f'/verify/{doc_id}')
  assert r.status_code == 200
  assert r.json()['signed'] is False and r.json()['is_valid'] is False

  r = client.post(
    f'/document/{name}/sign',
    json={'private_key': ctx['private_key'], 'certificate_serial': ctx['serial']},
    headers=ctx['headers'],
  )
  assert r.status_code == 200
  assert r.json()['sha256'] == hashlib.sha256(PDF).hexdigest()

  # portal público: sin autenticación
  r = client.get(f'/verify/{doc_id}')
  body = r.json()
  assert body['is_valid'] and body['integrity_ok'] and body['signature_valid']
  assert body['certificate']['status'] == 'valid'


def test_tampering_is_detected(client, make_cert):
  ctx = make_cert()
  name, doc_id = upload(client, ctx)

  client.post(
    f'/document/{name}/sign',
    json={'private_key': ctx['private_key'], 'certificate_serial': ctx['serial']},
    headers=ctx['headers'],
  )

  path = f'{STORAGE}/docs/{name}.pdf'
  original = open(path, 'rb').read()
  open(path, 'wb').write(b'%PDF-1.4 ALTERADO')

  body = client.get(f'/verify/{doc_id}').json()
  assert body['integrity_ok'] is False
  assert body['signature_valid'] is False
  assert body['is_valid'] is False

  open(path, 'wb').write(original)
  assert client.get(f'/verify/{doc_id}').json()['is_valid'] is True


def test_revoked_certificate_invalidates_verification(client, make_cert):
  ctx = make_cert()
  name, doc_id = upload(client, ctx)

  client.post(
    f'/document/{name}/sign',
    json={'private_key': ctx['private_key'], 'certificate_serial': ctx['serial']},
    headers=ctx['headers'],
  )
  client.delete(f'/cert/{ctx["serial"]}?reason=prueba', headers=ctx['headers'])

  body = client.get(f'/verify/{doc_id}').json()
  # la firma sigue verificando, pero el certificado ya no es confiable
  assert body['signature_valid'] is True
  assert body['certificate']['status'] == 'revoked'
  assert body['is_valid'] is False


def test_delete_removes_file_signature_and_record(client, make_cert):
  ctx = make_cert()
  name, doc_id = upload(client, ctx)

  client.post(
    f'/document/{name}/sign',
    json={'private_key': ctx['private_key'], 'certificate_serial': ctx['serial']},
    headers=ctx['headers'],
  )

  r = client.delete(f'/document/{name}.pdf', headers=ctx['headers'])
  assert r.status_code == 200
  assert not os.path.exists(f'{STORAGE}/docs/{name}.pdf')
  assert not os.path.exists(f'{STORAGE}/docs/{name}.sig')
  assert client.get(f'/verify/{doc_id}').status_code == 404
