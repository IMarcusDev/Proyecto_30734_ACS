from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

from src.config.dotenv import Env

CA_KEY_SIZE = 4096
CA_VALIDITY_DAYS = 3650


class CaService:
  """Autoridad Certificadora simulada.

  La clave privada de la Root CA vive en el servidor cifrada con
  CA_KEY_PASSWORD (simulación de HSM); se genera una única vez.
  """

  def __init__(self):
    self.ca_dir = Path(Env.CA_DIR)
    self.key_path = self.ca_dir / 'ca_key.pem'
    self.cert_path = self.ca_dir / 'ca_cert.pem'

  def ensure_ca(self) -> None:
    if self.key_path.exists() and self.cert_path.exists():
      return

    self.ca_dir.mkdir(parents=True, exist_ok=True)

    private_key = rsa.generate_private_key(
      public_exponent=65537,
      key_size=CA_KEY_SIZE
    )

    subject = x509.Name([
      x509.NameAttribute(NameOID.COUNTRY_NAME, 'EC'),
      x509.NameAttribute(NameOID.ORGANIZATION_NAME, Env.CA_ORGANIZATION),
      x509.NameAttribute(NameOID.COMMON_NAME, Env.CA_COMMON_NAME),
    ])

    now = datetime.now(timezone.utc)

    certificate = (
      x509.CertificateBuilder()
      .subject_name(subject)
      .issuer_name(subject)
      .public_key(private_key.public_key())
      .serial_number(x509.random_serial_number())
      .not_valid_before(now)
      .not_valid_after(now + timedelta(days=CA_VALIDITY_DAYS))
      .add_extension(
        x509.BasicConstraints(ca=True, path_length=0),
        critical=True
      )
      .add_extension(
        x509.KeyUsage(
          digital_signature=False,
          content_commitment=False,
          key_encipherment=False,
          data_encipherment=False,
          key_agreement=False,
          key_cert_sign=True,
          crl_sign=True,
          encipher_only=False,
          decipher_only=False
        ),
        critical=True
      )
      .sign(private_key, hashes.SHA256())
    )

    self.key_path.write_bytes(
      private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(
          Env.CA_KEY_PASSWORD.encode()
        )
      )
    )

    try:
      self.key_path.chmod(0o600)

    except OSError:
      pass

    self.cert_path.write_bytes(
      certificate.public_bytes(serialization.Encoding.PEM)
    )

  def load_certificate(self) -> x509.Certificate:
    self.ensure_ca()

    return x509.load_pem_x509_certificate(self.cert_path.read_bytes())

  def load_private_key(self):
    self.ensure_ca()

    return serialization.load_pem_private_key(
      self.key_path.read_bytes(),
      password=Env.CA_KEY_PASSWORD.encode()
    )

  def certificate_pem(self) -> str:
    self.ensure_ca()

    return self.cert_path.read_text()
