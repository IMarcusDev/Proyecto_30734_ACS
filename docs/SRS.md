# Especificación de Requisitos de Software (SRS)

**Proyecto:** Plataforma Web Segura de Firma Digital y Validación Criptográfica (_SelloDigital_)
**Asignatura de origen:** Ingeniería de Seguridad del Software (7mo semestre)
**Uso en Aseguramiento de la Calidad:** artefacto formal consolidado para la auditoría de las fases de _Inicio_ y _Análisis/Diseño_.
**Estándar de referencia:** IEEE Std 830-1998 (_Recommended Practice for Software Requirements Specifications_).
**Código del documento:** SRS-SD-001
**Versión:** 1.0
**Fecha de emisión:** 2026-07-20
**Estado:** Aprobado (línea base de requisitos — el producto está construido y desplegado en local).

> **Nota de consolidación.** Este SRS **unifica y formaliza** el contenido disperso en los
> documentos de diseño originales, que se conservan como registros de decisión y fuentes primarias:
> [Contexto.md](Contexto.md), [Requisitos.md](Requisitos.md), [Seguridad.md](Seguridad.md),
> [Arquitectura.md](Arquitectura.md), [Sprints.md](Sprints.md). Ante cualquier discrepancia,
> **este documento prevalece** como línea base; las fuentes primarias aportan el detalle extendido.

---

## Control documental

### Historial de cambios

| Versión | Fecha      | Autor                | Descripción                                                                                                     |
| ------- | ---------- | -------------------- | --------------------------------------------------------------------------------------------------------------- |
| 1.0     | 2026-07-20 | Equipo de desarrollo | Consolidación IEEE 830 de Contexto, Requisitos, Seguridad y Arquitectura como línea base para la auditoría SQA. |

### Aprobaciones

| Nombre          | Rol                | Firma | Fecha |
| --------------- | ------------------ | ----- | ----- |
| _(por definir)_ | Líder del proyecto |       |       |
| _(por definir)_ | Líder de SQA       |       |       |

---

## 1. Introducción

### 1.1 Propósito

Este documento especifica de forma completa, consistente y verificable los requisitos
funcionales y no funcionales de la **Plataforma Web Segura de Firma Digital y Validación
Criptográfica**. Está dirigido a: el equipo de desarrollo, el equipo de Aseguramiento de la
Calidad (SQA), el grupo auditor externo y el profesorado evaluador. Sirve como **línea base de
requisitos** contra la cual se verifica el producto ya construido y se auditan las fases del ciclo
de vida.

### 1.2 Alcance del producto

El sistema permite a un usuario autenticado **generar claves criptográficas, emitir y gestionar
certificados digitales X.509 firmados por una Autoridad Certificadora (CA) simulada, firmar
documentos PDF, verificar su autenticidad e integridad y cifrar/descifrar archivos** mediante
cifrado híbrido. Incorpora un **portal público de verificación** (sin autenticación) y una capa
transversal de **seguridad y auditoría**. Todo el ciclo de vida aplica prácticas **DevSecOps** y se
despliega en un **laboratorio virtualizado** cliente–servidor–atacante sobre Linux.

El sistema toma como **referente funcional a FIRMAEC** pero es un ejercicio **académico sin validez
legal**. Queda **fuera de alcance**: validez legal real, interoperabilidad con CAs oficiales,
integración con HSM/tokens físicos, perfiles PAdES/XAdES completos, alta disponibilidad productiva
y app móvil nativa. Detalle en [Contexto.md](Contexto.md) §5.

### 1.3 Definiciones, acrónimos y abreviaturas

| Término                | Definición                                                                           |
| ---------------------- | ------------------------------------------------------------------------------------ |
| **PKI**                | Infraestructura de Clave Pública.                                                    |
| **CA**                 | Autoridad Certificadora; entidad que emite y firma certificados.                     |
| **X.509**              | Estándar de certificados digitales.                                                  |
| **CRL**                | Lista/registro de revocación de certificados.                                        |
| **JWT**                | JSON Web Token; sesión sin estado. `access` (corta duración) + `refresh` (rotación). |
| **RBAC**               | Control de acceso basado en roles.                                                   |
| **RLS**                | Row-Level Security; filtrado por fila en PostgreSQL.                                 |
| **RSA-PSS / RSA-OAEP** | Esquemas de firma y de cifrado asimétrico.                                           |
| **AES-256-GCM**        | Cifrado simétrico autenticado.                                                       |
| **SAST / DAST**        | Análisis de seguridad estático / dinámico.                                           |
| **BFF**                | Backend For Frontend (rol del gateway).                                              |
| **SRS**                | Software Requirements Specification (este documento).                                |

