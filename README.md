# SelloDigital — Plataforma Web Segura de Firma Digital y Validación Criptográfica

Plataforma web para **generar claves, emitir y gestionar certificados X.509 firmados por una
Autoridad Certificadora (CA) simulada, firmar documentos PDF, verificar su autenticidad e
integridad y cifrar/descifrar archivos**, con un **portal público de verificación** y prácticas
**DevSecOps** de extremo a extremo. Toma como referente funcional a FIRMAEC; es un proyecto
**académico sin validez legal**.

> **Estado:** producto completo y desplegable en local. Auditoría de calidad (SQA) cerrada
> (Mantenimiento 1 y 2). Cobertura de pruebas del núcleo cripto **96.76%**.

---

## Características

- **Autenticación y sesión:** registro, login, JWT *access/refresh* con rotación, logout con denylist, recuperación de contraseña.
- **CA simulada + certificados (CRUD):** Root CA que firma certificados de usuario; emisión, consulta con estado, revocación con **CRL público**, descarga del certificado raíz.
- **Documentos y firma:** subir PDF, firmar (RSA-PSS sobre SHA-256) con **sello visual** opcional (QR al portal), verificar, descargar, eliminar.
- **Verificación pública:** valida integridad + firma + estado del certificado sin autenticación.
- **Integridad y cifrado:** SHA-256; **cifrado híbrido** AES-256-GCM + RSA-OAEP.
- **Seguridad transversal:** RBAC (matriz única), **RLS** en PostgreSQL, Zero Trust *service-to-service*, auditoría estructurada, cabeceras de seguridad y *rate limiting*.

## Arquitectura

Cliente–servidor con microservicios containerizados y un API Gateway (BFF) como único punto de entrada.

```
Frontend (Nuxt 3) ──HTTPS+JWT──▶ Gateway (NestJS) ──X-Service-Token──▶ Crypto (FastAPI/Python) ──▶ PostgreSQL (+RLS)
                                                                                         └─▶ Almacenamiento (PEM, PDF, .sig)
```

| Componente | Tecnología | Puerto (local) |
|---|---|---|
| Frontend | Nuxt 3 / Vue 3 | 3001 |
| API Gateway / BFF | NestJS | 3000 |
| Servicio criptográfico | Python / FastAPI | 8000 (interno) |
| Base de datos | PostgreSQL | interno |
| Mailpit (correo de desarrollo) | — | 127.0.0.1:8025 |

Detalle de diseño en [docs/Arquitectura.md](docs/Arquitectura.md) y [docs/SRS.md](docs/SRS.md).

---

## Despliegue local rápido (recomendado)

Requisitos: Docker + Docker Compose.

```sh
cd infra
cp example.env .env          # edita secretos (BD, JWT_SECRET ≥ 32, SERVICE_TOKEN, CA_KEY_PASSWORD)
# opcional: genera secretos fuertes automáticamente
bash deploy/gen-secrets.sh   # ver infra/deploy/README.md
docker compose up --build
```

Levanta **PostgreSQL + crypto + gateway (:3000) + frontend (:3001) + Mailpit (:8025)**. El
contenedor del servicio cripto crea tablas + RLS al arrancar. La red `backend` es interna: solo se
exponen el gateway y el frontend.

- **App:** http://localhost:3001
- **API (gateway):** http://localhost:3000
- **Correo de desarrollo (Mailpit):** http://127.0.0.1:8025

Verificación post-despliegue (smoke test): `bash infra/deploy/smoke.sh`.

### Primer administrador

El primer admin se asigna manualmente en la BD (el registro público crea usuarios `firmante`):

```sql
UPDATE users SET role = 'admin' WHERE username = '<tu_usuario>';
```

---

## Desarrollo por servicio (sin Docker)

<details>
<summary><strong>Servicio criptográfico (Python / FastAPI)</strong></summary>

