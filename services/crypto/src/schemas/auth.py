from pydantic import BaseModel, Field

# Validación básica de email sin dependencia extra (email-validator)
EMAIL_PATTERN = r'^[^@\s]+@[^@\s]+\.[^@\s]+$'


class LoginRequest(BaseModel):
  username: str
  password: str


class RefreshRequest(BaseModel):
  refresh_token: str


class TokenPairResponse(BaseModel):
  access_token: str
  refresh_token: str


class ForgotPasswordRequest(BaseModel):
  email: str = Field(max_length=255, pattern=EMAIL_PATTERN)


class ResetPasswordRequest(BaseModel):
  token: str = Field(min_length=16, max_length=128)
  new_password: str = Field(min_length=8)


class MessageResponse(BaseModel):
  message: str
