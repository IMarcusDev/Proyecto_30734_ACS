# Guion del Video Demostrativo y Defensa

## Video demostrativo (8–12 min)

| # | Escena | Qué mostrar | Duración |
|---|---|---|---|
| 1 | Introducción | Problema, objetivo, arquitectura (diagrama) | 1 min |
| 2 | Despliegue | `docker compose up` en Ubuntu Server; 4 servicios arriba; `smoke.sh` | 1 min |
| 3 | Registro y login | Alta de usuario, ingreso; mostrar tema claro/oscuro | 1 min |
| 4 | Emisión de certificado | Emitir cert firmado por la CA; **descarga única** de la clave privada; estado "válido" | 1.5 min |
| 5 | Firma de documento | Subir PDF, firmar con el certificado, hash SHA-256 | 1.5 min |
| 6 | Portal público de verificación | Verificar por enlace **sin sesión**; veredicto válido; **alterar el PDF** → inválido | 2 min |
| 7 | Revocación | Revocar cert → la verificación pasa a "no confiable" pese a firma válida | 1 min |
| 8 | Cifrado híbrido | Cifrar para un destinatario y descifrar con su clave | 1 min |
| 9 | Seguridad en acción | RBAC (firmante vs admin), auditoría, `app-tests.sh` en Kali (9/9), rate limit | 2 min |
| 10 | Cierre | Resultados, DevSecOps (pipeline verde), conclusiones | 1 min |

## Puntos clave para la defensa

**Preguntas probables y respuestas ancladas al código:**

- *¿Por qué la firma es sobre el hash y no sobre el archivo?* Eficiencia y estándar (RSA-PSS/SHA-256); `SignatureService.sign_digest` con `Prehashed`.
- *¿Cómo garantizan que la clave privada no se filtra?* No se persiste (S-2): se entrega una vez al emitir; solo viaja en el body al firmar/descifrar (riesgo R-004 documentado).
- *¿Qué pasa si falla la capa de aplicación?* RLS en PostgreSQL filtra filas aunque la app olvide un `WHERE` (defensa en profundidad, demostrable con las políticas activas).
- *¿La CA es real?* Simulada: Root CA propia que firma los certificados de usuario; su clave se cifra en disco (simulación de HSM).
- *¿Cómo evitan que un servicio confíe en otro por la red?* `SERVICE_TOKEN` + red Docker interna; el crypto rechaza (403) peticiones sin token (Zero Trust, RS-14).
- *¿Cómo verifican que funciona?* 31 tests pytest + 9 controles de seguridad automatizados + escaneo de dependencias/contenedor en CI.

## Checklist de entregables (Contexto.md §9)

- [ ] Código fuente documentado (repositorio Git)
- [ ] Plataforma desplegada en el laboratorio virtual
- [ ] Informe técnico
- [ ] Artículo técnico (`ARTICULO.md`)
- [ ] Video demostrativo
- [ ] Defensa final
