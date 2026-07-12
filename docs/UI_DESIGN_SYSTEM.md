# Sistema de Diseño UI · v3 — "Tinta y Sello"

**Estado:** v3 — reemplaza a `UI_DESIGN.md` (v2).
**Concepto:** *Imprenta de seguridad digital.* La plataforma firma, valida y protege documentos; su interfaz toma el lenguaje visual de los objetos que ya comunican confianza en el mundo físico: el papel de seguridad (tramas guilloché de billetes y certificados), el sello de una autoridad y la tinta de una rúbrica. Sobre esa base clásica se construye una capa moderna: superficies amplias, un acento ultramar vivo, vidrio con propósito y movimiento fluido que comunica estado.

La estética nunca compite con la claridad: en una herramienta de firma, **el veredicto (válido / inválido / revocado / expirado) es el producto**.

---

## 1. Análisis de la propuesta (crítica técnica)

Revisión del brief («moderno, espacioso, glasmorfismo, serio, colores vivos, animaciones fluidas, UX exquisita») contra las guías de diseño de producto. Qué se adopta tal cual, qué se acota y por qué:

| Idea del brief | Veredicto | Criterio técnico |
|---|---|---|
| **UI espaciosa** | **Adoptar y profundizar** | El aire es jerarquía. Se sube el ritmo vertical (secciones a 32/48 px), se amplían los formularios y se deja de envolver todo en tarjetas. La densidad alta se reserva para tablas (auditoría, certificados), donde sí es virtud. |
| **Glasmorfismo** | **Acotar a 3 usos con propósito** | El vidrio decorativo por defecto es el cliché nº 1 de la UI generada y degrada contraste y rendimiento. Se sanciona solo donde el desenfoque *significa* algo: barra de navegación sobre contenido que fluye por debajo, scrim de capas modales (el blur indica "esto de atrás se descarta") y la tarjeta de veredicto del portal público. En el resto de la interfaz: superficies opacas. Ver §8. |
| **Colores vivos** | **Adoptar como color semántico, no decorativo** | Lo vivo no es un arcoíris: es un acento ultramar de alta croma y estados (válido/inválido/revocado) saturados que se leen a un vistazo. Estrategia *restrained* de base con momentos *committed*: el veredicto público baña la tarjeta con el color del resultado. El color siempre significa; nunca adorna. |
| **Tono serio/profesional** | **Adoptar** | Lo aporta la estructura: retícula predecible, tipografía serif de "voz de documento" en titulares, neutros entintados (nunca `#FFF`/`#000` puros), cero gradientes de texto y cero decoración gratuita. |
| **Animaciones fluidas** | **Adoptar con sistema de tokens** | Movimiento con física real: curvas exponenciales (ease-out-quart/expo), 100–400 ms, salidas más rápidas que entradas, sin rebotes ni elásticos. En un panel, el motion comunica estado, no espectáculo; la única coreografía orquestada es la ceremonia del sello en la verificación pública. Ver §9. |
| **UX exquisita** | **Adoptar como diseño de ceremonias** | Los momentos críticos del dominio (descarga única de la clave privada, firma, veredicto, revocación) se diseñan como flujos guiados con validación en línea, errores con causa + remedio y estados vacíos que enseñan. Ver §11. |
| **"Moderno"** | **Reinterpretar** | Moderno no es imitar el SaaS de moda (eso caduca en un año). Es ejecución precisa: OKLCH, temas duales diseñados en pareja, `prefers-reduced-motion`, focus visible, esqueletos en vez de spinners. |

**Qué se conserva de la v2:** la dualidad claro/oscuro (claro por defecto), los cinco estados semánticos con color + icono + texto, la mono para datos criptográficos, WCAG AA como piso y los *nombres* de los tokens (`--bg`, `--surface`, `--accent`…) para que la migración sea un cambio de valores, no de API.

---

## 2. Registro y escena

- **Registro: producto.** Panel autenticado donde el usuario está en tarea (firmar, emitir, auditar). La familiaridad es una virtud: navegación estándar, mismo vocabulario de componentes en todas las pantallas, densidad donde hace falta.
- **Excepción de registro: `/verificar/[id]`.** Es la única superficie pública, la que ve un tercero que recibió un documento firmado. Ahí el diseño *es* el producto (confianza a primera vista) y se concentra la audacia: trama guilloché, tarjeta de vidrio, veredicto bañado en color y la ceremonia del sello.
- **Escena que decide el tema:** un funcionario firma y verifica actas en un monitor de oficina bien iluminada durante la jornada laboral → **claro por defecto**. El tema oscuro ("bóveda") queda como opción para sesiones técnicas largas (auditoría).

---

## 3. Principios

