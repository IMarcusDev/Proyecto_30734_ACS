# Contexto del Proyecto

**Proyecto:** Plataforma Web Segura de Firma Digital y Validación Criptográfica (nombre en clave: _a definir_, sugerencia: **RúbricaEC** / **SelloDigital**).
**Asignatura:** Ingeniería de Seguridad del Software — 7mo semestre, Ingeniería de Software.
**Modalidad:** Grupo de 2–3 integrantes. Duración 8–10 semanas.

---

## 1. Resumen ejecutivo

Se construirá una plataforma web que permita a un usuario autenticado **generar claves criptográficas, emitir y gestionar certificados digitales, firmar documentos PDF, verificar la autenticidad e integridad de esos documentos y cifrar/descifrar archivos**, apoyándose en una **Autoridad Certificadora (CA) simulada**. Todo el ciclo de vida del software se desarrolla aplicando prácticas **DevSecOps** (control de versiones, CI, análisis estático, escaneo de dependencias, gestión de vulnerabilidades) y se despliega en un **laboratorio virtualizado** que reproduce un escenario cliente–servidor–atacante en Linux.

El sistema toma como **referente funcional a FIRMAEC** (la aplicación oficial de firma electrónica del Ecuador), pero es un ejercicio **académico** que introduce mejoras de experiencia y arquitectura y que **no persigue validez legal**.

---

## 2. Problema y motivación

La firma electrónica es un pilar de la administración pública y privada en Ecuador (trámites SRI, contratación pública, documentos notariales, etc.). La herramienta de referencia, FIRMAEC, es históricamente una aplicación de **escritorio (Java)** que requiere instalación local, presenta fricción de usabilidad y ata al usuario a un dispositivo.

El problema que abordamos —en clave académica— es: **¿cómo diseñar y construir una plataforma de firma y validación criptográfica que sea segura por diseño, accesible desde la web y verificable de extremo a extremo, aplicando criptografía moderna y una cultura DevSecOps?**

La motivación pedagógica es integrar, en un solo producto, competencias de arquitectura de software, criptografía aplicada (hash, simétrica, asimétrica, PKI), seguridad ofensiva/defensiva y automatización.

---

## 3. Objetivo general

> Desarrollar una plataforma web segura utilizando principios de Ingeniería de Software, Criptografía Aplicada y DevSecOps, capaz de generar, firmar, validar y proteger documentos digitales mediante funciones hash, criptografía simétrica y asimétrica, certificados digitales y una Autoridad Certificadora (CA) simulada, implementada en un entorno virtualizado de red controlada en Linux.

_(Tomado del enunciado de la asignatura.)_

## 4. Objetivos específicos

1. **OE-1.** Implementar autenticación segura de usuarios con contraseñas hasheadas y control de sesiones basado en tokens.
2. **OE-2.** Ofrecer operaciones CRUD completas para Usuarios, Certificados y Documentos.
3. **OE-3.** Emitir certificados X.509 firmados por una **CA simulada** y validar su cadena de confianza, vigencia y estado de revocación.
4. **OE-4.** Firmar digitalmente documentos PDF con RSA y verificar autenticidad e integridad, detectando alteraciones.
5. **OE-5.** Cifrar y descifrar archivos combinando criptografía simétrica (AES) y asimétrica (RSA) mediante cifrado híbrido.
6. **OE-6.** Garantizar integridad mediante funciones hash SHA-256.
7. **OE-7.** Registrar logs y auditoría de accesos y eventos criptográficos.
8. **OE-8.** Integrar un pipeline **DevSecOps** con CI, pruebas automáticas y escaneo de seguridad, documentando vulnerabilidades y mitigaciones.
9. **OE-9.** Desplegar y validar el sistema en el laboratorio virtualizado, ejecutando pruebas de seguridad desde Kali Linux.
10. **OE-10.** Producir un análisis estadístico de las pruebas y un artículo técnico.

---

## 5. Alcance

### 5.1 Dentro del alcance (lo que SÍ se construye)

