from src.services.signature_service import SignatureService
from src.services.file_service import FileService
from src.config.dotenv import Env


class DocumentService:
  def __init__(self, file_service: FileService, signature_service: SignatureService):
    self.file_service = file_service
    self.signature_service = signature_service

  def sign_document(self, file_name: str, private_key) -> dict:
    content = self.file_service.read_file(f'{file_name}.pdf', Env.DOCUMENTS_DIR)

    signature = self.signature_service.sign_bytes(content, private_key)

    sig_path = self.file_service.join_path(f'{file_name}.sig', Env.DOCUMENTS_DIR)
    sig_path.write_bytes(signature)

    return {
      "file_path": str(self.file_service.join_path(f'{file_name}.pdf', Env.DOCUMENTS_DIR)),
      "sig_path":  str(sig_path),
      "signature": signature.hex()
    }

  def verify_document(self, file_name: str, public_key) -> dict:
    content = self.file_service.read_file(f'{file_name}.pdf', Env.DOCUMENTS_DIR)
    signature = self.file_service.read_file(f'{file_name}.sig', Env.DOCUMENTS_DIR)

    is_valid = self.signature_service.verify_bytes(content, signature, public_key)

    return {
      "file_name": file_name,
      "is_valid":  is_valid
    }
