# Ejecución del Servicio Criptográfico

## Entorno Virtual

Primeramente, es preferible tener un ambiente externo de Python para no unir dependencias con el dispositivo principal.
Es por ello que se prefiere utilizar un entorno virtual:

```sh
python -m venv venv
source venv/bin/activate

```

## Instalación de Dependencias

```sh
pip install -r requirements.txt

```

## Variables de Entorno

Revisar el [archivo de ejemplo](./example.env) y modificarlo para su uso:

```sh
cp example.env .env

```

Notas:

- `JWT_SECRET` debe tener **mínimo 32 caracteres** (el servicio no arranca con un secreto más corto). Generar con `openssl rand -hex 32`.
- `JWT_EXPIRATION_HOURS` controla la vida del access token y `JWT_REFRESH_EXPIRATION_HOURS` la del refresh token.
- `CA_KEY_PASSWORD` (**mínimo 16 caracteres**) cifra la clave privada de la Root CA en disco. La CA se genera automáticamente la primera vez que se necesita, en `CA_DIR` (`ca_key.pem` cifrada + `ca_cert.pem`).

## Creación de Base de Datos

Una vez se modifiquen las variables para que se conecte satisfactoriamente PostgreSQL, se debe generar la base de datos.
Es preferible crear primeramente la base de datos de forma manual, puesto que es una variable de entorno:

```sh
DB_USER=postgres

```

Si la base de datos ya está generada sin tablas, se ejecuta el script de creación de tablas (usuarios, certificados, documentos, auditoría, revocaciones y tokens revocados):

```sh
python -m src.db

```

## Ejecución del Servicio

```sh
python main.py

```

O directamente con uvicorn:

```sh
uvicorn main:app --reload

```

La documentación interactiva (Swagger UI) queda disponible en `http://localhost:8000/docs`.

# Seguridad (RBAC + RLS)

- **Roles**: `firmante` (default al registrarse) y `admin`. El rol viaja como claim en el JWT; un cambio de rol es efectivo al siguiente login/refresh.
- **RBAC**: cada endpoint verifica permisos `accion:recurso:alcance` (`own`/`any`) contra la matriz única en `src/security/permissions.py` (Seguridad.md §3). El firmante gestiona solo lo suyo; el admin puede leer/revocar/eliminar recursos de cualquiera (no puede *firmar* documentos ajenos).
- **Bootstrap del primer admin** (una sola vez, en la BD):
  ```sql
  UPDATE users SET role = 'admin' WHERE username = '<tu_usuario>';
  ```
- **RLS**: `python -m src.db` también aplica las políticas Row-Level Security en PostgreSQL (`certificates`, `documents`, `audit_logs`, `revocations`). La app fija `app.current_user_id`/`app.current_user_role` por transacción (`set_config(..., true)`); conectarse con un rol de BD **sin `BYPASSRLS`** (RS-13).
- **Rate limiting**: máximo 20 peticiones/minuto por IP sobre `/auth/*` → `429`.
- **Headers**: todas las respuestas incluyen `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Cache-Control: no-store` y una CSP restrictiva.

# Endpoints

> **Formato de errores:** todos los errores devuelven `{"detail": "<mensaje>"}` (convención FastAPI). Los cuerpos inválidos (campos faltantes, contraseña corta, etc.) devuelven `422` con el detalle de validación de Pydantic. Acceso sin permiso RBAC → `403 {"detail": "Forbidden"}`.

## AUTH

### POST `/auth/`

Autentica un usuario y devuelve un par de tokens JWT (access + refresh).

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `username` | string | ✓ |
| `password` | string | ✓ |

**Respuesta exitosa** `200`
```json
{
  "access_token": "<jwt>",
  "refresh_token": "<jwt>"
}

```

**Error** `401`
```json
{
  "detail": "Invalid credentials"
}

```

### POST `/auth/refresh`

Canjea un refresh token por un par de tokens nuevo. El refresh usado queda **revocado** (rotación): reutilizarlo devuelve `401`.

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `refresh_token` | string | ✓ |

**Respuesta exitosa** `200`
```json
{
  "access_token": "<jwt>",
  "refresh_token": "<jwt>"
}

```

