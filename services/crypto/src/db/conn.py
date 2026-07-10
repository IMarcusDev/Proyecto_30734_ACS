from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.config.dotenv import Env


DATABASE_URL = (
  f"postgresql://{Env.DB_USER}:"
  f"{Env.DB_PASSWORD}@"
  f"{Env.DB_HOST}:"
  f"{Env.DB_PORT}/"
  f"{Env.DB_NAME}"
)

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
  autocommit=False,
  autoflush=False,
  bind=engine
)


def get_db():
  db = SessionLocal()

  try:
    yield db

  finally:
    db.close()