1. **El veredicto es el producto.** El estado criptográfico se lee en < 1 segundo, desde el otro lado de la sala, y nunca depende solo del color.
2. **Confianza por precisión.** Alineación exacta, ritmo de espaciado consistente, datos criptográficos en mono agrupada. Los detalles ejecutados con precisión *son* el mensaje de seguridad.
3. **El color significa.** Acento para acción y selección; semánticos para estado; neutros para todo lo demás. Un color sin significado se elimina.
4. **El movimiento comunica estado.** Cada animación expresa causa y efecto (algo se abrió, se confirmó, se cargó). Decoración en movimiento: solo la ceremonia del sello.
5. **Ceremonia en lo crítico, fricción cero en lo rutinario.** Firmar o descargar una clave privada merece pasos deliberados; filtrar una tabla, ninguno.
6. **Accesibilidad primero.** AA de contraste, foco visible, teclado completo, `prefers-reduced-motion`, objetivos ≥ 44 px.

---

## 4. Color

### 4.1 Estrategia

*Restrained* como base (neutros entintados + un acento ≤ 10 % de la superficie), con dos momentos *committed*:

- **Veredicto público:** la tarjeta de resultado se baña con el color semántico (fondo saturado, texto claro). Es el único fondo extenso de color de toda la aplicación.
- **CTA primaria:** una sola por pantalla, siempre en acento sólido.

Fuente de verdad en **OKLCH** (croma alta sin estridencia, ajuste perceptual entre temas); se listan aproximaciones hex para tooling. Los neutros llevan un tinte de 0.004–0.012 de croma hacia el matiz del acento (h≈265): nunca `#FFFFFF` ni `#000000` puros.

> **Por qué el acento sigue siendo azul (y no otro reflejo):** los cinco estados semánticos ya ocupan verde, rojo, ámbar, violeta y gris; el carril azul es el único libre de colisiones. La diferencia con la v2 no es el matiz sino el carácter: de azul corporativo apagado a **ultramar "tinta"** de alta croma, el azul de la tinta de una estilográfica sobre papel de seguridad.

### 4.2 Tema claro (por defecto) — "papel de seguridad"

| Token | OKLCH | ≈ Hex | Uso |
|---|---|---|---|
| `--bg` | `oklch(97.5% 0.006 265)` | `#F5F6FB` | Fondo base (papel frío) |
| `--surface` | `oklch(99.2% 0.003 265)` | `#FCFCFE` | Tarjetas, paneles, tabla |
| `--surface-muted` | `oklch(95.5% 0.008 265)` | `#EEF0F8` | Zonas secundarias, cebra |
| `--border` | `oklch(90% 0.012 265)` | `#DCDFEE` | Bordes y divisores |
| `--text-primary` | `oklch(24% 0.025 265)` | `#1D2233` | Texto principal |
| `--text-secondary` | `oklch(45% 0.02 265)` | `#555C74` | Texto secundario |
| `--text-muted` | `oklch(58% 0.016 265)` | `#7B8199` | Metadatos |
| `--accent` | `oklch(50% 0.21 267)` | `#3B47DD` | Acción primaria, enlaces, selección |
| `--accent-hover` | `oklch(44% 0.19 267)` | `#333CB4` | Hover/active de acción |
| `--accent-soft` | `oklch(94% 0.03 267)` | `#E6E9FC` | Fondo de selección, chips |

### 4.3 Tema oscuro (opción) — "bóveda"

| Token | OKLCH | ≈ Hex | Uso |
|---|---|---|---|
| `--bg` | `oklch(18% 0.02 265)` | `#14161F` | Fondo |
| `--surface` | `oklch(22.5% 0.022 265)` | `#1C1F2B` | Tarjetas, paneles |
| `--surface-muted` | `oklch(20% 0.02 265)` | `#171A24` | Zonas secundarias |
| `--border` | `oklch(31% 0.025 265)` | `#2E3345` | Bordes (siempre visibles: refuerzan la elevación) |
| `--text-primary` | `oklch(92% 0.01 265)` | `#E3E5EE` | Texto principal |
| `--text-secondary` | `oklch(70% 0.018 265)` | `#9BA1B8` | Texto secundario |
| `--text-muted` | `oklch(56% 0.016 265)` | `#737A92` | Metadatos |
| `--accent` | `oklch(72% 0.15 268)` | `#98A1F5` | Enlaces, selección, focos |
| `--accent-solid` | `oklch(56% 0.19 267)` | `#525CE0` | Fondo de botón primario (texto blanco) |
| `--accent-soft` | `oklch(28% 0.06 267)` | `#252A4D` | Fondo de selección |

En claro, `--accent-solid = --accent`. En oscuro se separan: el acento claro serviría mal como fondo de botón (texto sin contraste), así que los botones usan `--accent-solid` y los enlaces `--accent`. **Regla:** el oscuro se desatura ligeramente, nunca se invierte; el contraste se verifica por tema, no se asume.

### 4.4 Estados semánticos (el corazón del sistema)

