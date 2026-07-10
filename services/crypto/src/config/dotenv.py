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