### 1.4 Referencias

- IEEE Std 830-1998 — _Recommended Practice for Software Requirements Specifications_.
- OWASP Top 10 (2021) — mapeo en §5.4.
- NIST SP 800-207 — _Zero Trust Architecture_ (base de §5.4).
- Documentos internos: [Contexto.md](Contexto.md), [Requisitos.md](Requisitos.md),
  [Seguridad.md](Seguridad.md), [Arquitectura.md](Arquitectura.md), [Sprints.md](Sprints.md),
  [../services/crypto/MANUAL.md](../services/crypto/MANUAL.md) (referencia de endpoints),
  [README.md](../README.md) (enunciado de la asignatura).

### 1.5 Visión general del documento

La §2 describe el producto, sus funciones, usuarios y restricciones. La §3 detalla las interfaces
externas. La §4 especifica los requisitos funcionales por módulo. La §5 recoge los requisitos no
funcionales, de seguridad y DevSecOps. La §6 aporta las matrices de trazabilidad. Los anexos
incluyen el modelo de datos y las decisiones arquitectónicas (ADR).

---

## 2. Descripción general

### 2.1 Perspectiva del producto

Sistema **cliente–servidor** con backend en **microservicios containerizados** y un **API
Gateway/BFF** como único punto de entrada. La motivación de diseño (ver [Arquitectura.md](Arquitectura.md) §1):
aislar el núcleo criptográfico sensible, permitir poliglotismo controlado (Node para orquestación,
Python obligatorio para cripto) y dar a cada servicio su propio pipeline DevSecOps.

Vista de componentes (implementación actual, incremental según ADR-002):

```mermaid
flowchart TB
    subgraph Cliente
        FE["Frontend — Nuxt 3 / Vue 3"]
    end
    subgraph Server["Ubuntu Server (Docker Compose)"]
        GW["API Gateway / BFF — NestJS<br/>JWT de borde, CORS, rate-limit, proxy"]
        CS["Crypto Service — Python / FastAPI<br/>auth, users, cert, document, verify, hash, crypt, audit"]
        PG[("PostgreSQL + RLS")]
        ST["Storage (filesystem):<br/>certificados .pem, documentos, .sig"]
        MAIL["Mailpit / SMTP (recuperación)"]
    end
    FE -->|HTTPS + JWT| GW
    GW -->|X-Service-Token| CS
    CS --> PG
    CS --> ST
    CS --> MAIL
```

### 2.2 Funciones del producto (resumen)

1. **Autenticación y sesión:** registro, login, JWT access/refresh con rotación, logout con denylist, recuperación de contraseña.
2. **Gestión de usuarios (CRUD):** crear, consultar, actualizar, eliminar; gestión de rol (admin).
3. **CA simulada y certificados (CRUD):** Root CA que firma certificados X.509 de usuario; emisión, consulta con estado, revocación con CRL público, descarga del certificado raíz.
4. **Documentos (CRUD) y firma:** subir PDF, firmar (RSA-PSS sobre hash SHA-256, con sello visual opcional), verificar, descargar, eliminar.
5. **Verificación pública:** portal sin autenticación que valida integridad + firma + estado del certificado.
6. **Integridad y cifrado:** hash SHA-256; cifrado híbrido AES-256-GCM + RSA-OAEP.
7. **Auditoría y seguridad transversal:** RBAC, RLS, Zero Trust service-to-service, logging estructurado, headers de seguridad, rate limiting.

### 2.3 Características de los usuarios

| Usuario                   | Perfil                                                                                                      | Autenticado |
| ------------------------- | ----------------------------------------------------------------------------------------------------------- | ----------- |
| **Firmante**              | Usuario estándar; gestiona sus propios recursos, firma y cifra.                                             | Sí          |
| **Administrador**         | Gestiona usuarios, revoca cualquier certificado, consulta toda la auditoría. **No puede firmar por otros.** | Sí          |
| **Verificador público**   | Valida un documento firmado o descarga el certificado raíz, sin cuenta.                                     | No          |
| **Operador de seguridad** | Ejecuta pentest/escaneo desde Kali (rol de proceso, no de la app).                                          | N/A         |

