# Requisitos del Sistema

**Convención de prioridad (MoSCoW):** `M` = Must (obligatorio), `S` = Should (deseable), `C` = Could (opcional/mejora), `W` = Won't (fuera de esta versión).
**Identificadores:** `RF-xx` funcionales, `RNF-xx` no funcionales, `RS-xx` de seguridad, `RD-xx` DevSecOps.

---

## 1. Roles y actores

| Rol                 | Descripción                                                   | Autenticado |
| ------------------- | ------------------------------------------------------------- | ----------- |
| Firmante            | Gestiona certificados, firma, cifra y verifica sus documentos | Sí          |
| Administrador       | Gestiona usuarios y consulta auditoría                        | Sí          |
| Verificador público | Valida un documento firmado por serial/enlace                 | No          |
| Sistema/CA          | Componente que firma certificados y sella eventos             | N/A         |

> En v1 el rol Administrador puede coincidir con Firmante mediante una bandera `is_admin`. Se separa conceptualmente para la trazabilidad.

---

## 2. Requisitos funcionales

### 2.1 Autenticación y sesión

| ID    | Requisito                                                                                                    | Prioridad |
| ----- | ------------------------------------------------------------------------------------------------------------ | --------- |
| RF-01 | El sistema debe permitir **registrar** un usuario con nombre, username y contraseña.                         | M         |
| RF-02 | Las contraseñas deben almacenarse **hasheadas con bcrypt** (nunca en texto plano).                           | M         |
| RF-03 | El sistema debe permitir **iniciar sesión** validando credenciales y devolver un **JWT** firmado.            | M         |
| RF-04 | El JWT debe tener **expiración** configurable (por defecto 1 h) y ser verificado en cada petición protegida. | M         |
| RF-05 | El sistema debe rechazar peticiones a rutas protegidas sin token válido (401).                               | M         |
| RF-06 | El sistema debe permitir **cerrar sesión** (invalidación en cliente y/o lista de revocación de tokens).      | S         |
| RF-07 | El sistema debería soportar **refresh token** para renovar sesión sin re-login.                              | C         |

### 2.2 Gestión de usuarios (CRUD)

| ID    | Requisito                                                         | Prioridad |
| ----- | ----------------------------------------------------------------- | --------- |
| RF-08 | **Crear** usuario (validando unicidad de username).               | M         |
| RF-09 | **Consultar** usuario por ID (sin exponer el hash de contraseña). | M         |
| RF-10 | **Actualizar** datos de usuario (nombre, contraseña).             | M         |
| RF-11 | **Eliminar** usuario (borrado lógico preferente sobre físico).    | M         |
| RF-12 | Listar usuarios (solo Administrador).                             | S         |

### 2.3 Autoridad Certificadora (CA) simulada

| ID    | Requisito                                                                                                                                     | Prioridad |
| ----- | --------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| RF-13 | El sistema debe **generar una Root CA** (par de claves + certificado autofirmado) una sola vez, y resguardar su clave privada en el servidor. | M         |
| RF-14 | La CA debe **firmar** los certificados de usuario (issuer = Root CA), no autofirmarlos.                                                       | M         |
| RF-15 | El sistema debe **validar la cadena de confianza** de un certificado contra la Root CA.                                                       | M         |
| RF-16 | El sistema debe exponer/descargar el **certificado raíz** público para permitir verificación externa.                                         | S         |

### 2.4 Gestión de certificados (CRUD)

| ID    | Requisito                                                                                                                              | Prioridad |
| ----- | -------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| RF-17 | **Emitir** certificado: generar par RSA, crear X.509 con CN/O/C, firmarlo con la CA y devolver certificado + clave privada al cliente. | M         |
| RF-18 | El servidor debe **persistir únicamente el certificado público** (no la clave privada del usuario).                                    | M         |
| RF-19 | **Consultar** metadatos de un certificado por serial (subject, vigencia, estado, emisor).                                              | M         |
| RF-20 | **Revocar** un certificado, registrando su serial en una **lista/registro de revocación (CRL)** persistente.                           | M         |
| RF-21 | La validación debe considerar: vigencia (fechas), cadena de confianza y **estado de revocación**.                                      | M         |
| RF-22 | Consultar el listado de certificados de un usuario con su estado (vigente/expirado/revocado).                                          | S         |
| RF-23 | Renovar/re-emitir un certificado próximo a expirar.                                                                                    | C         |

### 2.5 Gestión de documentos (CRUD)

| ID    | Requisito                                                      | Prioridad |
| ----- | -------------------------------------------------------------- | --------- |
| RF-24 | **Subir** un documento PDF (validando tipo y tamaño).          | M         |
| RF-25 | **Consultar/descargar** un documento y sus metadatos.          | M         |
| RF-26 | **Eliminar** un documento (y su firma asociada).               | M         |
| RF-27 | Sanitizar el nombre de archivo para prevenir _path traversal_. | M         |

### 2.6 Firma digital

