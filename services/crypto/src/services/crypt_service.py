import base64
import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

AES_KEY_SIZE = 32   # AES-256
NONCE_SIZE = 12     # recomendado para GCM

OAEP_PADDING = padding.OAEP(
  mgf=padding.MGF1(algorithm=hashes.SHA256()),
  algorithm=hashes.SHA256(),
  label=None
)

ENVELOPE_ALG = 'AES-256-GCM+RSA-OAEP-SHA256'


class CryptService:
  """Cifrado híbrido (ADR-005): AES para el contenido, RSA-OAEP para la clave."""

  def generate_key(self) -> bytes:
    return os.urandom(AES_KEY_SIZE)

  def encrypt_bytes(self, data: bytes, key: bytes) -> tuple[bytes, bytes]:
    nonce = os.urandom(NONCE_SIZE)
    ciphertext = AESGCM(key).encrypt(nonce, data, None)

    return nonce, ciphertext

  def decrypt_bytes(self, nonce: bytes, ciphertext: bytes, key: bytes) -> bytes:
    return AESGCM(key).decrypt(nonce, ciphertext, None)

  def encrypt_hybrid(self, data: bytes, public_key, filename: str = '') -> dict:
    key = self.generate_key()
    nonce, ciphertext = self.encrypt_bytes(data, key)

    wrapped_key = public_key.encrypt(key, OAEP_PADDING)

    return {
      'alg': ENVELOPE_ALG,
      'filename': filename,
      'wrapped_key': base64.b64encode(wrapped_key).decode(),
      'nonce': base64.b64encode(nonce).decode(),
      'ciphertext': base64.b64encode(ciphertext).decode(),
    }

  def decrypt_hybrid(self, envelope: dict, private_key) -> bytes:
    if envelope.get('alg') != ENVELOPE_ALG:
      raise ValueError(f'Algoritmo de sobre no soportado: {envelope.get("alg")}')

    key = private_key.decrypt(
      base64.b64decode(envelope['wrapped_key']),
      OAEP_PADDING
    )

    return self.decrypt_bytes(
      base64.b64decode(envelope['nonce']),
      base64.b64decode(envelope['ciphertext']),
      key
    )
