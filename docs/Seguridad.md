# Modelo de Seguridad: RBAC, RLS y Zero Trust

**Propósito:** definir el control de acceso formal del sistema en **capas** (defensa en profundidad), evitando depender de un único punto de verificación.

---

## 1. Enfoque general: defensa en profundidad

El acceso a cualquier recurso se controla en **tres capas complementarias**, de modo que si una falla, la siguiente contiene el impacto (principio _assume breach_):

| Capa           | Mecanismo                                                              | Dónde se aplica           |
| -------------- | ---------------------------------------------------------------------- | ------------------------- |
| **Borde**      | Autenticación (JWT), rate limiting, CORS, validación de entrada        | API Gateway (NestJS)      |
| **Aplicación** | **RBAC** — verificación de permiso por rol + comprobación de propiedad | Servicios (Nest / Python) |
| **Datos**      | **RLS** — políticas a nivel de fila en PostgreSQL                      | Base de datos (Supabase)  |

Sobre estas capas se aplican los **principios Zero Trust** (sección 4): nunca confiar por ubicación de red, verificar cada petición de forma explícita y otorgar el mínimo privilegio.

---

## 2. Roles del sistema

| Rol (código)                   | Descripción                                                                                                            | Autenticado |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------- | ----------- |
| `public`                       | Verificador anónimo: valida documentos firmados y descarga el certificado raíz                                         | No          |
| `firmante`                     | Usuario estándar: gestiona **sus** certificados y documentos, firma, cifra y verifica                                  | Sí          |
| `admin`                        | Administrador: gestiona usuarios, revoca cualquier certificado, consulta toda la auditoría y la configuración de la CA | Sí          |
| `auditor` _(opcional, Should)_ | Acceso de **solo lectura** a la auditoría global                                                                       | Sí          |

> Roles asignados mediante un _claim_ en el JWT (`role`) + bandera `is_admin` en la tabla `users`. Un usuario tiene exactamente un rol efectivo por sesión.

**Convención de permisos:** `accion:recurso:alcance` — donde alcance es `own` (solo recursos propios) o `any` (cualquier recurso).

---

## 3. Matriz RBAC (permisos × roles)

Leyenda: **✓** permitido · **✓ (own)** solo sobre recursos propios · **—** denegado.

### 3.1 Usuarios

| Permiso                       | `public` | `firmante` | `admin` |
| ----------------------------- | :------: | :--------: | :-----: |
| `create:user` (auto-registro) |    ✓     |     —      |    ✓    |
| `read:user:own`               |    —     |     ✓      |    ✓    |
| `read:user:any`               |    —     |     —      |    ✓    |
| `update:user:own`             |    —     |     ✓      |    ✓    |
| `update:user:any`             |    —     |     —      |    ✓    |
| `delete:user:own`             |    —     |     ✓      |    ✓    |
| `delete:user:any`             |    —     |     —      |    ✓    |
| `list:users`                  |    —     |     —      |    ✓    |

### 3.2 Certificados y CA

| Permiso                              | `public` | `firmante` | `admin` |
| ------------------------------------ | :------: | :--------: | :-----: |
| `issue:cert:own`                     |    —     |     ✓      |    ✓    |
| `read:cert:own`                      |    —     |     ✓      |    ✓    |
| `read:cert:any`                      |    —     |     —      |    ✓    |
| `list:cert:own`                      |    —     |     ✓      |    ✓    |
| `list:cert:any`                      |    —     |     —      |    ✓    |
| `revoke:cert:own`                    |    —     |     ✓      |    ✓    |
| `revoke:cert:any`                    |    —     |     —      |    ✓    |
| `read:ca-root` (descargar cert raíz) |    ✓     |     ✓      |    ✓    |
| `manage:ca` (configuración de la CA) |    —     |     —      |    ✓    |

### 3.3 Documentos, firma y cripto

| Permiso                                 | `public` | `firmante` | `admin` |
| --------------------------------------- | :------: | :--------: | :-----: |
| `upload:document:own`                   |    —     |     ✓      |    ✓    |
| `read:document:own`                     |    —     |     ✓      |    ✓    |
| `read:document:any` (metadatos)         |    —     |     —      |    ✓    |
| `delete:document:own`                   |    —     |     ✓      |    ✓    |
| `delete:document:any`                   |    —     |     —      |    ✓    |
| `sign:document:own`                     |    —     |     ✓      |    ✓    |
| `verify:signature` (portal público)     |    ✓     |     ✓      |    ✓    |
| `compute:hash`                          |    ✓     |     ✓      |    ✓    |
| `encrypt:file:own` / `decrypt:file:own` |    —     |     ✓      |    ✓    |

