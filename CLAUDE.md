# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Academic final project (Ingeniería de Seguridad del Software): a secure web platform for digital signatures and cryptographic validation (hash/SHA-256, AES, RSA, X.509 certificates, simulated CA) with DevSecOps practices. Documentation and commit messages are written in Spanish; API error messages mix Spanish and English.

## Commands

All crypto-service work happens in `services/crypto/`:

```sh
cd services/crypto
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp example.env .env        # then edit DB credentials, JWT_SECRET (min 32 chars), storage dirs
python -m src.db           # create tables (PostgreSQL DB itself must already exist)
python main.py             # run FastAPI dev server (uvicorn, reload, port 8000)
```

Note: the samba mount does not support symlinks — create the venv outside the repo (e.g. in the session scratchpad) if `python -m venv venv` fails with `Operation not supported`.

The NestJS gateway lives in `gateway/` (see `gateway/README.md`): `npm install --no-bin-links` (samba), `npm run build`, `npm start`. It needs the **same** `JWT_SECRET` as the crypto service plus a shared `SERVICE_TOKEN`. The Nuxt 3 frontend lives in `frontend/` (see `frontend/README.md`): dev server on port 3001, talks to the gateway via `NUXT_PUBLIC_API_BASE`.

Tests: `cd services/crypto && pytest` (needs `requirements-dev.txt`; SQLite-backed via `tests/conftest.py`, no PostgreSQL required). Full stack: `cd infra && cp example.env .env` (edit secrets) `&& docker compose up --build` — postgres + crypto + gateway (:3000) + frontend (:3001) + Mailpit (dev mail UI at 127.0.0.1:8025), with the `backend` network internal (only gateway/frontend exposed). The crypto container entrypoint runs `python -m src.db` (tables + RLS) with retries before serving.

CI (`.github/workflows/ci.yml`): ruff, pytest, Bandit, pip-audit + npm audit (blocking at high+), gateway/frontend builds, and Trivy scan of the crypto image (blocking on fixable HIGH/CRITICAL) — all must stay clean. Vulnerability management log lives in `security/VULNERABILIDADES.md` (found/fixed findings + accepted risks); update it when a scanner finds something or a risk decision is made.

## Architecture

### Current state: full stack (`services/crypto/` + `gateway/` + `frontend/` + `infra/`), post-Sprint 9

Sprint 9 (deployment + pentest + closing docs) is mostly manual VM work. Automatable pieces are done: `infra/deploy/` (lab topology, `gen-secrets.sh`, `smoke.sh` — both validated against the running stack), `security/pentest/` (`PLAN.md`, `app-tests.sh` verifying 9 security controls end-to-end — 9/9 pass, `recon.sh`, `HALLAZGOS.md`), and `docs/cierre/` (statistical-analysis, IEEE article, and demo/defense templates). The remaining work (nmap/ZAP/sqlmap from Kali, performance measurements, writing the article/video) happens in the lab VMs.

Layered structure, wired together in `main.py` (includes four APIRouters):

