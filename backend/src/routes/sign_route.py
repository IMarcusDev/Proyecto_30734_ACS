from flask import Blueprint, jsonify, request

from backend.src.security.decorators import jwt_required


route_name = '/sign'

sign_bp = Blueprint('sign', __name__, url_prefix=route_name)


# POST
@sign_bp.route('/upload', methods=['POST'])
@jwt_required
def upload_doc():
  

  return jsonify()