```sh
cd services/crypto
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp example.env .env          # edita credenciales de BD, JWT_SECRET, directorios de storage
python -m src.db             # crea tablas + RLS (PostgreSQL debe existir)
python main.py               # uvicorn en :8000
```
Referencia completa de endpoints: [services/crypto/MANUAL.md](services/crypto/MANUAL.md).
</details>

<details>
<summary><strong>Gateway (NestJS)</strong></summary>

```sh
cd gateway
npm install                  # (usa --no-bin-links en montajes samba)
npm run build && npm start   # :3000
```
Requiere el **mismo** `JWT_SECRET` que el servicio cripto y un `SERVICE_TOKEN` compartido.
</details>

<details>
<summary><strong>Frontend (Nuxt 3)</strong></summary>

```sh
cd frontend
npm install
npm run dev                  # :3001, habla con el gateway vía NUXT_PUBLIC_API_BASE
```
</details>

---

## Pruebas y calidad

```sh
# Servicio cripto: 50 pruebas, cobertura ≥ 85% (actual 96.76%)
cd services/crypto && pip install -r requirements-dev.txt && pytest

# Gateway: pruebas unitarias del guard JWT y las rutas públicas
cd gateway && npm test
```

**CI (GitHub Actions, `.github/workflows/ci.yml`)** — todo bloqueante:
`ruff` · `pytest` + cobertura · **Bandit** (SAST) · **pip-audit** + **npm audit** (high+) ·
build de gateway/frontend · **pruebas del gateway (Vitest)** · **Trivy** sobre la imagen del
servicio cripto (HIGH/CRITICAL corregibles).

Gestión de vulnerabilidades: [security/VULNERABILIDADES.md](security/VULNERABILIDADES.md).
Pentest de la aplicación: [security/pentest/](security/pentest/) (`app-tests.sh`, 9/9 controles).

---

## Seguridad (resumen)

- Contraseñas con **bcrypt**; JWT `HS256` de corta duración con denylist de logout.
- Claves privadas de usuario **nunca** se almacenan en el servidor; la clave de la Root CA vive cifrada en disco.
- **RBAC** (`accion:recurso:alcance`) como fuente única + **RLS** forzada en PostgreSQL (rol sin `BYPASSRLS`).
- **Zero Trust** *service-to-service* (`X-Service-Token`, comparación en tiempo constante), CORS restringido y *rate limiting* en `/auth`.
- Secretos fuera del repositorio (`.env` ignorado; `JWT_SECRET` ≥ 32).

Modelo completo en [docs/Seguridad.md](docs/Seguridad.md).

---

## Estructura del repositorio

```
frontend/          Nuxt 3 (UI)
gateway/           NestJS (BFF / API Gateway)
services/crypto/   Python / FastAPI (núcleo criptográfico) — MANUAL.md, tests/
infra/             Docker Compose + deploy/ (gen-secrets.sh, smoke.sh)
docs/              SRS.md, backlog.md, Arquitectura, Requisitos, Seguridad, UI_DESIGN_SYSTEM…
sqa/               Auditoría de calidad: hallazgos, planes CAPA, reportes y checklist de producción
security/          Gestión de vulnerabilidades y pentest
.github/workflows/ Pipeline CI DevSecOps
```

## Documentación

| Documento | Contenido |
|---|---|
| [docs/SRS.md](docs/SRS.md) | Especificación de requisitos (IEEE 830), trazabilidad y estado. |
| [docs/backlog.md](docs/backlog.md) | Backlog de producto y de mantenimiento/calidad. |
| [docs/Arquitectura.md](docs/Arquitectura.md) | Arquitectura, modelo de datos y ADRs. |
| [docs/Seguridad.md](docs/Seguridad.md) | RBAC, RLS y Zero Trust. |
| [services/crypto/MANUAL.md](services/crypto/MANUAL.md) | Referencia de la API (request/response). |
| [sqa/](sqa/) | Auditoría SQA: `AUDITORIA_CODIGO.md`, planes CAPA, reportes y `CHECKLIST-PRODUCCION.md`. |

---

*Proyecto académico (Ingeniería de Seguridad del Software). Referente funcional: FIRMAEC. Sin validez legal.*
