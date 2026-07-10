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

# Endpoints

> **Formato de errores:** todos los errores devuelven `{"detail": "<mensaje>"}` (convención FastAPI). Los cuerpos inválidos (campos faltantes, contraseña corta, etc.) devuelven `422` con el detalle de validación de Pydantic.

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

## USERS

### POST `/users/`

Crea un nuevo usuario (**registro público**, no requiere token).

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido | Restricción |
|-------|------|-----------|-------------|
| `name` | string | ✓ | 1–30 caracteres |
| `username` | string | ✓ | 3–100 caracteres, único |
| `password` | string | ✓ | mínimo 8 caracteres |

**Respuesta exitosa** `201`
```json
{
  "id": 1,
  "username": "jdoe",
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

### GET `/users/<user_id>`

Obtiene los datos de un usuario por su ID. Requiere `Authorization: Bearer <token>`.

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

Actualiza el nombre y/o la contraseña. Requiere token y solo permite modificar **la propia cuenta** (RBAC completo llega en el Sprint 5).

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `name` | string | |
| `password` | string (min 8) | |

**Respuesta exitosa** `200` — usuario actualizado (mismo formato que GET).

**Errores** `403` cuenta ajena · `404` usuario inexistente.

### DELETE `/users/<user_id>`

Elimina la cuenta. Requiere token y solo permite eliminar **la propia cuenta**.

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

> Todos los endpoints requieren `Authorization: Bearer <token>`.

### POST `/document/upload`

Sube un documento PDF al servidor.

**Parámetros de entrada** `multipart/form-data`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `file` | File (PDF) | ✓ |

**Respuesta exitosa** `201`
```json
{
  "filename":  "contrato.pdf",
  "file_path": "/ruta/storage/documents/contrato.pdf"
}

```

### POST `/document/<file_name>/sign`

Firma digitalmente un documento ya subido usando una clave privada RSA (RSA-PSS/SHA-256). Genera un archivo `.sig` junto al documento original sin modificarlo.

**Parámetros de entrada**

| Campo | Tipo | Ubicación |
|-------|------|-----------|
| `file_name` | string (sin extensión) | path |
| `private_key` | string PEM | body JSON |

**Respuesta exitosa** `200`
```json
{
  "file_path": "/ruta/storage/documents/contrato.pdf",
  "sig_path":  "/ruta/storage/documents/contrato.sig",
  "signature": "b4881f17391bff..."
}

```

**Error** `404`
```json
{
  "detail": "File not found: contrato.pdf"
}

```

### GET `/document/<file_name>`

Descarga un documento o consulta sus metadatos. `file_name` incluye la extensión (ej. `contrato.pdf`). Los nombres con `../` (path traversal) se rechazan con `400`.

**Parámetros de entrada**

| Campo | Tipo | Ubicación |
|-------|------|-----------|
| `file_name` | string (con extensión) | path |
| `meta` | boolean | query param (opcional) |

**Respuesta exitosa** `200` — sin `?meta`: descarga el archivo binario.

**Respuesta exitosa** `200` — con `?meta=1`:
```json
{
  "file_path":  "contrato.pdf",
  "filename":   "contrato.pdf",
  "size_bytes": 115854
}

```

**Error** `404` — documento inexistente.

### DELETE `/document/<file_name>`

Elimina un documento del servidor (`file_name` con extensión; la firma `.sig` se elimina por separado).

**Respuesta exitosa** `200`
```json
{
  "message": "Documento eliminado correctamente"
}

```

**Error** `404` — documento inexistente.
