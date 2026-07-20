# Product Backlog — Plataforma SelloDigital

**Código:** BKL-SD-001 · **Versión:** 1.0 · **Fecha:** 2026-07-20
**Fuente de requisitos:** [SRS.md](SRS.md) · **Planificación ejecutada:** [Sprints.md](Sprints.md)
**Estado global:** el backlog de producto (Must/Should del MVP) está **completado y desplegado en
local**. Este documento consolida el backlog histórico (trazabilidad) y abre el **backlog de
mantenimiento y calidad (SQA)** que gobierna las acciones correctivas de la auditoría.

Leyenda de estado: ✅ Done · 🔧 En mantenimiento · 📋 Pendiente (Could/Won't) · ⏭️ Diferido.
Estimación en _story points_ (SP), escala Fibonacci relativa.

---

## 1. Backlog de producto (histórico — entregado)

### Épica E1 — Autenticación y sesión (Sprint 1, 5)

| ID    | Historia de usuario                                                                           | Req.                | SP  | Estado |
| ----- | --------------------------------------------------------------------------------------------- | ------------------- | --- | ------ |
| US-01 | Como visitante quiero **registrarme** con username/email únicos para tener una cuenta.        | RF-01, RF-08        | 3   | ✅     |
| US-02 | Como usuario quiero **iniciar sesión** y recibir un JWT para operar de forma autenticada.     | RF-02, RF-03, RF-04 | 3   | ✅     |
| US-03 | Como usuario quiero **cerrar sesión** invalidando mi token (denylist).                        | RF-05, RF-06        | 3   | ✅     |
| US-04 | Como usuario quiero **renovar mi sesión** con refresh token rotado sin re-login.              | RF-07               | 5   | ✅     |
| US-05 | Como usuario quiero **recuperar mi contraseña** por email de forma segura y anti-enumeración. | RF-44               | 5   | ✅     |

### Épica E2 — Gestión de usuarios (Sprint 1, 5)

| ID    | Historia de usuario                                            | Req.         | SP  | Estado |
| ----- | -------------------------------------------------------------- | ------------ | --- | ------ |
| US-06 | Como usuario quiero **consultar y actualizar** mi perfil.      | RF-09, RF-10 | 3   | ✅     |
| US-07 | Como usuario quiero **eliminar** mi cuenta.                    | RF-11        | 2   | ✅     |
| US-08 | Como administrador quiero **listar usuarios y cambiar roles**. | RF-12, RF-45 | 3   | ✅     |

### Épica E3 — PKI: CA simulada y certificados (Sprint 2)

| ID    | Historia de usuario                                                                         | Req.                | SP  | Estado |
| ----- | ------------------------------------------------------------------------------------------- | ------------------- | --- | ------ |
| US-09 | Como sistema quiero una **Root CA** que firme certificados de usuario.                      | RF-13, RF-14        | 8   | ✅     |
| US-10 | Como firmante quiero **emitir un certificado** y recibir mi clave privada una única vez.    | RF-17, RF-18        | 5   | ✅     |
| US-11 | Como firmante quiero **consultar el estado** de mi certificado (vigente/expirado/revocado). | RF-19, RF-21, RF-22 | 5   | ✅     |
| US-12 | Como firmante/admin quiero **revocar** un certificado y publicarlo en la CRL.               | RF-20, RF-46        | 5   | ✅     |
| US-13 | Como verificador quiero **descargar el certificado raíz** para validar externamente.        | RF-16               | 2   | ✅     |

### Épica E4 — Documentos y firma digital (Sprint 3)

| ID    | Historia de usuario                                                             | Req.                | SP  | Estado |
| ----- | ------------------------------------------------------------------------------- | ------------------- | --- | ------ |
| US-14 | Como firmante quiero **subir, descargar y eliminar** PDFs de forma segura.      | RF-24…RF-27         | 5   | ✅     |
| US-15 | Como firmante quiero **firmar** un PDF (RSA-PSS sobre SHA-256).                 | RF-28, RF-29        | 8   | ✅     |
| US-16 | Como firmante quiero un **sello visual** con QR al portal de verificación.      | RF-47               | 8   | ✅     |
| US-17 | Como verificador quiero **verificar públicamente** integridad + firma + estado. | RF-30, RF-31, RF-34 | 5   | ✅     |

### Épica E5 — Integridad y cifrado (Sprint 4)

| ID    | Historia de usuario                                                            | Req.         | SP  | Estado |
| ----- | ------------------------------------------------------------------------------ | ------------ | --- | ------ |
| US-18 | Como usuario quiero **calcular/comparar hashes** SHA-256.                      | RF-35, RF-36 | 3   | ✅     |
| US-19 | Como usuario quiero **cifrar/descifrar** archivos con cifrado híbrido AES+RSA. | RF-37…RF-39  | 8   | ✅     |

### Épica E6 — Seguridad transversal y auditoría (Sprint 5, 6)

| ID    | Historia de usuario                                                           | Req.         | SP  | Estado |
| ----- | ----------------------------------------------------------------------------- | ------------ | --- | ------ |
| US-20 | Como sistema quiero **RBAC** con matriz única `accion:recurso:alcance`.       | RS-11, RS-17 | 5   | ✅     |
| US-21 | Como sistema quiero **RLS** en PostgreSQL como segunda capa.                  | RS-12, RS-13 | 5   | ✅     |
| US-22 | Como auditor quiero un **registro estructurado** de eventos de seguridad.     | RF-40…RF-43  | 5   | ✅     |
| US-23 | Como plataforma quiero **Zero Trust service-to-service** (`X-Service-Token`). | RS-14        | 3   | ✅     |

### Épica E7 — Frontend, gateway y DevSecOps (Sprint 6, 7, 8, 9)

| ID    | Historia de usuario                                                             | Req.          | SP  | Estado |
| ----- | ------------------------------------------------------------------------------- | ------------- | --- | ------ |
| US-24 | Como usuario quiero una **UI responsive y accesible** para todos los flujos.    | RNF-07…RNF-09 | 13  | ✅     |
| US-25 | Como plataforma quiero un **API Gateway** que centralice auth de borde y proxy. | ADR-001/007   | 8   | ✅     |
| US-26 | Como equipo quiero un **pipeline CI DevSecOps** con puertas de seguridad.       | RD-01…RD-08   | 8   | ✅     |
| US-27 | Como equipo quiero **desplegar el stack** con Docker Compose.                   | RNF-11        | 5   | ✅     |

---

## 2. Backlog de mantenimiento y calidad (SQA — auditoría)

Ítems derivados de la auditoría de calidad de código y de las brechas de la fase de Pruebas.
Se ejecutan como **acciones correctivas (CAPA)** en ramas de mantenimiento, sin commits directos a
`main`. Ver `sqa/AUDITORIA_CODIGO.md` (No Conformidades) y los planes CAPA asociados.

### Mantenimiento 1 — Refactor de calidad de código (rama `maintenance`, mergeada a `main`)

| ID     | Ítem                                                                                               | No conf. | Prio. | SP  | Estado |
| ------ | -------------------------------------------------------------------------------------------------- | -------- | ----- | --- | ------ |
| MNT-01 | Extraer la orquestación de firma a un servicio (thin controllers, SRP).                            | NC-01    | Alta  | 5   | ✅     |
| MNT-02 | Centralizar el mapeo de excepciones de dominio → HTTP (DRY).                                       | NC-02    | Alta  | 5   | ✅     |
| MNT-03 | Unificar la construcción de servicios (proveedores/DI coherente; evitar reinstanciar `CaService`). | NC-03    | Media | 3   | ✅     |
| MNT-04 | Constantes/enums para estados, roles y acciones de auditoría (magic strings).                      | NC-04    | Baja  | 3   | ✅     |
| MNT-05 | No filtrar mensajes internos de excepción al cliente en auth/JWT.                                  | NC-05    | Media | 2   | ✅     |

### Mantenimiento 2 — Fase de Pruebas + higiene (rama `pruebas`, sobre `main` con M1)

| ID     | Ítem                                                                                              | Brecha  | Prio. | SP  | Estado |
| ------ | ------------------------------------------------------------------------------------------------- | ------- | ----- | --- | ------ |
| MNT-06 | Aislar la suite del `.env` local (hermeticidad; neutralizar `SERVICE_TOKEN`/`SMTP_HOST`).         | NC-06   | Alta  | 2   | ✅     |
| MNT-07 | Medir **cobertura** (`pytest-cov`) y puerta `--cov-fail-under=85` (KPI SQA > 80%; actual 96.76%). | RD-03   | Alta  | 3   | ✅     |
| MNT-08 | Pruebas unitarias del **gateway** (Vitest: `isPublic`, `JwtGuard`) + job de CI.                   | RD-03   | Alta  | 5   | ✅     |
| MNT-09 | Prueba unitaria directa del núcleo cripto (`SignatureService`).                                   | RD-03   | Media | 3   | ✅     |
| HK-01  | Eliminar comentarios de código (backend + gateway); la documentación vive en los `.md`.           | Higiene | Media | 3   | ✅     |
| MNT-10 | Pruebas de componente del **frontend** (utilidades críticas / `useApi`).                          | RD-03   | Media | 5   | ⏭️     |

### Backlog diferido (Could / Won't de esta versión)

| ID    | Ítem                                   | Req.  | Estado |
| ----- | -------------------------------------- | ----- | ------ |
| BL-01 | Renovación/re-emisión de certificados. | RF-23 | ⏭️     |
| BL-02 | Firma por lotes.                       | RF-32 | ⏭️     |
| BL-03 | Sellado de tiempo (TSA, RFC 3161).     | RF-33 | ⏭️     |
| BL-04 | mTLS entre servicios internos.         | RS-16 | ⏭️     |
| BL-05 | Escaneo de secretos (gitleaks) en CI.  | RD-09 | 📋     |

---

## 3. Definición de Terminado (DoD)

Un ítem se considera **Done** cuando: (1) cumple sus criterios de aceptación; (2) pasa la revisión
por pares (PR aprobado); (3) el pipeline CI está en verde (lint, tests, SAST, escaneo de
dependencias y contenedores); (4) no introduce No Conformidades mayores; (5) la documentación
afectada (SRS/MANUAL) queda actualizada.