| Estado | Token | Claro | Oscuro | Significado |
|---|---|---|---|---|
| Válido | `--success` | `oklch(52% 0.14 152)` ≈ `#12854B` | `#34D284` | Firma/certificado válido |
| Inválido / error | `--danger` | `oklch(50% 0.19 25)` ≈ `#C42B2B` | `#F26D6D` | Firma inválida, error |
| Advertencia | `--warning` | `oklch(56% 0.13 70)` ≈ `#A96410` | `#F0A93B` | Próximo a expirar |
| Revocado | `--revoked` | `oklch(48% 0.20 295)` ≈ `#7231D6` | `#B79AF7` | Certificado revocado |
| Expirado | `--expired` | `oklch(52% 0.03 260)` ≈ `#68718A` | `#98A0B5` | Expirado (neutro, sin alarma) |

Cada semántico deriva tres variantes con `color-mix`: `-bg` (10–14 % sobre transparente), `-border` (30 %) y el tono pleno para texto/icono. Para el modo *committed* (veredicto público) el fondo usa **el tono fuerte del tema claro (≈50 % L) en ambos temas** con texto `oklch(98% …)`: los semánticos del tema oscuro (≈70 % L) existen para texto sobre fondos oscuros y no alcanzan AA como fondo de texto claro.

**Reglas duras:** estado = color + icono + texto, siempre los tres. Rojo/verde nunca como único par distintivo. Colores plenos jamás sobre elementos inactivos.

---

## 5. Tipografía

Tres voces, cada una con un trabajo:

| Rol | Fuente | Fallback | Dónde |
|---|---|---|---|
| **Documento** (display) | **Source Serif 4** (600–700) | Georgia, serif | H1 de página, veredicto público, cifras clave, estados vacíos |
| **Interfaz** (UI/cuerpo) | **Inter** (400/500/600) | system-ui, sans-serif | Todo lo demás: nav, formularios, tablas, botones |
| **Evidencia** (datos) | **JetBrains Mono** (400/600) | ui-monospace | Hashes, seriales, claves PEM, timestamps, JTI |

La serif es la voz del mundo documental (actas, certificados, notaría) y aparece con moderación: si está en todas partes deja de significar. Inter hace el trabajo silencioso del panel. La mono presenta la evidencia criptográfica con **dígitos tabulares** y hashes **agrupados de 8 en 8** (`3f9a01bc 77e2…`), legibles y comparables, nunca como un churro de 64 caracteres.

**Escala fija en rem** (panel, no marketing; ratio ≈ 1.2):

```css
--fs-xs: 0.8125rem;   /* 13px — metadatos, captions (piso absoluto) */
--fs-sm: 0.875rem;    /* 14px — etiquetas, tablas, badges           */
--fs-base: 1rem;      /* 16px — cuerpo, inputs, botones             */
--fs-lg: 1.1875rem;   /* 19px — subtítulos                          */
--fs-xl: 1.4375rem;   /* 23px — h2 de sección                       */
--fs-2xl: 1.75rem;    /* 28px — h1 de página (serif)                */
--fs-display: 2.375rem; /* 38px — veredicto público (serif)         */
```

Pesos: 400 cuerpo, 500 etiquetas/nav, 600 títulos y énfasis. Interlineado 1.5 en cuerpo, 1.2 en display. Prosa ≤ 72ch; tablas pueden correr densas. Sin tracking negativo en cuerpo. `font-display: swap` y preload solo de los pesos críticos (Inter 400/500, serif 600).

**Escala fluida de escritorio:** la raíz escala con el viewport — `html { font-size: clamp(16px, 14.6px + 0.11vw, 18px) }`. Como toda la escala está en `rem`, la aplicación completa crece a ~17–18 px en monitores grandes sin tocar componentes; a 1280 px o menos se queda en los 16 px de base. Las tablas corren a 0.9375rem (15 px efectivos) — legibles sin perder densidad.

---

## 6. Espaciado, radios, elevación, capas

**Espaciado (base 4):** `4, 8, 12, 16, 24, 32, 48, 64`. Ritmo de página espacioso: 48 px entre secciones, 24 px dentro de bloques, 16 px entre campos. Ritmo de tabla eficiente: celdas a 12–14 px vertical. La variación de ritmo *es* la jerarquía; el mismo padding en todo es monotonía.

**Retícula de página (escritorio):** el contenedor corre a `max-width: 1720px` con padding fluido (`clamp`) — el monitor de oficina es la escena principal y el ancho se gasta en contenido, no en márgenes. Las páginas de trabajo siguen el patrón **resumen → detalle + carril**:

1. **Encabezado** (`.page-header`): H1 serif + descripción a la izquierda; búsqueda/filtro o acciones contextuales a la derecha.
2. **KPIs** (`.kpis` / `.kpis-3`): fila de indicadores con icono semántico — el estado de salud del recurso leído en un vistazo antes de entrar al detalle (vigentes/por expirar/revocados; firmados/pendientes; éxitos/fallos).
3. **Retícula de dos zonas** (`.page-grid`): contenido protagonista (tabla) a la izquierda + **carril lateral** (`.rail`, ~380 px, sticky) con las acciones y el contexto (formulario de emisión, zona de subida, cadena de confianza). Las ceremonias que necesitan ancho (firma con sello, clave privada) viven en la columna principal o a ancho completo, nunca en el carril. Variante `.page-grid-split` para dos columnas simétricas (cifrar/descifrar). Auditoría prescinde del carril: tabla densa a todo lo ancho con barra de filtros.

