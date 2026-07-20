# Auditoría de Calidad de Código — Fase de Construcción

**Código:** AUD-COD-001 (usa el formato **F-SQA-02 · Registro de No Conformidades y Hallazgos**)
**Versión:** 1.0 · **Fecha:** 2026-07-20
**Auditor (interno):** equipo SQA · **Auditado:** servicio criptográfico (`services/crypto/`)
**Alcance:** estándares de codificación, principios **SOLID** y **Clean Code**, revisión de la
capa de rutas/servicios/repositorios del backend Python. Frontend y gateway se evalúan en
cobertura de pruebas (Mantenimiento 2), no en este ciclo de refactor.
**Referencia normativa:** PLA-SQA-002 §2.3 (fase de codificación), PLA-SQA-003 §4 (clasificación de
hallazgos y CAPA), ISO/IEC 25010 (mantenibilidad), PEP 8 adaptado (2 espacios, `ruff`).

---

## 1. Metodología

Revisión estática manual asistida, guiada por un checklist (SOLID + Clean Code + seguridad) sobre
los ~3.400 LOC del servicio Python. Se estableció una **línea base de pruebas verde** antes de
formular acciones correctivas: `pytest` → **44 pruebas OK** (ejecutando con `SERVICE_TOKEN`
neutralizado; ver NC-06). Cada hallazgo se clasifica según PLA-SQA-003 §4.1:

- **NC Mayor:** ausencia/falla total de un proceso o vulneración crítica de seguridad.
- **NC Menor:** incumplimiento puntual sin impacto crítico en el resultado.
- **OM (Oportunidad de Mejora):** no incumple una norma pero elevaría calidad/eficiencia.

---

## 2. Dictamen general

**El proyecto exhibe buena calidad de diseño.** Está correctamente estructurado en capas
(`routes` → `services` → `repositories` → `models`), con responsabilidades bien separadas, inyección
de dependencias por constructor en los servicios, una **única fuente de verdad** para la matriz
RBAC (`src/security/permissions.py`) y un estilo consistente (2 espacios, nombres claros, sin código
muerto evidente). No se detectaron No Conformidades **Mayores** de seguridad ni defectos
funcionales. Los hallazgos son **Menores y Oportunidades de Mejora** de mantenibilidad, concentrados
en la **capa de rutas** (controladores con exceso de orquestación y duplicación de manejo de
errores). Son abordables con un refactor de bajo riesgo respaldado por la suite existente.

### Fortalezas verificadas

- Arquitectura por capas con SRP razonable a nivel de servicios (`RNF-10`).
- RBAC centralizado y aplicado explícitamente por endpoint (Zero Trust, `RS-11`/`RS-17`).
- Clave privada de usuario nunca persistida; clave de CA cifrada en disco (`S-2`).
- Verificación clave↔certificado **antes** de escribir a disco al firmar (diseño defensivo).
- Suite de pruebas amplia (44 casos) que cubre los flujos críticos.

---

## 3. Registro de No Conformidades y Oportunidades de Mejora

| ID | Título | Principio | Severidad | Ubicación principal |
|---|---|---|---|---|
| NC-01 | Controlador "gordo": orquestación de firma en la ruta | SRP / Clean Code | Menor | `routes/document_route.py:106-185` |
| NC-02 | Duplicación del mapeo excepción→HTTP y de mensajes 404 | DRY | Menor | `routes/*` (5+ handlers) |
| NC-03 | Construcción de servicios inconsistente y repetida | DIP / DRY (+ efic.) | Menor | `routes/{document,certificate,crypt}_route.py` |
| NC-04 | *Magic strings* para estados, roles y acciones | Clean Code | OM | transversal |
| NC-05 | Fuga de mensajes internos de excepción al cliente | Clean Code / Seguridad | Menor | `security/dependencies.py:25`, `routes/auth_route.py:82` |
| NC-06 | Suite de pruebas no aislada del `.env` local | Testabilidad / SCM | Menor (prio. alta) | `tests/conftest.py`, `config/dotenv.py:5` |

---

### NC-01 · Controlador con exceso de lógica de orquestación (SRP)

