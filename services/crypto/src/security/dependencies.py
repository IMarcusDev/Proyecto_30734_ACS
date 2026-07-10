from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.config.dotenv import Env
from src.db.conn import get_db
from src.repositories.token_repository import TokenRepository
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

  except Exception as e:
    raise HTTPException(status_code=401, detail=str(e))

  if TokenRepository(db).is_revoked(payload['jti']):
    raise HTTPException(status_code=401, detail='Token revocado')

  return payload