**Error** `401` — token inválido, expirado, revocado o de tipo incorrecto.

### POST `/auth/logout`

Revoca el access token con el que se llama (denylist por `jti` en base de datos). Requiere `Authorization: Bearer <token>`.

**Respuesta exitosa** `200`
```json
{
  "message": "Sesión cerrada correctamente"
}

```

### POST `/auth/forgot-password`

Inicia la recuperación de contraseña (**público**). Si el email pertenece a una cuenta, se genera un token de un solo uso (válido **15 minutos**, solo se guarda su SHA-256 en BD) y se envía un correo (texto + HTML, plantilla en `src/services/mail_templates.py`) con un enlace a `FRONTEND_URL/restablecer?token=...`. Pedir un token nuevo invalida los anteriores.

El envío depende de la configuración: con `SMTP_HOST` definido sale por SMTP — en el stack Docker apunta a **Mailpit**, cuya bandeja web está en `http://localhost:8025`; en producción se apunta al relay real (`SMTP_USER`/`SMTP_PASSWORD`/`SMTP_STARTTLS=true`). Sin `SMTP_HOST`, el mensaje se escribe como archivo en `OUTBOX_DIR` (modo de los tests).

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido | Restricción |
|-------|------|-----------|-------------|
| `email` | string | ✓ | formato email, máx. 255 |

**Respuesta exitosa** `200` — **idéntica exista o no la cuenta** (anti-enumeración de usuarios):
```json
{
  "message": "Si el correo está registrado, recibirá un enlace de recuperación"
}

```

### POST `/auth/reset-password`

Consume un token de recuperación y establece la nueva contraseña (**público**).

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido | Restricción |
|-------|------|-----------|-------------|
| `token` | string | ✓ | token recibido por correo |
| `new_password` | string | ✓ | mínimo 8 caracteres |

**Respuesta exitosa** `200`
```json
{
  "message": "Contraseña restablecida correctamente"
}

```

**Error** `400` — mensaje genérico, sin distinguir el motivo (inexistente, usado o vencido):
```json
{
  "detail": "Token inválido o expirado"
}

```

## USERS

### POST `/users/`

Crea un nuevo usuario (**registro público**, no requiere token).

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido | Restricción |
|-------|------|-----------|-------------|
| `name` | string | ✓ | 1–30 caracteres |
| `username` | string | ✓ | 3–100 caracteres, único |
| `email` | string | ✓ | formato email, único (se usa para recuperar la contraseña) |
| `password` | string | ✓ | mínimo 8 caracteres |

**Respuesta exitosa** `201`
```json
{
  "id": 1,
  "username": "jdoe",
  "email": "jdoe@example.com",
  "name": "John Doe",
  "role": "firmante"
}

```

**Error** `409`
```json
{
  "detail": "Username already exists"
}

```

> Cuentas creadas antes de este campo tienen `email: null` y no pueden usar la recuperación de contraseña hasta registrar uno (directamente en la BD).

### GET `/users/`

**Solo admin** (`list:users`). Lista todos los usuarios.

### PATCH `/users/<user_id>/role`

**Solo admin** (`update:user:any`). Cambia el rol de un usuario (`firmante` | `admin`). El cambio es efectivo en el siguiente login/refresh del usuario afectado.

**Parámetros de entrada** `application/json`: `{"role": "admin"}`

### GET `/users/<user_id>`

Obtiene los datos de un usuario. Propio (`read:user:own`) o cualquiera si admin (`read:user:any`). Requiere `Authorization: Bearer <token>`.

**Respuesta exitosa** `200`
```json
{
  "id": 1,
  "username": "jdoe",
  "name": "John Doe",
  "role": "firmante"
}

```

**Error** `404`
```json
{
  "detail": "No se ha encontrado el usuario de id 1"
}

```

### PUT `/users/<user_id>`

Actualiza el nombre y/o la contraseña. Propio o cualquiera si admin (`update:user:any`).

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `name` | string | |
| `password` | string (min 8) | |

**Respuesta exitosa** `200` — usuario actualizado (mismo formato que GET).

**Errores** `403` cuenta ajena · `404` usuario inexistente.

### DELETE `/users/<user_id>`

