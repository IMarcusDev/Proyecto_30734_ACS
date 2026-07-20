import uuid
from datetime import datetime, timedelta, timezone

import jwt

from src.config.dotenv import Env
from src.constants import Role


class JwtService:
  def __init__(self, secret_key: str):
    self.secret_key = secret_key

  def _generate(self, user_id: int, role: str, token_type: str, hours: int) -> str:
    now = datetime.now(timezone.utc)

    payload = {
      'sub': str(user_id),
      'role': role,
      'type': token_type,
      'jti': str(uuid.uuid4()),
      'iat': now,
      'exp': now + timedelta(hours=hours)
    }

    return jwt.encode(
      payload,
      self.secret_key,
      algorithm='HS256'
    )

  def generate_token(self, user_id: int, role: str = Role.FIRMANTE) -> str:
    return self._generate(user_id, role, 'access', Env.JWT_EXPIRATION_HOURS)

  def generate_refresh_token(self, user_id: int, role: str = Role.FIRMANTE) -> str:
    return self._generate(user_id, role, 'refresh', Env.JWT_REFRESH_EXPIRATION_HOURS)

  def verify_token(self, token: str, expected_type: str = 'access') -> dict:
    payload = jwt.decode(
      token,
      self.secret_key,
      algorithms=['HS256']
    )

    if payload.get('type') != expected_type:
      raise jwt.InvalidTokenError(
        f'Se esperaba un token de tipo "{expected_type}"'
      )

    return payload
