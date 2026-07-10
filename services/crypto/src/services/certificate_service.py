from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization

from src.services.ca_service import CaService
from src.config.dotenv import Env

USER_CERT_VALIDITY_DAYS = 365


class CertificateService:
  def __init__(self, ca_service: CaService):
    self.ca_service = ca_service

  def issue_certificate(self, public_key, common_name: str, organization: str, country: str = "EC"):
    """Emite un certificado de usuario firmado por la Root CA (ADR-004)."""
    subject = x509.Name([
      x509.NameAttribute(NameOID.COUNTRY_NAME, country),
      x509.NameAttribute(NameOID.ORGANIZATION_NAME, organization),
      x509.NameAttribute(NameOID.COMMON_NAME, common_name)
    ])

    ca_certificate = self.ca_service.load_certificate()
    ca_private_key = self.ca_service.load_private_key()

    now = datetime.now(timezone.utc)

    return (
      x509.CertificateBuilder()
      .subject_name(subject)
      .issuer_name(ca_certificate.subject)
      .public_key(public_key)
      .serial_number(x509.random_serial_number())
      .not_valid_before(now)
      .not_valid_after(now + timedelta(days=USER_CERT_VALIDITY_DAYS))
      .add_extension(
        x509.BasicConstraints(ca=False, path_length=None),
        critical=True
      )
      .add_extension(
        x509.KeyUsage(
          digital_signature=True,
          content_commitment=True,
          key_encipherment=False,
          data_encipherment=False,
          key_agreement=False,
          key_cert_sign=False,
          crl_sign=False,
          encipher_only=False,
          decipher_only=False
        ),
        critical=True
      )
      .sign(ca_private_key, hashes.SHA256())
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

  def is_within_validity(self, certificate) -> bool:
    now = datetime.now(timezone.utc)

    return (
      certificate.not_valid_before_utc
      <= now
      <= certificate.not_valid_after_utc
    )

  def verify_chain(self, certificate) -> bool:
    """Verifica que el certificado fue emitido y firmado por la Root CA."""
    ca_certificate = self.ca_service.load_certificate()

    try:
      certificate.verify_directly_issued_by(ca_certificate)

      return True

    except Exception:
      return False

  def get_public_key(self, certificate):
    return certificate.public_key()
