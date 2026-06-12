from flask import Blueprint, jsonify, request, send_file

from src.config.dotenv import Env
from src.security.decorators import jwt_required
from src.db.conn import SessionLocal
from src.services.document_service import DocumentService
from src.services.file_service import FileService
from src.services.signature_service import SignatureService

route_name = '/document'
doc_path = Env.DOCUMENTS_DIR

document_bp = Blueprint('document', __name__, url_prefix=route_name)


# POST /document/upload
@document_bp.route("/upload", methods=['POST'])
@jwt_required
def upload_document():
  if 'file' not in request.files:
    return jsonify({"error": "No se encontró ningún archivo en la petición"}), 400

  file = request.files['file']

  if file.filename == '':
    return jsonify({"error": "El nombre del archivo está vacío"}), 400

  try:
    file_service = FileService()

    file_path = file_service.save_file(file, doc_path)

    return jsonify({
      "file_path": file_path,
      "filename": file.filename,
    }), 201

  except ValueError as e:
    return jsonify({"error": str(e)}), 400

  except Exception as e:
    return jsonify({"error": str(e)}), 500


# POST /document/<file_name>/sign
@document_bp.route("/<string:file_name>/sign", methods=['POST'])
@jwt_required
def sign_document(file_name: str):
  data = request.get_json()
  private_key_pem = data.get('private_key')

  if not private_key_pem:
    return jsonify({"error": "private_key es requerido"}), 400

  try:
    file_service      = FileService()
    signature_service = SignatureService()
    document_service  = DocumentService(file_service, signature_service)

    private_key = signature_service.load_private_key_from_pem(private_key_pem)
    result      = document_service.sign_document(file_name, private_key)

    return jsonify(result), 200

  except FileNotFoundError as e:
    return jsonify({"error": str(e)}), 404

  except ValueError as e:
    return jsonify({"error": str(e)}), 400

  except Exception as e:
    return jsonify({"error": str(e)}), 500


# GET /document/<file_path>
@document_bp.route("/<path:file_path>", methods=['GET'])
@jwt_required
def get_document(file_path: str):
  import os

  try:
    file_service = FileService()
    content = file_service.read_file(file_path, doc_path)

    if request.args.get('meta'):
      return jsonify({
        "file_path": file_path,
        "filename": os.path.basename(file_path),
        "size_bytes": len(content),
      }), 200

    return send_file(
      file_service.join_path(file_path, doc_path),
      as_attachment=True,
      download_name=os.path.basename(file_path),
    )

  except FileNotFoundError as e:
    return jsonify({"error": str(e)}), 404

  except Exception as e:
    return jsonify({"error": str(e)}), 500


# DELETE /document/<file_path>
@document_bp.route("/<path:file_path>", methods=['DELETE'])
@jwt_required
def delete_document(file_path: str):
  try:
    file_service = FileService()
    file_service.delete_file(file_path, doc_path)

    return jsonify({"message": "Documento eliminado correctamente"}), 200

  except FileNotFoundError as e:
    return jsonify({"error": str(e)}), 404

  except Exception as e:
    return jsonify({"error": str(e)}), 500