- `src/routes/` — FastAPI routers (`/auth`, `/users`, `/cert`, `/document`, `/verify`, `/hash`, `/crypt`, `/audit`). DB session comes from `Depends(get_db)`; services are instantiated per-request via small `build_*` helpers (no DI container). Errors follow FastAPI's `{"detail": ...}` shape. `/verify/{document_id}` is the **public verification portal** (no auth), alongside `/cert/ca` and `/cert/crl`.
- `src/schemas/` — Pydantic request/response models per domain.
- `src/services/` — business/crypto logic, one class per concern: `AuthService` (login + refresh rotation + logout), `JwtService` (access/refresh tokens with `jti`/`type` claims), `PasswordService` (bcrypt), `UserService` (full CRUD), `CaService` (simulated Root CA: generated once, private key encrypted on disk with `CA_KEY_PASSWORD`), `CertificateService` (X.509 **CA-signed** issuance, chain/validity checks), `SignatureService` (RSA-3072 PSS; `sign_digest`/`verify_digest` over prehashed SHA-256), `HashService` (SHA-256/512, wired at `/hash`), `CryptService` (hybrid AES-256-GCM + RSA-OAEP envelopes per ADR-005, wired at `/crypt` — encrypt *to* a certificate holder, decrypt with their private key), `FileService` (path-traversal-safe), `DocumentService` (signs/verifies the document's SHA-256 digest; sign is in-memory and only persisted after the key/cert match check), `StampService` (FIRMAEC-style visual seal: QR to the public verify URL + signer name, drawn as a vector overlay via pypdf + reportlab; `STAMP_ASPECT_RATIO = 0.32` must match `PdfStampPlacer.vue`), `PasswordResetService` (single-use, 15-min, SHA-256-hashed reset tokens; anti-enumeration) + `MailService` (SMTP when `SMTP_HOST` is set — Mailpit in the Docker stack, UI at `localhost:8025`; real relay in production via `SMTP_USER`/`SMTP_STARTTLS`; without `SMTP_HOST` it falls back to writing files to `OUTBOX_DIR`, the mode tests use; message bodies never hit app logs; text+HTML templates in `mail_templates.py`).
- `src/repositories/` — SQLAlchemy data access (`UserRepository`, `TokenRepository` for the JWT denylist, `CertificateRepository` for cert metadata + CRL, `DocumentRepository`, `PasswordResetRepository`).
- `src/models/` — SQLAlchemy models: `User` (with `role` and nullable unique `email`), `Certificate`, `Document`, `AuditLog`, `Revocation`, `RevokedToken`, `PasswordResetToken`.
- `src/db/` — engine/session/`get_db` (`conn.py`), declarative base, and `python -m src.db` entrypoint: creates tables, applies idempotent column migrations (`MIGRATIONS` in `__main__.py` — create_all never alters existing tables) **and** applies RLS policies (`rls_policies.py`, PostgreSQL only).
- `src/security/` — `dependencies.py` (`get_current_user`: verifies JWT, rejects denylisted `jti`s, sets the RLS context), `permissions.py` (**single source of truth** RBAC matrix, `accion:recurso:alcance` with `own`/`any`; helpers `require()` and `require_owner_or()`), `rls.py` (`set_rls_context` via `set_config(..., true)` per transaction; no-op outside PostgreSQL; role `service` is used for controlled public reads in `/verify` and `/cert/crl`).
- `src/config/dotenv.py` — `Env` class; required env vars fail at import time; `JWT_SECRET` shorter than 32 chars is rejected.

Gateway (Sprint 6, ADR-001/007): transparent reverse proxy (`gateway/src/proxy/proxy.controller.ts`, no body parser — multipart/binary pass through). Edge JWT verification with a public-path allowlist mirroring the crypto service (`gateway/src/auth/`), CORS, edge rate limiting on `/auth`, unified 502 when upstream is down. Zero Trust service-to-service (RS-14): the gateway sends `X-Service-Token`; when `SERVICE_TOKEN` is set in the crypto service's env, its middleware rejects any request without it (constant-time compare) — leave it unset for direct-to-crypto development.

Frontend (Sprint 7): pages `/login`, `/certificados`, `/documentos`, `/verificar/[id]` (public), `/cifrado`, `/auditoria`, plus public password recovery `/recuperar` (request link) and `/restablecer` (consume `?token=` from the simulated email). Design tokens live in `frontend/assets/css/main.css` (current CSS still follows `docs/UI_DESIGN.md` v2 §12; the new target system is `docs/UI_DESIGN_SYSTEM.md` v3 "Tinta y Sello", migration table in its §15) (light default, dark via `[data-theme='dark']`); status badges always combine color + icon + text (`StatusBadge.vue`); icons are inline Lucide paths (`AppIcon.vue`, no icon dependency). `useApi.ts` holds the token pair in localStorage and auto-retries once after a 401 via refresh. Auth-gated pages use `definePageMeta({ middleware: 'auth' })` (client-side check).

Security (post-Sprint 5): roles are `firmante`/`admin` carried as a JWT claim (re-read from DB on refresh; role changes require re-login). Admins get `:any` scopes (read/revoke/delete on others' resources) but **cannot sign** others' documents. First admin is bootstrapped manually in the DB (`UPDATE users SET role='admin' ...`). `AuditService` writes structured events (action/resource/outcome/ip) to `audit_logs` — auditing failures never break the request. `main.py` adds security headers to every response and in-memory rate limiting on `/auth/*` (20 req/min per IP → 429).

Certificate lifecycle: issuance stores the PEM on disk **and** metadata in the DB (owned by the JWT user); revocation creates a `Revocation` row (public CRL at `GET /cert/crl`) and keeps the PEM; `GET /cert/{serial}` computes `status` (`valid|expired|revoked|invalid`) from chain verification + validity window + CRL. `GET /cert/ca` (public) serves the trust anchor.

Document lifecycle: upload stores the file + SHA-256 + owner in the DB (duplicate filenames → 409); signing requires owning both the document and a **non-revoked, unexpired** certificate, and the provided private key must match the certificate (verified server-side before anything touches disk); documents are owner-scoped (403 otherwise). Signing optionally embeds the visual seal (`stamp: {page, x, y, width}` normalized 0..1, screen-style origin top-left): the stored PDF is replaced by the stamped version and the DB hash updated **before** signing, so the signature covers the stamped bytes; without `stamp` the file is untouched. The signing UI (`documentos.vue`) renders the PDF with `pdfjs-dist` in `PdfStampPlacer.vue` (client-only): click places a drag/arrow-key-movable ghost with the same aspect ratio as the real seal plus a size slider with cm readout. Public verification at `GET /verify/{document_id}` checks integrity (hash), signature, and certificate status — `is_valid` only if all three pass; the seal's QR links to `FRONTEND_URL/verificar/{id}`.

Users can only update/delete **their own account** until RBAC lands (Sprint 5). User registration (`POST /users/`) is public and requires a unique `email` (used only for password recovery; accounts predating the field have `email = NULL` and can't use the flow). Password recovery: `POST /auth/forgot-password` (public, always returns the same message; real outcome only in the audit log) emails a link via the simulated outbox; `POST /auth/reset-password` consumes the token — invalid/used/expired all yield the same generic 400. Requesting a new token invalidates previous ones; both endpoints sit under the `/auth/*` rate limit and the gateway public-path allowlist (`gateway/src/auth/public-paths.ts`) mirrors them.

Certificates and documents are stored on the **filesystem** (`storage/certificates/*.pem` named by serial, `storage/documents/`), not in the DB. Signing produces a detached `.sig` file next to the document. Private keys are returned to the client once and never persisted server-side.

Full endpoint reference (request/response shapes) is in `services/crypto/MANUAL.md`.

### Target architecture (docs, incrementally implemented)

The `docs/*.md` files are design documents describing where the project is headed — read them before making structural changes. `docs/Sprints.md` is the sprint plan being executed; work proceeds phase by phase with manual commits by the user at each phase end.

- **`Contexto.md`** — project context: objectives (OE-1..OE-10), scope, FIRMAEC as functional reference, actors, constraints (Python mandatory, PostgreSQL, user private keys never stored server-side).
- **`Arquitectura.md`** — target: Nuxt 3 frontend + NestJS API gateway + Python/FastAPI crypto microservice, PostgreSQL via Supabase local, Docker Compose on Ubuntu Server. Includes ADRs; key planned evolutions: CA-signed certificates replacing self-signed (ADR-004), hybrid AES+RSA-OAEP file encryption (ADR-005), certificate metadata + revocation (CRL) + audit tables in the DB, closing the user CRUD (update/delete missing).
- **`Requisitos.md`** — MoSCoW-prioritized requirements (RF/RNF/RS/RD identifiers).
- **`Seguridad.md`** — layered access-control model: RBAC in the app layer (roles `public`/`firmante`/`admin`, permission convention `accion:recurso:alcance` with `own`/`any` scopes), PostgreSQL RLS via `SET LOCAL app.current_user_id`, and Zero Trust principles.
- **`UI_DESIGN_SYSTEM.md`** — frontend design system v3 ("Tinta y Sello"): security-print visual identity (guilloché, CA seal, ultramarine ink accent), OKLCH tokens, purposeful glassmorphism (3 sanctioned uses only), motion tokens, UX ceremonies for critical flows; semantic state colors remain the top priority. Supersedes `UI_DESIGN.md` (v2, kept as decision record; the current CSS still implements v2).
- **`README.md`** — the course assignment brief (mandatory scope: Python backend, CRUD for users/certificates/documents, crypto topics, DevSecOps pipeline, virtualized lab with Kali/Ubuntu/Metasploitable2).

## Conventions

- Python uses **2-space indentation** throughout — match it.
- Known intentional weakness to fix, not replicate: the example `JWT_SECRET=123465789` is a placeholder; real secrets live only in `.env` (gitignored).
- **Controladores delgados + excepciones de dominio** (acción preventiva SQA, `sqa/CAPA-MNT-01.md`): las rutas orquestan mínimamente y delegan la regla de negocio en la capa de servicios (p. ej. `DocumentSigningService`). Para errores, los servicios lanzan las excepciones de `src/errors.py` (`NotFoundError` 404, `ConflictError` 409, `ValidationError` 400, `ForbiddenError` 403, `AuthError` 401) y los *exception handlers* de `main.py` las traducen a `{"detail": ...}`; **no** repitas bloques `try/except`/`HTTPException` en cada endpoint. Usa las constantes de `src/constants.py` (`CertStatus`, `Role`) en vez de literales de estado/rol.