### 2.4 Restricciones

- **R-1.** Backend, BD y APIs cripto sobre **Ubuntu Server**.
- **R-2.** El núcleo criptográfico se implementa en **Python** (obligatorio).
- **R-3.** Base de datos **PostgreSQL**.
- **R-4.** Control de versiones **Git** con flujo de ramas y Conventional Commits.
- **R-5.** Convención de código Python: **indentación de 2 espacios**, linter `ruff`.
- **R-6.** Los secretos no residen en el repositorio (`.env` ignorado); `JWT_SECRET` ≥ 32 caracteres.

### 2.5 Supuestos y dependencias

- **S-1.** Red interna controlada (host-only/NAT) entre VMs del laboratorio.
- **S-2.** Las **claves privadas de usuario nunca se almacenan en el servidor**: se entregan al cliente una única vez en la emisión. La clave de la Root CA sí se resguarda cifrada en disco (simulación de HSM).
- Dependencias externas: librería `cryptography` (pyca), `PyJWT`, `bcrypt`, SQLAlchemy, FastAPI, NestJS, Nuxt 3, Docker/Compose, GitHub Actions.

---

## 3. Interfaces externas

### 3.1 Interfaces de usuario

Frontend Nuxt 3 responsive (escritorio y móvil), tema claro por defecto y oscuro conmutable.
Páginas: `/login`, `/certificados`, `/documentos`, `/verificar/[id]` (pública), `/cifrado`,
`/auditoria`, `/recuperar` y `/restablecer` (públicas). Los estados de certificado/firma se
comunican siempre con **color + icono + texto** (accesibilidad, WCAG AA en elementos críticos).
Sistema de diseño en [UI_DESIGN_SYSTEM.md](UI_DESIGN_SYSTEM.md) (v3 "Tinta y Sello").

### 3.2 Interfaces de software (API)

API REST expuesta por el gateway y servida por el crypto service (FastAPI, OpenAPI automático).
Routers: `/auth`, `/users`, `/cert`, `/document`, `/verify`, `/hash`, `/crypt`, `/audit`.
Errores con la forma `{"detail": ...}`. Rutas públicas: `POST /users/` (registro),
`/auth/forgot-password`, `/auth/reset-password`, `GET /verify/{id}`, `GET /cert/ca`,
`GET /cert/crl`. El contrato completo (request/response) está en
[MANUAL.md](../services/crypto/MANUAL.md).

### 3.3 Interfaces de comunicación

- Cliente ↔ Gateway: **HTTPS/TLS** + `Authorization: Bearer <JWT>`.
- Gateway ↔ Crypto: HTTP interno con **`X-Service-Token`** (Zero Trust, comparación en tiempo constante).
- Crypto ↔ PostgreSQL: SQLAlchemy con rol **sin `BYPASSRLS`**.
- Crypto ↔ SMTP: Mailpit en desarrollo; relay real (STARTTLS) en producción.

---

## 4. Requisitos funcionales

> **Prioridad (MoSCoW):** `M` Must · `S` Should · `C` Could · `W` Won't.
> Todos los requisitos `M` están **implementados y verificados** en el producto actual (ver
> trazabilidad §6 y suite de pruebas en `services/crypto/tests/`).

### 4.1 Autenticación y sesión

| ID    | Requisito                                                                                 | Prio. | Estado |
| ----- | ----------------------------------------------------------------------------------------- | ----- | ------ |
| RF-01 | Registrar usuario (nombre, username, contraseña, email único).                            | M     | ✔      |
| RF-02 | Almacenar contraseñas hasheadas con **bcrypt** (nunca en claro).                          | M     | ✔      |
| RF-03 | Login que valida credenciales y devuelve un par de JWT (access + refresh).                | M     | ✔      |
| RF-04 | JWT con expiración configurable, verificado en cada petición protegida.                   | M     | ✔      |
| RF-05 | Rechazar rutas protegidas sin token válido (401).                                         | M     | ✔      |
| RF-06 | Logout con lista de revocación de tokens (`jti` en denylist).                             | S     | ✔      |
| RF-07 | Refresh token con **rotación** para renovar sesión.                                       | C     | ✔      |
| RF-44 | Recuperación de contraseña con token de un solo uso (15 min, hasheado), anti-enumeración. | S     | ✔      |

### 4.2 Gestión de usuarios (CRUD)

