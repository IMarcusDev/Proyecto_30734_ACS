# Sistema de Diseño UI

> **Reemplazado:** este documento (v2) fue sustituido por [`UI_DESIGN_SYSTEM.md`](UI_DESIGN_SYSTEM.md) (v3, "Tinta y Sello"). Se conserva como registro de decisiones; para trabajo nuevo usar la v3.

**Estado:** Borrador v2 (revisado para tono profesional/serio).
**Concepto:** *Minimalismo profesional con profundidad sobria.* Una interfaz institucional, técnica y confiable, apropiada para una herramienta de firma electrónica y seguridad. La estética se subordina a la **claridad, la confianza y la formalidad**.

---

## 1. Criterio técnico: qué conservar, reducir o eliminar

Tras el objetivo de un tono **profesional y serio**, se revisa la dirección visual con criterio técnico. En herramientas de confianza (firma, legal, gobierno, seguridad), el diseño debe leerse como **institucional y preciso**, no como *consumer* o *trendy*.

| Propuesta inicial | Veredicto | Criterio técnico |
|---|---|---|
| **Neomorfismo como lenguaje base** | **Eliminar / reducir al mínimo** | Contraste intrínsecamente bajo → conflicto con WCAG AA; la estética "blanda/de moda" resta seriedad. La profundidad debe ser **funcional y sutil** (sombra ligera de elevación), no el lenguaje dominante. |
| **Estética espacial/cósmica** (nebulosas, gradientes, *glow*) | **Eliminar la decoración literal** | Los gradientes cósmicos y los brillos distraen y restan formalidad. Se reinterpreta "espacial" como **aire (whitespace) y jerarquía**, no como ciencia ficción. |
| **Solo modo oscuro** | **Cambiar a soporte dual, claro por defecto** | El contexto legal/institucional (referente FIRMAEC/SRI) espera neutralidad clara y "papel". El modo oscuro se conserva como **opción** para el público técnico. |
| **Acento azul luminoso con *glow*** | **Conservar el azul, sin *glow*** | Un azul sobrio comunica confianza; el brillo lo vuelve *gamer/consumer*. |
| **Radios muy redondeados (20px)** | **Reducir a moderados (6–10px)** | Radios grandes leen "amigable/consumer"; radios moderados leen "profesional/enterprise". |
| **Colores semánticos de estado** | **Conservar y reforzar** | Es lo **más importante** de mantener: la comunicación inequívoca de válido/inválido/expirado/revocado es el núcleo de la confianza. |
| **Tipografía Inter + monoespaciada** | **Conservar** | Estándar profesional; la mono para datos técnicos (hashes, seriales) aporta precisión y seriedad. |
| **Minimalismo funcional** | **Conservar y profundizar** | Totalmente alineado con "serio/profesional". |

**Resumen de la nueva dirección:** minimalismo de alto contraste, profundidad por **sombras suaves** (no neomorfismo), paleta **neutra + un acento sobrio**, densidad de datos cómoda, y **claridad semántica** como prioridad.

---

## 2. Principios de diseño

1. **Confianza por claridad.** El estado (válido / inválido / expirado / revocado) se lee de un vistazo; nunca se sacrifica por estética.
2. **Formalidad institucional.** Composición ordenada, neutra y predecible; sin efectos llamativos.
3. **Minimalismo funcional.** Espacio en blanco, jerarquía tipográfica fuerte, cero adornos.
4. **Profundidad sutil.** Elevación mediante sombras suaves de una sola dirección (estilo *material* discreto), no neomorfismo.
5. **Densidad adecuada.** Tablas de certificados y auditoría con densidad media: legibles pero eficientes.
6. **Accesibilidad primero.** Contraste WCAG AA; foco visible; estado nunca comunicado solo por color.

---

## 3. Temas (dual)

- **Claro (por defecto):** apariencia institucional, "papel", ideal para el contexto legal/gubernamental.
- **Oscuro (opción):** para uso técnico prolongado; mantiene la misma sobriedad, sin efectos cósmicos.

---

## 4. Paleta de colores

### 4.1 Tema claro (por defecto)

