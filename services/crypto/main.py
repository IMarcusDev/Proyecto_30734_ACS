from fastapi import FastAPI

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
  version='0.2.0'
)

# Routes
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(document_router)
app.include_router(cert_router)
app.include_router(verify_router)
app.include_router(hash_router)
app.include_router(crypt_router)


if __name__ == '__main__':
  import uvicorn

  uvicorn.run('main:app', host='127.0.0.1', port=8000, reload=True)