Bajo 1180 px la retícula colapsa a una columna y el carril pasa arriba del contenido en flujo normal (deja de ser sticky).

**Radios:** `--radius-sm: 8px` (inputs, badges rectos), `--radius-md: 12px` (botones, tarjetas), `--radius-lg: 16px` (paneles, modales, veredicto), `999px` píldoras. Más suaves que la v2 (modernidad) sin llegar a lo *consumer*.

**Elevación** — dos materiales:

```css
--shadow-sm: 0 1px 2px oklch(24% 0.03 265 / 0.06);
--shadow-md: 0 6px 16px -4px oklch(24% 0.03 265 / 0.10);
--shadow-lg: 0 16px 40px -8px oklch(24% 0.03 265 / 0.16);  /* solo capas flotantes */
--focus-ring: 0 0 0 3px oklch(50% 0.21 267 / 0.30);
```

Las sombras van entintadas hacia el matiz de marca, nunca negro puro. En oscuro las sombras casi desaparecen: la separación la dan `--border` y el escalón de luminosidad entre `--bg` y `--surface`.

**Capas (z-index):** `0` contenido · `10` th sticky · `40` nav · `80` sheets/modales · `100` toasts. Nada fuera de la escala.

---

## 7. Firma visual: sello, guilloché y evidencia

La identidad memorable del sistema, gastada en un solo lugar y con disciplina en el resto.

### 7.1 El sello (`SelloVerificacion.vue`)

Sello circular SVG inspirado en los sellos de una autoridad certificadora: dos anillos concéntricos de línea fina, un anillo de texto en mono uppercase con tracking amplio (`CA RAÍZ SIMULADA · VERIFICADO ·` en `textPath`) y el icono de estado al centro. Se dibuja en `currentColor` para heredar el semántico (verde válido, rojo inválido, violeta revocado).

Aparece **solo** en: el veredicto de `/verificar/[id]` (protagonista, con su ceremonia de entrada, §9.3), la confirmación de firma exitosa (pequeño, 48 px) y como marca de agua a 4 % de opacidad en estados vacíos. En ningún otro sitio: un sello en cada tarjeta sería ruido; uno solo en el momento de verdad es identidad.

### 7.2 Trama guilloché

El único fondo decorativo permitido: anillos concéntricos de línea de 1px al estilo del papel de seguridad, en el matiz del acento a opacidad 4–6 %.

```css
.guilloche {
  background:
    repeating-radial-gradient(circle at 85% -20%,
      transparent 0 11px,
      oklch(50% 0.21 267 / 0.05) 11px 12px);
}
```

(En producción, un SVG de anillos + rosetas exportado como data-URI da un resultado más rico; la receta CSS es el fallback.) Dónde: fondo del hero de `/verificar/[id]`, panel lateral del login y estados vacíos. **Nunca** detrás de tablas ni formularios. Siempre `pointer-events: none` y bajo el contenido.

### 7.3 La evidencia como material

Los datos criptográficos se presentan como piezas de museo, no como texto residual: hash en mono agrupada de 8 con botón de copiado (feedback "Copiado" a los 100 ms), serial como `spec-chip` mono sobre `--accent-soft`, timestamps tabulares. El detalle técnico bien tipografiado es el equivalente visual de "esto está bien construido".

---

## 8. Vidrio (glasmorfismo con propósito)

Tres usos sancionados. Fuera de ellos, el vidrio está prohibido.

| Uso | Por qué el blur significa algo |
|---|---|
| **Barra de navegación** sticky | El contenido fluye por debajo al hacer scroll; el vidrio comunica "capa persistente sobre tu trabajo". |
| **Scrim de modales/sheets** | El desenfoque del fondo indica "esto de atrás queda suspendido y se puede descartar" (convención HIG). |
| **Tarjeta de veredicto** en `/verificar/[id]` | Flota sobre la trama guilloché: el documento (fondo) queda literalmente detrás del análisis (tarjeta). |

```css
--glass-bg: oklch(99.2% 0.003 265 / 0.72);       /* claro */
--glass-bg-dark: oklch(22.5% 0.022 265 / 0.72);  /* oscuro */
--glass-blur: saturate(1.4) blur(14px);
--scrim: oklch(18% 0.02 265 / 0.55);             /* 40–60% para legibilidad */

.glass {
  background: var(--glass-bg);
  backdrop-filter: var(--glass-blur);
  -webkit-backdrop-filter: var(--glass-blur);
  border: 1px solid oklch(100% 0 0 / 0.35);
  border-bottom-color: oklch(24% 0.03 265 / 0.08);
}
@supports not (backdrop-filter: blur(1px)) {
  .glass { background: var(--surface); }  /* fallback opaco */
}
```