| Token | Hex | Uso |
|---|---|---|
| `--bg` | `#F7F8FA` | Fondo (gris muy claro, frío) |
| `--surface` | `#FFFFFF` | Tarjetas, paneles |
| `--surface-muted` | `#F0F2F5` | Zonas secundarias |
| `--border` | `#E2E6ED` | Bordes/divisores |
| `--text-primary` | `#111827` | Texto principal |
| `--text-secondary` | `#4B5563` | Texto secundario |
| `--text-muted` | `#8A93A3` | Metadatos |
| `--accent` | `#1D4ED8` | Acción primaria (azul sobrio) |
| `--accent-hover` | `#1E40AF` | Hover |

### 4.2 Tema oscuro (opción)

| Token | Hex | Uso |
|---|---|---|
| `--bg` | `#0F1419` | Fondo (gris azulado profundo, sin tinte cósmico) |
| `--surface` | `#1A212B` | Tarjetas, paneles |
| `--surface-muted` | `#141A22` | Zonas secundarias |
| `--border` | `#2A3340` | Bordes/divisores |
| `--text-primary` | `#E5E9F0` | Texto principal |
| `--text-secondary` | `#9AA4B2` | Texto secundario |
| `--text-muted` | `#6B7480` | Metadatos |
| `--accent` | `#3B82F6` | Acción primaria |
| `--accent-hover` | `#60A5FA` | Hover |

### 4.3 Colores semánticos de estado (ambos temas — conservados y reforzados)

| Estado | Token | Claro | Oscuro | Significado |
|---|---|---|---|---|
| Válido | `--success` | `#15803D` | `#22C55E` | Firma/certificado válido |
| Advertencia | `--warning` | `#B45309` | `#F59E0B` | Próximo a expirar |
| Inválido / Error | `--danger` | `#B91C1C` | `#EF4444` | Firma inválida / error |
| Revocado | `--revoked` | `#6D28D9` | `#A78BFA` | Certificado revocado |
| Expirado | `--expired` | `#6B7280` | `#9CA3AF` | Certificado expirado (neutro) |

> Cada estado usa **color + icono + etiqueta de texto**, nunca solo color (accesibilidad para daltonismo).

---

## 5. Tipografía

| Rol | Fuente sugerida | Uso |
|---|---|---|
| UI / Sans | **Inter** (o IBM Plex Sans) | Interfaz general, títulos, cuerpo |
| Monoespaciada | **JetBrains Mono** (o IBM Plex Mono) | Hashes, seriales, claves, firmas, timestamps |

**Escala (rem):** `--fs-display 2.25` · `--fs-h1 1.75` · `--fs-h2 1.375` · `--fs-body 1.0` · `--fs-sm 0.875` · `--fs-mono 0.9375`.
Pesos: 400 cuerpo, 500 énfasis, 600 títulos. Interlineado 1.5 en cuerpo.
La escala tipográfica se reduce ligeramente frente a la v1: títulos más contenidos leen más **serio** que títulos muy grandes.

---

## 6. Espaciado, radios, elevación

- **Espaciado (base 8px):** 4, 8, 12, 16, 24, 32, 48.
- **Radios (moderados):** `--radius-sm: 6px`, `--radius-md: 8px`, `--radius-lg: 10px`.
- **Elevación (sombras suaves, NO neomorfismo):**

```css
:root {
  --shadow-sm: 0 1px 2px rgba(16, 24, 40, 0.06);
  --shadow-md: 0 4px 12px rgba(16, 24, 40, 0.08);
  --shadow-lg: 0 12px 24px rgba(16, 24, 40, 0.10);
  --focus-ring: 0 0 0 3px rgba(29, 78, 216, 0.28); /* anillo de foco accesible */
}
/* En tema oscuro, sombras más tenues y borde de 1px como refuerzo de separación */
```

---

## 7. Componentes clave

