from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.db.conn import get_db
from src.models.audit_log import AuditLog
from src.security.dependencies import get_current_user
from src.security.permissions import require

router = APIRouter(prefix='/audit', tags=['audit'])

PAGE_SIZE = 100


@router.get('/')
def list_audit_logs(
  user_id: int | None = None,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  """Auditoría global: función exclusiva de admin (read:audit:any).

  Opcional ?user_id= para acotar la bitácora de un usuario concreto.
  """
  require(user, 'read:audit:any')

  query = db.query(AuditLog)

  if user_id is not None:
    query = query.filter(AuditLog.user_id == user_id)

  return [
    log.to_dict()
    for log in query.order_by(AuditLog.created_at.desc()).limit(PAGE_SIZE).all()
  ]
