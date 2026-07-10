import os

from dotenv import load_dotenv

load_dotenv()


def required_env(name: str) -> str:
  value = os.getenv(name)

  if value is None:
    raise ValueError(
      f'Environment variable "{name}" is required'
    )

  return value


class Env:
  DB_HOST = required_env('DB_HOST')
  DB_PORT = required_env('DB_PORT')
  DB_NAME = required_env('DB_NAME')
  DB_USER = required_env('DB_USER')
  DB_PASSWORD = required_env('DB_PASSWORD')

  JWT_SECRET = required_env('JWT_SECRET')
  JWT_EXPIRATION_HOURS = int(os.getenv('JWT_EXPIRATION_HOURS', '1'))

  DOCUMENTS_DIR = os.getenv('DOCUMENTS_DIR', 'documents')
  CERTS_DIR = os.getenv('CERTS_DIR', 'certs')