| Componente | Descripción |
|---|---|
| **Botón primario** | Sólido `--accent`, texto blanco, radio moderado; hover `--accent-hover`; foco con `--focus-ring`. |
| **Botón secundario** | Contorno (borde `--border`) sobre `--surface`; sin relleno llamativo. |
| **Input / campo** | Borde `--border` de 1px sobre `--surface`; foco con anillo accesible. Sin hundido neomórfico. |
| **Tarjeta de certificado** | `--surface` con `--shadow-sm` y borde sutil; muestra CN, serial (mono), vigencia y **badge de estado**. |
| **Badge de estado** | Píldora con icono + texto + color semántico; fondo tenue del color, texto del tono fuerte. |
| **Visor de documento** | Panel del PDF con barra de acciones (firmar, verificar, cifrar, descargar). |
| **Panel de verificación** | Resultado grande y claro (válido / inválido), emisor, fecha de firma, cadena de confianza. |
| **Zona de subida (dropzone)** | Área con borde punteado `--border` y estado de arrastre; sin efectos neomórficos. |
| **Toast / alerta** | Notificación no bloqueante con color semántico e icono. |
| **Tabla de auditoría/certificados** | Densidad media, cabecera fija, timestamps/seriales en mono, cebra sutil. |

---

## 8. Iconografía

Set lineal, uniforme y sobrio: **Lucide** (o Phosphor, peso *regular*). Iconos clave: firma (pluma), escudo/candado, certificado (medalla), verificado (check-circle), inválido (x-circle), revocado (ban), reloj (expiración), llave, subida. Un solo grosor de trazo en todo el set.

---

## 9. Estados de firma/certificado — patrón visual

| Estado | Color | Icono | Etiqueta |
|---|---|---|---|
| Válido | `--success` | check-circle | "Firma válida" |
| Inválido | `--danger` | x-circle | "Firma inválida" |
| Expirado | `--expired` | clock | "Certificado expirado" |
| Revocado | `--revoked` | ban | "Certificado revocado" |
| Próximo a expirar | `--warning` | alert-triangle | "Expira pronto" |

Siempre **color + icono + texto** juntos.

---

## 10. Movimiento y microinteracciones

- Transiciones breves y discretas (120–200 ms, `ease-out`); nada de rebotes ni animaciones vistosas.
- Feedback funcional: cambio de estado de botón, entrada suave de toasts, aparición del veredicto de verificación (fade corto).
- **Respetar `prefers-reduced-motion`.**

---

## 11. Accesibilidad (checklist)

- [ ] Contraste texto/fondo ≥ 4.5:1 (AA) en cuerpo; ≥ 3:1 en texto grande y en el par acento/fondo de botones.
- [ ] Estados nunca comunicados solo por color (icono + texto).
- [ ] Foco visible (`--focus-ring`) en todos los controles.
- [ ] Objetivos táctiles ≥ 44×44 px en móvil.
- [ ] Etiquetas y `aria-*` en formularios y resultados.
- [ ] Navegación completa por teclado.

---

## 12. Tokens base (extracto — tema claro)

```css
:root {
  --bg: #F7F8FA;
  --surface: #FFFFFF;
  --surface-muted: #F0F2F5;
  --border: #E2E6ED;
  --text-primary: #111827;
  --text-secondary: #4B5563;
  --text-muted: #8A93A3;
  --accent: #1D4ED8;
  --accent-hover: #1E40AF;
  --success: #15803D;
  --warning: #B45309;
  --danger: #B91C1C;
  --revoked: #6D28D9;
  --expired: #6B7280;
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 10px;
  --shadow-sm: 0 1px 2px rgba(16, 24, 40, 0.06);
  --shadow-md: 0 4px 12px rgba(16, 24, 40, 0.08);
  --focus-ring: 0 0 0 3px rgba(29, 78, 216, 0.28);
}
```

---

## 13. Decisiones abiertas

- **⚑** ¿Confirmas **claro por defecto** (recomendado por el contexto institucional) con oscuro como opción, o prefieres **oscuro por defecto** para el público técnico?
- **⚑** Acento: azul sobrio (`#1D4ED8`, recomendado) o un **teal/verde-azulado** más asociado a lo criptográfico. Es un cambio de un token.
- **⚑** ¿Conservar algún acento neomórfico muy sutil en superficies no críticas, o eliminarlo por completo? (Recomendación: eliminarlo para máxima seriedad y accesibilidad.)
