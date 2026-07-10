from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base


class Certificate(Base):
  __tablename__ = 'certificates'

  id: Mapped[int] = mapped_column(
    Integer,
    primary_key=True,
    index=True
  )

  # Serial X.509 en hexadecimal (como lo expone la API)
  serial: Mapped[str] = mapped_column(
    String(64),
    unique=True,
    nullable=False,
    index=True
  )

  common_name: Mapped[str] = mapped_column(
    String(100),
    nullable=False
  )

  organization: Mapped[str] = mapped_column(
    String(100),
    nullable=False
  )

  country: Mapped[str] = mapped_column(
    String(2),
    nullable=False,
    default='EC'
  )

  # valid | expired | revoked
  status: Mapped[str] = mapped_column(
    String(20),
    nullable=False,
    default='valid'
  )

  user_id: Mapped[int] = mapped_column(
    ForeignKey('users.id', ondelete='CASCADE'),
    nullable=False,
    index=True
  )

  issued_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    nullable=False
  )

  expires_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    nullable=False
  )

  def to_dict(self):
    return {
      'id': self.id,
      'serial': self.serial,
      'common_name': self.common_name,
      'organization': self.organization,
      'country': self.country,
      'status': self.status,
      'user_id': self.user_id,
      'issued_at': self.issued_at.isoformat(),
      'expires_at': self.expires_at.isoformat()
    }