Elimina la cuenta. Propia o cualquiera si admin (`delete:user:any`).

**Respuesta exitosa** `200`
```json
{
  "message": "Usuario eliminado correctamente"
}

```

**Errores** `403` cuenta ajena · `404` usuario inexistente.

## CERT

> Salvo `/cert/ca` y `/cert/crl` (públicos), todos los endpoints requieren `Authorization: Bearer <token>`.

### GET `/cert/ca`

**Público.** Devuelve el certificado de la Root CA simulada (ancla de confianza) para verificar la cadena desde cualquier cliente.

**Respuesta exitosa** `200`
```json
{
  "ca_certificate": "-----BEGIN CERTIFICATE-----\n..."
}

```

### GET `/cert/crl`

**Público.** Registro de revocación (CRL propio): lista de certificados revocados con fecha y motivo.

**Respuesta exitosa** `200`
```json
[
  {
    "serial":      "0x1a2b3c...",
    "common_name": "jdoe",
    "revoked_at":  "2026-07-10T00:00:00+00:00",
    "reason":      "clave comprometida"
  }
]

```

### POST `/cert/`

Genera un par de claves RSA-3072, emite un certificado X.509 **firmado por la Root CA** (con `BasicConstraints` y `KeyUsage` de firma) y devuelve la clave privada al cliente. El servidor guarda el certificado en disco y sus metadatos en la base de datos, asociados al usuario autenticado.

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido | Default |
|-------|------|-----------|---------|
| `common_name` | string | ✓ | — |
| `organization` | string | ✓ | — |
| `country` | string (2 letras) | | `"EC"` |

**Respuesta exitosa** `201`
```json
{
  "certificate":    "-----BEGIN CERTIFICATE-----\n...",
  "private_key":    "-----BEGIN PRIVATE KEY-----\n...",
  "serial_number":  "0x1a2b3c...",
  "ca_certificate": "-----BEGIN CERTIFICATE-----\n..."
}

```

### GET `/cert/`

Lista los certificados **del usuario autenticado** (metadatos + estado desde la base de datos).

**Respuesta exitosa** `200`
```json
[
  {
    "serial":       "0x1a2b3c...",
    "common_name":  "jdoe",
    "organization": "Acme",
    "country":      "EC",
    "status":       "valid",
    "issued_at":    "2026-07-10T00:00:00+00:00",
    "expires_at":   "2027-07-10T00:00:00+00:00"
  }
]

```

### GET `/cert/<serial>`

Consulta un certificado por su número de serie (hexadecimal) con **validación completa**: cadena de confianza contra la CA, ventana de vigencia y estado de revocación. `status` es uno de `valid | expired | revoked | invalid`.

**Respuesta exitosa** `200`
```json
{
  "serial_number":     "0x1a2b3c...",
  "subject":           "CN=jdoe,O=Acme,C=EC",
  "valid_from":        "2026-07-10T00:00:00+00:00",
  "valid_until":       "2027-07-10T00:00:00+00:00",
  "status":            "valid",
  "chain_valid":       true,
  "is_valid":          true,
  "revoked_at":        null,
  "revocation_reason": null
}

```

**Error** `404` — serial no registrado.

### DELETE `/cert/<serial>?reason=<motivo>`

Revoca un certificado: crea una entrada en el registro CRL y marca el estado como `revoked`. El archivo `.pem` **no se elimina** (el historial se conserva). Solo el titular puede revocar su certificado.

**Respuesta exitosa** `200`
```json
{
  "message": "Certificado revocado correctamente"
}

```

**Errores** `403` certificado ajeno · `404` inexistente · `409` ya revocado.

## DOCUMENT

> Todos los endpoints requieren `Authorization: Bearer <token>`. Cada documento pertenece al usuario que lo subió; acceder a un documento ajeno devuelve `403`.

### POST `/document/upload`

Sube un documento PDF: guarda el archivo, calcula su **hash SHA-256** y lo registra en la base de datos a nombre del usuario autenticado.

**Parámetros de entrada** `multipart/form-data`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `file` | File (PDF) | ✓ |

