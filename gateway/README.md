# API Gateway (NestJS)

Punto único de entrada del sistema (BFF, ADR-001/ADR-007). Aplica la **capa de borde** de `docs/Seguridad.md` §1 y reenvía todo al servicio criptográfico.

## Responsabilidades

- **Verificación JWT en el borde**: toda ruta no pública exige un access token HS256 válido (mismo `JWT_SECRET` que el servicio cripto). El servicio cripto vuelve a verificar el token — verificación explícita en cada capa (Zero Trust).
- **Rutas públicas** (espejo del servicio cripto): `POST /auth/`, `POST /auth/refresh`, `POST /users/` (registro), `GET /verify/*`, `GET /cert/ca`, `GET /cert/crl`, `GET /health`.
- **Token de servicio (RS-14)**: cada petición reenviada lleva `X-Service-Token`; el servicio cripto rechaza con `403` cualquier petición que no lo traiga (cuando `SERVICE_TOKEN` está definido en su `.env`). Nadie confía por estar en la misma red.
- **Proxy transparente**: sin body parser — multipart, JSON y descargas binarias atraviesan el gateway sin modificarse. El JWT del usuario se propaga tal cual para RBAC/RLS; la IP original va en `X-Forwarded-For`.
- **Borde endurecido**: CORS restringido a `CORS_ORIGIN`, headers de seguridad, rate limiting sobre `/auth/*` (20 req/min por IP) y error unificado `502 {"detail": "Servicio criptográfico no disponible"}` si el upstream no responde.

## Ejecución

```sh
npm install          # en samba: npm install --no-bin-links
cp example.env .env  # configurar JWT_SECRET, SERVICE_TOKEN (mismos que services/crypto), CRYPTO_URL
npm run build
npm start            # escucha en PORT (default 3000)
```

Salud del gateway: `GET /health` → `{"status": "ok", "upstream": "..."}`.
