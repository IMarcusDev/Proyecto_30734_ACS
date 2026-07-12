import re
import smtplib
import time
from email.message import EmailMessage
from pathlib import Path


class MailService:
  """Envío de correo con dos modos según configuración (sin cambiar código):

  - SMTP (SMTP_HOST definido): en desarrollo apunta a Mailpit (UI web para ver
    los mensajes); en producción, a un relay real con credenciales/STARTTLS.
  - Outbox (fallback sin SMTP_HOST): cada mensaje se escribe como archivo en
    un directorio local. Es el modo de los tests (sin red).

  En ambos modos el contenido (que puede incluir enlaces de un solo uso)
  nunca pasa por los logs de la aplicación (RNF-03)."""

  def __init__(
    self,
    outbox_dir: str,
    smtp_host: str = '',
    smtp_port: int = 1025,
    smtp_from: str = 'no-reply@sellodigital.local',
    smtp_user: str = '',
    smtp_password: str = '',  # nosec B107 - default vacío = SMTP sin auth, no es credencial hardcodeada
    smtp_starttls: bool = False
  ) -> None:
    self.outbox_dir = outbox_dir
    self.smtp_host = smtp_host
    self.smtp_port = smtp_port
    self.smtp_from = smtp_from
    self.smtp_user = smtp_user
    self.smtp_password = smtp_password
    self.smtp_starttls = smtp_starttls

  def send(self, to: str, subject: str, body: str, html: str | None = None) -> None:
    if self.smtp_host:
      self._send_smtp(to, subject, body, html)
    else:
      self._write_outbox(to, subject, body)

  def _send_smtp(self, to: str, subject: str, body: str, html: str | None) -> None:
    message = EmailMessage()
    message['From'] = self.smtp_from
    message['To'] = to
    message['Subject'] = subject
    message.set_content(body)

    if html:
      message.add_alternative(html, subtype='html')

    with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10) as smtp:
      if self.smtp_starttls:
        smtp.starttls()

      if self.smtp_user:
        smtp.login(self.smtp_user, self.smtp_password)

      smtp.send_message(message)

    print(f'[mail] mensaje para {to} enviado vía SMTP {self.smtp_host}:{self.smtp_port}')

  def _write_outbox(self, to: str, subject: str, body: str) -> None:
    outbox = Path(self.outbox_dir)
    outbox.mkdir(parents=True, exist_ok=True)

    safe_to = re.sub(r'[^a-zA-Z0-9@._-]', '_', to)
    # time_ns completo: los nombres quedan ordenados cronológicamente
    path = outbox / f'{time.time_ns()}-{safe_to}.txt'

    path.write_text(
      f'To: {to}\nSubject: {subject}\n\n{body}\n',
      encoding='utf-8'
    )

    print(f'[mail simulado] mensaje para {to} escrito en {path}')