**Respuesta exitosa** `201`
```json
{
  "id":        1,
  "filename":  "contrato.pdf",
  "file_path": "/ruta/storage/documents/contrato.pdf",
  "sha256":    "9f86d081884c7d65..."
}

```

**Error** `409` — ya existe un documento con ese nombre.

### GET `/document/`

Lista los documentos **del usuario autenticado** (metadatos, hash y estado de firma).

**Respuesta exitosa** `200`
```json
[
  {
    "id":                 1,
    "filename":           "contrato.pdf",
    "sha256":             "9f86d081884c7d65...",
    "uploaded_at":        "2026-07-10T00:00:00+00:00",
    "signed_at":          null,
    "certificate_serial": null
  }
]

```

### POST `/document/<file_name>/sign`

Firma el **hash SHA-256** del documento con RSA-PSS y lo vincula a un certificado del firmante. Genera un archivo `.sig` junto al documento. Validaciones: el documento y el certificado deben ser del usuario, el certificado debe estar vigente (ni revocado ni expirado) y la clave privada aportada debe corresponder al certificado.

Con el campo opcional `stamp` se incrusta en el PDF un **sello visual** estilo FIRMAEC (QR que enlaza a `FRONTEND_URL/verificar/<id>` + "Firmado electrónicamente por:" + nombre del certificado) en la página y posición indicadas. En ese caso el PDF almacenado se reemplaza por la versión sellada **antes** de firmar: el hash registrado y firmado es el del PDF con sello, así que la verificación pública sigue siendo válida. Sin `stamp`, el documento original no se modifica (comportamiento previo).

**Parámetros de entrada**

| Campo | Tipo | Ubicación |
|-------|------|-----------|
| `file_name` | string (sin extensión) | path |
| `private_key` | string PEM | body JSON |
| `certificate_serial` | string hex | body JSON |
| `stamp` | objeto opcional `{page, x, y, width}` | body JSON |

`stamp.page` es el índice de página (base 0); `x`, `y` (esquina superior izquierda del sello, medida desde la esquina superior izquierda de la página) y `width` son fracciones normalizadas 0..1 del tamaño de página. La proporción alto/ancho del sello es fija (0.32) y `width` se limita al rango 0.15–0.8.

**Respuesta exitosa** `200`
```json
{
  "file_path": "/ruta/storage/documents/contrato.pdf",
  "sig_path":  "/ruta/storage/documents/contrato.sig",
  "sha256":    "9f86d081884c7d65...",
  "signature": "b4881f17391bff...",
  "stamped":   true
}

```

**Errores** `400` clave no corresponde al certificado, PDF inválido/cifrado o página fuera de rango (con `stamp` no se escribe nada a disco en estos casos) · `403` documento o certificado ajeno · `404` inexistente · `409` certificado revocado/expirado.

### GET `/document/<file_name>`

Descarga un documento propio o consulta sus metadatos (`?meta=1` devuelve el registro de BD + `size_bytes`). Los nombres con `../` (path traversal) se rechazan.

**Errores** `403` ajeno · `404` inexistente.

### DELETE `/document/<file_name>`

Elimina un documento propio: archivo, firma `.sig` (si existe) y registro en base de datos.

**Respuesta exitosa** `200`
```json
{
  "message": "Documento eliminado correctamente"
}

```

**Errores** `403` ajeno · `404` inexistente.

## VERIFY — Portal público de verificación

### GET `/verify/<document_id>`

**Público, sin autenticación** (mejora vs FIRMAEC): cualquier persona con el enlace puede verificar un documento firmado. Comprueba **integridad** (hash actual vs hash registrado), **firma** (RSA-PSS contra la clave pública del certificado) y **estado del certificado** (cadena con la CA, vigencia, revocación). `is_valid` es `true` solo si las tres comprobaciones pasan.

**Respuesta exitosa** `200` — documento firmado y válido:
```json
{
  "document_id":     1,
  "filename":        "contrato.pdf",
  "sha256":          "9f86d081884c7d65...",
  "signed":          true,
  "signed_at":       "2026-07-10T00:00:00+00:00",
  "integrity_ok":    true,
  "signature_valid": true,
  "certificate": {
    "serial":      "0x1a2b3c...",
    "common_name": "jdoe",
    "status":      "valid"
  },
  "is_valid":        true
}

```

