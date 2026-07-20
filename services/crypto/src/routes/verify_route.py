import os

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from src.config.dotenv import Env
from src.constants import Role
from src.db.conn import get_db
from src.repositories.certificate_repository import CertificateRepository
from src.repositories.document_repository import DocumentRepository
from src.schemas.document import VerifyResponse
from src.security.rls import set_rls_context
from src.services.audit_service import AuditService
from src.services.ca_service import CaService
from src.services.certificate_service import CertificateService
from src.services.document_service import DocumentService
from src.services.file_service import FileService
from src.services.hash_service import HashService
from src.services.signature_service import SignatureService

# Portal público de verificación: no requiere autenticación (mejora vs FIRMAEC)
router = APIRouter(prefix='/verify', tags=['verification'])


@router.get('/{document_id}', response_model=VerifyResponse)
def verify_document(document_id: int, request: Request, db: Session = Depends(get_db)):
  # Lectura pública controlada: las políticas RLS permiten SELECT al rol 'service'
  set_rls_context(db, None, Role.SERVICE)

  document = DocumentRepository(db).get_by_id(document_id)

  if document is None:
    raise HTTPException(
      status_code=404,
      detail=f'No se encontró el documento con id {document_id}'
    )

  file_service = FileService()
  hash_service = HashService()

  try:
    content = file_service.read_file(document.filename, Env.DOCUMENTS_DIR)

  except FileNotFoundError:
    raise HTTPException(
      status_code=404,
      detail=f'No se encontró el documento con id {document_id}'
    )

  current_hash = hash_service.sha256(content)
  integrity_ok = current_hash == document.sha256

  base = {
    'document_id': document.id,
    'filename': document.filename,
    'sha256': current_hash,
    'integrity_ok': integrity_ok,
  }

  if document.signed_at is None or document.certificate_serial is None:
    return {
      **base,
      'signed': False,
      'signature_valid': False,
      'is_valid': False,
    }

  certificate_service = CertificateService(CaService())
  certificate_repo = CertificateRepository(db)

  record = certificate_repo.get_by_serial(document.certificate_serial)

  signature_valid = False
  certificate_info = None
  certificate_ok = False

  try:
    certificate = certificate_service.load_certificate(document.certificate_serial)

    file_stem = os.path.splitext(document.filename)[0]
    document_service = DocumentService(file_service, SignatureService(), hash_service)
    result = document_service.verify_document(file_stem, certificate.public_key())
    signature_valid = result['is_valid']

    chain_valid = certificate_service.verify_chain(certificate)
    within_validity = certificate_service.is_within_validity(certificate)
    revoked = record is not None and record.status == 'revoked'

    if revoked:
      status = 'revoked'
    elif not within_validity:
      status = 'expired'
    elif not chain_valid:
      status = 'invalid'
    else:
      status = 'valid'
      certificate_ok = True

    certificate_info = {
      'serial': document.certificate_serial,
      'common_name': record.common_name if record else '',
      'status': status,
    }

  except FileNotFoundError:
    pass

  is_valid = integrity_ok and signature_valid and certificate_ok

  AuditService(db).log('verify:document', resource=f'document:{document.id}',
                       outcome='success' if is_valid else 'failure',
                       detail=f'integrity={integrity_ok} signature={signature_valid}',
                       request=request)

  return {
    **base,
    'signed': True,
    'signed_at': document.signed_at.isoformat(),
    'signature_valid': signature_valid,
    'certificate': certificate_info,
    'is_valid': is_valid,
  }
