from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.config.dotenv import Env
from src.db.conn import get_db
from src.repositories.token_repository import TokenRepository
from src.repositories.user_repository import UserRepository
from src.schemas.auth import LoginRequest, RefreshRequest, TokenPairResponse
from src.security.dependencies import get_current_user
from src.services.auth_service import AuthService
from src.services.jwt_service import JwtService
from src.services.password_service import PasswordService

router = APIRouter(prefix='/auth', tags=['auth'])


def build_auth_service(db: Session) -> AuthService:
  return AuthService(
    UserRepository(db),
    PasswordService(),
    JwtService(Env.JWT_SECRET),
    TokenRepository(db)
  )


@router.post('/', response_model=TokenPairResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
  try:
    return build_auth_service(db).login(body.username, body.password)

  except ValueError as e:
    raise HTTPException(status_code=401, detail=str(e))


@router.post('/refresh', response_model=TokenPairResponse)
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
  try:
    return build_auth_service(db).refresh(body.refresh_token)

  except Exception as e:
    raise HTTPException(status_code=401, detail=str(e))


@router.post('/logout')
def logout(
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  build_auth_service(db).logout(user)

  return {'message': 'Sesión cerrada correctamente'}
