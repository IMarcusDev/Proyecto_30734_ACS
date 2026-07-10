from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.db.conn import get_db
from src.repositories.user_repository import UserRepository
from src.schemas.user import UserCreateRequest, UserResponse, UserUpdateRequest
from src.security.dependencies import get_current_user
from src.services.password_service import PasswordService
from src.services.user_service import UserService

router = APIRouter(prefix='/users', tags=['users'])


def build_user_service(db: Session) -> UserService:
  return UserService(UserRepository(db), PasswordService())


def ensure_own_account(user: dict, user_id: int):
  # Hasta implementar RBAC (Sprint 5), cada usuario solo gestiona su cuenta
  if int(user['sub']) != user_id:
    raise HTTPException(
      status_code=403,
      detail='No puede modificar una cuenta ajena'
    )


# Registro público
@router.post('/', response_model=UserResponse, status_code=201)
def create_user(body: UserCreateRequest, db: Session = Depends(get_db)):
  try:
    user = build_user_service(db).create_user(body.username, body.password, body.name)

    return user.to_dict()

  except ValueError as e:
    raise HTTPException(status_code=409, detail=str(e))


@router.get('/{user_id}', response_model=UserResponse)
def get_user(
  user_id: int,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  found = build_user_service(db).get_user_by_id(user_id)

  if found is None:
    raise HTTPException(
      status_code=404,
      detail=f'No se ha encontrado el usuario de id {user_id}'
    )

  return found.to_dict()


@router.put('/{user_id}', response_model=UserResponse)
def update_user(
  user_id: int,
  body: UserUpdateRequest,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  ensure_own_account(user, user_id)

  try:
    updated = build_user_service(db).update_user(
      user_id,
      name=body.name,
      password=body.password
    )

    return updated.to_dict()

  except LookupError as e:
    raise HTTPException(status_code=404, detail=str(e))


@router.delete('/{user_id}')
def delete_user(
  user_id: int,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  ensure_own_account(user, user_id)

  try:
    build_user_service(db).delete_user(user_id)

    return {'message': 'Usuario eliminado correctamente'}

  except LookupError as e:
    raise HTTPException(status_code=404, detail=str(e))
