# Plantillas de correo (asunto, texto plano y HTML). El texto plano siempre
# acompaña al HTML: es el fallback de clientes sin soporte y lo que se escribe
# en el outbox simulado. Estilos inline: los clientes de correo no cargan CSS.

INK = '#1a2f6e'      # azul ultramar (UI_DESIGN_SYSTEM "Tinta y Sello")
PAPER = '#f6f4ee'
TEXT = '#232323'
MUTED = '#6b6b6b'


def password_reset_email(
  name: str,
  username: str,
  link: str,
  ttl_minutes: int
) -> tuple[str, str, str]:
  """Devuelve (asunto, cuerpo_texto, cuerpo_html) del correo de recuperación."""
  subject = 'SelloDigital — Restablecer contraseña'

  text = (
    f'Hola {name},\n\n'
    f'Se solicitó restablecer la contraseña de la cuenta "{username}".\n'
    f'Abra este enlace para definir una nueva contraseña '
    f'(válido {ttl_minutes} minutos, un solo uso):\n\n'
    f'{link}\n\n'
    f'Si usted no lo solicitó, ignore este mensaje.'
  )

  html = f"""\
<!doctype html>
<html lang="es">
<body style="margin:0; padding:24px; background:{PAPER}; font-family:Georgia,'Times New Roman',serif; color:{TEXT};">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
    <tr><td align="center">
      <table role="presentation" width="520" cellpadding="0" cellspacing="0"
             style="background:#ffffff; border:1px solid #ddd8cc; border-top:4px solid {INK};">
        <tr>
          <td style="padding:28px 32px 0;">
            <p style="margin:0; font-size:12px; letter-spacing:2px; text-transform:uppercase; color:{INK};">
              SelloDigital
            </p>
            <h1 style="margin:8px 0 0; font-size:22px; font-weight:normal; color:{TEXT};">
              Restablecer contraseña
            </h1>
          </td>
        </tr>
        <tr>
          <td style="padding:20px 32px 0; font-size:15px; line-height:1.6;">
            <p style="margin:0 0 12px;">Hola {name},</p>
            <p style="margin:0 0 12px;">
              Se solicitó restablecer la contraseña de la cuenta
              <strong>{username}</strong>. Pulse el botón para definir una nueva
              contraseña. El enlace vence en <strong>{ttl_minutes} minutos</strong>
              y solo puede usarse una vez.
            </p>
          </td>
        </tr>
        <tr>
          <td align="center" style="padding:12px 32px 4px;">
            <a href="{link}"
               style="display:inline-block; padding:12px 28px; background:{INK}; color:#ffffff;
                      text-decoration:none; font-size:15px; letter-spacing:0.5px;">
              Restablecer contraseña
            </a>
          </td>
        </tr>
        <tr>
          <td style="padding:16px 32px 28px; font-size:12px; line-height:1.5; color:{MUTED};">
            <p style="margin:0 0 8px;">
              Si el botón no funciona, copie este enlace en su navegador:<br>
              <a href="{link}" style="color:{INK}; word-break:break-all;">{link}</a>
            </p>
            <p style="margin:0;">Si usted no solicitó este cambio, ignore este mensaje.</p>
          </td>
        </tr>
      </table>
      <p style="margin:16px 0 0; font-size:11px; color:{MUTED};">
        SelloDigital · Firma digital y validación criptográfica
      </p>
    </td></tr>
  </table>
</body>
</html>
"""

  return subject, text, html