| ID    | Requisito                                                   | Prio. | Estado |
| ----- | ----------------------------------------------------------- | ----- | ------ |
| RF-08 | Crear usuario validando unicidad de username y email.       | M     | ✔      |
| RF-09 | Consultar usuario por ID sin exponer el hash de contraseña. | M     | ✔      |
| RF-10 | Actualizar datos de usuario (nombre, contraseña).           | M     | ✔      |
| RF-11 | Eliminar usuario.                                           | M     | ✔      |
| RF-12 | Listar usuarios (solo administrador).                       | S     | ✔      |
| RF-45 | Cambiar el rol de un usuario (solo administrador).          | S     | ✔      |

### 4.3 Autoridad Certificadora (CA) simulada

| ID    | Requisito                                                                            | Prio. | Estado |
| ----- | ------------------------------------------------------------------------------------ | ----- | ------ |
| RF-13 | Generar la Root CA una sola vez; clave privada cifrada en disco (`CA_KEY_PASSWORD`). | M     | ✔      |
| RF-14 | Firmar los certificados de usuario con la CA (issuer = Root CA), no autofirmar.      | M     | ✔      |
| RF-15 | Validar la cadena de confianza de un certificado contra la Root CA.                  | M     | ✔      |
| RF-16 | Exponer/descargar el certificado raíz público (`GET /cert/ca`).                      | S     | ✔      |

### 4.4 Gestión de certificados (CRUD)

| ID    | Requisito                                                                                                       | Prio. | Estado              |
| ----- | --------------------------------------------------------------------------------------------------------------- | ----- | ------------------- |
| RF-17 | Emitir certificado: generar par RSA-3072, X.509 firmado por la CA, devolver cert + clave privada una única vez. | M     | ✔                   |
| RF-18 | Persistir únicamente el certificado público + metadatos (no la clave privada del usuario).                      | M     | ✔                   |
| RF-19 | Consultar metadatos por serial (subject, vigencia, estado, emisor).                                             | M     | ✔                   |
| RF-20 | Revocar certificado registrándolo en la CRL persistente.                                                        | M     | ✔                   |
| RF-21 | Validar considerando vigencia + cadena + estado de revocación.                                                  | M     | ✔                   |
| RF-22 | Listar certificados del usuario con su estado.                                                                  | S     | ✔                   |
| RF-46 | CRL pública consultable sin autenticación (`GET /cert/crl`).                                                    | S     | ✔                   |
| RF-23 | Renovar/re-emitir certificado próximo a expirar.                                                                | C     | ✖ (no implementado) |

### 4.5 Gestión de documentos (CRUD)

| ID    | Requisito                                                    | Prio. | Estado |
| ----- | ------------------------------------------------------------ | ----- | ------ |
| RF-24 | Subir un documento PDF (validando nombre, duplicados → 409). | M     | ✔      |
| RF-25 | Consultar/descargar un documento y sus metadatos.            | M     | ✔      |
| RF-26 | Eliminar un documento y su firma `.sig` asociada.            | M     | ✔      |
| RF-27 | Sanear el nombre de archivo para prevenir _path traversal_.  | M     | ✔      |

### 4.6 Firma digital

| ID    | Requisito                                                                                                                                | Prio. | Estado |
| ----- | ---------------------------------------------------------------------------------------------------------------------------------------- | ----- | ------ |
| RF-28 | Firmar: SHA-256 del documento + RSA-PSS con la clave privada del usuario.                                                                | M     | ✔      |
| RF-29 | Generar artefacto de firma `.sig`; sin sello, el documento original no se modifica.                                                      | M     | ✔      |
| RF-30 | Verificar firma con la clave pública del certificado (integridad + autenticidad).                                                        | M     | ✔      |
| RF-31 | Detectar alteraciones: si el documento cambia, la firma resulta inválida.                                                                | M     | ✔      |
| RF-34 | Portal público de verificación por ID/enlace, sin autenticación.                                                                         | S     | ✔      |
| RF-47 | Sello visual FIRMAEC-style (QR al portal + nombre del firmante) embebido antes de firmar, de modo que la firma cubre los bytes sellados. | S     | ✔      |
| RF-32 | Firma por lotes.                                                                                                                         | C     | ✖      |
| RF-33 | Sellado de tiempo (TSA simulada, RFC 3161).                                                                                              | C     | ✖      |

### 4.7 Integridad (hash)

