import os

from dotenv import load_dotenv

load_dotenv()

JWT_SECRET_MIN_LENGTH = 32


def required_env(name: str) -> str:
  value = os.getenv(name)

  if value is None:
    raise ValueError(
      f'Environment variable "{name}" is required'
    )

  return value


def required_secret(name: str, min_length: int) -> str:
  value = required_env(name)

  if len(value) < min_length:
    raise ValueError(
      f'Environment variable "{name}" must be at least {min_length} characters long'
    )

  return value


class Env:
  DB_HOST = required_env('DB_HOST')
  DB_PORT = required_env('DB_PORT')
  DB_NAME = required_env('DB_NAME')
  DB_USER = required_env('DB_USER')
  DB_PASSWORD = required_env('DB_PASSWORD')

  JWT_SECRET = required_secret('JWT_SECRET', JWT_SECRET_MIN_LENGTH)
  JWT_EXPIRATION_HOURS = int(os.getenv('JWT_EXPIRATION_HOURS', '1'))
  JWT_REFRESH_EXPIRATION_HOURS = int(os.getenv('JWT_REFRESH_EXPIRATION_HOURS', '24'))

  DOCUMENTS_DIR = os.getenv('DOCUMENTS_DIR', 'documents')
  CERTS_DIR = os.getenv('CERTS_DIR', 'certs')

  # Correo: con SMTP_HOST definido se envía por SMTP (Mailpit en desarrollo,
  # relay real en producción); sin él, fallback a archivos en OUTBOX_DIR.
  # Los enlaces de recuperación apuntan a FRONTEND_URL.
  SMTP_HOST = os.getenv('SMTP_HOST', '')
  SMTP_PORT = int(os.getenv('SMTP_PORT', '1025'))
  SMTP_FROM = os.getenv('SMTP_FROM', 'no-reply@sellodigital.local')
  SMTP_USER = os.getenv('SMTP_USER', '')
  SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
  SMTP_STARTTLS = os.getenv('SMTP_STARTTLS', 'false').lower() == 'true'
  OUTBOX_DIR = os.getenv('OUTBOX_DIR', './storage/outbox')
  FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:3001')

  # Zero Trust (RS-14): si se define, toda petición debe traer X-Service-Token.
  # Vacío = servicio expuesto directamente (desarrollo sin gateway).
  SERVICE_TOKEN = os.getenv('SERVICE_TOKEN', '')

  # CA simulada: la clave privada se cifra en disco (simulación de HSM)
  CA_DIR = os.getenv('CA_DIR', './storage/ca')
  CA_KEY_PASSWORD = required_secret('CA_KEY_PASSWORD', 16)
  CA_COMMON_NAME = os.getenv('CA_COMMON_NAME', 'Root CA Simulada ISSW')
  CA_ORGANIZATION = os.getenv('CA_ORGANIZATION', 'Universidad de las Fuerzas Armadas ESPE')
