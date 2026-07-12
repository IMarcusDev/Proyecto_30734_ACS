from src.config.dotenv import Env
from src.schemas.document import StampPlacement
from src.services.file_service import FileService
from src.services.hash_service import HashService
from src.services.signature_service import SignatureService
from src.services.stamp_service import StampService


class DocumentService:
  def __init__(
    self,
    file_service: FileService,
    signature_service: SignatureService,
    hash_service: HashService,
    stamp_service: StampService | None = None
  ):
    self.file_service = file_service
    self.signature_service = signature_service
    self.hash_service = hash_service
    self.stamp_service = stamp_service or StampService()

  def compute_hash(self, file_name: str) -> str:
    content = self.file_service.read_file(file_name, Env.DOCUMENTS_DIR)

    return self.hash_service.sha256(content)

  def sign_document(
    self,
    file_name: str,
    private_key,
    stamp: StampPlacement | None = None,
    signer_name: str = '',
    verify_url: str = ''
  ) -> dict:
    """Firma el hash SHA-256 del documento (RSA-PSS) en memoria.

    Si `stamp` viene, primero incrusta el sello visual (QR + firmante) y firma
    el hash del PDF sellado. No escribe nada a disco: el llamador debe validar
    la firma contra el certificado y luego invocar `persist_signature`.
    """
    content = self.file_service.read_file(f'{file_name}.pdf', Env.DOCUMENTS_DIR)

    if stamp is not None:
      content = self.stamp_service.stamp_pdf(
        content,
        page=stamp.page,
        x=stamp.x,
        y=stamp.y,
        width=stamp.width,
        signer_name=signer_name,
        verify_url=verify_url,
      )

    digest = bytes.fromhex(self.hash_service.sha256(content))
    signature = self.signature_service.sign_digest(digest, private_key)

    return {
      "content":   content,
      "stamped":   stamp is not None,
      "file_path": str(self.file_service.join_path(f'{file_name}.pdf', Env.DOCUMENTS_DIR)),
      "sig_path":  str(self.file_service.join_path(f'{file_name}.sig', Env.DOCUMENTS_DIR)),
      "sha256":    digest.hex(),
      "signature": signature.hex()
    }

  def persist_signature(self, file_name: str, result: dict) -> None:
    """Escribe la firma .sig y, si el documento fue sellado, el PDF actualizado."""
    if result['stamped']:
      pdf_path = self.file_service.join_path(f'{file_name}.pdf', Env.DOCUMENTS_DIR)
      pdf_path.write_bytes(result['content'])

    sig_path = self.file_service.join_path(f'{file_name}.sig', Env.DOCUMENTS_DIR)
    sig_path.write_bytes(bytes.fromhex(result['signature']))

  def verify_document(self, file_name: str, public_key) -> dict:
    content = self.file_service.read_file(f'{file_name}.pdf', Env.DOCUMENTS_DIR)
    signature = self.file_service.read_file(f'{file_name}.sig', Env.DOCUMENTS_DIR)

    digest = bytes.fromhex(self.hash_service.sha256(content))
    is_valid = self.signature_service.verify_digest(digest, signature, public_key)

    return {
      "file_name": file_name,
      "sha256":    digest.hex(),
      "is_valid":  is_valid
    }
