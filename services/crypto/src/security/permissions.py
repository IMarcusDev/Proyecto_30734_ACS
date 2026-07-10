from fastapi import HTTPException

# Única fuente de verdad de la matriz RBAC (Seguridad.md §3, RS-17).
# Convención: accion:recurso:alcance, con alcance own | any.

_FIRMANTE = {
  'read:user:own',
  'update:user:own',
  'delete:user:own',
  'issue:cert:own',
  'read:cert:own',
  'list:cert:own',
  'revoke:cert:own',
  'upload:document:own',
  'read:document:own',
  'delete:document:own',
  'sign:document:own',
  'encrypt:file:own',
  'decrypt:file:own',
  'compute:hash',
  'read:audit:own',
}

_ADMIN = _FIRMANTE | {
  'read:user:any',
  'update:user:any',
  'delete:user:any',
  'list:users',
  'read:cert:any',
  'list:cert:any',
  'revoke:cert:any',
  'read:document:any',
  'delete:document:any',
  'read:audit:any',
  'manage:ca',
}

PERMISSIONS_BY_ROLE: dict[str, set[str]] = {
  'firmante': _FIRMANTE,
  'admin': _ADMIN,
}


def has_permission(role: str, permission: str) -> bool:
  return permission in PERMISSIONS_BY_ROLE.get(role, set())


def require(user: dict, permission: str) -> None:
  if not has_permission(user.get('role', 'public'), permission):
    raise HTTPException(status_code=403, detail='Forbidden')


def require_owner_or(user: dict, owner_id: int, action_resource: str) -> None:
  """Permiso con alcance: own si el recurso es propio, si no exige :any.

  action_resource va sin alcance, p. ej. 'read:cert'.
  """
  role = user.get('role', 'public')

  if int(user['sub']) == owner_id and has_permission(role, f'{action_resource}:own'):
    return

  if has_permission(role, f'{action_resource}:any'):
    return

  raise HTTPException(status_code=403, detail='Forbidden')
