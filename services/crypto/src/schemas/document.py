from pydantic import BaseModel, Field


class StampPlacement(BaseModel):
  """Posición del sello visual, normalizada (0..1) respecto a la página.

  (x, y) es la esquina superior izquierda del sello medida desde la esquina
  superior izquierda de la página; width es la fracción del ancho de página.
  """
  page: int = Field(ge=0)
  x: float = Field(ge=0, le=1)
  y: float = Field(ge=0, le=1)
  width: float = Field(gt=0, le=1)


class DocumentSignRequest(BaseModel):
  private_key: str
  certificate_serial: str = Field(min_length=3)
  # Si se envía, se incrusta en el PDF el sello visual (QR + firmante)
  # antes de calcular el hash que se firma
  stamp: StampPlacement | None = None


class DocumentSignResponse(BaseModel):
  file_path: str
  sig_path: str
  sha256: str
  signature: str
  stamped: bool = False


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
