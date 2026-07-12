import os

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from src.config.dotenv import Env
from src.db.conn import get_db
from src.models.document import Document
from src.repositories.certificate_repository import CertificateRepository
from src.repositories.document_repository import DocumentRepository
from src.schemas.document import (
  DocumentListItem,
  DocumentSignRequest,
  DocumentSignResponse,
)
from src.security.dependencies import get_current_user
from src.security.permissions import require_owner_or
from src.services.audit_service import AuditService
from src.services.ca_service import CaService
from src.services.certificate_service import CertificateService
from src.services.document_service import DocumentService
from src.services.file_service import FileService
from src.services.hash_service import HashService
from src.services.signature_service import SignatureService
from src.services.stamp_service import StampService

router = APIRouter(prefix='/document', tags=['documents'])

doc_path = Env.DOCUMENTS_DIR


def build_document_service() -> DocumentService:
  return DocumentService(FileService(), SignatureService(), HashService(), StampService())


def get_accessible_document(db: Session, user: dict, filename: str, action: str) -> Document:
  document = DocumentRepository(db).get_by_filename(filename)

  if document is None:
    raise HTTPException(status_code=404, detail=f'File not found: {filename}')

  # own para el dueño; admin accede vía <action>:document:any
  require_owner_or(user, document.user_id, f'{action}:document')

  return document


@router.post('/upload', status_code=201)
def upload_document(
  file: UploadFile,
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  if not file.filename:
    raise HTTPException(status_code=400, detail='El nombre del archivo está vacío')

  repo = DocumentRepository(db)

  if repo.get_by_filename(file.filename) is not None:
    raise HTTPException(
      status_code=409,
      detail=f'Ya existe un documento con el nombre {file.filename}'
    )

  try:
    file_service = FileService()

    file_path = file_service.save_file(file, doc_path)

    content = file_service.read_file(os.path.basename(file_path), doc_path)
    sha256 = HashService().sha256(content)

    document = repo.create(
      filename=os.path.basename(file_path),
      sha256=sha256,
      user_id=int(user['sub'])
    )

    AuditService(db).log('upload:document', resource=f'document:{document.id}',
                         user_id=int(user['sub']), request=request)

    return {
      'id': document.id,
      'file_path': file_path,
      'filename': document.filename,
      'sha256': sha256,
    }

  except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))


@router.get('/', response_model=list[DocumentListItem])
def list_own_documents(
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  return [
    d.to_dict()
    for d in DocumentRepository(db).list_by_user(int(user['sub']))
  ]


@router.post('/{file_name}/sign', response_model=DocumentSignResponse)
def sign_document(
  file_name: str,
  body: DocumentSignRequest,
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  # Firmar es siempre sobre documento propio (sign:document:own)
  document = get_accessible_document(db, user, f'{file_name}.pdf', 'sign')

  # El certificado debe ser del firmante y estar vigente
  certificate_record = CertificateRepository(db).get_by_serial(body.certificate_serial)

  if certificate_record is None:
    raise HTTPException(
      status_code=404,
      detail=f'No se encontró el certificado con serial {body.certificate_serial}'
    )

  if certificate_record.user_id != int(user['sub']):
    raise HTTPException(status_code=403, detail='No puede firmar con un certificado ajeno')

  if certificate_record.status == 'revoked':
    raise HTTPException(status_code=409, detail='El certificado está revocado')

  try:
    document_service = build_document_service()
    signature_service = SignatureService()
    certificate_service = CertificateService(CaService())

    certificate = certificate_service.load_certificate(body.certificate_serial)

    if not certificate_service.is_within_validity(certificate):
      raise HTTPException(status_code=409, detail='El certificado está expirado')

    private_key = signature_service.load_private_key_from_pem(body.private_key)

    # Firma en memoria; con sello visual el QR enlaza al portal público
    result = document_service.sign_document(
      file_name,
      private_key,
      stamp=body.stamp,
      signer_name=certificate_record.common_name,
      verify_url=f'{Env.FRONTEND_URL}/verificar/{document.id}',
    )

    # La clave privada aportada debe corresponder al certificado declarado;
    # nada se escribe a disco hasta que esta verificación pasa
    if not signature_service.verify_digest(
      bytes.fromhex(result['sha256']),
      bytes.fromhex(result['signature']),
      certificate.public_key()
    ):
      raise HTTPException(
        status_code=400,
        detail='La clave privada no corresponde al certificado indicado'
      )

    document_service.persist_signature(file_name, result)

    DocumentRepository(db).mark_signed(
      document, body.certificate_serial, sha256=result['sha256']
    )

    AuditService(db).log('sign:document', resource=f'document:{document.id}',
                         user_id=int(user['sub']),
                         detail=f'cert={body.certificate_serial} stamped={result["stamped"]}',
                         request=request)

    return {k: v for k, v in result.items() if k != 'content'}

  except HTTPException:
    raise

  except FileNotFoundError as e:
    raise HTTPException(status_code=404, detail=str(e))

  except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))


@router.get('/{file_path:path}')
def get_document(
  file_path: str,
  meta: bool = False,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  document = get_accessible_document(db, user, os.path.basename(file_path), 'read')

  try:
    file_service = FileService()
    content = file_service.read_file(document.filename, doc_path)

    if meta:
      return {
        **document.to_dict(),
        'size_bytes': len(content),
      }

    return FileResponse(
      file_service.join_path(document.filename, doc_path),
      filename=document.filename,
    )

  except FileNotFoundError as e:
    raise HTTPException(status_code=404, detail=str(e))

  except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))


@router.delete('/{file_path:path}')
def delete_document(
  file_path: str,
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  document = get_accessible_document(db, user, os.path.basename(file_path), 'delete')

  try:
    file_service = FileService()
    file_service.delete_file(document.filename, doc_path)

    # La firma separada (.sig) se elimina junto al documento
    sig_name = f'{os.path.splitext(document.filename)[0]}.sig'
    sig_file = file_service.join_path(sig_name, doc_path)

    if sig_file.exists():
      sig_file.unlink()

    DocumentRepository(db).delete(document)

    AuditService(db).log('delete:document', resource=f'document:{document.id}',
                         user_id=int(user['sub']), request=request)

    return {'message': 'Documento eliminado correctamente'}

  except FileNotFoundError as e:
    raise HTTPException(status_code=404, detail=str(e))

  except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))
