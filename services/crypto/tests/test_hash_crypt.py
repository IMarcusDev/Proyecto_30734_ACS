import base64
import hashlib

DATA = b'informe confidencial ' * 500


def test_hash_endpoints(client, make_user):
  headers, _, _ = make_user()

  r = client.post('/hash/', files={'file': ('a.bin', DATA)}, headers=headers)
  assert r.status_code == 200
  assert r.json()['hash'] == hashlib.sha256(DATA).hexdigest()

  r = client.post('/hash/', files={'file': ('a.bin', DATA)}, data={'algorithm': 'sha512'}, headers=headers)
  assert r.json()['hash'] == hashlib.sha512(DATA).hexdigest()

  r = client.post('/hash/', files={'file': ('a.bin', b'x')}, data={'algorithm': 'md5'}, headers=headers)
  assert r.status_code == 400

  assert client.post('/hash/', files={'file': ('a.bin', b'x')}).status_code == 401


def test_hash_compare_detects_tampering(client, make_user):
  headers, _, _ = make_user()
  expected = hashlib.sha256(DATA).hexdigest()

  r = client.post('/hash/compare', files={'file': ('a.bin', DATA)},
                  data={'expected_hash': expected.upper()}, headers=headers)
  assert r.json()['match'] is True

  r = client.post('/hash/compare', files={'file': ('a.bin', DATA + b'!')},
                  data={'expected_hash': expected}, headers=headers)
  assert r.json()['match'] is False


def test_hybrid_encryption_roundtrip(client, make_cert):
  recipient = make_cert()

  r = client.post('/crypt/encrypt', files={'file': ('secreto.bin', DATA)},
                  data={'certificate_serial': recipient['serial']}, headers=recipient['headers'])
  assert r.status_code == 200
  envelope = r.json()['envelope']
  assert envelope['alg'] == 'AES-256-GCM+RSA-OAEP-SHA256'

  # el contenido está realmente cifrado
  ciphertext = base64.b64decode(envelope['ciphertext'])
  assert DATA not in ciphertext

  r = client.post('/crypt/decrypt',
                  json={'envelope': envelope, 'private_key': recipient['private_key']},
                  headers=recipient['headers'])
  assert r.status_code == 200
  assert r.content == DATA
  assert 'secreto.bin' in r.headers.get('content-disposition', '')


def test_hybrid_encryption_rejections(client, make_cert):
  recipient = make_cert()
  intruder = make_cert()

  r = client.post('/crypt/encrypt', files={'file': ('x', b'x')},
                  data={'certificate_serial': '0xdead'}, headers=recipient['headers'])
  assert r.status_code == 404

  r = client.post('/crypt/encrypt', files={'file': ('s.bin', DATA)},
                  data={'certificate_serial': recipient['serial']}, headers=recipient['headers'])
  envelope = r.json()['envelope']

  # clave privada ajena
  r = client.post('/crypt/decrypt',
                  json={'envelope': envelope, 'private_key': intruder['private_key']},
                  headers=intruder['headers'])
  assert r.status_code == 400

  # sobre alterado: GCM autentica
  corrupted = dict(envelope, ciphertext=base64.b64encode(b'\x00' * 64).decode())
  r = client.post('/crypt/decrypt',
                  json={'envelope': corrupted, 'private_key': recipient['private_key']},
                  headers=recipient['headers'])
  assert r.status_code == 400

  # cifrar para un certificado revocado
  client.delete(f'/cert/{recipient["serial"]}', headers=recipient['headers'])
  r = client.post('/crypt/encrypt', files={'file': ('x', b'x')},
                  data={'certificate_serial': recipient['serial']}, headers=recipient['headers'])
  assert r.status_code == 409
