"""Excepciones de dominio con su código HTTP asociado (NC-02).

Los servicios/rutas lanzan estas excepciones semánticas en lugar de decidir el
código HTTP en cada handler. `main.py` registra los *exception handlers* que las
traducen a la respuesta `{"detail": ...}` estándar, eliminando la duplicación de
bloques try/except en la capa de rutas.
"""


class DomainError(Exception):
  """Error de negocio traducible a una respuesta HTTP."""

  status_code = 400


class ValidationError(DomainError):
  """Entrada inválida o petición mal formada → 400."""

  status_code = 400


class NotFoundError(DomainError):
  """Recurso inexistente → 404."""

  status_code = 404


class ForbiddenError(DomainError):
  """Operación no permitida sobre el recurso → 403."""

  status_code = 403


class ConflictError(DomainError):
  """Conflicto de estado (duplicado, ya revocado, expirado) → 409."""

  status_code = 409


class AuthError(DomainError):
  """Fallo de autenticación → 401."""

  status_code = 401
