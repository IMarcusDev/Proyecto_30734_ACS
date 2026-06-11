from cryptography.fernet import Fernet


class CryptService:
  def generate_key(self) -> bytes:
    return Fernet.generate_key()

  def encrypt_bytes(self, data: bytes, key: bytes) -> bytes:
    fernet = Fernet(key)

    return fernet.encrypt(data)

  def decrypt_bytes(self, token: bytes, key: bytes) -> bytes:
    fernet = Fernet(key)

    return fernet.decrypt(token)
