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
  all: bool = False,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  """Auditoría propia (read:audit:own); con ?all=1 requiere read:audit:any."""
  query = db.query(AuditLog)

  if all:
    require(user, 'read:audit:any')
  else:
    require(user, 'read:audit:own')
    query = query.filter(AuditLog.user_id == int(user['sub']))

  return [
    log.to_dict()
    for log in query.order_by(AuditLog.created_at.desc()).limit(PAGE_SIZE).all()
  ]
