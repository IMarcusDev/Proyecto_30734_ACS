from cryptography.hazmat.primitives import serialization
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from src.constants import CertStatus, Role
from src.db.conn import get_db
from src.errors import ConflictError
from src.repositories.certificate_repository import CertificateRepository
from src.routes.common import build_certificate_service, get_certificate_record_or_404
from src.schemas.certificate import (
  CertificateInfoResponse,
  CertificateIssueRequest,
  CertificateIssueResponse,
  CertificateListItem,
  CrlEntry,
)
from src.security.dependencies import get_current_user
from src.security.permissions import require_owner_or
from src.security.rls import set_rls_context
from src.services.audit_service import AuditService
from src.services.ca_service import CaService
from src.services.signature_service import SignatureService

router = APIRouter(prefix='/cert', tags=['certificates'])


# Ancla de confianza pública: cualquiera puede descargar el certificado de la CA
@router.get('/ca')
def get_ca_certificate():
  return {'ca_certificate': CaService().certificate_pem()}


# Registro CRL público: estado de revocación consultable sin autenticación
@router.get('/crl', response_model=list[CrlEntry])
def get_crl(db: Session = Depends(get_db)):
  set_rls_context(db, None, Role.SERVICE)

  return [
    {
      'serial': certificate.serial,
      'common_name': certificate.common_name,
      'revoked_at': revocation.revoked_at.isoformat(),
      'reason': revocation.reason,
    }
    for certificate, revocation in CertificateRepository(db).list_revocations()
  ]


@router.get('/', response_model=list[CertificateListItem])
def list_own_certificates(
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  return [
    c.to_dict()
    for c in CertificateRepository(db).list_by_user(int(user['sub']))
  ]


@router.post('/', response_model=CertificateIssueResponse, status_code=201)
def issue_certificate(
  body: CertificateIssueRequest,
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  signature_service = SignatureService()
  certificate_service = build_certificate_service()

  private_key, public_key = signature_service.generate_key_pair()

  certificate = certificate_service.issue_certificate(
    public_key=public_key,
    common_name=body.common_name,
    organization=body.organization,
    country=body.country,
  )

  certificate_service.save_certificate(certificate)

  CertificateRepository(db).create(
    serial=hex(certificate.serial_number),
    common_name=body.common_name,
    organization=body.organization,
    country=body.country,
    user_id=int(user['sub']),
    issued_at=certificate.not_valid_before_utc,
    expires_at=certificate.not_valid_after_utc,
  )

  AuditService(db).log('issue:cert', resource=f'cert:{hex(certificate.serial_number)}',
                       user_id=int(user['sub']), request=request)

  cert_pem = certificate.public_bytes(serialization.Encoding.PEM).decode()

  # La clave privada se entrega una única vez y no se persiste en el servidor
  private_key_pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
  ).decode()

  return {
    'certificate': cert_pem,
    'private_key': private_key_pem,
    'serial_number': hex(certificate.serial_number),
    'ca_certificate': certificate_service.ca_service.certificate_pem(),
  }


@router.get('/{serial}', response_model=CertificateInfoResponse)
def get_certificate(
  serial: str,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  record = get_certificate_record_or_404(db, serial)

  require_owner_or(user, record.user_id, 'read:cert')

  certificate_service = build_certificate_service()
  certificate = certificate_service.load_certificate(serial)

  chain_valid = certificate_service.verify_chain(certificate)
  within_validity = certificate_service.is_within_validity(certificate)

  revocation = CertificateRepository(db).get_revocation(record.id)

  if revocation is not None:
    status = CertStatus.REVOKED
  elif not within_validity:
    status = CertStatus.EXPIRED
  elif not chain_valid:
    status = CertStatus.INVALID
  else:
    status = CertStatus.VALID

  return {
    'serial_number': record.serial,
    'subject': certificate.subject.rfc4514_string(),
    'valid_from': certificate.not_valid_before_utc.isoformat(),
    'valid_until': certificate.not_valid_after_utc.isoformat(),
    'status': status,
    'chain_valid': chain_valid,
    'is_valid': status == CertStatus.VALID,
    'revoked_at': revocation.revoked_at.isoformat() if revocation else None,
    'revocation_reason': revocation.reason if revocation else None,
  }


@router.delete('/{serial}')
def revoke_certificate(
  serial: str,
  request: Request,
  reason: str | None = None,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  record = get_certificate_record_or_404(db, serial)

  # El titular revoca lo suyo; admin puede revocar cualquiera (revoke:cert:any)
  require_owner_or(user, record.user_id, 'revoke:cert')

  if record.status == CertStatus.REVOKED:
    raise ConflictError('El certificado ya está revocado')

  CertificateRepository(db).revoke(record, reason)

  AuditService(db).log('revoke:cert', resource=f'cert:{serial}',
                       user_id=int(user['sub']), detail=reason, request=request)

  return {'message': 'Certificado revocado correctamente'}
