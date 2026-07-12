from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from src.db.conn import get_db
from src.repositories.user_repository import UserRepository
from src.schemas.user import (
  UserCreateRequest,
  UserResponse,
  UserRoleUpdateRequest,
  UserUpdateRequest,
)
from src.security.dependencies import get_current_user
from src.security.permissions import require, require_owner_or
from src.services.audit_service import AuditService
from src.services.password_service import PasswordService
from src.services.user_service import UserService

router = APIRouter(prefix='/users', tags=['users'])


def build_user_service(db: Session) -> UserService:
  return UserService(UserRepository(db), PasswordService())


# Registro público
@router.post('/', response_model=UserResponse, status_code=201)
def create_user(body: UserCreateRequest, request: Request, db: Session = Depends(get_db)):
  audit = AuditService(db)

  try:
    user = build_user_service(db).create_user(
      body.username, body.password, body.name, email=body.email
    )

    audit.log('create:user', resource=f'user:{user.id}', user_id=user.id, request=request)

    return user.to_dict()

  except ValueError as e:
    audit.log('create:user', resource=f'username:{body.username}',
              outcome='failure', detail=str(e), request=request)

    raise HTTPException(status_code=409, detail=str(e))


@router.get('/', response_model=list[UserResponse])
def list_users(
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  require(user, 'list:users')

  return [u.to_dict() for u in UserRepository(db).list_all()]


@router.get('/{user_id}', response_model=UserResponse)
def get_user(
  user_id: int,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  require_owner_or(user, user_id, 'read:user')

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
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  require_owner_or(user, user_id, 'update:user')

  try:
    updated = build_user_service(db).update_user(
      user_id,
      name=body.name,
      password=body.password
    )

    AuditService(db).log('update:user', resource=f'user:{user_id}',
                         user_id=int(user['sub']), request=request)

    return updated.to_dict()

  except LookupError as e:
    raise HTTPException(status_code=404, detail=str(e))


@router.patch('/{user_id}/role', response_model=UserResponse)
def update_user_role(
  user_id: int,
  body: UserRoleUpdateRequest,
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  require(user, 'update:user:any')

  repo = UserRepository(db)
  found = repo.get_by_id(user_id)

  if found is None:
    raise HTTPException(
      status_code=404,
      detail=f'No se ha encontrado el usuario de id {user_id}'
    )

  updated = repo.update_role(found, body.role)

  AuditService(db).log('update:user-role', resource=f'user:{user_id}',
                       user_id=int(user['sub']), detail=f'role={body.role}',
                       request=request)

  return updated.to_dict()


@router.delete('/{user_id}')
def delete_user(
  user_id: int,
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  require_owner_or(user, user_id, 'delete:user')

  try:
    build_user_service(db).delete_user(user_id)

    AuditService(db).log('delete:user', resource=f'user:{user_id}',
                         user_id=int(user['sub']), request=request)

    return {'message': 'Usuario eliminado correctamente'}

  except LookupError as e:
    raise HTTPException(status_code=404, detail=str(e))
