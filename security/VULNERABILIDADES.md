# Registro de Gestión de Vulnerabilidades

**Proceso** (OE-8): toda vulnerabilidad detectada (CI, pentest, revisión) se registra aquí con severidad, estado y mitigación. El pipeline bloquea el merge ante hallazgos de Bandit, pip-audit/npm audit (high+) o Trivy (HIGH/CRITICAL con fix disponible).

Estados: `abierta` · `mitigada` · `aceptada` (riesgo asumido y justificado) · `resuelta`.

## Hallazgos corregidos durante el desarrollo

| ID | Fecha | Origen | Descripción | Severidad | Estado |
|---|---|---|---|---|---|
| V-001 | 2026-07-09 | Bandit (B201) | Flask con `debug=True` fijo en `main.py`: el debugger de Werkzeug permite ejecución de código remoto. | Alta | **resuelta** (Sprint 0: debug por env; luego migración a FastAPI) |
| V-002 | 2026-07-09 | Revisión | `JWT_SECRET` de ejemplo débil (`123465789`) y sin longitud mínima. | Alta | **resuelta** (Sprint 1: mínimo 32 caracteres obligatorio, la app no arranca) |
| V-003 | 2026-07-09 | Revisión | Expiración del JWT cacheada en 1h ignorando `JWT_EXPIRATION_HOURS`; sin logout efectivo ni rotación de refresh. | Media | **resuelta** (Sprint 1: denylist por `jti` en BD + rotación) |
| V-004 | 2026-07-09 | Revisión | Path traversal en `GET/DELETE /document/<path>`: permitía leer archivos fuera del directorio de documentos. | Alta | **resuelta** (Sprint 1: `FileService.join_path` valida contención con `resolve()`) |
| V-005 | 2026-07-09 | Revisión | Revocación de certificados borraba el `.pem` (sin registro; el serial volvía a "no encontrado"). | Media | **resuelta** (Sprint 2: registro CRL en BD, el archivo se conserva) |
| V-006 | 2026-07-09 | Revisión | Registro de usuarios exigía JWT (imposible registrarse) y `POST /users/` no validaba longitud de contraseña. | Media | **resuelta** (Sprint 1: registro público con validación Pydantic, mínimo 8) |
| V-007 | 2026-07-10 | pytest | FK de `audit_logs.user_id` sin `ON DELETE`: eliminar un usuario con eventos auditados fallaba con `IntegrityError` (denegación de servicio del CRUD). | Media | **resuelta** (Sprint 8: `SET NULL` — la auditoría sobrevive anonimizada) |

## Riesgos aceptados (documentados)

| ID | Descripción | Justificación | Revisión |
|---|---|---|---|
| R-001 | Rate limiting en memoria (por proceso): se reinicia con el servicio y no se comparte entre réplicas. | Alcance académico single-instance; en producción se usaría Redis o el rate limiter del proxy. | Sprint 9 (pentest) |
| R-002 | JWT HS256 con secreto compartido entre gateway y crypto (no RS256 con clave pública). | Simplicidad pedagógica; ambos servicios son del mismo dominio de confianza. Migrar a RS256 si se agregan más consumidores. | — |
| R-003 | Primer admin creado manualmente en BD (`UPDATE users SET role='admin'`). | Evita un endpoint de bootstrap explotable; procedimiento documentado en MANUAL.md. | — |
| R-004 | La clave privada del usuario viaja en el body al firmar/descifrar (TLS asumido). | Restricción S-2: el servidor no almacena claves; la alternativa (firma en cliente/WebCrypto) queda como mejora futura. | Sprint 9 |
| R-005 | mTLS entre contenedores no implementado (RS-16, Should/Could). | La segmentación de red Docker (`backend` interna) + `SERVICE_TOKEN` cubren la línea base Must (RS-14). | — |
| R-006 | Bandit B107 (falso positivo) en `mail_service.py`: `smtp_password: str = ''` como parámetro opcional del constructor. | El valor por defecto vacío indica "SMTP sin autenticación" (igual que `smtp_host`/`smtp_user`), no es una credencial hardcodeada; el valor real llega por `.env`/`SMTP_PASSWORD`. Suprimido con `# nosec B107`. | 2026-07-12 |

## Resultados de escaneo (última ejecución local: 2026-07-10)

| Herramienta | Alcance | Resultado |
|---|---|---|
| Bandit | `services/crypto` (sin tests) | 0 hallazgos |
| pip-audit | `requirements.txt` | 0 vulnerabilidades conocidas |
| npm audit (high+) | `gateway/`, `frontend/` | 0 vulnerabilidades |
| pytest | 31 tests | 31 passed |

Los resultados del pentest desde Kali (Sprint 9) se documentarán en `security/pentest/`.