Reglas: el texto sobre vidrio debe mantener 4.5:1 contra el *peor* fondo posible por debajo (por eso la base a 72 % de opacidad, no 30 %); el área con `backdrop-filter` se mantiene acotada (nunca a página completa salvo el scrim); en `prefers-reduced-transparency` o dispositivos lentos, fallback opaco.

---

## 9. Movimiento

### 9.1 Tokens

```css
--dur-instant: 100ms;  /* feedback de pulsación, copiado           */
--dur-fast: 160ms;     /* hover, toggles, badges                   */
--dur-base: 240ms;     /* menús, tooltips, entrada de toast        */
--dur-slow: 400ms;     /* sheets, modales, acordeones              */
--dur-ceremony: 700ms; /* SOLO el sello del veredicto público      */

--ease-out: cubic-bezier(0.25, 1, 0.5, 1);      /* quart — default   */
--ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1); /* entradas enfáticas */
--ease-in: cubic-bezier(0.7, 0, 0.84, 0);       /* salidas           */
--ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);  /* toggles ahí-y-vuelta */
```

Toda transición usa un token; ninguna duración o curva ad-hoc. Las salidas duran ~70 % de las entradas. Prohibidos: `ease` genérico, `linear` en UI, rebotes y elásticos, animar `width/height/top/left/margin` (usar `transform`, `opacity` y, acotados, `filter`/`backdrop-filter`).

### 9.2 Recetas del panel

- **Pulsación:** `scale(0.98)` a `--dur-instant`; restaura al soltar. En botones y filas accionables.
- **Hover:** cambio de color/sombra a `--dur-fast`. Las tarjetas accionables elevan con `translateY(-2px) + --shadow-md`; nada se mueve más de 4 px.
- **Menús/tooltips:** `opacity + translateY(4px→0)` a `--dur-base` con `--ease-out-expo`.
- **Toast:** entra desde arriba `translateY(-10px→0) + opacity` (240 ms), sale en fade (160 ms), la pila refluye con `transform`. Auto-descarte 4,5 s (7 s en errores), pausado en hover.
- **Listas/tablas:** *stagger* de entrada solo en la primera carga: 30 ms/fila, máximo 8 filas escalonadas, el resto aparece junto.
- **Carga:** esqueletos con shimmer (fondo `--surface-muted`, barrido a 1.6 s) para > 300 ms de espera; nunca un spinner en medio del contenido. El shimmer respeta reduced-motion (pasa a pulso de opacidad).
- **Cambio de contenido en el mismo contenedor:** crossfade a `--dur-fast`.
- **Sin coreografía de carga de página** en el panel: el usuario entra a trabajar, no a ver un desfile.

### 9.3 La ceremonia del sello (única coreografía)

En `/verificar/[id]`, cuando llega el resultado: (1) la tarjeta de veredicto aparece con `opacity + translateY(12px→0)` (400 ms, expo); (2) 150 ms después el sello entra como un estampado real: `scale(1.18→1) + rotate(-5deg→0) + opacity`, 550 ms `--ease-out-expo`; (3) los tres chequeos (integridad, firma, certificado) se revelan escalonados a 60 ms. Total < 1.2 s, interrumpible, y con `prefers-reduced-motion` se sustituye íntegra por un crossfade de 200 ms. El resultado es legible desde el primer frame: la animación celebra el veredicto, no lo retrasa.

### 9.4 Percepción

Feedback visual ≤ 100 ms tras cualquier tap/click. Para operaciones criptográficas (firmar, verificar, cifrar) **no** se usa UI optimista: un estado de progreso breve y honesto ("Verificando firma…", con el botón deshabilitado y spinner embebido) comunica que hay trabajo real; un resultado instantáneo en una operación "seria" genera desconfianza.

---

## 10. Componentes

Todo componente interactivo define sus 7 estados: default, hover, focus, active, disabled, loading, error. No se entrega con la mitad.

