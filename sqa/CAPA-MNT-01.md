# Plan de Acción Correctiva — Mantenimiento 1 (Refactor de calidad)

**Código:** CAPA-MNT-01 (formato **F-SQA-03 · Plan de Acciones Correctivas y Preventivas**)
**Versión:** 1.0 · **Fecha:** 2026-07-20
**Origen:** [AUDITORIA_CODIGO.md](AUDITORIA_CODIGO.md) (NC-01…NC-05)
**Responsable:** equipo de desarrollo · **Verifica:** SQA
**Rama de trabajo:** `maintenance` (base `main`). **Prohibido** commitear directo a `main`; la
integración se hace por merge/PR tras la verificación de eficacia.

---

## 1. Análisis de causa raíz (5 porqués, resumen)

La lógica de negocio y el manejo de errores se ubicaron en la capa de rutas porque el crecimiento
por sprints priorizó entregar funcionalidad end-to-end sobre consolidar la capa de aplicación. No
existió una convención explícita de "controladores delgados" ni un mecanismo central de mapeo de
errores, por lo que cada endpoint replicó el patrón. **Causa raíz:** ausencia de un estándar
documentado de responsabilidades por capa y de manejo de errores de dominio.

## 2. Acciones definidas

| Ítem   | No conf. | Acción correctiva                                                                                                   | Archivos previstos                                                         |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| MNT-01 | NC-01    | Extraer `DocumentSigningService` que encapsule la política de firma; la ruta queda como adaptador HTTP + auditoría. | `services/document_signing_service.py` (nuevo), `routes/document_route.py` |
| MNT-02 | NC-02    | Excepciones de dominio + _exception handlers_ de FastAPI; retirar `try/except`/`HTTPException` repetidos.           | `src/errors.py` (nuevo), `main.py`, `routes/*`                             |
| MNT-03 | NC-03    | Unificar la construcción de servicios en proveedores coherentes; una instancia por petición.                        | `routes/*` (helpers `build_*`)                                             |
| MNT-04 | NC-04    | Enums/constantes para estados, roles y acciones de auditoría.                                                       | `src/constants.py` (nuevo) y usos                                          |
| MNT-05 | NC-05    | Capturar excepciones JWT específicas y responder mensaje genérico; detalle solo en log/auditoría.                   | `security/dependencies.py`, `routes/auth_route.py`                         |

## 3. Acción preventiva

Documentar en `docs` la convención "**controladores delgados + excepciones de dominio**"
para que futuros endpoints no reintroduzcan la duplicación (evita recurrencia — NC-01/NC-02).

## 4. Plan de implementación y verificación de eficacia

1. Crear rama `maintenance` desde `main`.
2. Establecer línea base: `SERVICE_TOKEN= pytest` → 44 OK (registrado en la auditoría).
3. Aplicar MNT-05 → MNT-04 → MNT-02 → MNT-03 → MNT-01 (de menor a mayor riesgo), corriendo la suite
   tras cada paso.
4. **Criterio de eficacia:** suite en verde sin regresiones (≥ 44), `ruff` limpio, Bandit sin
   nuevos hallazgos, y las rutas afectadas reducidas a orquestación mínima.
5. Actualizar `MANUAL.md` si cambia algún contrato (no se espera cambio de API).
6. Abrir PR `maintenance → main`; el equipo revisa y realiza el **merge manual**.
7. SQA verifica el cierre y solo entonces arranca Mantenimiento 2 sobre `main` actualizado.

## 5. Restricción de compatibilidad

El refactor es **de estructura interna**: no debe cambiar el contrato HTTP público (rutas, códigos
de estado, forma `{"detail": ...}`). La suite existente es el contrato de regresión.
