"""Constantes con nombre para valores de dominio (NC-04).

Se usan cadenas simples (no Enum) para preservar la compatibilidad directa con
las columnas de texto de la base de datos y las comparaciones existentes.
"""


class CertStatus:
  """Estados posibles de un certificado."""

  VALID = 'valid'
  EXPIRED = 'expired'
  REVOKED = 'revoked'
  INVALID = 'invalid'


class Role:
  """Roles del sistema (claim `role` del JWT). Ver Seguridad.md §2."""

  PUBLIC = 'public'
  FIRMANTE = 'firmante'
  ADMIN = 'admin'
  SERVICE = 'service'
