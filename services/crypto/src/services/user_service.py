from src.errors import ConflictError, NotFoundError
from src.models.user import User
from src.repositories.user_repository import UserRepository
from src.services.password_service import PasswordService


class UserService:
  def __init__(self, user_repo: UserRepository, password_serv: PasswordService):
    self.user_repo = user_repo
    self.password_serv = password_serv

  def get_user_by_id(self, id: int) -> User | None:
    return self.user_repo.get_by_id(id)

  def get_user_by_username(self, username: str) -> User | None:
    return self.user_repo.get_by_username(username)

  def create_user(self, username: str, password: str, name: str, email: str | None = None) -> User:
    existing_user = self.user_repo.get_by_username(username)

    if existing_user:
      raise ConflictError('Username already exists')

    if email is not None and self.user_repo.get_by_email(email):
      raise ConflictError('Email already exists')

    return self.user_repo.create(
      username,
      self.password_serv.hash_password(password),
      name,
      email=email
    )

  def update_user(self, id: int, name: str | None = None, password: str | None = None) -> User:
    user = self.user_repo.get_by_id(id)

    if user is None:
      raise NotFoundError(f'No se ha encontrado el usuario de id {id}')

    password_hash = (
      self.password_serv.hash_password(password)
      if password is not None
      else None
    )

    return self.user_repo.update(user, name=name, password=password_hash)

  def delete_user(self, id: int) -> None:
    user = self.user_repo.get_by_id(id)

    if user is None:
      raise NotFoundError(f'No se ha encontrado el usuario de id {id}')

    self.user_repo.delete(user)
