from pydantic import BaseModel, Field


class CertificateIssueRequest(BaseModel):
  common_name: str = Field(min_length=1, max_length=100)
  organization: str = Field(min_length=1, max_length=100)
  country: str = Field(default='EC', min_length=2, max_length=2)


class CertificateIssueResponse(BaseModel):
  certificate: str
  private_key: str
  serial_number: str
  ca_certificate: str


class CertificateInfoResponse(BaseModel):
  serial_number: str
  subject: str
  valid_from: str
  valid_until: str
  # valid | expired | revoked | invalid
  status: str
  chain_valid: bool
  is_valid: bool
  revoked_at: str | None = None
  revocation_reason: str | None = None


class CertificateListItem(BaseModel):
  serial: str
  common_name: str
  organization: str
  country: str
  status: str
  issued_at: str
  expires_at: str


class CrlEntry(BaseModel):
  serial: str
  common_name: str
  revoked_at: str
  reason: str | None = None
