from cryptography.hazmat.primitives import serialization
from fastapi import APIRouter, Depends, HTTPException

from src.schemas.certificate import (
  CertificateInfoResponse,
  CertificateIssueRequest,
  CertificateIssueResponse,
)
from src.security.dependencies import get_current_user
from src.services.certificate_service import CertificateService
from src.services.signature_service import SignatureService

router = APIRouter(prefix='/cert', tags=['certificates'])


@router.post('/', response_model=CertificateIssueResponse, status_code=201)
def issue_certificate(
  body: CertificateIssueRequest,
  user: dict = Depends(get_current_user)
):
  try:
    signature_service = SignatureService()
    certificate_service = CertificateService(signature_service)

    private_key, _ = signature_service.generate_key_pair()

    certificate = certificate_service.create_self_signed_certificate(
      private_key=private_key,
      common_name=body.common_name,
      organization=body.organization,
      country=body.country,
    )

    certificate_service.save_certificate(certificate)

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
    }

  except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))


@router.get('/{serial}', response_model=CertificateInfoResponse)
def get_certificate(serial: str, user: dict = Depends(get_current_user)):
  try:
    certificate_service = CertificateService(SignatureService())

    # Certificado se busca en el almacén persistente por su serial
    certificate = certificate_service.load_certificate(serial)

    return {
      'serial_number': hex(certificate.serial_number),
      'subject': certificate.subject.rfc4514_string(),
      'valid_from': certificate.not_valid_before_utc.isoformat(),
      'valid_until': certificate.not_valid_after_utc.isoformat(),
      'is_valid': certificate_service.validate_certificate(certificate),
    }

  except FileNotFoundError:
    raise HTTPException(
      status_code=404,
      detail=f'No se encontró el certificado con serial {serial}'
    )

  except Exception as e:
    raise HTTPException(status_code=400, detail=str(e))


@router.delete('/{serial}')
def revoke_certificate(serial: str, user: dict = Depends(get_current_user)):
  try:
    certificate_service = CertificateService(SignatureService())

    certificate_service.delete_certificate(serial)

    return {'message': 'Certificado revocado correctamente'}

  except FileNotFoundError:
    raise HTTPException(
      status_code=404,
      detail=f'No se encontró el certificado con serial {serial}'
    )

  except Exception as e:
    raise HTTPException(status_code=400, detail=str(e))