### 3.4 Auditoría

| Permiso          | `public` | `firmante` | `admin` | `auditor` |
| ---------------- | :------: | :--------: | :-----: | :-------: |
| `read:audit:own` |    —     |     ✓      |    ✓    |     ✓     |
| `read:audit:any` |    —     |     —      |    ✓    |     ✓     |

---

## 4. Aplicación del RBAC (enforcement)

El permiso se verifica **explícitamente en cada endpoint**, no por confianza en la capa anterior (Zero Trust). Se propone un decorador que extienda el `jwt_required` ya existente:

```python
# Ejemplo (servicio Python) — evolución del decorador actual
def require_permission(permission: str):
  def decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
      role = g.user.get("role", "public")
      if permission not in PERMISSIONS_BY_ROLE[role]:
        return jsonify({"error": "Forbidden"}), 403
      return func(*args, **kwargs)
    return wrapper
  return decorator

# Uso
@cert_bp.route("/<serial>", methods=["DELETE"])
@jwt_required
@require_permission("revoke:cert:any")   # admin
def revoke_any_certificate(serial): ...
```

Para permisos con alcance `own`, además del permiso se valida **propiedad** del recurso (`recurso.user_id == g.user.id`) en la capa de servicio, **y** se refuerza con RLS en la base de datos.

`PERMISSIONS_BY_ROLE` se deriva directamente de la matriz de la sección 3 y es la **única fuente de verdad** de los permisos (evita lógica dispersa).

---

## 5. Row Level Security (RLS)

### 5.1 Qué es y por qué

RLS permite que **PostgreSQL** filtre filas por usuario **antes** de devolverlas, aunque la consulta no incluya un `WHERE user_id = ...`. Es la segunda línea de defensa Zero Trust: aun si un bug en la aplicación olvidara un filtro, la base de datos **no expone** filas ajenas.

### 5.2 Reconciliación con la autenticación (decisión)

Hay una tensión a resolver, porque la identidad la maneja nuestro JWT propio y no Supabase Auth:

| Opción                                                  | Cómo funciona la RLS                                                                                            | Nota                                                       |
| ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| **A — Supabase Auth**                                   | Políticas usan `auth.uid()` nativo                                                                              | Menos código, pero abstrae el aprendizaje cripto de auth   |
| **B — JWT propio + variable de sesión** _(recomendada)_ | La app ejecuta `SET LOCAL app.current_user_id = ...` por transacción; las políticas usan `current_setting(...)` | Mantiene el valor pedagógico del JWT propio y conserva RLS |
| **C — Solo capa de aplicación**                         | No hay RLS                                                                                                      | Contradice Zero Trust; descartada                          |

**Recomendación:** **Opción B**. Tras verificar el JWT, cada petición abre una transacción y fija el usuario/rol actuales como variables de sesión; las políticas leen esas variables.

```python
# Al inicio de la transacción, tras verificar el JWT
session.execute(text("SET LOCAL app.current_user_id = :uid"), {"uid": g.user.id})
session.execute(text("SET LOCAL app.current_user_role = :role"), {"role": g.user.role})
```

### 5.3 Políticas de ejemplo (Opción B)

```sql
-- Certificados: cada usuario solo ve/gestiona los suyos; admin ve todo
ALTER TABLE certificates ENABLE ROW LEVEL SECURITY;
ALTER TABLE certificates FORCE ROW LEVEL SECURITY;   -- aplica también al owner de la tabla

CREATE POLICY cert_own ON certificates
  USING (user_id = current_setting('app.current_user_id')::int);

CREATE POLICY cert_admin ON certificates
  USING (current_setting('app.current_user_role', true) = 'admin');

-- Documentos: idéntico patrón
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents FORCE ROW LEVEL SECURITY;

CREATE POLICY doc_select_own ON documents FOR SELECT
  USING (user_id = current_setting('app.current_user_id')::int);

CREATE POLICY doc_modify_own ON documents FOR ALL
  USING (user_id = current_setting('app.current_user_id')::int)
  WITH CHECK (user_id = current_setting('app.current_user_id')::int);

-- Auditoría: el usuario ve la suya; admin/auditor ven todo
ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;
CREATE POLICY audit_own ON audit_log FOR SELECT
  USING (
    user_id = current_setting('app.current_user_id')::int
    OR current_setting('app.current_user_role', true) IN ('admin','auditor')
  );
```

