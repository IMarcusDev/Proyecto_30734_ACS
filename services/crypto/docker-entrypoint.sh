#!/bin/sh
set -e

# Espera a PostgreSQL y crea tablas + políticas RLS antes de servir
tries=0
until python -m src.db; do
  tries=$((tries + 1))

  if [ "$tries" -ge 15 ]; then
    echo "No se pudo inicializar la base de datos tras $tries intentos" >&2
    exit 1
  fi

  echo "Base de datos no disponible, reintentando ($tries)..."
  sleep 2
done

exec python -m uvicorn main:app --host 0.0.0.0 --port 8000
