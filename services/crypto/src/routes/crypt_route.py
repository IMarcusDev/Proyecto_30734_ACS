from urllib.parse import quote

from fastapi import APIRouter, Depends, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from src.db.conn import get_db
from src.repositories.certificate_repository import CertificateRepository
from src.schemas.crypt import DecryptRequest, EncryptResponse
from src.security.dependencies import get_current_user
from src.services.audit_service import AuditService
from src.services.ca_service import CaService
from src.services.certificate_service import CertificateService
from src.services.crypt_service import CryptService
from src.services.signature_service import SignatureService

router = APIRouter(prefix='/crypt', tags=['encryption'])


@router.post('/encrypt', response_model=EncryptResponse)
def encrypt_file(
  request: Request,
  file: UploadFile,
  certificate_serial: str = Form(),
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  """Cifra un archivo para el titular de un certificado (cifrado híbrido ADR-005)."""
  record = CertificateRepository(db).get_by_serial(certificate_serial)

  if record is None:
    raise HTTPException(
      status_code=404,
      detail=f'No se encontró el certificado con serial {certificate_serial}'
    )

  if record.status == 'revoked':
    raise HTTPException(status_code=409, detail='El certificado está revocado')

  certificate_service = CertificateService(CaService())

  try:
    certificate = certificate_service.load_certificate(certificate_serial)

  except FileNotFoundError:
    raise HTTPException(
      status_code=404,
      detail=f'No se encontró el certificado con serial {certificate_serial}'
    )

  if not certificate_service.is_within_validity(certificate):
    raise HTTPException(status_code=409, detail='El certificado está expirado')

  envelope = CryptService().encrypt_hybrid(
    file.file.read(),
    certificate.public_key(),
    filename=file.filename or ''
  )

  AuditService(db).log('encrypt:file', resource=f'cert:{certificate_serial}',
                       user_id=int(user['sub']), request=request)

  return {
    'certificate_serial': certificate_serial,
    'envelope': envelope,
  }


@router.post('/decrypt')
def decrypt_file(
  body: DecryptRequest,
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  """Descifra un sobre híbrido con la clave privada RSA del destinatario."""
  audit = AuditService(db)

  try:
    private_key = SignatureService().load_private_key_from_pem(body.private_key)

    plaintext = CryptService().decrypt_hybrid(
      body.envelope.model_dump(),
      private_key
    )

    audit.log('decrypt:file', resource=body.envelope.filename or None,
              user_id=int(user['sub']), request=request)

  except ValueError as e:
    audit.log('decrypt:file', user_id=int(user['sub']),
              outcome='failure', detail=str(e), request=request)

    raise HTTPException(status_code=400, detail=str(e))

  except Exception:
    audit.log('decrypt:file', user_id=int(user['sub']),
              outcome='failure', detail='clave incorrecta o sobre corrupto',
              request=request)

    raise HTTPException(
      status_code=400,
      detail='No se pudo descifrar: clave incorrecta o sobre corrupto'
    )

  filename = body.envelope.filename or 'archivo.bin'

  return Response(
    content=plaintext,
    media_type='application/octet-stream',
    headers={
      'Content-Disposition': f"attachment; filename*=UTF-8''{quote(filename)}"
    }
  )