| Componente | Especificación |
|---|---|
| **Botón primario** | Fondo `--accent-solid`, texto blanco, radio `--radius-md`, alto ≥ 44 px. Hover `--accent-hover`; loading = spinner embebido + texto ("Firmando…") + disabled; **uno por pantalla**. |
| **Botón secundario** | Borde `--border` sobre `--surface`; hover `--surface-muted`. |
| **Botón terciario/ghost** | Solo texto en `--accent`; para acciones de tabla. |
| **Botón destructivo** | Fondo `--danger` solo en el paso de confirmación; antes, secundario con texto rojo. Separado espacialmente de las acciones normales. |
| **Input** | Borde 1px `--border`, fondo `--surface`, radio `--radius-sm`, alto 44 px. Focus: borde `--accent` + `--focus-ring`. Error: borde `--danger` + mensaje debajo del campo con icono. Label visible siempre (nunca placeholder-como-label); ayuda persistente en campos complejos; validación al `blur`, no por tecla. |
| **Password/clave** | Toggle mostrar/ocultar; PEM en `textarea` mono con contador de líneas. |
| **Dropzone** | Borde discontinuo 2px `--border`, radio `--radius-lg`, padding 48px (espaciosa). Drag-over: borde `--accent` + fondo `--accent-soft` + icono a escala 1.05. Con archivo: nombre + tamaño + hash calculado en chips mono. |
| **StatusBadge** | Píldora `color + icono + texto` con las variantes `-bg`/`-border` del semántico. Nunca solo un punto de color. |
| **Veredicto (panel)** | Modo *committed*: fondo semántico pleno, texto `oklch(98%…)`, título serif `--fs-display`, sello a la derecha. Debajo, los tres chequeos como lista con badges. |
| **Tabla** | Contenedor `--surface` con borde y radio `--radius-md`; th sticky con fondo `--surface`, peso 600, `--fs-xs` uppercase con tracking; celdas a 0.9375rem con 14 px de padding vertical; filas con `border-bottom` `--border` y hover `--surface-muted` (sin cebra: el hover ya orienta y la cebra pelea con los tints semánticos); IDs/hashes/fechas en mono tabular; segunda línea de celda con `.cell-sub` (organización, contexto) y notas bajo fechas con `.date-note` ("Faltan 23 días"); pie `.table-foot` con el conteo (y el conteo filtrado); columnas ordenables con `aria-sort`. |
| **KPI** | `.kpi`: icono en cuadro teñido del semántico (`.ok`/`.warn`/`.bad`/`.rev`; acento por defecto) + cifra en serif `--fs-2xl` tabular + etiqueta `--fs-xs`. Siempre en fila (`.kpis`), siempre resumen de la tabla que sigue — nunca decoración de dashboard. |
| **Búsqueda de tabla** | `.search`: input con icono embebido a la izquierda, en el encabezado de página o barra de filtros; filtra en cliente sin fricción (§ principio 5). |
| **Toast** | Centro superior bajo la nav (en el recorrido visual, no en la esquina). Fondo teñido del semántico (`color-mix` 10 % sobre `--surface`) + borde completo teñido (45–50 %) + icono + mensaje `--fs-base` peso 500 + botón de cierre; **sin franja lateral** (patrón vetado). `aria-live="polite"`, no roba foco, auto-descarte 4,5 s (7 s en errores) pausado en hover. |
| **Modal / Sheet** | Último recurso (¿puede ser inline o progressive disclosure?). Si existe: scrim `--scrim` con blur, panel `--radius-lg`, entrada desde su origen (scale 0.96 + fade), cierre con Esc/click-fuera/botón visible, confirmación si hay cambios sin guardar. |
| **Esqueleto** | Bloques `--surface-muted` con shimmer reproduciendo la geometría real del contenido (reserva el espacio: CLS ≈ 0). |
| **Estado vacío** | Serif `--fs-lg` + explicación de una línea + CTA que enseña la acción ("Aún no hay certificados. Emite el primero para poder firmar documentos.") + sello como marca de agua. |
| **Nav superior** | `.glass` sticky; enlaces con icono + label (nunca solo iconos; el icono a 75 % de opacidad salvo el activo); activo = texto `--accent` + subrayado 2px; incluye toggle de tema y menú de usuario. |
| **Hash/serial** | Componente `HashChip`: mono agrupada de 8, truncado medio (`3f9a01bc…88d21e04`) con título completo en tooltip accesible + botón copiar. |

**Iconografía:** Lucide inline (ya en `AppIcon.vue`), un solo grosor de trazo (2px), tamaños tokenizados (16/20/24). Prohibido el emoji como icono. Botones de solo-icono llevan `aria-label` y área táctil ≥ 44 px.

---

## 11. Ceremonias UX (los momentos que definen el producto)

### 11.1 Descarga única de la clave privada (emisión de certificado)

El servidor muestra la clave **una sola vez**; perderla es irreversible. El flujo lo dice sin dramatismo y sin dejar escapatoria al error:

1. Tras emitir, la vista entra en **modo ceremonia**: el resto de la página se atenúa; un panel con borde `--warning` presenta la clave en mono con máscara parcial y botones "Mostrar" / "Copiar" / "Descargar .pem".
2. Copy exacta: *"Esta clave privada se muestra una sola vez y no se guarda en el servidor. Si la pierdes, no podrás firmar con este certificado."*
3. El botón "Continuar" permanece deshabilitado hasta marcar el checkbox *"Descargué mi clave privada"* (que se habilita después de descargar o copiar).
4. Al salir sin confirmar: confirmación de descarte con la consecuencia explícita.

### 11.2 Firma de documento

