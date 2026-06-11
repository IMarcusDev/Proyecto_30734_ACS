from src.models.user import User
from src.repositories.user_repository import UserRepository
from src.services.password_service import PasswordService
from src.services.jwt_service import JwtService


class AuthService:
  def __init__(self, user_repo: UserRepository, password_serv: PasswordService, jwt_serv: JwtService) -> None:
    self.user_repo = user_repo
    self.password_serv = password_serv
    self.jwt_serv = jwt_serv

  def login(self, username, password) -> str:
    user = self.user_repo.get_by_username(username)

    if not user:
      raise Exception("Invalid credentials")

    if not self.password_serv.verify_password(password, user.password):
      raise Exception("Invalid credentials")

    token = self.jwt_serv.generate_token(user.id)

    return token
