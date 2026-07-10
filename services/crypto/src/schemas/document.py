from pydantic import BaseModel


class DocumentSignRequest(BaseModel):
  private_key: str


class DocumentSignResponse(BaseModel):
  file_path: str
  sig_path: str
  signature: str


class DocumentVerifyResponse(BaseModel):
  file_name: str
  is_valid: bool
