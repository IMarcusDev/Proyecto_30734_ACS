# Arquitectura y Tecnologías

---

## 1. Estilo arquitectónico

Arquitectura **cliente–servidor** con backend orientado a **microservicios containerizados** y un **BFF/API Gateway** como punto único de entrada. Esta elección se justifica por:

- **Separación de responsabilidades:** aislar el núcleo criptográfico (sensible) del resto de la lógica.
- **Poliglotismo controlado:** Node/NestJS para orquestación de API y Python para los algoritmos criptográficos (Python es obligatorio por la asignatura).
- **DevSecOps:** cada servicio tiene su propio pipeline de build, test y escaneo.

> **Aclaración importante sobre las VMs:** los microservicios **no** se reparten entre las máquinas virtuales del laboratorio. Todas las máquinas forman un _escenario de seguridad_, no un clúster de despliegue. **Todo el backend corre containerizado en Ubuntu Server** mediante Docker Compose.

---

## 2. Vista de componentes

```mermaid
flowchart TB
    subgraph Cliente["Ubuntu Desktop (cliente legítimo)"]
        FE["Frontend<br/>Nuxt 3 / Vue 3<br/>SPA/SSR"]
    end

    subgraph Server["Ubuntu Server (host Docker)"]
        GW["API Gateway / BFF<br/>NestJS"]
        subgraph Servicios["Microservicios"]
            AUTH["Auth Service<br/>(JWT, sesiones)"]
            CRYPTO["Crypto Service<br/>Python / FastAPI<br/>(hash, AES, RSA, X.509, CA)"]
            DOCS["Document Service<br/>(upload, firma, verificación)"]
        end
        subgraph Datos["Persistencia (Supabase local)"]
            PG[("PostgreSQL")]
            ST["Storage<br/>(documentos, certificados)"]
        end
        AUDIT["Audit/Logging"]
    end

    subgraph Ataque["Kali Linux"]
        PENTEST["Nmap, ZAP, sqlmap, Burp"]
    end

    subgraph Vuln["Metasploitable2"]
        TARGET["Objetivo vulnerable<br/>(detección/monitoreo)"]
    end

    FE -->|HTTPS/JSON + JWT| GW
    GW --> AUTH
    GW --> CRYPTO
    GW --> DOCS
    DOCS --> CRYPTO
    AUTH --> PG
    DOCS --> PG
    DOCS --> ST
    CRYPTO --> ST
    AUTH --> AUDIT
    CRYPTO --> AUDIT
    DOCS --> AUDIT
    PENTEST -.ataque.-> GW
    PENTEST -.escaneo.-> TARGET
```

---

## 3. Stack tecnológico por capa

| Capa                   | Tecnología                                          | Rol                                                                           |
| ---------------------- | --------------------------------------------------- | ----------------------------------------------------------------------------- |
| Frontend               | **Nuxt 3 (Vue 3)**, TypeScript, Pinia, Tailwind CSS | Interfaz de usuario, SSR/SPA                                                  |
| API Gateway / BFF      | **NestJS** (Node + TypeScript)                      | Autenticación de borde, orquestación, agregación de respuestas, rate limiting |
| Servicio criptográfico | **Python + FastAPI** (async, OpenAPI automático)    | Hash, AES, RSA, X.509, CA, firma/verificación                                 |
| Librería cripto        | **`cryptography`** (pyca), `bcrypt`, `PyJWT`        | Primitivas criptográficas                                                     |
| Base de datos          | **PostgreSQL** vía **Supabase (local)**             | Usuarios, certificados, revocaciones, auditoría                               |
| Almacenamiento         | **Supabase Storage** o filesystem del servidor      | Documentos, firmas, certificados públicos                                     |
| Contenedores           | **Docker + Docker Compose**                         | Empaquetado y despliegue                                                      |
| CI/CD                  | **GitHub Actions**                                  | Build, test, SAST, escaneo                                                    |
| Seguridad ofensiva     | **Kali** (Nmap, ZAP, sqlmap, Burp)                  | Pentest                                                                       |

> **Sobre el prototipo Flask actual:** es una base válida. Recomendación: **migrar incrementalmente a FastAPI** para el servicio criptográfico (mejor tipado, OpenAPI que Nest consume directo, async), reutilizando los _services_ ya escritos (`CertificateService`, `SignatureService`, `HashService`, `CryptService`), que están bien separados y son portables casi tal cual. Si el tiempo aprieta, **Flask también cumple** y no bloquea nada.

---

## 4. Modelo de datos (entidades principales)