**Severidad:** Menor · **Principio:** *Single Responsibility* / *thin controllers*.
**Evidencia:** el handler `sign_document` ([document_route.py:106-185](../services/crypto/src/routes/document_route.py#L106-L185))
concentra ~50 líneas de orquestación de negocio: búsqueda del certificado, verificación de
propiedad, estado de revocación, vigencia, firma en memoria, verificación clave↔certificado,
persistencia y auditoría. La ruta debería **coordinar mínimamente** y delegar la política de firma a
un servicio. En menor grado ocurre en `issue_certificate` y `get_certificate`
([certificate_route.py](../services/crypto/src/routes/certificate_route.py)).
**Impacto:** dificulta la prueba unitaria aislada de la regla de negocio y su reutilización; mezcla
responsabilidades HTTP con reglas criptográficas.
**Acción propuesta (MNT-01):** extraer un `DocumentSigningService.sign(...)` que reciba el
documento, el serial y la clave, y encapsule las validaciones y la firma; la ruta queda como
adaptador HTTP + auditoría.

### NC-02 · Duplicación del manejo de errores y de mensajes (DRY)

**Severidad:** Menor · **Principio:** *Don't Repeat Yourself*.
**Evidencia:** el bloque `except ValueError → 400` / `except FileNotFoundError → 404` se repite en
~6 handlers; el mensaje `"No se encontró el certificado con serial {serial}"` aparece **5 veces**
(certificate_route: L127, L139, L183; document_route: L121; crypt_route: L32, L47).
**Impacto:** cambios de contrato de error deben replicarse en muchos sitios (riesgo de
inconsistencia).
**Acción propuesta (MNT-02):** definir excepciones de dominio (`NotFoundError`, `ValidationError`,
`ConflictError`) y **exception handlers** de FastAPI que las mapeen a la respuesta `{"detail": ...}`,
eliminando los `try/except`/`HTTPException` repetidos de las rutas.

### NC-03 · Construcción de servicios inconsistente y repetida (DIP/DRY)

**Severidad:** Menor (con nota de eficiencia) · **Principio:** *Dependency Inversion* / consistencia.
**Evidencia:** conviven `build_document_service()`, `build_certificate_service()`,
`build_user_service()` con instanciaciones inline (`CertificateService(CaService())`,
`SignatureService()`, `FileService()`, `HashService()`). En `sign_document` se crean **tres** vías de
servicios a la vez. Cada operación con la CA reconstruye `CaService` y **re-lee/re-parsea** el
certificado y la clave de la CA desde disco ([ca_service.py:95-111](../services/crypto/src/services/ca_service.py#L95-L111)).
**Impacto:** wiring disperso y difícil de sustituir en pruebas; lecturas de disco redundantes por
petición (eficiencia menor).
**Acción propuesta (MNT-03):** unificar la creación de servicios en **proveedores `Depends`** (o
helpers `build_*` homogéneos) reutilizables; construir cada servicio una sola vez por petición.

### NC-04 · *Magic strings* para estados, roles y acciones (OM)

**Severidad:** Oportunidad de Mejora · **Principio:** Clean Code (constantes con nombre).
**Evidencia:** literales `'valid' | 'expired' | 'revoked' | 'invalid'`, roles
`'firmante' | 'admin' | 'public' | 'service'` y acciones de auditoría (`'sign:document'`, …)
dispersos como cadenas.
**Impacto:** riesgo de typos silenciosos; refactor frágil.
**Acción propuesta (MNT-04):** introducir `Enum`/constantes (`CertStatus`, `Role`, `AuditAction`)
como fuente única, reutilizando el patrón ya existente en `permissions.py`.

### NC-05 · Fuga de mensajes internos de excepción (Clean Code / Seguridad)

**Severidad:** Menor · **Principio:** manejo de errores + mínima exposición.
**Evidencia:** [dependencies.py:25-26](../services/crypto/src/security/dependencies.py#L25-L26)
captura `Exception` genérica y devuelve `detail=str(e)` al cliente; ídem en `refresh`
([auth_route.py:82-85](../services/crypto/src/routes/auth_route.py#L82-L85)).
**Impacto:** puede revelar detalles internos (tipo de fallo JWT, trazas de librería) y captura
demasiado amplia.
**Acción propuesta (MNT-05):** capturar excepciones específicas de PyJWT y responder con un mensaje
genérico (`'Token inválido'`), registrando el detalle solo en auditoría/log del servidor.

### NC-06 · Suite de pruebas no aislada del entorno local (Testabilidad)

**Severidad:** Menor, **prioridad alta** · **Principio:** pruebas herméticas / SCM.
**Evidencia:** `config/dotenv.py` invoca `load_dotenv()` en import; `tests/conftest.py` fija
variables pero **no neutraliza `SERVICE_TOKEN`**. Con un `.env` real presente (desarrollo), el
middleware Zero Trust rechaza toda petición y **20+ pruebas fallan** con 403; la suite solo pasa en
CI porque allí no existe `.env`. Verificado localmente: sin neutralizar → múltiples fallos;
`SERVICE_TOKEN=` → **44 OK**.
**Impacto:** falsos negativos para quien ejecuta las pruebas en local; erosiona la confianza en la
suite (KPI de calidad).
**Acción propuesta (MNT-06, en Mantenimiento 2):** en `conftest.py` forzar
`os.environ['SERVICE_TOKEN'] = ''` (y demás variables sensibles) antes de importar `main`, para que
la suite sea reproducible con o sin `.env`.

---

## 4. Resumen y decisión

- **NC Mayores:** 0
- **NC Menores:** 5 (NC-01, NC-02, NC-03, NC-05, NC-06)
- **Oportunidades de Mejora:** 1 (NC-04)

**Decisión de calidad:** el producto **cumple** los estándares de la Parte 1/2 del Plan SQA con
observaciones menores. Se abre **CAPA** en dos frentes de mantenimiento sobre ramas dedicadas:

1. **Mantenimiento 1 (rama `maintenance`):** NC-01…NC-05 (refactor de calidad). Plan en
   [CAPA-MNT-01.md](CAPA-MNT-01.md).
2. **Mantenimiento 2 (rama de pruebas, sobre `main` tras el merge de M1):** NC-06 + brechas de
   cobertura (gateway/frontend/cobertura). Plan en `CAPA-MNT-02.md` (se emite al iniciar esa fase).

Criterio de eficacia (verificación de cierre): la suite `pytest` permanece en **verde (≥ 44
pruebas)** tras cada acción, sin regresiones, y `ruff`/Bandit sin nuevos hallazgos.
