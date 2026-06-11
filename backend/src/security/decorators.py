from functools import wraps
from flask import request, jsonify, g

from src.config.dotenv import Env
from src.services.jwt_service import JwtService


def jwt_required(func):
  @wraps(func)
  def wrapper(*args, **kwargs):
    print(request.headers)

    auth_header = request.headers.get('Authorization')

    if not auth_header:
      return jsonify({
        'error': 'Missing token'
      }), 401

    try:
      token = auth_header.split(' ')[1]

      jwt_service = JwtService(
        Env.JWT_SECRET
      )

      payload = jwt_service.verify_token(
        token
      )

      g.user = payload

    except Exception as e:
      return jsonify({
        'error': str(e)
      }), 401

    return func(*args, **kwargs)

  return wrapper