from sqlalchemy import text
from sqlalchemy.orm import Session


def set_rls_context(db: Session, user_id: int | None, role: str) -> None:
  """Fija usuario/rol como variables de transacción para las políticas RLS.

  Opción B de Seguridad.md §5.2: set_config(..., true) == SET LOCAL, así el
  valor no se filtra entre conexiones reutilizadas por el pool (§5.4).
  Solo aplica en PostgreSQL; en otros motores (tests) no hace nada.
  """
  if db.get_bind().dialect.name != 'postgresql':
    return

  db.execute(
    text(
      "SELECT set_config('app.current_user_id', :uid, true), "
      "set_config('app.current_user_role', :role, true)"
    ),
    {'uid': str(user_id) if user_id is not None else '0', 'role': role}
  )
