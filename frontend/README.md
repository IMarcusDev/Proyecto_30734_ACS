# Frontend (Nuxt 3)

Interfaz web de la plataforma, según el sistema de diseño de `docs/UI_DESIGN.md`: minimalismo institucional, **tema claro por defecto** con oscuro opcional, estados semánticos (válido/inválido/expirado/revocado) siempre con **color + icono + texto**, y tipografía monoespaciada para hashes/seriales.

## Vistas

| Ruta | Descripción |
|---|---|
| `/login` | Ingreso y registro |
| `/certificados` | Panel de certificados: emisión (con entrega única de la clave privada), estados semánticos, revocación |
| `/documentos` | Dropzone de subida, firma con certificado + clave privada, descarga, enlace público de verificación |
| `/verificar/[id]` | **Portal público** de verificación (sin sesión): veredicto grande + detalle de integridad/firma/certificado |
| `/cifrado` | Cifrado híbrido hacia un certificado destinatario y descifrado de sobres |
| `/auditoria` | Eventos propios; auditoría global si el rol es admin |

La clave privada del usuario **nunca se almacena**: se descarga al emitir el certificado y solo viaja en el cuerpo de las peticiones de firma/descifrado.

## Ejecución

```sh
npm install          # en samba: npm install --no-bin-links
npm run dev          # desarrollo en http://localhost:3001
npm run build && node .output/server/index.mjs   # producción
```

Configuración: `NUXT_PUBLIC_API_BASE` apunta al **gateway** (default `http://localhost:3000`). El `CORS_ORIGIN` del gateway debe incluir el origen de este frontend.
