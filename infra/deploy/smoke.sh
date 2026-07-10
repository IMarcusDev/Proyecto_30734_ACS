#!/bin/sh
# Prueba de humo del despliegue: recorre el flujo completo contra el gateway.
# Uso: ./smoke.sh http://localhost:3000
set -e

BASE="${1:-http://localhost:3000}"
U="smoke-$(date +%s)"
P="clave-segura-123"

json() { python3 -c "import json,sys; print(json.load(sys.stdin)$1)"; }

echo "1. Salud del gateway"
curl -sf "$BASE/health" >/dev/null && echo "   OK"

echo "2. CA pública"
curl -sf "$BASE/cert/ca" | grep -q 'BEGIN CERTIFICATE' && echo "   OK"

echo "3. Registro y login"
curl -sf -X POST "$BASE/users/" -H 'Content-Type: application/json' \
  -d "{\"username\":\"$U\",\"password\":\"$P\",\"name\":\"Smoke\"}" >/dev/null
TOKEN="$(curl -sf -X POST "$BASE/auth/" -H 'Content-Type: application/json' \
  -d "{\"username\":\"$U\",\"password\":\"$P\"}" | json "['access_token']")"
echo "   OK"

echo "4. Emisión de certificado"
curl -sf -X POST "$BASE/cert/" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"common_name":"Smoke","organization":"Lab"}' | grep -q serial_number && echo "   OK"

echo ""
echo "Despliegue funcional en $BASE"
