from datetime import datetime, timezone

from sqlalchemy.orm import Session

from src.models.password_reset_token import PasswordResetToken


class PasswordResetRepository:
  def __init__(self, db: Session):
    self.db = db

  def create(self, user_id: int, token_hash: str, expires_at: datetime) -> PasswordResetToken:
    token = PasswordResetToken(
      user_id=user_id,
      token_hash=token_hash,
      expires_at=expires_at
    )

    self.db.add(token)
    self.db.commit()
    self.db.refresh(token)

    return token

  def get_by_hash(self, token_hash: str) -> PasswordResetToken | None:
    return (
      self.db.query(PasswordResetToken)
      .filter(PasswordResetToken.token_hash == token_hash)
      .first()
    )

  def mark_used(self, token: PasswordResetToken) -> None:
    token.used_at = datetime.now(timezone.utc)

    self.db.commit()

  def invalidate_active_for_user(self, user_id: int) -> None:
    # Pedir un token nuevo anula los anteriores: solo el último enlace sirve
    now = datetime.now(timezone.utc)

    (
      self.db.query(PasswordResetToken)
      .filter(
        PasswordResetToken.user_id == user_id,
        PasswordResetToken.used_at.is_(None)
      )
      .update({PasswordResetToken.used_at: now})
    )

    self.db.commit()
