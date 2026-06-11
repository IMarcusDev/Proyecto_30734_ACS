from flask import Blueprint, jsonify, request

from src.security.decorators import jwt_required
from src.db.conn import SessionLocal
from src.repositories.user_repository import UserRepository
from src.services.user_service import UserService
from src.services.password_service import PasswordService
from src.services.jwt_service import JwtService

from src.config.dotenv import Env

route_name = '/users'

user_bp = Blueprint('users', __name__, url_prefix=route_name)


# GET
@user_bp.route("/<int:user_id>", methods=['GET'])
@jwt_required
def get_user(user_id: int):
  db = SessionLocal()

  try:
    repository = UserRepository(db)
    password_service = PasswordService()

    user_service = UserService(repository, password_service)

    user = user_service.get_user_by_id(user_id)

    if user is None:
      return jsonify({
        'error': f'No se ha encontrado el usuario de id {user_id}'
      })

    return jsonify(user.to_dict()), 200

  except ValueError as e:
    return jsonify({
      "error": str(e)
    }), 401

  finally:
    db.close()


# POST
@user_bp.route("/", methods=['POST'])
@jwt_required
def create_user():
  db = SessionLocal()
  data = request.get_json()

  name = data.get('name')
  username = data.get('username')
  password = data.get('password')

  try:
    repository = UserRepository(db)
    password_service = PasswordService()

    user_service = UserService(repository, password_service)

    user = user_service.create_user(username, password, name)

    return jsonify(user.to_dict()), 201

  except ValueError as e:
    return jsonify({
      "error": str(e)
    }), 401

  finally:
    db.close()
