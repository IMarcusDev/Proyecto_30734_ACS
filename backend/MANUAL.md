# Ejecución de Backend

## Entorno Virtual

Primeramente, es preferible tener un ambiente externo de Python para no unir dependencias con el dispositivo principal.
Es por ello que se prefiere utilizar un entorno virtual:

```sh
python -m venv venv

```

## Instalación de Dependencias

```sh
pip install -r requirements.txt

```

## Variables de Entorno

Aunque únicamente se utiliza una base de datos para el registro de usuarios, se deben configurar algunas variables para que esta pueda funcionar, además de ciertas carpetas para el almacenamiento de los certificados, documentos y firmas.

Revisar el [archivo de ejemplo](./example.env) y modificarlo para su uso:

```sh
cp example.env .env

```

Modificar en el [nuevo archivo de entorno](./.env)

## Creación de Base de Datos

Una vez se modifiquen las variables para que se conecte satisfactoriamente PostgreSQL, se debe generar la base de datos.
Es preferible crear primeramente la base de datos de forma manual, puesto que es una variable de entorno:

```sh
DB_USER=postgres

```

Si la base de datos ya está generada sin tablas, se ejecuta el script de creación de tablas:

```sh
python -m src.db

```

## Ejecución de Backend

Para poder ejecutar el backend, únicamente se inicia como si fuese cualquier otro script de Python:

```sh
python main.py

```

# Endpoints

## AUTH

### POST `/auth/`

Autentica un usuario y devuelve un token JWT.

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `username` | string | ✓ |
| `password` | string | ✓ |

**Respuesta exitosa** `200`
```json
{
  "access_token": "<jwt>"
}

```

**Error** `401`
```json
{
  "error": "Invalid credentials"
}

```

## USERS

### GET `/users/<user_id>`

Obtiene los datos de un usuario por su ID.

**Parámetros de entrada**

| Campo | Tipo | Ubicación |
|-------|------|-----------|
| `user_id` | integer | path |

**Respuesta exitosa** `200`
```json
{
  "id": 1,
  "username": "jdoe",
  "name": "John Doe"
}

```

**Error** `404`
```json
{
  "error": "No se ha encontrado el usuario de id 1"
}
```

### POST `/users/`

Crea un nuevo usuario.

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido |
|-------|------|-----------|
| `name` | string | ✓ |
| `username` | string | ✓ |
| `password` | string | ✓ |

**Respuesta exitosa** `201`
```json
{
  "id": 1,
  "username": "jdoe",
  "name": "John Doe"
}

```

**Error** `401`
```json
{
  "error": "Username already exists"
}
```

## CERT

> Todos los endpoints requieren `Authorization: Bearer <token>`.

### POST `/cert/`

Genera un par de claves RSA, emite un certificado X.509 autofirmado y devuelve la clave privada al cliente. El servidor guarda únicamente el certificado.

**Parámetros de entrada** `application/json`

| Campo | Tipo | Requerido | Default |
|-------|------|-----------|---------|
| `common_name` | string | ✓ | — |
| `organization` | string | ✓ | — |
| `country` | string | | `"EC"` |

**Respuesta exitosa** `201`
```json
{
  "certificate":   "-----BEGIN CERTIFICATE-----\n...",
  "private_key":   "-----BEGIN PRIVATE KEY-----\n...",
  "serial_number": "0x1a2b3c..."
}

```

**Error** `400`
```json
{
  "error": "common_name y organization son requeridos"
}

```

### GET `/cert/<serial>`

Consulta los metadatos de un certificado almacenado por su número de serie.

**Parámetros de entrada**

| Campo | Tipo | Ubicación |
|-------|------|-----------|
| `serial` | string hex | path |

**Respuesta exitosa** `200`
```json
{
  "serial_number": "0x1a2b3c...",
  "subject":       "CN=jdoe,O=Acme,C=EC",
  "valid_from":    "2025-01-01T00:00:00+00:00",
  "valid_until":   "2026-01-01T00:00:00+00:00",
  "is_valid":      true
}

```

**Error** `404`
```json
{
  "error": "No se encontró el certificado con serial 0x1a2b3c..."
}

```

### DELETE `/cert/<serial>`

Revoca (elimina) un certificado del servidor.

**Parámetros de entrada**

| Campo | Tipo | Ubicación |
|-------|------|-----------|
| `serial` | string hex | path |

**Respuesta exitosa** `200`
```json
{
  "message": "Certificado revocado correctamente"
}

```

**Error** `404`
```json
{
  "error": "No se encontró el certificado con serial 0x1a2b3c..."
}

```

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
  "file_path": "storage/documents/contrato.pdf"
}

```

**Error** `400`
```json
{
  "error": "No se encontró ningún archivo en la petición"
}

```

### POST `/document/<file_name>/sign`

Firma digitalmente un documento ya subido usando una clave privada RSA. Genera un archivo `.sig` junto al documento original sin modificarlo.

**Parámetros de entrada**

| Campo | Tipo | Ubicación |
|-------|------|-----------|
| `file_name` | string (sin extensión) | path |
| `private_key` | string PEM | body JSON |

**Respuesta exitosa** `200`
```json
{
  "file_path": "storage/documents/contrato.pdf",
  "sig_path":  "storage/documents/contrato.sig",
  "signature": "b4881f17391bff..."
}

```

**Error** `404`
```json
{
  "error": "File not found: contrato.pdf"
}

```

### GET `/document/<file_name>`

Descarga un documento o consulta sus metadatos.

**Parámetros de entrada**

| Campo | Tipo | Ubicación |
|-------|------|-----------|
| `file_name` | string (sin extensión) | path |
| `meta` | cualquier valor | query param (opcional) |

**Respuesta exitosa** `200` — sin `?meta`: descarga el archivo binario.

**Respuesta exitosa** `200` — con `?meta`:
```json
{
  "file_name":  "contrato",
  "file_path":  "storage/documents/contrato.pdf",
  "size_bytes": 115854
}

```

**Error** `404`
```json
{
  "error": "File not found: contrato.pdf"
}

```

### DELETE `/document/<file_name>`

Elimina un documento y su firma del servidor.

**Parámetros de entrada**

| Campo | Tipo | Ubicación |
|-------|------|-----------|
| `file_name` | string (sin extensión) | path |

**Respuesta exitosa** `200`
```json
{
  "message": "Documento eliminado correctamente"
}

```

**Error** `404`
```json
{
  "error": "File not found: contrato.pdf"
}

```
