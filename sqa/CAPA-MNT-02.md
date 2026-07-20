# Plan de Acción Correctiva — Mantenimiento 2 (Fase de Pruebas + limpieza)

**Código:** CAPA-MNT-02 (formato **F-SQA-03**)
**Versión:** 1.0 · **Fecha:** 2026-07-20
**Origen:** [AUDITORIA_CODIGO.md](AUDITORIA_CODIGO.md) (NC-06) + brechas de cobertura del [SRS](../docs/SRS.md) §6.3 + directriz de higiene de código.
**Rama:** `pruebas` (base `main`, con Mantenimiento 1 ya integrado).
**Responsable:** equipo de desarrollo · **Verifica:** SQA.

---

## 1. Análisis de causa raíz

Las pruebas se concentraron en el núcleo criptográfico (Python) por *shift-left*; el gateway y el
frontend se incorporaron después **sin herramienta de pruebas**, no se instrumentó **cobertura** y
la suite dependía de la ausencia de un `.env` local (NC-06). Los comentarios de código eran notas
de coordinación del equipo durante los sprints; con el proyecto cerrado, esa información pertenece a
los documentos `.md`, no al código. **Causa raíz:** faltó estandarizar el instrumental de pruebas
multi-servicio y una política de documentación (docs vs. comentarios).

## 2. Acciones definidas

| Ítem | Brecha | Acción |
|---|---|---|
| MNT-06 | NC-06 | `conftest.py` neutraliza `SERVICE_TOKEN` y `SMTP_HOST` antes de importar la app → suite hermética con o sin `.env`. |
| MNT-07 | Cobertura | `pytest-cov` con reporte y **puerta `--cov-fail-under=85`** (KPI SQA > 80%). |
| MNT-08 | Gateway sin pruebas | Vitest + pruebas unitarias de `isPublic` y `JwtGuard`; job de CI que las ejecuta. |
| MNT-09 | Núcleo cripto | Prueba unitaria directa de `SignatureService` (firma/verificación, generación de claves, carga de PEM). |
| HK-01 | Higiene | Eliminar los comentarios de código (notas para el equipo) del servicio cripto y del gateway; la documentación vive en los `.md`. |

## 3. Acción preventiva

Convención de documentación: **la explicación y el "por qué" van en los `.md`** (SRS, ADRs, reportes
SQA), no en comentarios de código; el código se mantiene autoexplicativo. Se conservan únicamente
las directivas funcionales (`# noqa`, `# type:`, shebangs) y los *docstrings* de API.

## 4. Verificación de eficacia (criterios de cierre)

1. `pytest` (sin prefijo `SERVICE_TOKEN=`, con `.env` real presente) en **verde** y cobertura ≥ 85%.
2. `ruff` limpio; `bandit` sin hallazgos.
3. Gateway: `npm run build` + `npm test` en verde; CI ejecuta la suite del gateway.
4. Sin comentarios de código remanentes (salvo pragmas funcionales) en `services/crypto/` y `gateway/src/`.
5. Abrir PR `pruebas → main`; el equipo revisa y realiza el **merge manual**.

## 5. Alcance de la limpieza de comentarios

Cubre el **backend Python** (`services/crypto/src`, `main.py`, `tests/`) y el **gateway**
(`gateway/src`). El frontend (Nuxt/Vue) queda fuera de este ciclo por su naturaleza de plantillas;
puede abordarse en una acción de higiene posterior si se requiere.
