import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from src.repositories.password_reset_repository import PasswordResetRepository
from src.repositories.user_repository import UserRepository
from src.services.mail_service import MailService
from src.services.mail_templates import password_reset_email
from src.services.password_service import PasswordService

RESET_TOKEN_TTL_MINUTES = 15


class PasswordResetService:
  def __init__(
    self,
    user_repo: UserRepository,
    reset_repo: PasswordResetRepository,
    password_serv: PasswordService,
    mail_serv: MailService,
    frontend_url: str
  ) -> None:
    self.user_repo = user_repo
    self.reset_repo = reset_repo
    self.password_serv = password_serv
    self.mail_serv = mail_serv
    self.frontend_url = frontend_url.rstrip('/')

  def request_reset(self, email: str) -> None:
    """Genera y "envía" un token de reset. Si el email no existe, no hace nada:
    la respuesta HTTP es idéntica en ambos casos (anti-enumeración, RNF)."""
    user = self.user_repo.get_by_email(email)

    if user is None:
      return

    # Solo el enlace más reciente es válido
    self.reset_repo.invalidate_active_for_user(user.id)

    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=RESET_TOKEN_TTL_MINUTES)

    # En BD solo se guarda el hash: el token en claro viaja únicamente al correo
    self.reset_repo.create(user.id, self._hash(token), expires_at)

    link = f'{self.frontend_url}/restablecer?token={token}'

    subject, text, html = password_reset_email(
      user.name, user.username, link, RESET_TOKEN_TTL_MINUTES
    )

    self.mail_serv.send(to=email, subject=subject, body=text, html=html)

  def reset_password(self, token: str, new_password: str) -> int:
    """Consume un token válido y establece la nueva contraseña.
    Devuelve el id del usuario; ValueError con mensaje genérico si el token
    no existe, ya se usó o expiró (no se distingue el motivo)."""
    row = self.reset_repo.get_by_hash(self._hash(token))

    if row is None or row.used_at is not None or self._expired(row.expires_at):
      raise ValueError('Token inválido o expirado')

    user = self.user_repo.get_by_id(row.user_id)

    if user is None:
      raise ValueError('Token inválido o expirado')

    self.reset_repo.mark_used(row)
    self.user_repo.update(user, password=self.password_serv.hash_password(new_password))

    return user.id

  def _hash(self, token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

  def _expired(self, expires_at: datetime) -> bool:
    # SQLite devuelve datetimes naive; se asumen UTC
    if expires_at.tzinfo is None:
      expires_at = expires_at.replace(tzinfo=timezone.utc)

    return expires_at < datetime.now(timezone.utc)
