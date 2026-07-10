from sqlalchemy import text

from src.db.conn import engine

# Políticas RLS (Seguridad.md §5.3, RS-12): certificates, documents, audit_logs.
# El rol 'service' lo usa la app para lecturas públicas controladas
# (portal de verificación y CRL) sin usuario autenticado.

RLS_STATEMENTS = [
  # --- certificates
  'ALTER TABLE certificates ENABLE ROW LEVEL SECURITY',
  'ALTER TABLE certificates FORCE ROW LEVEL SECURITY',
  'DROP POLICY IF EXISTS cert_own ON certificates',
  """CREATE POLICY cert_own ON certificates FOR ALL
     USING (user_id = current_setting('app.current_user_id', true)::int)
     WITH CHECK (user_id = current_setting('app.current_user_id', true)::int)""",
  'DROP POLICY IF EXISTS cert_admin ON certificates',
  """CREATE POLICY cert_admin ON certificates FOR ALL
     USING (current_setting('app.current_user_role', true) = 'admin')""",
  'DROP POLICY IF EXISTS cert_service_read ON certificates',
  """CREATE POLICY cert_service_read ON certificates FOR SELECT
     USING (current_setting('app.current_user_role', true) = 'service')""",

  # --- documents
  'ALTER TABLE documents ENABLE ROW LEVEL SECURITY',
  'ALTER TABLE documents FORCE ROW LEVEL SECURITY',
  'DROP POLICY IF EXISTS doc_own ON documents',
  """CREATE POLICY doc_own ON documents FOR ALL
     USING (user_id = current_setting('app.current_user_id', true)::int)
     WITH CHECK (user_id = current_setting('app.current_user_id', true)::int)""",
  'DROP POLICY IF EXISTS doc_admin ON documents',
  """CREATE POLICY doc_admin ON documents FOR ALL
     USING (current_setting('app.current_user_role', true) = 'admin')""",
  'DROP POLICY IF EXISTS doc_service_read ON documents',
  """CREATE POLICY doc_service_read ON documents FOR SELECT
     USING (current_setting('app.current_user_role', true) = 'service')""",

  # --- audit_logs: cualquiera inserta; lectura propia o admin
  'ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY',
  'ALTER TABLE audit_logs FORCE ROW LEVEL SECURITY',
  'DROP POLICY IF EXISTS audit_insert ON audit_logs',
  'CREATE POLICY audit_insert ON audit_logs FOR INSERT WITH CHECK (true)',
  'DROP POLICY IF EXISTS audit_read ON audit_logs',
  """CREATE POLICY audit_read ON audit_logs FOR SELECT
     USING (
       user_id = current_setting('app.current_user_id', true)::int
       OR current_setting('app.current_user_role', true) IN ('admin', 'auditor')
     )""",

  # --- revocations: siguen al certificado (lectura pública para la CRL)
  'ALTER TABLE revocations ENABLE ROW LEVEL SECURITY',
  'ALTER TABLE revocations FORCE ROW LEVEL SECURITY',
  'DROP POLICY IF EXISTS revocation_read ON revocations',
  'CREATE POLICY revocation_read ON revocations FOR SELECT USING (true)',
  'DROP POLICY IF EXISTS revocation_write ON revocations',
  """CREATE POLICY revocation_write ON revocations FOR INSERT
     WITH CHECK (current_setting('app.current_user_id', true) IS NOT NULL)""",
]


def apply_rls():
  if engine.dialect.name != 'postgresql':
    print('RLS omitido: solo aplica en PostgreSQL')

    return

  with engine.begin() as conn:
    for statement in RLS_STATEMENTS:
      conn.execute(text(statement))

  print('Políticas RLS aplicadas')
