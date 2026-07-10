from pydantic import BaseModel, Field


class CertificateIssueRequest(BaseModel):
  common_name: str = Field(min_length=1, max_length=100)
  organization: str = Field(min_length=1, max_length=100)
  country: str = Field(default='EC', min_length=2, max_length=2)


class CertificateIssueResponse(BaseModel):
  certificate: str
  private_key: str
  serial_number: str


class CertificateInfoResponse(BaseModel):
  serial_number: str
  subject: str
  valid_from: str
  valid_until: str
  is_valid: bool
