from sqlalchemy.orm import Session

from src.models.user import User


class UserRepository:
  def __init__(self, db: Session):
    self.db = db

  def get_by_id(self, user_id: int):
    return self.db.query(User).filter(User.id == user_id).first()

  def get_by_username(self, user_username: str):
    return self.db.query(User).filter(User.username == user_username).first()

  def get_by_email(self, email: str):
    return self.db.query(User).filter(User.email == email).first()

  def create(self, username: str, password: str, name: str, email: str | None = None):
    user = User(
      username=username,
      password=password,
      name=name,
      email=email
    )

    self.db.add(user)
    self.db.commit()
    self.db.refresh(user)

    return user

  def update(self, user: User, name: str | None = None, password: str | None = None):
    if name is not None:
      user.name = name

    if password is not None:
      user.password = password

    self.db.commit()
    self.db.refresh(user)

    return user

  def update_role(self, user: User, role: str):
    user.role = role

    self.db.commit()
    self.db.refresh(user)

    return user

  def list_all(self):
    return self.db.query(User).order_by(User.id).all()

  def delete(self, user: User):
    self.db.delete(user)
    self.db.commit()
