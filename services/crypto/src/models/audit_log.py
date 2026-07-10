from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base


class AuditLog(Base):
  __tablename__ = 'audit_logs'

  id: Mapped[int] = mapped_column(
    Integer,
    primary_key=True,
    index=True
  )

  # Nullable: eventos anónimos (login fallido, verificación pública).
  # SET NULL: la auditoría sobrevive al borrado del usuario, anonimizada.
  user_id: Mapped[int | None] = mapped_column(
    ForeignKey('users.id', ondelete='SET NULL'),
    nullable=True,
    index=True
  )

  # Convención accion:recurso (ej. 'crear:certificado', 'firmar:documento')
  action: Mapped[str] = mapped_column(
    String(100),
    nullable=False,
    index=True
  )

  resource: Mapped[str | None] = mapped_column(
    String(255),
    nullable=True
  )

  # success | failure
  outcome: Mapped[str] = mapped_column(
    String(20),
    nullable=False,
    default='success'
  )

  detail: Mapped[str | None] = mapped_column(
    Text,
    nullable=True
  )

  ip_address: Mapped[str | None] = mapped_column(
    String(45),
    nullable=True
  )

  created_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    nullable=False
  )

  def to_dict(self):
    return {
      'id': self.id,
      'user_id': self.user_id,
      'action': self.action,
      'resource': self.resource,
      'outcome': self.outcome,
      'detail': self.detail,
      'ip_address': self.ip_address,
      'created_at': self.created_at.isoformat()
    }
