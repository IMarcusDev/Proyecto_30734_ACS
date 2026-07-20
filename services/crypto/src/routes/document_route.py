import os

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from src.config.dotenv import Env
from src.db.conn import get_db
from src.models.document import Document
from src.repositories.document_repository import DocumentRepository
from src.schemas.document import (
  DocumentListItem,
  DocumentSignRequest,
  DocumentSignResponse,
)
from src.security.dependencies import get_current_user
from src.security.permissions import require_owner_or
from src.services.audit_service import AuditService
from src.services.document_signing_service import DocumentSigningService
from src.services.file_service import FileService
from src.services.hash_service import HashService

router = APIRouter(prefix='/document', tags=['documents'])

doc_path = Env.DOCUMENTS_DIR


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

  result = DocumentSigningService(db).sign(
    document,
    file_name,
    body.certificate_serial,
    body.private_key,
    user_id=int(user['sub']),
    verify_url=f'{Env.FRONTEND_URL}/verificar/{document.id}',
    stamp=body.stamp,
  )

  AuditService(db).log('sign:document', resource=f'document:{document.id}',
                       user_id=int(user['sub']),
                       detail=f'cert={body.certificate_serial} stamped={result["stamped"]}',
                       request=request)

  return {k: v for k, v in result.items() if k != 'content'}


@router.get('/{file_path:path}')
def get_document(
  file_path: str,
  meta: bool = False,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  document = get_accessible_document(db, user, os.path.basename(file_path), 'read')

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


@router.delete('/{file_path:path}')
def delete_document(
  file_path: str,
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  document = get_accessible_document(db, user, os.path.basename(file_path), 'delete')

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
