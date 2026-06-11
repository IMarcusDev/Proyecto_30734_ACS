from src.db.base import Base
from src.db.conn import engine

from src.models.user import User

def create_tables():
  Base.metadata.create_all(bind=engine)


create_tables()
