from pydantic import BaseModel, Field

from src.schemas.auth import EMAIL_PATTERN


class UserCreateRequest(BaseModel):
  username: str = Field(min_length=3, max_length=100)
  email: str = Field(max_length=255, pattern=EMAIL_PATTERN)
  password: str = Field(min_length=8)
  name: str = Field(min_length=1, max_length=30)


class UserUpdateRequest(BaseModel):
  name: str | None = Field(default=None, min_length=1, max_length=30)
  password: str | None = Field(default=None, min_length=8)


class UserRoleUpdateRequest(BaseModel):
  role: str = Field(pattern='^(firmante|admin)$')


class UserResponse(BaseModel):
  id: int
  username: str
  # None en cuentas creadas antes de que el registro pidiera email
  email: str | None = None
  name: str
  role: str
