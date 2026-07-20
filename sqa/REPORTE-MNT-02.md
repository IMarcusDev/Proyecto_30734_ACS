# Reporte de Mantenimiento 2 — Verificación de eficacia (CAPA-MNT-02)

**Código:** REP-MNT-002 · **Versión:** 1.0 · **Fecha:** 2026-07-20
**Rama:** `pruebas` (base `main` con M1) · **Origen:** [CAPA-MNT-02.md](CAPA-MNT-02.md)

---

## 1. Acciones ejecutadas

| Ítem | Acción realizada | Archivos |
|---|---|---|
| **MNT-06** | `conftest.py` fija `SERVICE_TOKEN=''` y `SMTP_HOST=''` antes de importar la app: la suite es hermética con o sin `.env` local. | `tests/conftest.py` |
| **MNT-07** | `pytest-cov` + puerta de cobertura `--cov-fail-under=85` en `pytest.ini`; dependencia añadida. | `pytest.ini`, `requirements-dev.txt` |
| **MNT-08** | Vitest + pruebas de `isPublic` (6) y `JwtGuard` (5); job de CI ejecuta `npm test`. | `gateway/vitest.config.ts`, `gateway/vitest.setup.ts`, `gateway/src/auth/*.spec.ts`, `.github/workflows/ci.yml`, `gateway/package.json` |
| **MNT-09** | Prueba unitaria directa de `SignatureService` (RSA-3072, firma/verificación de digest y bytes, carga/guardado de claves). | `tests/test_signature_service.py` |
| **HK-01** | Eliminados **143** comentarios de código (89 en `src`+`main`, 47 en `tests`, 7 en gateway) conservando pragmas funcionales y docstrings. | `services/crypto/**`, `gateway/src/**` |

## 2. Evidencia de eficacia

| Verificación | Resultado |
|---|---|
| `pytest` **sin** `SERVICE_TOKEN=` (con `.env` real presente) | ✅ **50 passed** (antes fallaban 20+ localmente — NC-06 cerrada) |
| Cobertura de código | ✅ **96.76%** (puerta ≥ 85%; KPI SQA > 80% superado) |
| `ruff check .` (src + tests) | ✅ All checks passed |
| `bandit -r src main.py` | ✅ No issues identified |
| Gateway `npm run build` | ✅ BUILD OK |
| Gateway `npm test` (vitest) | ✅ **10 passed** (2 archivos) |
| Comentarios de código remanentes | ✅ Solo pragmas funcionales (`# noqa`) y colores hex en literales |

Reproducción:

```sh
cd services/crypto && pytest            # 50 OK, cobertura 96.76%
cd gateway && npm ci && npm test        # 10 OK
```

## 3. Estado de las No Conformidades / brechas

- **Cerradas:** NC-06 (hermeticidad), brecha de cobertura (instrumentada + puerta), brecha de
  pruebas del gateway (10 pruebas + CI), higiene de comentarios (HK-01).
- **Resultado:** todas las No Conformidades de la auditoría (NC-01…NC-06) quedan **cerradas**.

## 4. Cierre del ciclo de auditoría

Con M1 (refactor) y M2 (pruebas + higiene) integrados, y el
[checklist de liberación a producción](CHECKLIST-PRODUCCION.md) preparado, el proyecto queda listo
para la fase de Despliegue/Mantenimiento. Abrir PR `pruebas → main` para el **merge manual**.
