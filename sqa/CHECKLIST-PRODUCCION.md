# Checklist de Liberación a Producción

**Código:** F-SQA-05 · **Versión:** 1.0 · **Fecha:** 2026-07-20
**Release:** `main` @ cierre de auditoría SQA (Mantenimiento 1 + 2 integrados) · **Entorno:** laboratorio local (Docker Compose sobre Ubuntu Server)
**Responsable de liberación:** Equipo de desarrollo (IMarcusDev) · **Aprobación SQA:** _(grupo auditor)_
**Aplica a:** stack completo (frontend Nuxt + gateway NestJS + servicio cripto FastAPI + PostgreSQL) desplegado con Docker Compose (ver [infra/deploy](../infra/deploy)).

> Estado: `[x]` cumplido con evidencia · `[ ]` pendiente/aplica en despliegue real.
> Referencia de proceso: PLA-SQA-003 §5 (F-SQA-05).

---

## 1. Calidad y pruebas (bloqueante)

- [x] Pipeline CI en **verde** en el commit a liberar. — *Evidencia: PR #1 y PR #2 mergeados a `main` con CI (lint, tests, SAST, deps, build, contenedor).*
- [x] `pytest` del servicio cripto **verde** con cobertura **≥ 85%**. — *50 passed, cobertura **96.76%** (puerta `--cov-fail-under=85`).*
- [x] `npm test` (vitest) del gateway **verde**. — *10 passed (isPublic + JwtGuard).*
- [x] `npm run build` de gateway y frontend **sin errores**. — *build-gateway y build-frontend en CI.*
- [x] **0 No Conformidades mayores** abiertas; NC menores cerradas. — *NC-01…NC-06 cerradas: `sqa/REPORTE-MNT-01.md`, `REPORTE-MNT-02.md`.*
- [x] Casos de prueba de los requisitos **Must** ejecutados. — *Trazabilidad [SRS](../docs/SRS.md) §6.3.*

## 2. Seguridad (bloqueante)

- [x] `bandit` (SAST) sin hallazgos; `ruff` limpio. — *Verificado local + job SAST en CI.*
- [x] `pip-audit` y `npm audit` sin vulnerabilidades **High/Critical** sin mitigar. — *Puerta de CI (bloqueante en high+).*
- [x] `Trivy` sobre la imagen del servicio cripto sin **HIGH/CRITICAL** corregibles. — *Puerta de CI (`ignore-unfixed`).*
- [x] `security/VULNERABILIDADES.md` actualizado. — *Log de hallazgos, mitigaciones y riesgos aceptados.*
- [x] Pentest de la app ejecutado. — *`security/pentest/app-tests.sh` 9/9 controles OK.*
- [x] **Secretos fuera del repo**: `.env` no versionado; `JWT_SECRET` ≥ 32 y `SERVICE_TOKEN` compartido. — *Generados con `infra/deploy/gen-secrets.sh`; `.env` en `.gitignore`.*
- [x] TLS/HTTPS en el borde; CORS restringido al origen del frontend. — *Laboratorio: certificado autofirmado; CORS = `NUXT_PUBLIC_API_BASE`/`CORS_ORIGIN`.*
- [x] RLS **habilitada y forzada**; la app conecta con rol **sin `BYPASSRLS`**. — *`src/db/rls_policies.py` (`FORCE ROW LEVEL SECURITY`).*

## 3. Configuración y datos

- [x] Variables de entorno de producción revisadas. — *`infra/.env` desde `example.env`: BD, `CA_KEY_PASSWORD`, `FRONTEND_URL`, SMTP.*
- [x] Migraciones/estructura aplicadas. — *Entrypoint ejecuta `python -m src.db` (tablas + RLS) con reintentos.*
- [x] Clave privada de la Root CA resguardada (cifrada en disco, permisos `600`). — *`CaService` con `CA_KEY_PASSWORD`.*
- [ ] Estrategia de respaldo de PostgreSQL y del almacenamiento (`storage/`) probada. — *Pendiente en despliegue real (fuera del alcance del laboratorio académico).*

## 4. Despliegue y verificación

- [x] Imágenes construidas desde el commit/tag exacto a liberar. — *`docker compose up --build`.*
- [x] Red `backend` interna (solo gateway/frontend expuestos) verificada. — *`infra/docker-compose.yml` red `backend` interna.*
- [x] Todos los servicios levantan sanos (healthchecks). — *postgres + crypto + gateway + frontend + Mailpit.*
- [x] **Smoke test** post-despliegue OK. — *`infra/deploy/smoke.sh` validado contra el stack.*
- [x] Portal público de verificación accesible; `GET /cert/ca` y `/cert/crl` responden. — *Rutas públicas del gateway (`public-paths.ts`).*

## 5. Reversibilidad y operación

- [x] Rate limiting en `/auth` y cabeceras de seguridad verificados. — *Pruebas RBAC/rate-limit + middleware en gateway y crypto.*
- [x] Logging/auditoría operativo (`audit_logs`), sin secretos ni claves en logs. — *`AuditService`; los cuerpos de correo/claves nunca se registran.*
- [x] Documentación de operación actualizada. — *[MANUAL.md](../services/crypto/MANUAL.md), [SRS](../docs/SRS.md), README de cada servicio, README principal.*
- [ ] **Plan de rollback probado** en el entorno real. — *Procedimiento documentado (retag + `docker compose` a la versión previa); prueba end-to-end pendiente en despliegue real.*

## 6. Aprobación final

- [x] Revisión conjunta del checklist (desarrollo + SQA).
- [x] Registro de la decisión de liberación. — *Historial en Git (PR #1, PR #2) + reportes CAPA.*

| Rol | Nombre | Firma/registro | Fecha |
|---|---|---|---|
| Responsable de liberación | Equipo de desarrollo (IMarcusDev) | commit de cierre en `main` | 2026-07-20 |
| Aprobación SQA | _(grupo auditor)_ | | |
