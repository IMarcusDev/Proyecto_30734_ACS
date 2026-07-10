import jwt
from datetime import datetime, timedelta, timezone


class JwtService:
  def __init__(self, secret_key: str):
    self.secret_key = secret_key

  def generate_token(self, user_id: int):
    payload = {
      "sub": str(user_id),
      "exp": datetime.now(timezone.utc) + timedelta(hours=1)
    }

    return jwt.encode(
      payload,
      self.secret_key,
      algorithm="HS256"
    )

  def verify_token(self, token: str):
    return jwt.decode(
      token,
      self.secret_key,
      algorithms=["HS256"]
    )
