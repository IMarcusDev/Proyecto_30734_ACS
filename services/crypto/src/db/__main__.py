from src.db.base import Base
from src.db.conn import engine

# Importar todos los modelos para registrarlos en el metadata
import src.models.user  # noqa: F401
import src.models.certificate  # noqa: F401
import src.models.document  # noqa: F401
import src.models.audit_log  # noqa: F401
import src.models.revocation  # noqa: F401
import src.models.revoked_token  # noqa: F401


from src.db.rls_policies import apply_rls


def create_tables():
  Base.metadata.create_all(bind=engine)


create_tables()
apply_rls()
