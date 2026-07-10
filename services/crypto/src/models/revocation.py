from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base


class Revocation(Base):
  __tablename__ = 'revocations'

  id: Mapped[int] = mapped_column(
    Integer,
    primary_key=True,
    index=True
  )

  certificate_id: Mapped[int] = mapped_column(
    ForeignKey('certificates.id', ondelete='CASCADE'),
    unique=True,
    nullable=False
  )

  reason: Mapped[str | None] = mapped_column(
    String(255),
    nullable=True
  )

  revoked_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    nullable=False
  )

  def to_dict(self):
    return {
      'id': self.id,
      'certificate_id': self.certificate_id,
      'reason': self.reason,
      'revoked_at': self.revoked_at.isoformat()
    }
