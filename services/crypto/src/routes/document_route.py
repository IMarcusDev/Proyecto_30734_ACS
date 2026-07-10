import os

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse

from src.config.dotenv import Env
from src.schemas.document import DocumentSignRequest, DocumentSignResponse
from src.security.dependencies import get_current_user
from src.services.document_service import DocumentService
from src.services.file_service import FileService
from src.services.signature_service import SignatureService

router = APIRouter(prefix='/document', tags=['documents'])

doc_path = Env.DOCUMENTS_DIR


@router.post('/upload', status_code=201)
def upload_document(file: UploadFile, user: dict = Depends(get_current_user)):
  if not file.filename:
    raise HTTPException(status_code=400, detail='El nombre del archivo está vacío')

  try:
    file_service = FileService()

    file_path = file_service.save_file(file, doc_path)

    return {
      'file_path': file_path,
      'filename': file.filename,
    }

  except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))


@router.post('/{file_name}/sign', response_model=DocumentSignResponse)
def sign_document(
  file_name: str,
  body: DocumentSignRequest,
  user: dict = Depends(get_current_user)
):
  try:
    file_service = FileService()
    signature_service = SignatureService()
    document_service = DocumentService(file_service, signature_service)

    private_key = signature_service.load_private_key_from_pem(body.private_key)

    return document_service.sign_document(file_name, private_key)

  except FileNotFoundError as e:
    raise HTTPException(status_code=404, detail=str(e))

  except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))


@router.get('/{file_path:path}')
def get_document(
  file_path: str,
  meta: bool = False,
  user: dict = Depends(get_current_user)
):
  try:
    file_service = FileService()
    content = file_service.read_file(file_path, doc_path)

    if meta:
      return {
        'file_path': file_path,
        'filename': os.path.basename(file_path),
        'size_bytes': len(content),
      }

    return FileResponse(
      file_service.join_path(file_path, doc_path),
      filename=os.path.basename(file_path),
    )

  except FileNotFoundError as e:
    raise HTTPException(status_code=404, detail=str(e))

  except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))


@router.delete('/{file_path:path}')
def delete_document(file_path: str, user: dict = Depends(get_current_user)):
  try:
    file_service = FileService()
    file_service.delete_file(file_path, doc_path)

    return {'message': 'Documento eliminado correctamente'}

  except FileNotFoundError as e:
    raise HTTPException(status_code=404, detail=str(e))

  except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))
