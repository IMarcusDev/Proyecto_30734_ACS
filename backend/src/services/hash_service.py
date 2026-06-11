import hashlib

class HashService:
  def sha256(data: bytes):
    return hashlib.sha256(data).hexdigest()

  def sha512(data: bytes):
    return hashlib.sha512(data).hexdigest()
