from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base


class PasswordResetToken(Base):
  __tablename__ = 'password_reset_tokens'

  id: Mapped[int] = mapped_column(
    Integer,
    primary_key=True,
    index=True
  )

  user_id: Mapped[int] = mapped_column(
    Integer,
    ForeignKey('users.id', ondelete='CASCADE'),
    nullable=False,
    index=True
  )

  # SHA-256 del token en claro: si la BD se filtra, los tokens no sirven
  token_hash: Mapped[str] = mapped_column(
    String(64),
    unique=True,
    nullable=False,
    index=True
  )

  expires_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    nullable=False
  )

  # Un solo uso: al consumirse se marca en vez de borrarse (trazabilidad)
  used_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True),
    nullable=True
  )