### 5.4 Advertencias técnicas (importantes)

- La aplicación debe conectarse con un **rol de BD sujeto a RLS** (no superusuario, sin `BYPASSRLS`). Por eso se añade `FORCE ROW LEVEL SECURITY`.
- Con **pooling de conexiones** (Supabase pooler / PgBouncer en modo _transaction_), usar **`SET LOCAL` dentro de la misma transacción** que la consulta, para que el valor no se filtre entre conexiones reutilizadas.
- RLS filtra filas, **no** reemplaza al RBAC: la capa de aplicación sigue validando permisos y acciones (p. ej. quién puede _revocar_, no solo _ver_).

---

## 6. Zero Trust

### 6.1 Principios (NIST SP 800-207) aplicados

Adoptamos un enfoque Zero Trust **pragmático**: no implementamos una arquitectura ZTA completa (motor de políticas, postura de dispositivo, autenticación continua), pero sí sus **controles esenciales**, lo que es razonable y defendible para el alcance académico.

| Principio Zero Trust                 | Control en el proyecto                                                                                                                     |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **Nunca confiar, siempre verificar** | Cada petición (incluida service-to-service) porta y **verifica** un token; ningún servicio confía en otro por estar "en la misma red"      |
| **Verificación explícita**           | Se valida identidad (JWT), permiso (RBAC), propiedad (RLS) y, en cripto, cadena de confianza + vigencia + revocación **en cada operación** |
| **Mínimo privilegio**                | RBAC + RLS + rol de BD sin `BYPASSRLS` + claves privadas de usuario nunca en el servidor + contenedores con capacidades mínimas            |
| **Asumir la brecha**                 | Segmentación de red entre contenedores, secretos fuera del código, tokens de **corta duración**, auditoría de todos los eventos            |
| **Micro-segmentación**               | Solo el Gateway se expone; los servicios internos viven en redes Docker privadas                                                           |
| **Monitoreo continuo**               | Logging estructurado + escenario de detección con Metasploitable2/Kali                                                                     |

### 6.2 Confianza entre servicios (service-to-service)

En Zero Trust, la comunicación interna **también** se autentica:

- **Línea base (Must):** cada llamada interna incluye un **token de servicio** firmado (o el JWT del usuario propagado), verificado por el servicio destino. No hay endpoints internos "abiertos".
- **Ideal (Should/Could):** **mTLS** entre contenedores para autenticación mutua y cifrado del canal interno. Se documenta como objetivo; su implementación depende del tiempo disponible.

### 6.3 Tokens y sesión

- JWT de **corta duración** (1 h) + _refresh token_ opcional.
- Lista de revocación de tokens para _logout_ efectivo (Should).
- El rol y el `user_id` viajan como _claims_ verificados, nunca como parámetros confiables del cliente.

---

## 7. Requisitos de seguridad añadidos

Estos requisitos complementan la sección 4 de `Requisitos.md`:

| ID    | Requisito                                                                                                                   | Prioridad |
| ----- | --------------------------------------------------------------------------------------------------------------------------- | --------- |
| RS-11 | Todo endpoint debe validar el **permiso RBAC** del rol antes de ejecutar la acción.                                         | M         |
| RS-12 | Las tablas con datos por usuario (`certificates`, `documents`, `audit_log`) deben tener **RLS habilitada y forzada**.       | M         |
| RS-13 | La aplicación debe conectarse a la BD con un rol **sin `BYPASSRLS`** y fijar el usuario/rol por transacción.                | M         |
| RS-14 | Las llamadas **service-to-service** deben autenticarse (token de servicio o JWT propagado); ningún servicio confía por red. | M         |
| RS-15 | Se debe aplicar **mínimo privilegio** en roles de BD, permisos de archivos de claves y capacidades de contenedores.         | M         |
| RS-16 | Comunicación interna mediante **mTLS** entre servicios.                                                                     | S/C       |
| RS-17 | La matriz RBAC debe residir en una **única fuente de verdad** (config central), no dispersa en el código.                   | S         |

---

## 8. Trazabilidad

| Concepto                    | Documentos relacionados                        |
| --------------------------- | ---------------------------------------------- |
| Roles y actores             | `Contexto.md` §7, `Requisitos.md` §1           |
| RBAC (matriz + enforcement) | este documento §3–§4                           |
| RLS (políticas)             | este documento §5, `Arquitectura.md` §7        |
| Zero Trust                  | este documento §6, `Arquitectura.md` (ADR-007) |
| OWASP                       | `Requisitos.md` §4                             |
