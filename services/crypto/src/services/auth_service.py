from datetime import datetime, timezone

from src.repositories.token_repository import TokenRepository
from src.repositories.user_repository import UserRepository
from src.services.jwt_service import JwtService
from src.services.password_service import PasswordService


class AuthService:
  def __init__(
    self,
    user_repo: UserRepository,
    password_serv: PasswordService,
    jwt_serv: JwtService,
    token_repo: TokenRepository
  ) -> None:
    self.user_repo = user_repo
    self.password_serv = password_serv
    self.jwt_serv = jwt_serv
    self.token_repo = token_repo

  def login(self, username: str, password: str) -> dict:
    user = self.user_repo.get_by_username(username)

    if not user:
      raise ValueError('Invalid credentials')

    if not self.password_serv.verify_password(password, user.password):
      raise ValueError('Invalid credentials')

    return {
      'access_token': self.jwt_serv.generate_token(user.id, user.role),
      'refresh_token': self.jwt_serv.generate_refresh_token(user.id, user.role)
    }

  def refresh(self, refresh_token: str) -> dict:
    payload = self.jwt_serv.verify_token(refresh_token, expected_type='refresh')

    if self.token_repo.is_revoked(payload['jti']):
      raise ValueError('Token revocado')

    # El rol se relee de la BD: un cambio de rol invalida el claim anterior
    user = self.user_repo.get_by_id(int(payload['sub']))

    if user is None:
      raise ValueError('Invalid credentials')

    # Rotación: el refresh usado queda revocado y se emite un par nuevo
    self._revoke_payload(payload)

    return {
      'access_token': self.jwt_serv.generate_token(user.id, user.role),
      'refresh_token': self.jwt_serv.generate_refresh_token(user.id, user.role)
    }

  def logout(self, payload: dict) -> None:
    if self.token_repo.is_revoked(payload['jti']):
      return

    self._revoke_payload(payload)

  def _revoke_payload(self, payload: dict) -> None:
    self.token_repo.revoke(
      payload['jti'],
      datetime.fromtimestamp(payload['exp'], tz=timezone.utc)
    )
