import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.config.dotenv import Env
from src.constants import Role
from src.db.conn import get_db
from src.repositories.token_repository import TokenRepository
from src.security.rls import set_rls_context
from src.services.jwt_service import JwtService

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
  credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
  db: Session = Depends(get_db)
) -> dict:
  if credentials is None:
    raise HTTPException(status_code=401, detail='Missing token')

  try:
    jwt_service = JwtService(Env.JWT_SECRET)
    payload = jwt_service.verify_token(credentials.credentials)

  # Solo errores de JWT devuelven 401 con un mensaje genérico; el detalle interno
  # nunca se expone al cliente (NC-05). Otros errores no se enmascaran como 401.
  except jwt.PyJWTError:
    raise HTTPException(status_code=401, detail='Token inválido o expirado')

  if TokenRepository(db).is_revoked(payload['jti']):
    raise HTTPException(status_code=401, detail='Token revocado')

  # Contexto para las políticas RLS (defensa en profundidad, ADR-006)
  set_rls_context(db, int(payload['sub']), payload.get('role', Role.FIRMANTE))

  return payload
