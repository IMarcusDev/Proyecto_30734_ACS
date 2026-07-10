from src.services.file_service import FileService
from src.services.hash_service import HashService
from src.services.signature_service import SignatureService
from src.config.dotenv import Env


class DocumentService:
  def __init__(
    self,
    file_service: FileService,
    signature_service: SignatureService,
    hash_service: HashService
  ):
    self.file_service = file_service
    self.signature_service = signature_service
    self.hash_service = hash_service

  def compute_hash(self, file_name: str) -> str:
    content = self.file_service.read_file(file_name, Env.DOCUMENTS_DIR)

    return self.hash_service.sha256(content)

  def sign_document(self, file_name: str, private_key) -> dict:
    """Firma el hash SHA-256 del documento (RSA-PSS) y guarda la firma .sig."""
    content = self.file_service.read_file(f'{file_name}.pdf', Env.DOCUMENTS_DIR)

    digest = bytes.fromhex(self.hash_service.sha256(content))
    signature = self.signature_service.sign_digest(digest, private_key)

    sig_path = self.file_service.join_path(f'{file_name}.sig', Env.DOCUMENTS_DIR)
    sig_path.write_bytes(signature)

    return {
      "file_path": str(self.file_service.join_path(f'{file_name}.pdf', Env.DOCUMENTS_DIR)),
      "sig_path":  str(sig_path),
      "sha256":    digest.hex(),
      "signature": signature.hex()
    }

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
