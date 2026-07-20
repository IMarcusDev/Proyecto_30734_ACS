# Checklist de Liberación a Producción

**Código:** F-SQA-05 · **Versión:** 1.0 · **Fecha:** 2026-07-20
**Release:** _(tag/versión a liberar)_ · **Responsable de liberación:** _(nombre)_ · **Aprobación SQA:** _(nombre)_
**Aplica a:** stack completo (frontend Nuxt + gateway NestJS + servicio cripto FastAPI + PostgreSQL) desplegado con Docker Compose en Ubuntu Server (ver [infra/deploy](../infra/deploy)).

> Marca cada ítem `[x]` con evidencia (enlace a run de CI, captura o comando). Un ítem **bloqueante**
> sin cumplir **impide** la liberación. Referencia de proceso: PLA-SQA-003 §5 (F-SQA-05).

---

## 1. Calidad y pruebas (bloqueante)

- [ ] Pipeline CI en **verde** en el commit a liberar (lint, tests, SAST, deps, build, contenedor).
- [ ] `pytest` del servicio cripto **verde** con cobertura **≥ 85%** (actual 96.76%). Evidencia: run de CI.
- [ ] `npm test` (vitest) del gateway **verde** (10 pruebas).
- [ ] `npm run build` de gateway y frontend **sin errores**.
- [ ] **0 No Conformidades mayores** abiertas; NC menores registradas con plan (NC-01…NC-06 cerradas — ver `sqa/REPORTE-MNT-01.md` y `REPORTE-MNT-02.md`).
- [ ] Casos de prueba de los requisitos **Must** ejecutados (trazabilidad [SRS](../docs/SRS.md) §6.3).

## 2. Seguridad (bloqueante)

- [ ] `bandit` (SAST) sin hallazgos; `ruff` limpio.
- [ ] `pip-audit` y `npm audit` (gateway/frontend) sin vulnerabilidades **High/Critical** sin mitigar.
- [ ] `Trivy` sobre la imagen del servicio cripto sin **HIGH/CRITICAL** corregibles.
- [ ] `security/VULNERABILIDADES.md` actualizado (hallazgos, mitigaciones y riesgos aceptados).
- [ ] Pentest de la app ejecutado: `security/pentest/app-tests.sh` **9/9** controles OK.
- [ ] **Secretos fuera del repo**: `.env` no versionado; `JWT_SECRET` ≥ 32 y `SERVICE_TOKEN` compartido generados con `infra/deploy/gen-secrets.sh` (no valores de ejemplo).
- [ ] TLS/HTTPS habilitado en el borde; CORS restringido al origen del frontend.
- [ ] RLS **habilitada y forzada**; la app conecta con rol **sin `BYPASSRLS`**.

## 3. Configuración y datos

- [ ] Variables de entorno de producción revisadas (`infra/.env` a partir de `example.env`): BD, `CA_KEY_PASSWORD`, `FRONTEND_URL`, SMTP real (`SMTP_HOST`/`SMTP_STARTTLS`).
- [ ] Migraciones/estructura aplicadas: el entrypoint ejecuta `python -m src.db` (tablas + RLS) con reintentos.
- [ ] Clave privada de la Root CA resguardada (cifrada en disco, permisos `600`); respaldo seguro realizado.
- [ ] Estrategia de respaldo de PostgreSQL y del almacenamiento (`storage/`) definida y probada.

## 4. Despliegue y verificación

- [ ] Imágenes construidas desde el commit/tag exacto a liberar.
- [ ] Red `backend` interna (solo gateway/frontend expuestos) verificada.
- [ ] `docker compose up --build` levanta todos los servicios sanos (healthchecks).
- [ ] **Smoke test** post-despliegue OK: `infra/deploy/smoke.sh` (flujos críticos end-to-end).
- [ ] Portal público de verificación accesible sin autenticación; `GET /cert/ca` y `/cert/crl` responden.

## 5. Reversibilidad y operación

- [ ] **Plan de rollback probado**: retag/`docker compose` a la versión anterior; procedimiento documentado y con tiempo estimado.
- [ ] Cabeceras de seguridad y **rate limiting** en `/auth` verificados en el entorno desplegado.
- [ ] Logging/auditoría operativo (`audit_logs`), sin secretos ni claves en logs.
- [ ] Documentación de usuario/operación actualizada ([MANUAL.md](../services/crypto/MANUAL.md), `README` de cada servicio, [SRS](../docs/SRS.md)).

## 6. Aprobación final

- [ ] Revisión conjunta del checklist (desarrollo + SQA).
- [ ] Registro de la decisión de liberación (fecha, versión, responsables).

| Rol | Nombre | Firma/registro | Fecha |
|---|---|---|---|
| Responsable de liberación | | | |
| Aprobación SQA | | | |
