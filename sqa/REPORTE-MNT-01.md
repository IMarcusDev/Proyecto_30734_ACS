# Reporte de Mantenimiento 1 — Verificación de eficacia (CAPA-MNT-01)

**Código:** REP-MNT-001 · **Versión:** 1.0 · **Fecha:** 2026-07-20
**Rama:** `maintenance` (base `main`) · **Origen:** [CAPA-MNT-01.md](CAPA-MNT-01.md) / [AUDITORIA_CODIGO.md](AUDITORIA_CODIGO.md)
**Restricción respetada:** sin cambios en el contrato HTTP público (rutas, códigos, forma `{"detail": ...}`).

---

## 1. Acciones ejecutadas

| No conf.  | Acción realizada                                                                                                                                                                                                   | Archivos                                                                                                                                   |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **NC-05** | JWT/refresh capturan solo excepciones específicas y devuelven un mensaje genérico (`Token inválido o expirado`); el detalle interno queda en auditoría, no en la respuesta.                                        | `security/dependencies.py`, `routes/auth_route.py`                                                                                         |
| **NC-04** | Constantes con nombre `CertStatus` y `Role`; sustituidos los literales de estado/rol en modelos, repositorios, seguridad y rutas. (Los literales SQL de `rls_policies.py` se conservan por legibilidad.)           | `src/constants.py` (nuevo) + 8 usos                                                                                                        |
| **NC-02** | Excepciones de dominio (`src/errors.py`) + _exception handlers_ centrales en `main.py`; eliminados los `try/except`/`HTTPException` repetidos y el mensaje 404 duplicado (helper `get_certificate_record_or_404`). | `src/errors.py` (nuevo), `src/routes/common.py` (nuevo), `main.py`, `routes/{user,certificate,crypt}_route.py`, `services/user_service.py` |
| **NC-03** | Constructor único `build_certificate_service()`; una instancia de servicio por petición; retiradas instanciaciones inline duplicadas.                                                                              | `src/routes/common.py`, `routes/{certificate,crypt,document}_route.py`                                                                     |
| **NC-01** | Extraído `DocumentSigningService` que encapsula la política de firma; la ruta `sign_document` pasó de ~80 a ~20 líneas (adaptador HTTP + auditoría).                                                               | `src/services/document_signing_service.py` (nuevo), `routes/document_route.py`                                                             |

## 2. Evidencia de eficacia (criterios de cierre)

| Verificación                 | Resultado                                                                                    |
| ---------------------------- | -------------------------------------------------------------------------------------------- |
| Suite `pytest` (regresión)   | **44 passed** (línea base preservada, 0 regresiones)                                         |
| Lint `ruff check .`          | **All checks passed**                                                                        |
| SAST `bandit -r src main.py` | **No issues identified**                                                                     |
| Contrato HTTP público        | Sin cambios (mismos códigos 400/401/403/404/409 y mensajes verificados)                      |
| Impacto en tamaño            | Rutas más delgadas: **−89 líneas netas** en archivos existentes + 4 módulos nuevos cohesivos |

Comando de reproducción de la suite (hermeticidad — ver NC-06, pendiente en M2):

```sh
cd services/crypto && SERVICE_TOKEN= pytest
```

## 3. Estado de las No Conformidades

- **Cerradas (eficacia verificada):** NC-01, NC-02, NC-03, NC-04, NC-05.
- **Pendiente:** NC-06 (hermeticidad de la suite) → se aborda en **Mantenimiento 2** junto con las brechas de cobertura (gateway/frontend/`pytest-cov`), sobre `main` una vez integrada esta rama.

## 4. Integración

Abrir PR `maintenance → main`; el equipo revisa y realiza el **merge manual**. Tras el merge, SQA
confirma el cierre y arranca Mantenimiento 2.
