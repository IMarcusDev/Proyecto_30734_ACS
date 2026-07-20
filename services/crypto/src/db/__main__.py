from src.db.base import Base
from src.db.conn import engine

import src.models.user  # noqa: F401
import src.models.certificate  # noqa: F401
import src.models.document  # noqa: F401
import src.models.audit_log  # noqa: F401
import src.models.revocation  # noqa: F401
import src.models.revoked_token  # noqa: F401
import src.models.password_reset_token  # noqa: F401


from sqlalchemy import text

from src.db.rls_policies import apply_rls

MIGRATIONS = [
  'ALTER TABLE users ADD COLUMN IF NOT EXISTS email VARCHAR(255)',
  'CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users (email)',
]


def create_tables():
  Base.metadata.create_all(bind=engine)


def apply_migrations():
  if engine.dialect.name != 'postgresql':
    return

  with engine.begin() as conn:
    for statement in MIGRATIONS:
      conn.execute(text(statement))


create_tables()
apply_migrations()
apply_rls()