```mermaid
erDiagram
    USER ||--o{ CERTIFICATE : posee
    USER ||--o{ DOCUMENT : sube
    CERTIFICATE ||--o{ SIGNATURE : usa
    DOCUMENT ||--o{ SIGNATURE : tiene
    CERTIFICATE ||--o| REVOCATION : puede_estar
    USER ||--o{ AUDIT_LOG : genera

    USER {
        int id PK
        string username UK
        string password_hash
        string name
        bool is_admin
        bool is_active
        datetime created_at
    }
    CERTIFICATE {
        string serial PK
        int user_id FK
        string subject
        string issuer
        datetime valid_from
        datetime valid_until
        string status
        text pem_public
    }
    REVOCATION {
        string serial PK
        int user_id FK
        datetime revoked_at
        string reason
    }
    DOCUMENT {
        int id PK
        int user_id FK
        string filename
        string storage_path
        string sha256
        int size_bytes
        datetime uploaded_at
    }
    SIGNATURE {
        int id PK
        int document_id FK
        string certificate_serial FK
        string sig_path
        datetime signed_at
        datetime timestamp_tsa
    }
    AUDIT_LOG {
        int id PK
        int user_id FK
        string event_type
        string detail
        string ip
        datetime created_at
    }
```

> El prototipo hoy guarda certificados como archivos `.pem` nombrados por serial. Se propone **complementar** con las tablas anteriores para: consultar estado sin abrir archivos, mantener el registro de **revocación (CRL)** y la **auditoría**.

---

## 5. Flujos clave

### 5.1 Emisión de certificado (con CA)

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant GW as Gateway (Nest)
    participant CS as Crypto Service (Python)
    participant DB as PostgreSQL
    FE->>GW: POST /cert (CN, O, C) + JWT
    GW->>CS: emitir certificado
    CS->>CS: generar par RSA de usuario
    CS->>CS: construir X.509 y firmar con clave de la Root CA
    CS->>DB: guardar certificado público + metadatos
    CS-->>GW: certificado + clave privada (una sola vez)
    GW-->>FE: 201 {certificate, private_key, serial}
    Note over FE: La clave privada se descarga y NO se guarda en el servidor
```

### 5.2 Firma y verificación

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant GW as Gateway
    participant DS as Document Service
    participant CS as Crypto Service
    FE->>GW: POST /document/{id}/sign (private_key)
    GW->>DS: firmar documento
    DS->>CS: SHA-256(doc) + firmar RSA-PSS
    CS-->>DS: firma (.sig)
    DS-->>FE: {sig_path, signature}
    FE->>GW: GET /verify/{serial} (verificación pública)
    GW->>CS: verificar firma con clave pública del certificado
    CS-->>FE: {is_valid, issuer, signed_at}
```

---

## 6. Autoridad Certificadora simulada

- **Root CA:** se genera una vez (script de bootstrap). Clave privada resguardada en el servidor con permisos restringidos (simulación de HSM); certificado raíz público disponible para descarga.
- **Emisión:** los certificados de usuario se firman con la clave de la CA (`issuer = Root CA`), reemplazando el autofirmado actual del prototipo.
- **Validación de confianza:** verificar firma del certificado contra la clave pública de la CA + vigencia + no revocado (consulta a `REVOCATION`).

---

## 7. Seguridad transversal

| Aspecto          | Implementación                                                                                                                         |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Transporte       | HTTPS/TLS (certificado autofirmado en laboratorio)                                                                                     |
| AuthN            | JWT verificado en el Gateway y en cada servicio (Zero Trust: sin confianza por red)                                                    |
| AuthZ — **RBAC** | Permiso por rol + comprobación de propiedad en la capa de aplicación (ver `Seguridad.md` §3–§4)                                        |
| AuthZ — **RLS**  | Políticas a nivel de fila en PostgreSQL como segunda capa (ver `Seguridad.md` §5)                                                      |
| **Zero Trust**   | Verificación explícita por petición, mínimo privilegio, micro-segmentación, service-to-service autenticado (ver `Seguridad.md` §6)     |
| Secretos         | `.env` fuera del repo (ya en `.gitignore`), variables inyectadas por Compose; JWT_SECRET fuerte (reemplazar el `123465789` de ejemplo) |
| Entradas         | Validación con Pydantic (Python) y class-validator (Nest); saneo de nombres de archivo                                                 |
| BD               | ORM (SQLAlchemy) + consultas parametrizadas; rol de BD **sin `BYPASSRLS`**                                                             |
| CORS             | Restringido al origen del frontend                                                                                                     |
| Rate limiting    | En el Gateway para login y endpoints sensibles                                                                                         |
| Claves privadas  | De usuario: nunca persistidas en servidor. De CA: resguardadas con permisos mínimos                                                    |

> El detalle completo del modelo de seguridad (matriz RBAC, políticas RLS y controles Zero Trust) está en **`Seguridad.md`**.

---

## 8. Pipeline DevSecOps

```mermaid
flowchart LR
    A[Commit / PR] --> B[CI: GitHub Actions]
    B --> C[Lint + Tests]
    C --> D[SAST: Bandit / ESLint]
    D --> E[Deps: pip-audit / npm audit / Dependency-Check]
    E --> F[Build imágenes Docker]
    F --> G[Trivy: escaneo de imágenes]
    G --> H[Artefactos / Deploy a Ubuntu Server]
    H --> I[DAST/Pentest desde Kali: ZAP, Nmap]
    I --> J[Registro de vulnerabilidades y mitigaciones]
```

Herramientas: **Bandit, ESLint, pip-audit/Safety, npm audit, OWASP Dependency-Check, Trivy, gitleaks, Nmap, OWASP ZAP, sqlmap.**

