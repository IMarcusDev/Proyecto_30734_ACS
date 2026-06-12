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

  def create_user(self, username: str, password: str, name: str) -> User:
    existing_user = self.user_repo.get_by_username(username)

    if existing_user:
      raise ValueError("Username already exists")

    return self.user_repo.create(username, self.password_serv.hash_password(password), name)
