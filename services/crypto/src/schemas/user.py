from pydantic import BaseModel, Field


class UserCreateRequest(BaseModel):
  username: str = Field(min_length=3, max_length=100)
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
  name: str
  role: str
