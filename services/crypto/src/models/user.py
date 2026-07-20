from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.constants import Role
from src.db.base import Base


class User(Base):
  __tablename__ = 'users'

  id: Mapped[int] = mapped_column(
    Integer,
    primary_key=True,
    index=True
  )

  username: Mapped[str] = mapped_column(
    String(100),
    unique=True,
    nullable=False
  )

  email: Mapped[str | None] = mapped_column(
    String(255),
    unique=True,
    index=True,
    nullable=True
  )

  password: Mapped[str] = mapped_column(
    String(),
    nullable=False
  )

  name: Mapped[str] = mapped_column(
    String(30),
    nullable=False
  )

  role: Mapped[str] = mapped_column(
    String(20),
    nullable=False,
    default=Role.FIRMANTE
  )

  def to_dict(self):
    return {
      'id': self.id,
      'username': self.username,
      'email': self.email,
      'name': self.name,
      'role': self.role
    }
