from sqlalchemy.orm import Session

from src.models.user import User


class UserRepository:
  def __init__(self, db: Session):
    self.db = db

  def get_by_id(self, user_id: int):
    return self.db.query(User).filter(User.id == user_id).first()

  def get_by_username(self, user_username: str):
    return self.db.query(User).filter(User.username == user_username).first()

  def create(self, username: str, password: str, name: str):
    user = User(
      username=username,
      password=password,
      name=name
    )

    self.db.add(user)
    self.db.commit()
    self.db.refresh(user)

    return user
