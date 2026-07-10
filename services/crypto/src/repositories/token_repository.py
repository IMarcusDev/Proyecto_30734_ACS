from datetime import datetime

from sqlalchemy.orm import Session

from src.models.revoked_token import RevokedToken


class TokenRepository:
  def __init__(self, db: Session):
    self.db = db

  def revoke(self, jti: str, expires_at: datetime):
    token = RevokedToken(
      jti=jti,
      expires_at=expires_at
    )

    self.db.add(token)
    self.db.commit()

  def is_revoked(self, jti: str) -> bool:
    return (
      self.db.query(RevokedToken)
      .filter(RevokedToken.jti == jti)
      .first()
    ) is not None
