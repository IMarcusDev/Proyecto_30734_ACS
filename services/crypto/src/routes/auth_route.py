import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from src.config.dotenv import Env
from src.db.conn import get_db
from src.repositories.password_reset_repository import PasswordResetRepository
from src.repositories.token_repository import TokenRepository
from src.repositories.user_repository import UserRepository
from src.schemas.auth import (
  ForgotPasswordRequest,
  LoginRequest,
  MessageResponse,
  RefreshRequest,
  ResetPasswordRequest,
  TokenPairResponse,
)
from src.security.dependencies import get_current_user
from src.services.audit_service import AuditService
from src.services.auth_service import AuthService
from src.services.jwt_service import JwtService
from src.services.mail_service import MailService
from src.services.password_reset_service import PasswordResetService
from src.services.password_service import PasswordService

router = APIRouter(prefix='/auth', tags=['auth'])


def build_auth_service(db: Session) -> AuthService:
  return AuthService(
    UserRepository(db),
    PasswordService(),
    JwtService(Env.JWT_SECRET),
    TokenRepository(db)
  )


def build_password_reset_service(db: Session) -> PasswordResetService:
  mail = MailService(
    Env.OUTBOX_DIR,
    smtp_host=Env.SMTP_HOST,
    smtp_port=Env.SMTP_PORT,
    smtp_from=Env.SMTP_FROM,
    smtp_user=Env.SMTP_USER,
    smtp_password=Env.SMTP_PASSWORD,
    smtp_starttls=Env.SMTP_STARTTLS
  )

  return PasswordResetService(
    UserRepository(db),
    PasswordResetRepository(db),
    PasswordService(),
    mail,
    Env.FRONTEND_URL
  )


@router.post('/', response_model=TokenPairResponse)
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
  audit = AuditService(db)

  try:
    tokens = build_auth_service(db).login(body.username, body.password)

    user = UserRepository(db).get_by_username(body.username)
    audit.log('login', resource=f'username:{body.username}',
              user_id=user.id if user else None, request=request)

    return tokens

  except ValueError as e:
    audit.log('login', resource=f'username:{body.username}',
              outcome='failure', detail=str(e), request=request)

    raise HTTPException(status_code=401, detail=str(e))


@router.post('/refresh', response_model=TokenPairResponse)
def refresh(body: RefreshRequest, request: Request, db: Session = Depends(get_db)):
  try:
    return build_auth_service(db).refresh(body.refresh_token)

  # El detalle real queda solo en la auditoría; el cliente recibe un mensaje genérico (NC-05)
  except (jwt.PyJWTError, ValueError) as e:
    AuditService(db).log('refresh', outcome='failure', detail=str(e), request=request)

    raise HTTPException(status_code=401, detail='Token inválido o expirado')


@router.post('/forgot-password', response_model=MessageResponse)
def forgot_password(body: ForgotPasswordRequest, request: Request, db: Session = Depends(get_db)):
  # Respuesta idéntica exista o no la cuenta (anti-enumeración de usuarios);
  # el detalle real queda solo en la auditoría
  build_password_reset_service(db).request_reset(body.email)

  AuditService(db).log('password:forgot', resource=f'email:{body.email}', request=request)

  return {'message': 'Si el correo está registrado, recibirá un enlace de recuperación'}


@router.post('/reset-password', response_model=MessageResponse)
def reset_password(body: ResetPasswordRequest, request: Request, db: Session = Depends(get_db)):
  audit = AuditService(db)

  try:
    user_id = build_password_reset_service(db).reset_password(body.token, body.new_password)

    audit.log('password:reset', resource=f'user:{user_id}', user_id=user_id, request=request)

    return {'message': 'Contraseña restablecida correctamente'}

  except ValueError as e:
    audit.log('password:reset', outcome='failure', detail=str(e), request=request)

    raise HTTPException(status_code=400, detail=str(e))


@router.post('/logout')
def logout(
  request: Request,
  user: dict = Depends(get_current_user),
  db: Session = Depends(get_db)
):
  build_auth_service(db).logout(user)

  AuditService(db).log('logout', user_id=int(user['sub']), request=request)

  return {'message': 'Sesión cerrada correctamente'}
