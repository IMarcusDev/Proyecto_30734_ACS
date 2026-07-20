from sqlalchemy.orm import Session

from src.constants import CertStatus
from src.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from src.models.document import Document
from src.repositories.certificate_repository import CertificateRepository
from src.repositories.document_repository import DocumentRepository
from src.schemas.document import StampPlacement
from src.services.ca_service import CaService
from src.services.certificate_service import CertificateService
from src.services.document_service import DocumentService
from src.services.file_service import FileService
from src.services.hash_service import HashService
from src.services.signature_service import SignatureService
from src.services.stamp_service import StampService


class DocumentSigningService:
  """Orquesta la política de firma de un documento (NC-01).

  Concentra la regla de negocio que antes vivía en la ruta: valida el certificado
  (propiedad, revocación, vigencia), firma el hash en memoria, comprueba que la
  clave privada corresponde al certificado **antes** de escribir a disco, persiste
  la firma y actualiza el hash del documento. Lanza excepciones de dominio; la
  traducción a HTTP la hacen los handlers centrales de `main.py`.
  """

  def __init__(self, db: Session):
    self.certificates = CertificateRepository(db)
    self.documents = DocumentRepository(db)
    self.document_service = DocumentService(
      FileService(), SignatureService(), HashService(), StampService()
    )
    self.signature_service = SignatureService()
    self.certificate_service = CertificateService(CaService())

  def sign(
    self,
    document: Document,
    file_name: str,
    certificate_serial: str,
    private_key_pem: str,
    user_id: int,
    verify_url: str,
    stamp: StampPlacement | None = None,
  ) -> dict:
    certificate_record = self._require_signing_certificate(certificate_serial, user_id)

    certificate = self.certificate_service.load_certificate(certificate_serial)

    if not self.certificate_service.is_within_validity(certificate):
      raise ConflictError('El certificado está expirado')

    private_key = self.signature_service.load_private_key_from_pem(private_key_pem)

    # Firma en memoria; con sello visual el QR enlaza al portal público
    result = self.document_service.sign_document(
      file_name,
      private_key,
      stamp=stamp,
      signer_name=certificate_record.common_name,
      verify_url=verify_url,
    )

    # La clave privada aportada debe corresponder al certificado declarado;
    # nada se escribe a disco hasta que esta verificación pasa
    if not self.signature_service.verify_digest(
      bytes.fromhex(result['sha256']),
      bytes.fromhex(result['signature']),
      certificate.public_key(),
    ):
      raise ValidationError('La clave privada no corresponde al certificado indicado')

    self.document_service.persist_signature(file_name, result)
    self.documents.mark_signed(document, certificate_serial, sha256=result['sha256'])

    return result

  def _require_signing_certificate(self, serial: str, user_id: int):
    record = self.certificates.get_by_serial(serial)

    if record is None:
      raise NotFoundError(f'No se encontró el certificado con serial {serial}')

    if record.user_id != user_id:
      raise ForbiddenError('No puede firmar con un certificado ajeno')

    if record.status == CertStatus.REVOKED:
      raise ConflictError('El certificado está revocado')

    return record