---

## 9. Despliegue en el laboratorio virtualizado

| VM                  | Rol                   | Software                                                               |
| ------------------- | --------------------- | ---------------------------------------------------------------------- |
| **Ubuntu Server**   | Host de la plataforma | Docker + Compose: Nuxt, Nest, Python, Supabase (Postgres/Storage)      |
| **Ubuntu Desktop**  | Cliente legítimo      | Navegador accediendo a la web; genera tráfico "normal"                 |
| **Kali Linux**      | Atacante / auditor    | Nmap, ZAP, sqlmap, Burp contra Ubuntu Server                           |
| **Metasploitable2** | Objetivo vulnerable   | Prácticas de escaneo, detección y monitoreo (no forma parte de la app) |

Red interna host-only/NAT en VirtualBox/VMware para tráfico controlado entre VMs.

---

## 10. Estructura de repositorio (monorepo propuesto)

```
/
├─ frontend/           # Nuxt 3
├─ gateway/            # NestJS (BFF/API Gateway)
├─ services/
│  └─ crypto/          # Python + FastAPI (núcleo cripto, evolución del prototipo actual)
├─ infra/
│  ├─ docker-compose.yml
│  └─ supabase/        # config local
├─ .github/workflows/  # CI DevSecOps
├─ docs/               # Contexto, Requisitos, Arquitectura, UI_DESIGN
└─ security/           # reportes de escaneo, gestión de vulnerabilidades
```

---

## 11. Registro de decisiones arquitectónicas (ADR)

**ADR-001 — Poliglota Nest + Python.**
_Contexto:_ Python es obligatorio; el equipo prefiere Nest para API.
_Decisión:_ Gateway en NestJS + núcleo cripto en Python/FastAPI.
_Alternativa:_ backend 100% Python (FastAPI) — más simple, menos superficie. _Consecuencia:_ más complejidad operativa a cambio de mostrar arquitectura moderna y cumplir preferencia del equipo.

**ADR-002 — Microservicios evolutivos.**
_Decisión:_ documentar el objetivo en microservicios pero **implementar de forma incremental** (empezar con Gateway + Crypto). _Motivo:_ riesgo de sobre-ingeniería en 8 semanas con equipo pequeño.

**ADR-003 — Identidad: autenticación propia + RLS por variable de sesión.**
_Decisión:_ **autenticación propia** (bcrypt + JWT, como el prototipo) por su **valor pedagógico**. Para conservar **RLS** con JWT propio, la app fija `SET LOCAL app.current_user_id` / `app.current_user_role` por transacción y las políticas usan `current_setting(...)`. _Alternativa:_ Supabase Auth (RLS con `auth.uid()` nativo, menos código, pero abstrae el aprendizaje cripto). Ver `Seguridad.md` §5.2.

**ADR-006 — Control de acceso en capas (RBAC + RLS).**
_Decisión:_ RBAC en la capa de aplicación (permiso por rol + propiedad) **y** RLS en la capa de datos como defensa en profundidad. La matriz de permisos vive en una única fuente de verdad. Ver `Seguridad.md` §3–§5.

**ADR-007 — Zero Trust service-to-service.**
_Decisión:_ ningún servicio confía en otro por estar en la misma red; toda llamada interna se autentica (token de servicio o JWT propagado). mTLS entre contenedores como objetivo Should/Could. Ver `Seguridad.md` §6.2.

**ADR-004 — CA que firma vs. autofirmado.**
_Decisión:_ Root CA que firma los certificados de usuario (reemplaza autofirmado). _Motivo:_ cumple mejor el requisito de "CA simulada que firma certificados".

**ADR-005 — Cifrado híbrido para archivos.**
_Decisión:_ AES para el contenido + RSA-OAEP para envolver la clave AES. _Motivo:_ cubre a la vez "cifrado de archivos" e "intercambio seguro de claves".

---

## 12. Evaluación del prototipo actual y ruta de evolución

| Componente actual                                | Estado                | Acción propuesta                                          |
| ------------------------------------------------ | --------------------- | --------------------------------------------------------- |
| `AuthService` / `JwtService` / `PasswordService` | Sólido                | Portar; endurecer JWT_SECRET; añadir logout/refresh       |
| `UserService` / `UserRepository`                 | Incompleto            | Añadir **update** y **delete** (cerrar CRUD)              |
| `CertificateService`                             | Autofirmado           | Evolucionar a **emisión firmada por CA** + registro en BD |
| `SignatureService`                               | Sólido (RSA-3072 PSS) | Firmar sobre el **hash**; mantener                        |
| `CryptService` (Fernet/AES)                      | No cableado a rutas   | Exponer endpoints de cifrado + **cifrado híbrido**        |
| `HashService`                                    | No cableado           | Exponer endpoints de integridad                           |
| Revocación (borra `.pem`)                        | Débil                 | Reemplazar por **CRL/registro** en BD                     |
| Auditoría                                        | Ausente               | Crear módulo de logging estructurado                      |
| Almacenamiento                                   | Filesystem            | Mantener o migrar a Supabase Storage                      |
