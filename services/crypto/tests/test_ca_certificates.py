import os

from cryptography import x509

from conftest import STORAGE


def test_ca_certificate_is_public_and_stable(client):
  r = client.get('/cert/ca')
  assert r.status_code == 200
  ca_pem = r.json()['ca_certificate']
  assert '-----BEGIN CERTIFICATE-----' in ca_pem

  assert client.get('/cert/ca').json()['ca_certificate'] == ca_pem


def test_ca_private_key_is_encrypted_on_disk(client):
  client.get('/cert/ca')  # fuerza la creación de la CA

  key_pem = open(f'{STORAGE}/ca/ca_key.pem').read()
  assert 'ENCRYPTED' in key_pem


def test_issued_certificate_is_signed_by_ca(client, make_cert):
  ctx = make_cert()

  certificate = x509.load_pem_x509_certificate(ctx['certificate'].encode())
  ca = x509.load_pem_x509_certificate(ctx['ca_certificate'].encode())

  certificate.verify_directly_issued_by(ca)  # lanza si la cadena no es válida
  assert certificate.issuer == ca.subject

  constraints = certificate.extensions.get_extension_for_class(x509.BasicConstraints).value
  assert constraints.ca is False


def test_certificate_status_and_ownership(client, make_cert, make_user):
  ctx = make_cert()

  r = client.get(f'/cert/{ctx["serial"]}', headers=ctx['headers'])
  assert r.status_code == 200
  body = r.json()
  assert body['status'] == 'valid' and body['chain_valid'] and body['is_valid']

  r = client.get('/cert/', headers=ctx['headers'])
  assert [c['serial'] for c in r.json()] == [ctx['serial']]

  # otro firmante no ve certificados ajenos
  other_headers, _, _ = make_user()
  assert client.get(f'/cert/{ctx["serial"]}', headers=other_headers).status_code == 403
  assert client.get('/cert/', headers=other_headers).json() == []

  assert client.get('/cert/0xdeadbeef', headers=ctx['headers']).status_code == 404


def test_revocation_with_crl(client, make_cert, make_user):
  ctx = make_cert()
  other_headers, _, _ = make_user()

  # solo el titular revoca
  assert client.delete(f'/cert/{ctx["serial"]}', headers=other_headers).status_code == 403

  r = client.delete(f'/cert/{ctx["serial"]}?reason=clave%20comprometida', headers=ctx['headers'])
  assert r.status_code == 200

  # doble revocación
  assert client.delete(f'/cert/{ctx["serial"]}', headers=ctx['headers']).status_code == 409

  r = client.get(f'/cert/{ctx["serial"]}', headers=ctx['headers'])
  body = r.json()
  assert body['status'] == 'revoked' and body['is_valid'] is False
  assert body['revocation_reason'] == 'clave comprometida'

  # el PEM se conserva (historial)
  assert os.path.exists(f'{STORAGE}/certs/{int(ctx["serial"], 16)}.pem')

  # la CRL es pública e incluye la entrada
  crl = client.get('/cert/crl').json()
  assert any(e['serial'] == ctx['serial'] for e in crl)
