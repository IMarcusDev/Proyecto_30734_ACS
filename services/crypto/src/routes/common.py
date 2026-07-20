"""Utilidades compartidas por las rutas para evitar duplicación (NC-02, NC-03)."""

from sqlalchemy.orm import Session

from src.errors import NotFoundError
from src.models.certificate import Certificate
from src.repositories.certificate_repository import CertificateRepository
from src.services.ca_service import CaService
from src.services.certificate_service import CertificateService


def build_certificate_service() -> CertificateService:
  """Constructor único del servicio de certificados (NC-03)."""
  return CertificateService(CaService())


def get_certificate_record_or_404(db: Session, serial: str) -> Certificate:
  """Devuelve el metadato del certificado o lanza 404 con el mensaje estándar."""
  record = CertificateRepository(db).get_by_serial(serial)

  if record is None:
    raise NotFoundError(f'No se encontró el certificado con serial {serial}')

  return record