| ID    | Requisito                                              | Prio. | Estado |
| ----- | ------------------------------------------------------ | ----- | ------ |
| RF-35 | Calcular el hash SHA-256 (y SHA-512) de un contenido.  | M     | ✔      |
| RF-36 | Comparar hashes para evidenciar integridad/alteración. | M     | ✔      |

### 4.8 Cifrado de archivos

| ID    | Requisito                                                                                                | Prio. | Estado |
| ----- | -------------------------------------------------------------------------------------------------------- | ----- | ------ |
| RF-37 | Cifrar un archivo con AES (simétrico).                                                                   | M     | ✔      |
| RF-38 | Descifrar el archivo con la clave correspondiente.                                                       | M     | ✔      |
| RF-39 | Cifrado híbrido: clave AES-256-GCM protegida con RSA-OAEP (envelope hacia el titular de un certificado). | S     | ✔      |

### 4.9 Logs y auditoría

| ID    | Requisito                                                                             | Prio. | Estado |
| ----- | ------------------------------------------------------------------------------------- | ----- | ------ |
| RF-40 | Registrar accesos (login exitoso/fallido) con timestamp, usuario e IP.                | M     | ✔      |
| RF-41 | Registrar eventos criptográficos (emisión, firma, verificación, revocación, cifrado). | M     | ✔      |
| RF-42 | Registrar errores y validaciones fallidas.                                            | M     | ✔      |
| RF-43 | Consultar la auditoría (según alcance del rol).                                       | S     | ✔      |

---

## 5. Requisitos no funcionales

### 5.1 Seguridad (calidad)

| ID     | Requisito                                                         | Prio. | Estado                    |
| ------ | ----------------------------------------------------------------- | ----- | ------------------------- |
| RNF-01 | Comunicación cliente–servidor sobre HTTPS/TLS.                    | M     | ✔ (lab: cert autofirmado) |
| RNF-02 | Secretos fuera del repositorio (`.env` ignorado).                 | M     | ✔                         |
| RNF-03 | Contraseñas y claves privadas nunca en logs.                      | M     | ✔                         |
| RNF-04 | Validar y sanear todas las entradas (Pydantic / class-validator). | M     | ✔                         |

### 5.2 Rendimiento

| ID     | Requisito                                                   | Prio. | Estado                   |
| ------ | ----------------------------------------------------------- | ----- | ------------------------ |
| RNF-05 | Firma/verificación de un PDF < 5 MB en < 2 s (laboratorio). | S     | Por medir (fase pruebas) |
| RNF-06 | Login < 1 s bajo carga nominal.                             | S     | Por medir                |

### 5.3 Usabilidad, mantenibilidad y portabilidad

| ID     | Requisito                                                                                  | Prio. | Estado                            |
| ------ | ------------------------------------------------------------------------------------------ | ----- | --------------------------------- |
| RNF-07 | Interfaz responsive (escritorio y móvil).                                                  | M     | ✔                                 |
| RNF-08 | Estados de certificado/firma comunicados de forma clara y accesible.                       | M     | ✔                                 |
| RNF-09 | Contraste mínimo WCAG AA en elementos críticos.                                            | S     | ✔                                 |
| RNF-10 | Arquitectura por capas (rutas/servicios/repositorios) con separación de responsabilidades. | M     | ✔                                 |
| RNF-11 | Sistema containerizado y desplegable con un comando (Docker Compose).                      | M     | ✔                                 |
| RNF-12 | Estilo de código consistente y linters configurados (ruff, tsc).                           | S     | ✔                                 |
| RNF-13 | Servicios reiniciables de forma independiente sin pérdida de datos persistidos.            | S     | ✔                                 |
| RNF-14 | Escalado independiente del servicio criptográfico.                                         | C     | Parcial (arquitectura lo permite) |

### 5.4 Requisitos de seguridad (mapeo OWASP y modelo de acceso)

Mapeo OWASP Top 10 (2021) — detalle en [Requisitos.md](Requisitos.md) §4:

