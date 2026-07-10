from flask import Blueprint, jsonify, request

from src.config.dotenv import Env
from src.security.decorators import jwt_required
from src.db.conn import SessionLocal
from src.services.certificate_service import CertificateService
from src.services.signature_service import SignatureService

from cryptography.hazmat.primitives import serialization

route_name = '/cert'
cert_path = Env.CERTS_DIR

cert_bp = Blueprint('cert', __name__, url_prefix=route_name)


# POST
@cert_bp.route("/", methods=['POST'])
@jwt_required
def issue_certificate():
  db = SessionLocal()
  data = request.get_json()

  common_name = data.get('common_name')
  organization = data.get('organization')
  country = data.get('country', 'EC')

  if not common_name or not organization:
    return jsonify({"error": "common_name y organization son requeridos"}), 400

  try:
    signature_service = SignatureService()
    certificate_service = CertificateService(signature_service)

    private_key, _ = signature_service.generate_key_pair()

    certificate = certificate_service.create_self_signed_certificate(
      private_key=private_key,
      common_name=common_name,
      organization=organization,
      country=country,
    )

    certificate_service.save_certificate(certificate)

    cert_pem = certificate.public_bytes(serialization.Encoding.PEM).decode()

    private_key_pem = private_key.private_bytes(
      encoding=serialization.Encoding.PEM,
      format=serialization.PrivateFormat.PKCS8,
      encryption_algorithm=serialization.NoEncryption()
    ).decode()

    return jsonify({
      "certificate": cert_pem,
      "private_key": private_key_pem,
      "serial_number": hex(certificate.serial_number),
    }), 201

  except ValueError as e:
    return jsonify({"error": str(e)}), 400

  finally:
    db.close()


# GET
@cert_bp.route("/<string:serial>", methods=['GET'])
@jwt_required
def get_certificate(serial: str):
  db = SessionLocal()

  try:
    signature_service = SignatureService()
    certificate_service = CertificateService(signature_service)

    # Certificado se busca en el almacén persistente por su serial
    certificate = certificate_service.load_certificate(serial)

    subject = certificate.subject.rfc4514_string()
    valid_from = certificate.not_valid_before_utc.isoformat()
    valid_until = certificate.not_valid_after_utc.isoformat()
    is_valid = certificate_service.validate_certificate(certificate)

    return jsonify({
      "serial_number": hex(certificate.serial_number),
      "subject": subject,
      "valid_from": valid_from,
      "valid_until": valid_until,
      "is_valid": is_valid,
    }), 200

  except FileNotFoundError:
    return jsonify({"error": f"No se encontró el certificado con serial {serial}"}), 404

  except Exception as e:
    return jsonify({"error": str(e)}), 400

  finally:
    db.close()


# DELETE
@cert_bp.route("/<string:serial>", methods=['DELETE'])
@jwt_required
def revoke_certificate(serial: str):
  import os

  path = f"{cert_path}/{int(serial, 16)}.pem"

  try:
    if not os.path.exists(path):
      return jsonify({"error": f"No se encontró el certificado con serial {serial}"}), 404

    os.remove(path)

    return jsonify({"message": "Certificado revocado correctamente"}), 200

  except Exception as e:
    return jsonify({"error": str(e)}), 400
