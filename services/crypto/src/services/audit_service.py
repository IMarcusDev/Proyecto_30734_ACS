import logging
from datetime import datetime, timezone

from fastapi import Request
from sqlalchemy.orm import Session

from src.models.audit_log import AuditLog

logger = logging.getLogger('audit')


class AuditService:
  """Auditoría estructurada (OE-7): registra en BD y en el log de aplicación.

  Un fallo al auditar nunca debe romper la petición: se degrada a warning.
  """

  def __init__(self, db: Session):
    self.db = db

  def log(
    self,
    action: str,
    resource: str | None = None,
    user_id: int | None = None,
    outcome: str = 'success',
    detail: str | None = None,
    request: Request | None = None
  ) -> None:
    ip = request.client.host if request is not None and request.client else None

    try:
      self.db.add(AuditLog(
        user_id=user_id,
        action=action,
        resource=resource,
        outcome=outcome,
        detail=detail,
        ip_address=ip,
        created_at=datetime.now(timezone.utc)
      ))
      self.db.commit()

    except Exception as e:
      self.db.rollback()
      logger.warning('No se pudo registrar auditoría: %s', e)

    logger.info(
      'action=%s resource=%s user_id=%s outcome=%s ip=%s detail=%s',
      action, resource, user_id, outcome, ip, detail
    )
