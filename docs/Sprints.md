# Planificación de Sprints

**Estado:** Aprobado para ejecución — fase de Programación.
**Horizonte:** 8–10 semanas (ver `Contexto.md` R-5).
**Metodología de entrega:** cada sprint termina en uno o más commits atómicos (Conventional Commits, mensajes en español). Los commits los realiza el equipo manualmente al cierre de cada fase.

Trazabilidad: OE-x = objetivos específicos (`Contexto.md` §4), ADR-x = decisiones (`Arquitectura.md` §11), ruta de evolución = `Arquitectura.md` §12.

---

## Sprint 0 — Fundaciones del repositorio (semana 1)

Objetivo: dejar el monorepo listo según `Arquitectura.md` §10 y el control de versiones operativo (R-4).

- [ ] `git init` + `.gitignore` (venv, `.env`, `storage/`, `__pycache__`, `node_modules`).
- [ ] Reestructurar a monorepo: `docs/` (mover los `.md` de diseño), `services/crypto/` (evolución del `backend/` actual), `infra/`, `security/`, `.github/workflows/`.
- [ ] Limpiar `requirements.txt` (solo deps reales: Flask→FastAPI según avance, SQLAlchemy, psycopg2-binary, cryptography, bcrypt, PyJWT, python-dotenv).
- [ ] CI mínimo (shift-left): workflow con lint + Bandit sobre el código Python.

**Commits sugeridos:**
1. `chore: inicializar repositorio y estructura monorepo según Arquitectura §10`
2. `ci: agregar pipeline mínimo con lint y análisis estático (Bandit)`

---

## Sprint 1 — Consolidación del núcleo Python (semanas 1–2)

Objetivo: cerrar deuda del prototipo (ruta de evolución §12) y sentar el modelo de datos completo. OE-1, OE-2 (parcial).

- [ ] Migrar el núcleo cripto de Flask a **FastAPI** (ADR-001, mantener estructura por capas y 2 espacios de indentación).
- [ ] Cerrar CRUD de usuarios: **update** y **delete** (RF 2.2).
- [ ] Endurecer sesión: `JWT_SECRET` fuerte obligatorio, expiración, logout/refresh.
- [ ] Modelos SQLAlchemy nuevos: `Certificate` (metadatos + estado), `Document`, `AuditLog`, `Revocation/CRL`.

**Commits sugeridos:**
1. `refactor: migrar núcleo criptográfico de Flask a FastAPI`
2. `feat(users): completar CRUD con actualización y eliminación`
3. `feat(auth): endurecer JWT con expiración, logout y refresh`
4. `feat(db): agregar modelos de certificados, documentos, auditoría y revocación`

---

## Sprint 2 — PKI: CA simulada (semanas 2–3)

Objetivo: reemplazar autofirmado por emisión firmada por Root CA (ADR-004). OE-3.

- [ ] Generación única de la Root CA (clave resguardada en servidor, simulación de HSM — S-2).
- [ ] Emisión de certificados de usuario firmados por la CA; metadatos persistidos en BD.
- [ ] Revocación vía registro/CRL en BD (reemplaza el borrado de `.pem`).
- [ ] Validación completa: cadena de confianza, vigencia y estado de revocación.

**Commits sugeridos:**
1. `feat(ca): implementar Root CA simulada y emisión de certificados firmados`
2. `feat(cert): persistir metadatos y estado de certificados en base de datos`
3. `feat(cert): agregar revocación con CRL y validación de cadena, vigencia y estado`

---

## Sprint 3 — Documentos, firma y verificación (semanas 3–4)

Objetivo: ciclo completo de firma. OE-4, OE-6 (parcial).

- [ ] CRUD de documentos completo (subir PDF, consultar, descargar, eliminar).
- [ ] Firma RSA-PSS **sobre el hash SHA-256** del documento; verificación con clave pública del certificado; detección de alteraciones.
- [ ] **Portal público de verificación**: endpoint sin autenticación por serial/enlace (mejora vs FIRMAEC, `Contexto.md` §6).

**Commits sugeridos:**
1. `feat(docs): completar CRUD de documentos`
2. `feat(firma): firmar sobre hash SHA-256 y verificar integridad y autenticidad`
3. `feat(verify): agregar portal público de verificación sin autenticación`

---

## Sprint 4 — Integridad y cifrado híbrido (semanas 4–5)

Objetivo: cablear los servicios huérfanos a rutas. OE-5, OE-6.

- [ ] Endpoints de hash SHA-256 (cálculo y comparación) usando `HashService`.
- [ ] Cifrado híbrido AES + RSA-OAEP para archivos (ADR-005); descifrado.