| Módulo                     | Incluye                                                                                         |
| -------------------------- | ----------------------------------------------------------------------------------------------- |
| **Autenticación**          | Registro/login, hash de contraseñas (bcrypt), emisión y verificación de JWT, control de sesión. |
| **Usuarios (CRUD)**        | Crear, consultar, actualizar y eliminar (lógica o física).                                      |
| **CA simulada**            | Root CA generada una vez; firma de certificados de usuario; registro de emisión y revocación.   |
| **Certificados (CRUD)**    | Emitir, consultar (metadatos + estado), revocar; validación de vigencia y cadena.               |
| **Documentos (CRUD)**      | Subir PDF, firmar, verificar, consultar/descargar, eliminar.                                    |
| **Firma digital**          | Firma RSA-PSS sobre el hash del documento; verificación con clave pública del certificado.      |
| **Integridad**             | Cálculo y comparación de hash SHA-256; detección de alteraciones.                               |
| **Cifrado de archivos**    | Cifrado híbrido AES + RSA (empaquetado de clave con RSA-OAEP).                                  |
| **Auditoría**              | Log estructurado de accesos, eventos cripto, errores y validaciones.                            |
| **DevSecOps**              | Git + CI (GitHub Actions), SAST, escaneo de dependencias/contenedores, pentest desde Kali.      |
| **Portal de verificación** | _(Mejora)_ Verificación pública de un documento firmado sin necesidad de autenticarse.          |

### 5.2 Fuera del alcance (lo que NO se construye)

- **Validez legal real** ni interoperabilidad con las CAs oficiales del Ecuador (Banco Central, Security Data, etc.).
- Integración con tokens/HSM físicos reales (se **simula** el resguardo de claves).
- Formatos avanzados de firma embebida legalmente reconocidos (PAdES/XAdES completos) — se puede aproximar como _stretch goal_, no como requisito.
- Alta disponibilidad, balanceo de carga productivo o multi-tenant a escala.
- App móvil nativa (la web debe ser responsive, pero no hay app nativa).

---

## 6. Referente FIRMAEC y mejoras propuestas

| Aspecto                | FIRMAEC (referente)                             | Nuestra plataforma (propuesta)                                      |
| ---------------------- | ----------------------------------------------- | ------------------------------------------------------------------- |
| Plataforma             | App de escritorio (Java), requiere instalación  | 100% web, responsive, sin instalación                               |
| Origen del certificado | Certificados de CAs acreditadas (token/archivo) | CA simulada propia + emisión en línea                               |
| Verificación           | Local, dentro de la app                         | Portal público de verificación por enlace/serial                    |
| Firma por lotes        | Limitada                                        | Firma de múltiples documentos en una operación _(mejora, opcional)_ |
| Sellado de tiempo      | Depende de TSA externa                          | TSA simulada (RFC 3161 básico) _(mejora, opcional)_                 |
| Trazabilidad           | Baja visibilidad para el usuario                | Panel de auditoría y estado de certificados                         |
| Revocación             | Gestionada por la CA emisora                    | Registro/CRL propio con estado consultable                          |

---

## 7. Actores del sistema

- **Usuario firmante:** se autentica, gestiona sus certificados y firma/cifra documentos.
- **Verificador (público):** valida un documento firmado sin cuenta (portal de verificación).
- **Administrador:** gestiona usuarios y supervisa la auditoría _(rol mínimo; puede fusionarse con firmante en v1)_.
- **Operador de seguridad (equipo):** ejecuta pentest y análisis desde Kali.
- **CA simulada (componente):** entidad de confianza que firma los certificados.

---

## 8. Supuestos y restricciones

- **R-1.** El backend, la base de datos y las APIs criptográficas se hospedan en **Ubuntu Server**.
- **R-2.** El framework de backend criptográfico es **Python** (obligatorio por la asignatura).
- **R-3.** La base de datos es **PostgreSQL** (vía Supabase local).
- **R-4.** El control de versiones es **Git** con repositorio en GitHub o GitLab.
- **R-5.** El equipo dispone de ~4–5 h/semana por integrante durante 8–10 semanas.
- **S-1.** Se asume conectividad de red interna controlada entre las VMs (host-only/NAT).
- **S-2.** Las claves privadas de usuario **no se almacenan en el servidor**: se entregan al cliente al emitir el certificado (el servidor guarda solo el certificado público). La clave de la Root CA sí se resguarda en el servidor (simulación de HSM).

---

## 9. Entregables asociados

Código fuente (repositorio Git documentado), plataforma desplegada en el laboratorio virtual, informe técnico, artículo técnico, video demostrativo y defensa final.

---

## 10. Glosario breve

- **PKI:** Infraestructura de Clave Pública.
- **CA:** Autoridad Certificadora; entidad que emite y firma certificados.
- **X.509:** Estándar de certificados digitales.
- **CRL:** Lista de Revocación de Certificados.
- **JWT:** JSON Web Token, usado para sesiones sin estado.
- **SAST/DAST:** Análisis de seguridad estático/dinámico.
- **TSA:** Autoridad de Sellado de Tiempo.
- **PAdES/XAdES:** Perfiles de firma avanzada para PDF/XML.
