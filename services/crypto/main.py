import hmac
import time
from collections import defaultdict, deque

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.config.dotenv import Env
from src.errors import DomainError

from src.routes.audit_route import router as audit_router
from src.routes.auth_route import router as auth_router
from src.routes.certificate_route import router as cert_router
from src.routes.crypt_route import router as crypt_router
from src.routes.document_route import router as document_router
from src.routes.hash_route import router as hash_router
from src.routes.user_route import router as user_router
from src.routes.verify_route import router as verify_router

app = FastAPI(
  title='Servicio Criptográfico',
  description='Núcleo de firma digital, certificados X.509 y validación criptográfica',
  version='0.5.0'
)

# Routes
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(document_router)
app.include_router(cert_router)
app.include_router(verify_router)
app.include_router(hash_router)
app.include_router(crypt_router)
app.include_router(audit_router)

# --- Endurecimiento HTTP ---

SECURITY_HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'no-referrer',
  'Cache-Control': 'no-store',
  'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'",
}


# --- Traducción centralizada de errores de dominio a HTTP (NC-02) ---

def _error_response(status_code: int, detail: str) -> JSONResponse:
  return JSONResponse(
    status_code=status_code,
    content={'detail': detail},
    headers=SECURITY_HEADERS
  )


@app.exception_handler(DomainError)
async def _domain_error_handler(request: Request, exc: DomainError):
  return _error_response(exc.status_code, str(exc))


@app.exception_handler(ValueError)
async def _value_error_handler(request: Request, exc: ValueError):
  # Entradas inválidas de la capa de servicios (p. ej. saneo de nombres, sello
  # fuera de rango) se reportan de forma uniforme como 400
  return _error_response(400, str(exc))


@app.exception_handler(FileNotFoundError)
async def _file_not_found_handler(request: Request, exc: FileNotFoundError):
  return _error_response(404, str(exc))


# Rate limiting básico en memoria para /auth (fuerza bruta de credenciales)
RATE_WINDOW_SECONDS = 60
RATE_LIMIT_REQUESTS = 20
_rate_buckets: dict[str, deque] = defaultdict(deque)


@app.middleware('http')
async def security_middleware(request, call_next):
  # Zero Trust (RS-14): con SERVICE_TOKEN definido, solo se aceptan peticiones
  # autenticadas del gateway; nadie confía por estar en la misma red.
  if Env.SERVICE_TOKEN:
    provided = request.headers.get('x-service-token', '')

    if not hmac.compare_digest(provided, Env.SERVICE_TOKEN):
      return JSONResponse(
        status_code=403,
        content={'detail': 'Service token inválido'},
        headers=SECURITY_HEADERS
      )

  if request.url.path.startswith('/auth'):
    ip = request.client.host if request.client else 'unknown'
    now = time.monotonic()
    bucket = _rate_buckets[ip]

    while bucket and now - bucket[0] > RATE_WINDOW_SECONDS:
      bucket.popleft()

    if len(bucket) >= RATE_LIMIT_REQUESTS:
      return JSONResponse(
        status_code=429,
        content={'detail': 'Demasiadas peticiones, intente más tarde'},
        headers={'Retry-After': str(RATE_WINDOW_SECONDS), **SECURITY_HEADERS}
      )

    bucket.append(now)

  response = await call_next(request)

  response.headers.update(SECURITY_HEADERS)

  return response


if __name__ == '__main__':
  import uvicorn

  uvicorn.run('main:app', host='127.0.0.1', port=8000, reload=True)
