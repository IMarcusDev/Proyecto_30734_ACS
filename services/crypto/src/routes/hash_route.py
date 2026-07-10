from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile

from src.schemas.crypt import HashCompareResponse, HashResponse
from src.security.dependencies import get_current_user
from src.services.hash_service import HashService

router = APIRouter(prefix='/hash', tags=['integrity'])

ALGORITHMS = ('sha256', 'sha512')


def compute(file: UploadFile, algorithm: str) -> str:
  if algorithm not in ALGORITHMS:
    raise HTTPException(
      status_code=400,
      detail=f'Algoritmo no soportado: {algorithm} (use sha256 o sha512)'
    )

  hash_service = HashService()
  content = file.file.read()

  return getattr(hash_service, algorithm)(content)


@router.post('/', response_model=HashResponse)
def hash_file(
  file: UploadFile,
  algorithm: str = Form(default='sha256'),
  user: dict = Depends(get_current_user)
):
  """Calcula el hash de un archivo (integridad, OE-6)."""
  return {
    'filename': file.filename or '',
    'algorithm': algorithm,
    'hash': compute(file, algorithm),
  }


@router.post('/compare', response_model=HashCompareResponse)
def compare_hash(
  file: UploadFile,
  expected_hash: str = Form(),
  algorithm: str = Form(default='sha256'),
  user: dict = Depends(get_current_user)
):
  """Compara el hash de un archivo con uno esperado (detección de alteraciones)."""
  computed = compute(file, algorithm)
  expected = expected_hash.strip().lower()

  return {
    'filename': file.filename or '',
    'algorithm': algorithm,
    'computed': computed,
    'expected': expected,
    'match': computed == expected,
  }
