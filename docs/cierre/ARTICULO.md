# Artículo Técnico (plantilla IEEE)

**Título propuesto:** *Diseño y evaluación de una plataforma web segura de firma digital con enfoque DevSecOps y una Autoridad Certificadora simulada*

**Autores:** _Nombres_ — Ingeniería de Software, _Universidad_.

---

## Resumen (Abstract)

150–250 palabras: problema (firma electrónica accesible y verificable), enfoque (plataforma web + criptografía aplicada + DevSecOps + laboratorio virtualizado), resultados clave (controles verificados, rendimiento) y aporte (CA simulada + portal público de verificación como mejora sobre FIRMAEC).

**Palabras clave:** firma digital, PKI, X.509, RSA-PSS, cifrado híbrido, RBAC, RLS, Zero Trust, DevSecOps.

## 1. Introducción

Contexto (FIRMAEC, `Contexto.md` §2), problema y objetivo general (`Contexto.md` §3). Contribuciones enumeradas.

## 2. Trabajo relacionado

Firma electrónica en Ecuador; herramientas de escritorio vs. web; PKI y CAs; prácticas DevSecOps.

## 3. Arquitectura del sistema

Resumir `Arquitectura.md`: frontend Nuxt + gateway NestJS + servicio cripto Python/FastAPI + PostgreSQL; diagrama de componentes; decisiones (ADR-001..007). Destacar defensa en profundidad (borde/RBAC/RLS).

## 4. Criptografía aplicada

- Hash SHA-256 para integridad (OE-6).
- Firma RSA-3072 PSS **sobre el hash** del documento (OE-4).
- Certificados X.509 firmados por una **CA simulada** (OE-3, ADR-004); validación de cadena, vigencia y revocación (CRL).
- Cifrado **híbrido** AES-256-GCM + RSA-OAEP (OE-5, ADR-005).

## 5. Seguridad

RBAC (`accion:recurso:alcance`), RLS por variable de sesión, Zero Trust service-to-service, auditoría (`Seguridad.md`). Mapa OWASP (`Requisitos.md` §4).

## 6. Metodología DevSecOps

Pipeline CI (ruff, pytest, Bandit, pip-audit/npm audit, Trivy), contenedores de mínimo privilegio, gestión de vulnerabilidades (`security/`).

## 7. Evaluación

Datos de `ANALISIS_ESTADISTICO.md`: cobertura de tests, resultados del pentest, rendimiento. Tablas y figuras.

## 8. Discusión y limitaciones

Alcance académico (sin validez legal), riesgos aceptados (`security/VULNERABILIDADES.md`), mejoras futuras (mTLS, firma en cliente con WebCrypto, RS256).

## 9. Conclusiones

Cumplimiento de objetivos (OE-1..OE-10) y aporte pedagógico.

## Referencias

RFC 5280 (X.509), RFC 8017 (PKCS#1/RSA), NIST SP 800-207 (Zero Trust), OWASP WSTG/ASVS, documentación de FIRMAEC.
