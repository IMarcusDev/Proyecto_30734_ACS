import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from src.config.dotenv import Env
from src.services.signature_service import SignatureService


@pytest.fixture()
def service():
  return SignatureService()


def test_generate_key_pair_is_rsa_3072(service):
  private_key, public_key = service.generate_key_pair()

  assert isinstance(private_key, rsa.RSAPrivateKey)
  assert private_key.key_size == 3072
  assert public_key.public_numbers() == private_key.public_key().public_numbers()


def test_sign_and_verify_digest_roundtrip(service):
  private_key, public_key = service.generate_key_pair()
  digest = bytes(range(32))

  signature = service.sign_digest(digest, private_key)

  assert service.verify_digest(digest, signature, public_key) is True


def test_verify_digest_rejects_wrong_key_and_tampered_digest(service):
  private_key, public_key = service.generate_key_pair()
  other_private, _ = service.generate_key_pair()
  digest = bytes(range(32))
  signature = service.sign_digest(digest, private_key)

  assert service.verify_digest(digest, signature, other_private.public_key()) is False

  tampered = bytes([digest[0] ^ 0xFF]) + digest[1:]

  assert service.verify_digest(tampered, signature, public_key) is False


def test_sign_and_verify_bytes_roundtrip(service):
  private_key, public_key = service.generate_key_pair()
  data = b'contenido a firmar'

  signature = service.sign_bytes(data, private_key)

  assert service.verify_bytes(data, signature, public_key) is True
  assert service.verify_bytes(b'otro contenido', signature, public_key) is False


def test_load_private_key_from_pem_roundtrip(service):
  private_key, _ = service.generate_key_pair()
  pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
  ).decode()

  loaded = service.load_private_key_from_pem(pem)

  assert loaded.private_numbers() == private_key.private_numbers()


def test_save_and_load_keys_by_path(service):
  private_key, public_key = service.generate_key_pair()

  service.save_private_key(private_key, f'{Env.CERTS_DIR}/unit-priv.pem')
  loaded_priv = service.load_private_key('unit-priv')

  assert loaded_priv.private_numbers() == private_key.private_numbers()

  service.save_public_key(public_key, f'{Env.CERTS_DIR}/unit-pub.pem')
  loaded_pub = service.load_public_key('unit-pub')

  assert loaded_pub.public_numbers() == public_key.public_numbers()
