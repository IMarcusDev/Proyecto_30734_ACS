from datetime import datetime, timezone

from sqlalchemy.orm import Session

from src.constants import CertStatus
from src.models.certificate import Certificate
from src.models.revocation import Revocation


class CertificateRepository:
  def __init__(self, db: Session):
    self.db = db

  def create(
    self,
    serial: str,
    common_name: str,
    organization: str,
    country: str,
    user_id: int,
    issued_at: datetime,
    expires_at: datetime
  ) -> Certificate:
    certificate = Certificate(
      serial=serial,
      common_name=common_name,
      organization=organization,
      country=country,
      user_id=user_id,
      issued_at=issued_at,
      expires_at=expires_at
    )

    self.db.add(certificate)
    self.db.commit()
    self.db.refresh(certificate)

    return certificate

  def get_by_serial(self, serial: str) -> Certificate | None:
    return (
      self.db.query(Certificate)
      .filter(Certificate.serial == serial)
      .first()
    )

  def list_by_user(self, user_id: int) -> list[Certificate]:
    return (
      self.db.query(Certificate)
      .filter(Certificate.user_id == user_id)
      .order_by(Certificate.issued_at.desc())
      .all()
    )

  def revoke(self, certificate: Certificate, reason: str | None = None) -> Revocation:
    revocation = Revocation(
      certificate_id=certificate.id,
      reason=reason,
      revoked_at=datetime.now(timezone.utc)
    )

    certificate.status = CertStatus.REVOKED

    self.db.add(revocation)
    self.db.commit()
    self.db.refresh(revocation)

    return revocation

  def get_revocation(self, certificate_id: int) -> Revocation | None:
    return (
      self.db.query(Revocation)
      .filter(Revocation.certificate_id == certificate_id)
      .first()
    )

  def list_revocations(self) -> list[tuple]:
    """Registro CRL: pares (certificado, revocación) ordenados por fecha."""
    return (
      self.db.query(Certificate, Revocation)
      .join(Revocation, Revocation.certificate_id == Certificate.id)
      .order_by(Revocation.revoked_at.desc())
      .all()
    )