| ID    | Requisito                                                                     | OWASP |
| ----- | ----------------------------------------------------------------------------- | ----- |
| RS-01 | Control de acceso por token en toda ruta protegida.                           | A01   |
| RS-02 | Algoritmos vigentes (RSA ≥ 3072, SHA-256, AES-256, bcrypt).                   | A02   |
| RS-03 | ORM / consultas parametrizadas contra inyección.                              | A03   |
| RS-04 | Diseño seguro: mínimo privilegio; clave privada de usuario nunca en servidor. | A04   |
| RS-05 | Configuración segura: secretos fuera del repo, JWT fuerte, CORS restrictivo.  | A05   |
| RS-06 | Escaneo y actualización de dependencias vulnerables.                          | A06   |
| RS-07 | Monitoreo/limitación de intentos de autenticación (rate limiting en `/auth`). | A07   |
| RS-08 | Verificación de integridad de artefactos y firmas.                            | A08   |
| RS-09 | Logging y auditoría de eventos de seguridad.                                  | A09   |
| RS-10 | Validación de paths para prevenir path traversal/SSRF.                        | A10   |

Modelo de acceso en capas (defensa en profundidad) — detalle en [Seguridad.md](Seguridad.md):

| ID    | Requisito                                                                                     | Prio. | Estado                        |
| ----- | --------------------------------------------------------------------------------------------- | ----- | ----------------------------- |
| RS-11 | Todo endpoint valida el permiso RBAC del rol antes de actuar.                                 | M     | ✔                             |
| RS-12 | RLS habilitada y forzada en `certificates`, `documents`, `audit_logs`.                        | M     | ✔ (PostgreSQL)                |
| RS-13 | Conexión a BD con rol sin `BYPASSRLS`; usuario/rol fijados por transacción.                   | M     | ✔                             |
| RS-14 | Llamadas service-to-service autenticadas (`X-Service-Token`); ningún servicio confía por red. | M     | ✔                             |
| RS-15 | Mínimo privilegio en roles de BD, permisos de claves y contenedores.                          | M     | ✔                             |
| RS-16 | mTLS entre servicios internos.                                                                | S/C   | ✖ (documentado como objetivo) |
| RS-17 | Matriz RBAC en una única fuente de verdad (`src/security/permissions.py`).                    | S     | ✔                             |

> **Convención RBAC:** `accion:recurso:alcance`, con alcance `own` (recurso propio) o `any`
> (cualquiera). Matriz completa en [Seguridad.md](Seguridad.md) §3.

### 5.5 Requisitos DevSecOps

| ID    | Requisito                                                             | Prio. | Estado                             |
| ----- | --------------------------------------------------------------------- | ----- | ---------------------------------- |
| RD-01 | Repositorio Git con flujo de ramas y Conventional Commits.            | M     | ✔                                  |
| RD-02 | Pipeline CI (GitHub Actions) en cada push/PR.                         | M     | ✔                                  |
| RD-03 | Pruebas automáticas (unitarias/integración de servicios cripto).      | M     | ✔ (44 pruebas)                     |
| RD-04 | SAST: Bandit (Python).                                                | M     | ✔                                  |
| RD-05 | Escaneo de dependencias: pip-audit + npm audit (bloqueante en high+). | M     | ✔                                  |
| RD-06 | Escaneo de contenedores: Trivy (bloqueante en HIGH/CRITICAL con fix). | S     | ✔                                  |
| RD-07 | Pentest desde Kali (Nmap, ZAP, sqlmap).                               | M     | ✔ (plan + app-tests)               |
| RD-08 | Documento de gestión de vulnerabilidades.                             | M     | ✔ (`security/VULNERABILIDADES.md`) |
| RD-09 | Escaneo de secretos (gitleaks).                                       | S     | ✖ (no integrado en CI)             |

---

## 6. Trazabilidad

### 6.1 Objetivo específico ↔ requisitos

| Objetivo (Contexto §4)                     | Requisitos                                   |
| ------------------------------------------ | -------------------------------------------- |
| OE-1 Autenticación segura                  | RF-01…RF-07, RF-44, RS-01, RS-07             |
| OE-2 CRUD usuarios/certificados/documentos | RF-08…RF-12, RF-45, RF-17…RF-27, RF-24…RF-27 |
| OE-3 CA simulada + validación de cadena    | RF-13…RF-22, RF-46                           |
| OE-4 Firma y verificación                  | RF-28…RF-34, RF-47                           |
| OE-5 Cifrado híbrido                       | RF-37…RF-39                                  |
| OE-6 Integridad SHA-256                    | RF-35, RF-36                                 |
| OE-7 Logs y auditoría                      | RF-40…RF-43, RS-09                           |
| OE-8 Pipeline DevSecOps                    | RD-01…RD-09                                  |
| OE-9 Laboratorio y pentest                 | RD-07, RNF-11                                |
| OE-10 Análisis estadístico y artículo      | Fase de cierre (`docs/cierre/`)              |

