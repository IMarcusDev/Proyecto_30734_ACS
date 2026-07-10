from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization

from cryptography.hazmat.primitives.asymmetric import rsa, padding, utils

from src.config.dotenv import Env

PSS_PADDING = padding.PSS(
  mgf=padding.MGF1(hashes.SHA256()),
  salt_length=padding.PSS.MAX_LENGTH
)


class SignatureService:
  def sign_digest(self, digest: bytes, private_key) -> bytes:
    """Firma un digest SHA-256 ya calculado (RSA-PSS, Prehashed)."""
    return private_key.sign(
      digest,
      PSS_PADDING,
      utils.Prehashed(hashes.SHA256())
    )

  def verify_digest(self, digest: bytes, signature: bytes, public_key) -> bool:
    try:
      public_key.verify(
        signature,
        digest,
        PSS_PADDING,
        utils.Prehashed(hashes.SHA256())
      )

      return True

    except Exception:
      return False

  def generate_key_pair(self):
    private_key = rsa.generate_private_key(
      public_exponent=65537,
      key_size=3072
    )

    public_key = private_key.public_key()

    return private_key, public_key

  def sign_bytes(self, data: bytes, private_key) -> bytes:
    return private_key.sign(
      data,
      padding.PSS(
        mgf=padding.MGF1(
            hashes.SHA256()
        ),
        salt_length=padding.PSS.MAX_LENGTH
      ),
      hashes.SHA256()
    )

  def verify_bytes(self, data: bytes, signature: bytes, public_key) -> bool:
    try:
      public_key.verify(
        signature,
        data,
        padding.PSS(
          mgf=padding.MGF1(
            hashes.SHA256()
          ),
          salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
      )

      return True

    except Exception:
      return False

  def save_private_key(self, private_key, path: str):
    with open(path, "wb") as f:
      f.write(
        private_key.private_bytes(
          encoding=serialization.Encoding.PEM,
          format=serialization.PrivateFormat.PKCS8,
          encryption_algorithm=serialization.NoEncryption()
        )
      )

  def save_public_key(self, public_key, path: str):
    with open(path, "wb") as f:
      f.write(
        public_key.public_bytes(
          encoding=serialization.Encoding.PEM,
          format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
      )

  def load_private_key_from_pem(self, pem: str):
    return serialization.load_pem_private_key(
      pem.encode(),
      password=None
    )

  def load_private_key(self, serial: str):
    path = Path(f'{Env.CERTS_DIR}/{serial}.pem')

    with open(path, "rb") as f:
      return serialization.load_pem_private_key(
        f.read(),
        password=None
      )

  def load_public_key(self, serial: str):
    path = Path(f'{Env.CERTS_DIR}/{serial}.pem')

    with open(path, "rb") as f:
      return serialization.load_pem_public_key(
        f.read()
      )