Casos: documento sin firmar → `signed: false, is_valid: false`; documento alterado → `integrity_ok: false, signature_valid: false`; certificado revocado → la firma verifica pero `is_valid: false` con `certificate.status: "revoked"`.

**Error** `404` — documento inexistente.

## AUDIT — Auditoría

### GET `/audit/`

Devuelve los últimos 100 eventos de auditoría **del usuario autenticado** (`read:audit:own`). Con `?all=1` devuelve la auditoría global (**solo admin**, `read:audit:any`).

**Respuesta exitosa** `200`
```json
[
  {
    "id":         42,
    "user_id":    1,
    "action":     "sign:document",
    "resource":   "document:7",
    "outcome":    "success",
    "detail":     "cert=0x1a2b3c...",
    "ip_address": "10.0.0.5",
    "created_at": "2026-07-10T00:00:00+00:00"
  }
]

```

Acciones auditadas: `login` (éxito y fallo), `refresh` (fallo), `logout`, `create:user`, `update:user`, `update:user-role`, `delete:user`, `issue:cert`, `revoke:cert`, `upload:document`, `sign:document`, `delete:document`, `verify:document` (portal público), `encrypt:file`, `decrypt:file` (éxito y fallo).

## HASH — Integridad

> Requiere `Authorization: Bearer <token>`.

### POST `/hash/`

Calcula el hash de un archivo.

**Parámetros de entrada** `multipart/form-data`

| Campo | Tipo | Requerido | Default |
|-------|------|-----------|---------|
| `file` | File | ✓ | — |
| `algorithm` | `sha256` \| `sha512` | | `sha256` |

**Respuesta exitosa** `200`
```json
{
  "filename":  "informe.pdf",
  "algorithm": "sha256",
  "hash":      "9f86d081884c7d65..."
}

```

### POST `/hash/compare`

Compara el hash de un archivo con uno esperado (detección de alteraciones). La comparación no distingue mayúsculas.

**Parámetros de entrada** `multipart/form-data`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `file` | File | ✓ |
| `expected_hash` | string hex | ✓ |
| `algorithm` | `sha256` \| `sha512` | |

**Respuesta exitosa** `200`
```json
{
  "filename":  "informe.pdf",
  "algorithm": "sha256",
  "computed":  "9f86d081884c7d65...",
  "expected":  "9f86d081884c7d65...",
  "match":     true
}

```

## CRYPT — Cifrado híbrido de archivos

> Requiere `Authorization: Bearer <token>`. Esquema ADR-005: el contenido se cifra con **AES-256-GCM** (clave aleatoria por archivo) y esa clave se envuelve con **RSA-OAEP (SHA-256)** usando la clave pública del certificado del destinatario. Solo quien tenga la clave privada del certificado puede descifrar.

### POST `/crypt/encrypt`

Cifra un archivo para el titular de un certificado. El certificado destinatario debe existir y estar vigente (ni revocado ni expirado).

**Parámetros de entrada** `multipart/form-data`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `file` | File | ✓ |
| `certificate_serial` | string hex | ✓ |

**Respuesta exitosa** `200` — el "sobre" cifrado (guardarlo completo para poder descifrar):
```json
{
  "certificate_serial": "0x1a2b3c...",
  "envelope": {
    "alg":         "AES-256-GCM+RSA-OAEP-SHA256",
    "filename":    "informe.pdf",
    "wrapped_key": "<base64>",
    "nonce":       "<base64>",
    "ciphertext":  "<base64>"
  }
}

```

**Errores** `404` certificado inexistente · `409` revocado o expirado.

### POST `/crypt/decrypt`

Descifra un sobre híbrido con la clave privada del destinatario. Devuelve el archivo original como descarga binaria (GCM autentica el contenido: un sobre alterado o una clave incorrecta dan `400`).

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `envelope` | objeto (ver arriba) | ✓ |
| `private_key` | string PEM | ✓ |

**Respuesta exitosa** `200` — binario (`application/octet-stream`) con el nombre original en `Content-Disposition`.

**Error** `400` — clave incorrecta, sobre corrupto o algoritmo no soportado.