### 6.2 Tema criptográfico obligatorio ↔ requisitos

| Tema               | Requisitos                 |
| ------------------ | -------------------------- |
| Hash (SHA-256)     | RF-02, RF-28, RF-35, RF-36 |
| Simétrico (AES)    | RF-37, RF-38, RF-39        |
| Asimétrico (RSA)   | RF-17, RF-28, RF-39        |
| Firma digital      | RF-28…RF-34, RF-47         |
| Certificados X.509 | RF-17…RF-23                |
| CA simulada        | RF-13…RF-16                |

### 6.3 Requisito ↔ verificación (evidencia de prueba)

| Módulo                           | Suite de prueba                       |
| -------------------------------- | ------------------------------------- |
| Autenticación/usuarios           | `tests/test_auth_users.py`            |
| CA y certificados                | `tests/test_ca_certificates.py`       |
| Documentos, firma y verificación | `tests/test_documents_sign_verify.py` |
| Sello visual                     | `tests/test_visual_stamp.py`          |
| Hash y cifrado                   | `tests/test_hash_crypt.py`            |
| RBAC y auditoría                 | `tests/test_rbac_audit.py`            |
| Recuperación de contraseña       | `tests/test_password_reset.py`        |

> **Brecha de cobertura conocida (para la fase de Pruebas / Mantenimiento 2):** el **gateway
> (NestJS)** y el **frontend (Nuxt)** no tienen pruebas automatizadas; no se mide **cobertura**
> (`pytest-cov`); la suite no es **herméticamente aislada** de un `.env` local (ver auditoría de
> código). Estas brechas se gestionan como acciones correctivas.

---

## Anexo A — Modelo de datos

Entidades persistidas en PostgreSQL (los certificados `.pem`, documentos y `.sig` viven en el
filesystem). Detalle y diagrama ER en [Arquitectura.md](Arquitectura.md) §4.

- **User** (`id`, `username` UK, `password_hash`, `name`, `email` nullable UK, `role`, `is_active`, `created_at`).
- **Certificate** (`id`, `serial` UK, `user_id` FK, `common_name`, `organization`, `country`, `status`, `issued_at`, `expires_at`).
- **Revocation** (`id`, `certificate_id` FK, `revoked_at`, `reason`).
- **Document** (`id`, `user_id` FK, `filename`, `sha256`, `certificate_serial` nullable, `signed_at` nullable, `uploaded_at`).
- **AuditLog** (`id`, `user_id` FK nullable, `action`, `resource`, `outcome`, `ip`, `created_at`).
- **RevokedToken** (`jti`, `expires_at`) — denylist de JWT.
- **PasswordResetToken** (`id`, `user_id` FK, `token_hash`, `expires_at`, `used_at`).

## Anexo B — Decisiones arquitectónicas (ADR)

Registro resumido (detalle en [Arquitectura.md](Arquitectura.md) §11):

| ADR     | Decisión                                                                   |
| ------- | -------------------------------------------------------------------------- |
| ADR-001 | Poliglota: Gateway NestJS + núcleo cripto Python/FastAPI.                  |
| ADR-002 | Microservicios evolutivos (empezar Gateway + Crypto, extraer después).     |
| ADR-003 | Identidad: autenticación propia (bcrypt+JWT) + RLS por variable de sesión. |
| ADR-004 | CA que firma los certificados de usuario (reemplaza autofirmado).          |
| ADR-005 | Cifrado híbrido AES-256-GCM + RSA-OAEP para archivos.                      |
| ADR-006 | Control de acceso en capas (RBAC en app + RLS en datos).                   |
| ADR-007 | Zero Trust service-to-service (`X-Service-Token`; mTLS como objetivo).     |

## Anexo C — Criterios de aceptación (ejemplos)

- **HU-1 (Firma):** dado un PDF y una clave privada válida, al firmar se genera un `.sig` y (sin
  sello) el original no cambia; si se altera un byte y se verifica, la firma es **inválida**.
- **HU-2 (Certificado):** al emitir con CN y O, el issuer es la Root CA y la clave privada se
  entrega una única vez; al consultar por serial se ve el estado (vigente/expirado/revocado).
- **HU-3 (Verificación pública):** dado un ID/enlace, el portal muestra validez, emisor y fecha de
  firma sin requerir cuenta.

---

_Fin del SRS — línea base de requisitos v1.0._
