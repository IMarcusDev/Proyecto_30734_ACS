from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base


class Document(Base):
  __tablename__ = 'documents'

  id: Mapped[int] = mapped_column(
    Integer,
    primary_key=True,
    index=True
  )

  filename: Mapped[str] = mapped_column(
    String(255),
    nullable=False,
    index=True
  )

  # SHA-256 del contenido al momento de subirlo
  sha256: Mapped[str | None] = mapped_column(
    String(64),
    nullable=True
  )

  user_id: Mapped[int] = mapped_column(
    ForeignKey('users.id', ondelete='CASCADE'),
    nullable=False,
    index=True
  )

  uploaded_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    nullable=False
  )

  signed_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True),
    nullable=True
  )

  # Serial del certificado con el que se firmó (si aplica)
  certificate_serial: Mapped[str | None] = mapped_column(
    String(64),
    nullable=True
  )

  def to_dict(self):
    return {
      'id': self.id,
      'filename': self.filename,
      'sha256': self.sha256,
      'user_id': self.user_id,
      'uploaded_at': self.uploaded_at.isoformat(),
      'signed_at': self.signed_at.isoformat() if self.signed_at else None,
      'certificate_serial': self.certificate_serial
    }
