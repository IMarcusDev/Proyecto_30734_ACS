from pydantic import BaseModel, Field


class DocumentSignRequest(BaseModel):
  private_key: str
  certificate_serial: str = Field(min_length=3)


class DocumentSignResponse(BaseModel):
  file_path: str
  sig_path: str
  sha256: str
  signature: str


class DocumentListItem(BaseModel):
  id: int
  filename: str
  sha256: str | None
  uploaded_at: str
  signed_at: str | None
  certificate_serial: str | None


class VerifyCertificateInfo(BaseModel):
  serial: str
  common_name: str
  status: str


class VerifyResponse(BaseModel):
  document_id: int
  filename: str
  sha256: str
  signed: bool
  signed_at: str | None = None
  integrity_ok: bool
  signature_valid: bool
  certificate: VerifyCertificateInfo | None = None
  # válido solo si la firma verifica y el certificado sigue siendo válido
  is_valid: bool
