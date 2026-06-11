from flask import Blueprint, jsonify, request

from src.db.conn import SessionLocal
from src.repositories.user_repository import UserRepository
from src.services.auth_service import AuthService
from src.services.password_service import PasswordService
from src.services.jwt_service import JwtService

from src.config.dotenv import Env

route_name = '/auth'

auth_bp = Blueprint('auth', __name__, url_prefix=route_name)


# POST
@auth_bp.route("/", methods=['POST'])
def login():
  db = SessionLocal()
  data = request.get_json()

  username = data.get('username')
  password = data.get('password')

  try:
    repository = UserRepository(db)
    password_service = PasswordService()
    jwt_service = JwtService(Env.JWT_SECRET)

    auth_service = AuthService(repository, password_service, jwt_service)

    token = auth_service.login(username, password)

    return jsonify({
      "access_token": token
      }), 200

  except ValueError as e:
    return jsonify({
      "error": str(e)
    }), 401

  finally:
    db.close()
