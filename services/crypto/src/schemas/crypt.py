from pydantic import BaseModel


class Envelope(BaseModel):
  alg: str
  filename: str = ''
  wrapped_key: str
  nonce: str
  ciphertext: str


class EncryptResponse(BaseModel):
  certificate_serial: str
  envelope: Envelope


class DecryptRequest(BaseModel):
  envelope: Envelope
  private_key: str


class HashResponse(BaseModel):
  filename: str
  algorithm: str
  hash: str


class HashCompareResponse(BaseModel):
  filename: str
  algorithm: str
  computed: str
  expected: str
  match: bool
