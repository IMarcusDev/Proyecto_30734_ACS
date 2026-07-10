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
cp example.env .env        # then edit DB credentials, JWT_SECRET, storage dirs
python -m src.db           # create tables (PostgreSQL DB itself must already exist)
FLASK_DEBUG=1 python main.py   # run Flask dev server
```

CI (`.github/workflows/ci.yml`) runs `ruff check services/crypto` and `bandit -r services/crypto` on every push/PR — both must stay clean. There are **no tests yet** (pytest is planned for Sprint 8, see `docs/Sprints.md`). `frontend/`, `gateway/`, `infra/` and `security/` are placeholders being filled sprint by sprint.

## Architecture

### Current state: Flask monolith prototype (`services/crypto/`)

Layered structure, wired together in `main.py` (registers four blueprints):

- `src/routes/` — Flask blueprints (`/auth`, `/users`, `/cert`, `/document`). Routes create a `SessionLocal()` per request and instantiate services directly (no DI container).
- `src/services/` — business/crypto logic, one class per concern: `AuthService`, `JwtService`, `PasswordService` (bcrypt), `UserService`, `CertificateService` (X.509, currently **self-signed**), `SignatureService` (RSA-3072 PSS), `HashService` (SHA-256), `CryptService` (Fernet/AES), `FileService`, `DocumentService`. `HashService` and `CryptService` are **not yet wired to any route**.
- `src/repositories/` — SQLAlchemy data access (`UserRepository`). Only `User` is persisted in the DB.
- `src/models/` — SQLAlchemy models (`User` only so far).
- `src/db/` — engine/session (`conn.py`), declarative base, and `python -m src.db` table-creation entrypoint.
- `src/security/decorators.py` — `@jwt_required` decorator; puts the JWT payload on `g.user`.
- `src/config/dotenv.py` — `Env` class; required env vars fail at import time.

Certificates and documents are stored on the **filesystem** (`storage/certificates/*.pem` named by serial, `storage/documents/`), not in the DB. Signing produces a detached `.sig` file next to the document. Private keys are returned to the client once and never persisted server-side.

Full endpoint reference (request/response shapes) is in `services/crypto/MANUAL.md`.

### Target architecture (docs, incrementally implemented)

The `docs/*.md` files are design documents describing where the project is headed — read them before making structural changes. `docs/Sprints.md` is the sprint plan being executed; work proceeds phase by phase with manual commits by the user at each phase end.

- **`Contexto.md`** — project context: objectives (OE-1..OE-10), scope, FIRMAEC as functional reference, actors, constraints (Python mandatory, PostgreSQL, user private keys never stored server-side).
- **`Arquitectura.md`** — target: Nuxt 3 frontend + NestJS API gateway + Python/FastAPI crypto microservice, PostgreSQL via Supabase local, Docker Compose on Ubuntu Server. Includes ADRs; key planned evolutions: CA-signed certificates replacing self-signed (ADR-004), hybrid AES+RSA-OAEP file encryption (ADR-005), certificate metadata + revocation (CRL) + audit tables in the DB, closing the user CRUD (update/delete missing).
- **`Requisitos.md`** — MoSCoW-prioritized requirements (RF/RNF/RS/RD identifiers).
- **`Seguridad.md`** — layered access-control model: RBAC in the app layer (roles `public`/`firmante`/`admin`, permission convention `accion:recurso:alcance` with `own`/`any` scopes), PostgreSQL RLS via `SET LOCAL app.current_user_id`, and Zero Trust principles.
- **`UI_DESIGN.md`** — frontend design system: institutional/professional minimalism, light mode default, semantic state colors (valid/invalid/expired/revoked) are the top priority.
- **`README.md`** — the course assignment brief (mandatory scope: Python backend, CRUD for users/certificates/documents, crypto topics, DevSecOps pipeline, virtualized lab with Kali/Ubuntu/Metasploitable2).

## Conventions

- Python uses **2-space indentation** throughout — match it.
- Known intentional weakness to fix, not replicate: the example `JWT_SECRET=123465789` is a placeholder; real secrets live only in `.env` (gitignored).