**Commits sugeridos:**
1. `feat(hash): exponer endpoints de integridad SHA-256`
2. `feat(cifrado): implementar cifrado híbrido AES + RSA-OAEP de archivos`

---

## Sprint 5 — Seguridad transversal y auditoría (semana 5)

Objetivo: defensa en profundidad según `Seguridad.md`. OE-7, ADR-003, ADR-006.

- [ ] RBAC con convención `accion:recurso:alcance` (`own`/`any`) y matriz de permisos única.
- [ ] RLS en PostgreSQL con `SET LOCAL app.current_user_id` / `app.current_user_role` por transacción.
- [ ] Auditoría estructurada: accesos, eventos cripto, errores y validaciones (tabla + logs).
- [ ] Endurecimiento HTTP: headers de seguridad, rate limiting básico.

**Commits sugeridos:**
1. `feat(rbac): implementar control de acceso por roles y permisos con alcance own/any`
2. `feat(rls): habilitar Row-Level Security por variable de sesión en PostgreSQL`
3. `feat(audit): agregar módulo de auditoría estructurada de eventos`

---

## Sprint 6 — Gateway NestJS (semanas 5–6)

Objetivo: capa BFF según ADR-001/ADR-002 (incremental: Gateway + Crypto primero). ADR-007.

- [ ] Scaffold NestJS en `gateway/`; proxy autenticado hacia el servicio cripto.
- [ ] Propagación de JWT / token de servicio entre gateway y crypto (Zero Trust).
- [ ] Validación de entrada (DTOs) y manejo de errores unificado.

**Commits sugeridos:**
1. `feat(gateway): crear API gateway NestJS con proxy al servicio criptográfico`
2. `feat(gateway): autenticar llamadas internas servicio a servicio`

---

## Sprint 7 — Frontend Nuxt 3 (semanas 6–7)

Objetivo: interfaz según `UI_DESIGN.md` (minimalismo institucional, light mode, colores semánticos de estado como prioridad).

- [ ] Scaffold Nuxt 3 en `frontend/`; sistema de diseño base.
- [ ] Vistas: login/registro, panel de certificados (estados valid/invalid/expired/revoked), firma y verificación de documentos, cifrado.
- [ ] Portal público de verificación (sin sesión).

**Commits sugeridos:**
1. `feat(front): scaffold Nuxt 3 con sistema de diseño institucional`
2. `feat(front): vistas de autenticación, certificados y firma de documentos`
3. `feat(front): portal público de verificación`

---

## Sprint 8 — DevSecOps completo (semanas 7–8)

Objetivo: pipeline CI con puertas de seguridad. OE-8.

- [ ] pytest con cobertura de servicios cripto y rutas críticas.
- [ ] GitHub Actions: tests + Bandit (SAST) + pip-audit / escaneo de dependencias + escaneo de contenedores.
- [ ] Docker Compose (`infra/`): frontend, gateway, crypto, PostgreSQL/Supabase local.
- [ ] Registro de vulnerabilidades y mitigaciones en `security/`.

**Commits sugeridos:**
1. `test: agregar suite pytest para servicios criptográficos y rutas`
2. `ci: ampliar pipeline con SAST, escaneo de dependencias y contenedores`
3. `build: agregar Docker Compose para despliegue local completo`

---

## Sprint 9 — Laboratorio, pentest y cierre (semanas 8–10)

Objetivo: despliegue y validación ofensiva. OE-9, OE-10.

- [ ] Despliegue en Ubuntu Server (red host-only/NAT con Kali y Metasploitable2).
- [ ] Pentest desde Kali; documentar hallazgos y mitigaciones en `security/`.
- [ ] Análisis estadístico de pruebas, artículo técnico, video demostrativo.

**Commits sugeridos:**
1. `docs(security): documentar despliegue del laboratorio y resultados de pentest`
2. `docs: agregar análisis estadístico y material de defensa final`

---

## Reglas de trabajo

- **Fin de fase:** Claude avisa explícitamente el cierre de cada sprint/checkpoint y propone el mensaje de commit; el equipo commitea manualmente.
- **Formato de commit:** Conventional Commits (`feat`, `fix`, `refactor`, `chore`, `ci`, `test`, `docs`, `build`) con descripción en español, modo imperativo, ≤ 72 caracteres en el título.
- **Los sprints 6–7 (gateway y frontend) pueden solaparse** con 8 si el tiempo aprieta; los Must (M) de `Requisitos.md` viven en los sprints 1–5.