| ID    | Requisito                                                                                                  | Prioridad |
| ----- | ---------------------------------------------------------------------------------------------------------- | --------- |
| RF-28 | **Firmar** un documento: calcular hash SHA-256 y firmarlo con RSA-PSS usando la clave privada del usuario. | M         |
| RF-29 | Generar un artefacto de firma (`.sig`) sin modificar el documento original.                                | M         |
| RF-30 | **Verificar** una firma con la clave pública del certificado, confirmando integridad y autenticidad.       | M         |
| RF-31 | La verificación debe **detectar alteraciones**: si el documento cambia, la firma resulta inválida.         | M         |
| RF-32 | **Firma por lotes**: firmar varios documentos en una sola operación.                                       | C         |
| RF-33 | **Sellado de tiempo** (TSA simulada, RFC 3161 básico) adjunto a la firma.                                  | C         |
| RF-34 | **Portal de verificación público**: validar un documento firmado por serial/enlace sin autenticación.      | S         |

### 2.7 Integridad (hash)

| ID    | Requisito                                                                              | Prioridad |
| ----- | -------------------------------------------------------------------------------------- | --------- |
| RF-35 | Calcular el hash **SHA-256** de un archivo y devolverlo al usuario.                    | M         |
| RF-36 | Comparar el hash de dos versiones de un archivo para evidenciar integridad/alteración. | M         |

### 2.8 Cifrado de archivos

| ID    | Requisito                                                                                                         | Prioridad |
| ----- | ----------------------------------------------------------------------------------------------------------------- | --------- |
| RF-37 | **Cifrar** un archivo con **AES** (cifrado simétrico).                                                            | M         |
| RF-38 | **Descifrar** el archivo con la clave correspondiente.                                                            | M         |
| RF-39 | Implementar **cifrado híbrido**: la clave AES se protege con **RSA-OAEP** (cubre "intercambio seguro de claves"). | S         |

### 2.9 Logs y auditoría

| ID    | Requisito                                                                                 | Prioridad |
| ----- | ----------------------------------------------------------------------------------------- | --------- |
| RF-40 | Registrar **accesos** (login exitoso/fallido) con timestamp y usuario.                    | M         |
| RF-41 | Registrar **eventos criptográficos** (emisión, firma, verificación, revocación, cifrado). | M         |
| RF-42 | Registrar **errores** y validaciones fallidas.                                            | M         |
| RF-43 | Permitir consultar la auditoría (Administrador).                                          | S         |

---

## 3. Requisitos no funcionales

### 3.1 Seguridad (ver también sección 4)

| ID     | Requisito                                                                                                                                      | Prioridad |
| ------ | ---------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| RNF-01 | Toda comunicación cliente–servidor debe viajar sobre **HTTPS/TLS**.                                                                            | M         |
| RNF-02 | Los secretos (JWT_SECRET, credenciales de BD, clave de CA) **no deben estar en el repositorio** (uso de `.env` ignorado + gestor de secretos). | M         |
| RNF-03 | Las contraseñas y claves privadas nunca deben registrarse en logs.                                                                             | M         |
| RNF-04 | El sistema debe validar y sanear **todas las entradas** del usuario.                                                                           | M         |

### 3.2 Rendimiento

| ID     | Requisito                                                                                            | Prioridad |
| ------ | ---------------------------------------------------------------------------------------------------- | --------- |
| RNF-05 | La firma/verificación de un documento < 5 MB debe completarse en < 2 s en el entorno de laboratorio. | S         |
| RNF-06 | El login debe responder en < 1 s bajo carga nominal.                                                 | S         |

### 3.3 Usabilidad

| ID     | Requisito                                                                                                                            | Prioridad |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------ | --------- |
| RNF-07 | La interfaz debe ser **responsive** y usable en escritorio y móvil.                                                                  | M         |
| RNF-08 | Los estados de un certificado/firma (válido, expirado, revocado, inválido) deben comunicarse visualmente de forma clara y accesible. | M         |
| RNF-09 | Debe cumplir contraste mínimo **WCAG AA** en elementos críticos.                                                                     | S         |

### 3.4 Mantenibilidad y portabilidad

| ID     | Requisito                                                                                            | Prioridad |
| ------ | ---------------------------------------------------------------------------------------------------- | --------- |
| RNF-10 | Arquitectura por capas/servicios con separación de responsabilidades (rutas/servicios/repositorios). | M         |
| RNF-11 | El sistema debe ser **containerizado** (Docker) y desplegable con un solo comando (Docker Compose).  | M         |
| RNF-12 | Código con estilo consistente y linters configurados.                                                | S         |

### 3.5 Disponibilidad y escalabilidad

| ID     | Requisito                                                                                      | Prioridad |
| ------ | ---------------------------------------------------------------------------------------------- | --------- |
| RNF-13 | Los servicios deben poder reiniciarse de forma independiente sin pérdida de datos persistidos. | S         |
| RNF-14 | La arquitectura debe permitir escalar el servicio criptográfico de forma independiente.        | C         |

---

## 4. Requisitos de seguridad (mapeo OWASP)