Tres pasos inline con indicador de progreso (nada de modales): **documento → certificado → clave privada**. Solo se listan certificados válidos (los revocados/expirados aparecen deshabilitados con el motivo, no ocultos: *"Revocado el 12/06/2026"*). La clave se valida al enviar y el error es concreto: *"La clave no corresponde al certificado CN=…. Verifica que sea el archivo .pem descargado al emitirlo."* Confirmación: sello pequeño + toast "Documento firmado" + la fila de la tabla se actualiza con crossfade.

### 11.3 Veredicto público (`/verificar/[id]`)

Para un tercero sin cuenta y sin contexto. Jerarquía estricta: (1) veredicto *committed* con serif y sello, (2) los tres chequeos (integridad del archivo, firma criptográfica, estado del certificado) cada uno con badge y explicación de una línea en lenguaje llano, (3) detalles técnicos (hash, serial, cadena) en un acordeón "Ver evidencia técnica". Si falla un chequeo, se nombra cuál y qué significa: *"El documento fue modificado después de firmarse."* Nunca un "inválido" sin causa.

### 11.4 Revocación (destructiva)

Botón secundario con texto `--danger` → panel de confirmación que explica la consecuencia (*"Las firmas futuras con este certificado serán inválidas. Esta acción no se puede deshacer."*) → botón destructivo pleno que exige escribir los 8 primeros caracteres del serial. Sin deshacer posible = doble fricción deliberada.

### 11.5 Voz y errores

Sentence case, verbos activos, la misma palabra para la misma acción en todo el flujo (el botón "Firmar documento" produce el toast "Documento firmado"). Los errores dicen **causa + remedio**, nunca "Error 422" ni disculpas vacías. Los estados vacíos invitan a actuar. El nombre visible de las cosas es el del usuario (certificado, documento, firma), no el del sistema (registro, entidad, payload).

---

## 12. Accesibilidad (checklist bloqueante)

- [ ] Contraste ≥ 4.5:1 en texto normal y ≥ 3:1 en texto grande/iconos, **verificado en ambos temas** y sobre vidrio contra el peor fondo.
- [ ] Estado nunca solo por color: icono + texto siempre.
- [ ] Focus visible (`--focus-ring`) en todo control; orden de tabulación = orden visual; salto al contenido.
- [ ] Objetivos táctiles ≥ 44×44 px, separación ≥ 8 px.
- [ ] Formularios: label visible + `for`, error junto al campo con `role="alert"`, foco al primer campo inválido tras submit, `autocomplete` correcto.
- [ ] `prefers-reduced-motion`: alternativa de crossfade definida (no solo "quitar animación").
- [ ] Toasts con `aria-live="polite"`; modales con foco atrapado y Esc.
- [ ] Tablas con `aria-sort`; hash truncado con texto completo accesible.
- [ ] Zoom nunca deshabilitado; body ≥ 16 px en móvil; sin scroll horizontal a 375 px.

---

## 13. Anti-patrones (prohibiciones del sistema)

1. **Vidrio fuera de los 3 usos de §8.** Glass decorativo en tarjetas = vetado.
2. **Franjas laterales de color** (`border-left` > 1px como acento) en toasts, alerts o tarjetas. Sustituir por borde completo teñido, fondo tenue o icono.
3. **Texto en degradado** (`background-clip: text`). Énfasis = peso o tamaño.
4. **Rebotes y elásticos**; duraciones > 500 ms fuera de la ceremonia.
5. **Grids de tarjetas idénticas** icono+título+texto; y tarjetas anidadas.
6. **Modal como primer recurso** para flujos primarios.
7. **Emoji como icono**; iconos de sets mezclados o grosores dispares.
8. **`#FFF`/`#000` puros**; hex crudos en componentes (solo tokens).
9. **Color pleno en estados inactivos**; acento como decoración.
10. **UI optimista en operaciones criptográficas** (§9.4).
11. **Serif en labels, botones o datos** (solo titulares y veredictos).
12. **Más de una CTA primaria por pantalla.**
13. **Spinner central como estado de carga** (esqueletos).
14. **Placeholder como único label.**

---

## 14. Tokens base (bloque de referencia para `frontend/assets/css/main.css`)

