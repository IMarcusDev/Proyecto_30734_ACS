import hashlib

class HashService:
  def sha256(self, data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

  def sha512(self, data: bytes) -> str:
    return hashlib.sha512(data).hexdigest()
