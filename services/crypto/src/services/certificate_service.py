from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization

from src.services.signature_service import SignatureService
from src.config.dotenv import Env


class CertificateService:
  def __init__(self, signature_service: SignatureService):
    self.signature_service = signature_service

  def create_self_signed_certificate(self, private_key, common_name: str, organization: str, country: str = "EC"):
    subject = issuer = x509.Name([
      x509.NameAttribute(NameOID.COUNTRY_NAME,country),
      x509.NameAttribute(NameOID.ORGANIZATION_NAME,organization),
      x509.NameAttribute(NameOID.COMMON_NAME,common_name)
    ])

    return (
      x509.CertificateBuilder()
      .subject_name(subject)
      .issuer_name(issuer)
      .public_key(private_key.public_key())
      .serial_number(x509.random_serial_number())
      .not_valid_before(datetime.now(timezone.utc))
      .not_valid_after(datetime.now(timezone.utc)+ timedelta(days=365))
      .sign(private_key,hashes.SHA256())
    )

  def save_certificate(self, certificate):
    dir = Path(Env.CERTS_DIR)
    path = dir / f'{certificate.serial_number}.pem'

    with open(path, "wb") as f:
      f.write(
        certificate.public_bytes(
          serialization.Encoding.PEM
        )
      )

  def load_certificate(self, serial: str):
    dir = Path(Env.CERTS_DIR)
    path = dir / f'{int(serial, 16)}.pem'

    with open(path, "rb") as f:
      return x509.load_pem_x509_certificate(f.read())

  def delete_certificate(self, serial: str):
    dir = Path(Env.CERTS_DIR)
    path = dir / f'{int(serial, 16)}.pem'

    if not path.exists():
      raise FileNotFoundError(f'Certificate not found: {serial}')

    path.unlink()

  def validate_certificate(self, certificate) -> bool:
    now = datetime.now().astimezone()

    return (
      certificate.not_valid_before_utc
      <= now
      <= certificate.not_valid_after_utc
    )

  def get_public_key(self, certificate):
    return certificate.public_key()