```css
:root {
  /* Superficie y texto (claro) */
  --bg: oklch(97.5% 0.006 265);
  --surface: oklch(99.2% 0.003 265);
  --surface-muted: oklch(95.5% 0.008 265);
  --border: oklch(90% 0.012 265);
  --text-primary: oklch(24% 0.025 265);
  --text-secondary: oklch(45% 0.02 265);
  --text-muted: oklch(58% 0.016 265);

  /* Acción */
  --accent: oklch(50% 0.21 267);
  --accent-solid: var(--accent);
  --accent-hover: oklch(44% 0.19 267);
  --accent-soft: oklch(94% 0.03 267);

  /* Semánticos */
  --success: oklch(52% 0.14 152);
  --danger: oklch(50% 0.19 25);
  --warning: oklch(56% 0.13 70);
  --revoked: oklch(48% 0.20 295);
  --expired: oklch(52% 0.03 260);

  /* Tipografía */
  --font-display: 'Source Serif 4', Georgia, serif;
  --font-sans: 'Inter', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, monospace;
  --fs-xs: 0.8125rem; --fs-sm: 0.875rem; --fs-base: 1rem;
  --fs-lg: 1.1875rem; --fs-xl: 1.4375rem; --fs-2xl: 1.75rem;
  --fs-display: 2.375rem;

  /* Geometría */
  --radius-sm: 8px; --radius-md: 12px; --radius-lg: 16px;

  /* Elevación */
  --shadow-sm: 0 1px 2px oklch(24% 0.03 265 / 0.06);
  --shadow-md: 0 6px 16px -4px oklch(24% 0.03 265 / 0.10);
  --shadow-lg: 0 16px 40px -8px oklch(24% 0.03 265 / 0.16);
  --focus-ring: 0 0 0 3px oklch(50% 0.21 267 / 0.30);

  /* Vidrio */
  --glass-bg: oklch(99.2% 0.003 265 / 0.72);
  --glass-blur: saturate(1.4) blur(14px);
  --scrim: oklch(18% 0.02 265 / 0.55);

  /* Movimiento */
  --dur-instant: 100ms; --dur-fast: 160ms; --dur-base: 240ms;
  --dur-slow: 400ms; --dur-ceremony: 700ms;
  --ease-out: cubic-bezier(0.25, 1, 0.5, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in: cubic-bezier(0.7, 0, 0.84, 0);
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);
}

[data-theme='dark'] {
  --bg: oklch(18% 0.02 265);
  --surface: oklch(22.5% 0.022 265);
  --surface-muted: oklch(20% 0.02 265);
  --border: oklch(31% 0.025 265);
  --text-primary: oklch(92% 0.01 265);
  --text-secondary: oklch(70% 0.018 265);
  --text-muted: oklch(56% 0.016 265);
  --accent: oklch(72% 0.15 268);
  --accent-solid: oklch(56% 0.19 267);
  --accent-hover: oklch(62% 0.19 267);
  --accent-soft: oklch(28% 0.06 267);
  --success: oklch(76% 0.15 155);
  --danger: oklch(70% 0.16 25);
  --warning: oklch(76% 0.13 75);
  --revoked: oklch(76% 0.12 295);
  --expired: oklch(70% 0.03 260);
  --shadow-sm: none; --shadow-md: none;
  --shadow-lg: 0 16px 40px -8px oklch(0% 0 0 / 0.45);
  --glass-bg: oklch(22.5% 0.022 265 / 0.72);
  --scrim: oklch(8% 0.01 265 / 0.6);
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
  /* Las alternativas de crossfade se definen por componente */
}
```

---

## 15. Migración desde la v2

La API de tokens se conserva; el trabajo es de valores y de componentes puntuales:

| Área | Cambio |
|---|---|
| Tokens de color | Reemplazar valores hex por OKLCH (§14). Añadir `--accent-solid`, `--accent-soft`, vidrio y motion. |
| Fuentes | Añadir Source Serif 4 (600) y aplicar `--font-display` a `h1` y al veredicto. |
| `.toast` | Quitar `border-left: 4px` (anti-patrón §13.2) → borde completo teñido + icono. |
| `.table` | Quitar cebra `nth-child(even)` → hover row. `th` con peso 600. |
| Radios | 6/8/10 → 8/12/16. |
| `.nav` | Migrar a `.glass` sticky con fallback opaco. |
| Transiciones | Sustituir `150ms ease-out` sueltos por tokens `--dur-*`/`--ease-*`. |
| Nuevos componentes | `SelloVerificacion.vue`, `HashChip.vue`, esqueletos, ceremonia de clave privada (§11.1). |
| `/verificar/[id]` | Rediseño con guilloché + tarjeta glass + ceremonia del sello (§9.3). |

---

## 16. Checklist para toda vista nueva

- [ ] H1 de página en `--font-display`; el resto en Inter.
- [ ] Una sola CTA primaria; secundarias visualmente subordinadas.
- [ ] Ritmo espacioso: secciones a 48 px, sin envolver todo en tarjetas.
- [ ] Datos criptográficos con `HashChip`/mono agrupada, nunca texto plano largo.
- [ ] Los 7 estados definidos en cada control interactivo.
- [ ] Estados de carga como esqueletos que reservan espacio (CLS ≈ 0).
- [ ] Estado vacío que enseña + estado de error con causa y remedio.
- [ ] Sin vidrio ni guilloché fuera de los lugares sancionados (§7.2, §8).
- [ ] Transiciones solo con tokens de §9.1; reduced-motion cubierto.
- [ ] Probado en ambos temas y a 375 px; contraste verificado en oscuro.
- [ ] Teclado completo + foco visible antes de dar por terminada la vista.
