#!/bin/sh
# Genera secretos fuertes en el archivo .env de infra (idempotente por clave).
# Uso: ejecutar desde infra/ con un .env ya copiado de example.env
set -e

ENV_FILE="${1:-.env}"

if [ ! -f "$ENV_FILE" ]; then
  echo "No existe $ENV_FILE. Copie example.env primero: cp example.env .env" >&2
  exit 1
fi

set_secret() {
  key="$1"
  value="$2"

  if grep -q "^${key}=" "$ENV_FILE"; then
    # BSD/GNU sed compatible: reescribe la línea
    tmp="$(mktemp)"
    grep -v "^${key}=" "$ENV_FILE" > "$tmp"
    printf '%s=%s\n' "$key" "$value" >> "$tmp"
    mv "$tmp" "$ENV_FILE"
  else
    printf '%s=%s\n' "$key" "$value" >> "$ENV_FILE"
  fi

  echo "  $key generado"
}

echo "Generando secretos en $ENV_FILE..."
set_secret DB_PASSWORD "$(openssl rand -hex 16)"
set_secret JWT_SECRET "$(openssl rand -hex 32)"
set_secret SERVICE_TOKEN "$(openssl rand -hex 32)"
set_secret CA_KEY_PASSWORD "$(openssl rand -hex 16)"
echo "Listo. Revise CORS_ORIGIN y PUBLIC_API_BASE según la IP del lab."