| ID    | Requisito                                                                                      | OWASP Top 10                  |
| ----- | ---------------------------------------------------------------------------------------------- | ----------------------------- |
| RS-01 | Control de acceso por token en todas las rutas protegidas.                                     | A01 Broken Access Control     |
| RS-02 | Uso de algoritmos y parámetros criptográficos vigentes (RSA ≥ 3072, SHA-256, AES-256, bcrypt). | A02 Cryptographic Failures    |
| RS-03 | Consultas parametrizadas / ORM para prevenir inyección.                                        | A03 Injection                 |
| RS-04 | Diseño seguro: mínimo privilegio, no exponer claves privadas del usuario en el servidor.       | A04 Insecure Design           |
| RS-05 | Configuración segura: secretos fuera del repo, JWT_SECRET fuerte, CORS restrictivo.            | A05 Security Misconfiguration |
| RS-06 | Escaneo y actualización de dependencias vulnerables.                                           | A06 Vulnerable Components     |
| RS-07 | Bloqueo/monitoreo de intentos de autenticación fallidos.                                       | A07 Auth Failures             |
| RS-08 | Verificación de integridad de artefactos y firmas.                                             | A08 Integrity Failures        |
| RS-09 | Logging y auditoría de eventos de seguridad.                                                   | A09 Logging Failures          |
| RS-10 | Validación de URLs/paths para prevenir SSRF y path traversal.                                  | A10 SSRF                      |

> Los requisitos de **control de acceso (RBAC), RLS y Zero Trust** (RS-11 a RS-17) se detallan en **`Seguridad.md`** §7, junto con la matriz de permisos y las políticas de base de datos.

---

## 5. Requisitos DevSecOps

| ID    | Requisito                                                                           | Prioridad |
| ----- | ----------------------------------------------------------------------------------- | --------- |
| RD-01 | Repositorio Git con flujo de ramas y commits significativos.                        | M         |
| RD-02 | Pipeline de **CI** (GitHub Actions) que se ejecute en cada push/PR.                 | M         |
| RD-03 | **Pruebas automáticas** (unitarias mínimas para servicios cripto).                  | M         |
| RD-04 | **SAST**: Bandit (Python), ESLint + reglas de seguridad (JS/TS).                    | M         |
| RD-05 | **Escaneo de dependencias**: pip-audit/Safety, `npm audit`, OWASP Dependency-Check. | M         |
| RD-06 | **Escaneo de contenedores/IaC**: Trivy.                                             | S         |
| RD-07 | **Pentest** desde Kali: Nmap, OWASP ZAP, sqlmap sobre Ubuntu Server.                | M         |
| RD-08 | Documento de **gestión de vulnerabilidades**: hallazgo, severidad, mitigación.      | M         |
| RD-09 | Escaneo de secretos en el repositorio (gitleaks).                                   | S         |

---

## 6. Trazabilidad criptografía obligatoria → requisitos

| Tema obligatorio              | Requisitos que lo cubren                            |
| ----------------------------- | --------------------------------------------------- |
| Hash (SHA-256)                | RF-02 (contraseñas vía bcrypt), RF-28, RF-35, RF-36 |
| Criptografía simétrica (AES)  | RF-37, RF-38, RF-39                                 |
| Criptografía asimétrica (RSA) | RF-17, RF-28, RF-39                                 |
| Firma digital                 | RF-28 a RF-34                                       |
| Certificados digitales        | RF-17 a RF-23                                       |
| CA simulada                   | RF-13 a RF-16                                       |

---

## 7. Ejemplos de historias de usuario y criterios de aceptación

**HU-1 (Firma):** _Como firmante, quiero firmar un PDF con mi certificado para garantizar su autenticidad._

- Dado un documento subido y una clave privada válida, cuando firmo, entonces se genera un `.sig` y el documento original no se modifica.
- Cuando altero un byte del documento y verifico, entonces la firma se reporta como **inválida**.

**HU-2 (Certificado):** _Como firmante, quiero emitir un certificado firmado por la CA para poder firmar documentos._

- Dado que solicito un certificado con CN y O, cuando se emite, entonces el issuer es la Root CA y recibo mi clave privada una única vez.
- Cuando consulto el certificado por serial, entonces veo su estado (vigente/expirado/revocado).

**HU-3 (Verificación pública):** _Como verificador, quiero validar un documento firmado sin cuenta._

- Dado un serial/enlace, cuando accedo al portal, entonces veo el resultado de validez, el emisor y la fecha de firma.

---

## 8. Matriz de trazabilidad requisito ↔ objetivo (resumen)

| Objetivo | Requisitos                                   |
| -------- | -------------------------------------------- |
| OE-1     | RF-01…RF-07, RS-01, RS-07                    |
| OE-2     | RF-08…RF-12, RF-17…RF-27                     |
| OE-3     | RF-13…RF-23                                  |
| OE-4     | RF-28…RF-36                                  |
| OE-5     | RF-37…RF-39                                  |
| OE-6     | RF-35, RF-36                                 |
| OE-7     | RF-40…RF-43, RS-09                           |
| OE-8     | RD-01…RD-09                                  |
| OE-9     | RD-07, RNF-11                                |
| OE-10    | (análisis estadístico y artículo — fase 7–8) |
