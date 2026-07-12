<script setup lang="ts">
export interface StampPlacement {
  page: number
  x: number
  y: number
  width: number
}

const props = defineProps<{ blob: Blob; signerName: string }>()
const placement = defineModel<StampPlacement | null>({ default: null })

// Deben coincidir con stamp_service.py (STAMP_ASPECT_RATIO, MIN/MAX_WIDTH_FRACTION)
const ASPECT = 0.32
const MIN_W = 0.15
const MAX_W = 0.8

const stageEl = ref<HTMLDivElement>()
const canvasEl = ref<HTMLCanvasElement>()
const pageIndex = ref(0)
const numPages = ref(0)
const widthFrac = ref(0.35)
const loading = ref(true)
const error = ref('')
const pagePts = ref({ w: 612, h: 792 })
const canvasSize = ref({ w: 0, h: 0 })

let pdfDoc: {
  numPages: number
  getPage: (n: number) => Promise<unknown>
  loadingTask: { destroy: () => Promise<void> }
} | null = null
let renderTask: { cancel: () => void; promise: Promise<void> } | null = null

// Alto del sello como fracción del alto de página (depende de la proporción de la página)
const heightFrac = computed(() => widthFrac.value * ASPECT * (pagePts.value.w / pagePts.value.h))

const sizeCm = computed(() => {
  const wCm = (widthFrac.value * pagePts.value.w / 72) * 2.54
  return `≈ ${wCm.toFixed(1)} × ${(wCm * ASPECT).toFixed(1)} cm`
})

const ghostStyle = computed(() => {
  const p = placement.value
  if (!p || p.page !== pageIndex.value) return null

  const { w, h } = canvasSize.value
  const ghostW = p.width * w

  return {
    left: `${p.x * w}px`,
    top: `${p.y * h}px`,
    width: `${ghostW}px`,
    height: `${ghostW * ASPECT}px`,
    fontSize: `${ghostW * ASPECT * 0.14}px`,
  }
})

function clamp(value: number, min: number, max: number) {
  return Math.min(Math.max(value, min), max)
}

function setPlacement(x: number, y: number) {
  placement.value = {
    page: pageIndex.value,
    x: clamp(x, 0, 1 - widthFrac.value),
    y: clamp(y, 0, 1 - heightFrac.value),
    width: widthFrac.value,
  }
}

async function loadPdf() {
  loading.value = true
  error.value = ''
  placement.value = null
  pageIndex.value = 0

  try {
    const pdfjs = await import('pdfjs-dist')
    const worker = await import('pdfjs-dist/build/pdf.worker.min.mjs?url')

    pdfjs.GlobalWorkerOptions.workerSrc = worker.default

    await pdfDoc?.loadingTask.destroy()
    pdfDoc = await pdfjs.getDocument({ data: await props.blob.arrayBuffer() }).promise
    numPages.value = pdfDoc!.numPages

    await renderPage()
  } catch {
    error.value = 'No se pudo cargar la vista previa del PDF'
  } finally {
    loading.value = false
  }
}

async function renderPage() {
  if (!pdfDoc || !canvasEl.value || !stageEl.value) return

  const page = (await pdfDoc.getPage(pageIndex.value + 1)) as {
    getViewport: (o: { scale: number }) => { width: number; height: number }
    render: (o: object) => { cancel: () => void; promise: Promise<void> }
  }

  const base = page.getViewport({ scale: 1 })
  pagePts.value = { w: base.width, h: base.height }

  const stageW = stageEl.value.clientWidth
  const scale = stageW / base.width
  const viewport = page.getViewport({ scale })
  const dpr = window.devicePixelRatio || 1

  const canvas = canvasEl.value
  canvas.width = Math.floor(viewport.width * dpr)
  canvas.height = Math.floor(viewport.height * dpr)
  canvas.style.width = `${viewport.width}px`
  canvas.style.height = `${viewport.height}px`
  canvasSize.value = { w: viewport.width, h: viewport.height }

  renderTask?.cancel()
  renderTask = page.render({
    canvasContext: canvas.getContext('2d'),
    viewport,
    transform: dpr !== 1 ? [dpr, 0, 0, dpr, 0, 0] : undefined,
  })

  await renderTask.promise.catch(() => {})
}

function goTo(delta: number) {
  pageIndex.value = clamp(pageIndex.value + delta, 0, numPages.value - 1)
}

function onStageClick(event: MouseEvent) {
  if (!canvasEl.value || canvasSize.value.w === 0) return

  const rect = canvasEl.value.getBoundingClientRect()
  const x = (event.clientX - rect.left) / rect.width - widthFrac.value / 2
  const y = (event.clientY - rect.top) / rect.height - heightFrac.value / 2

  setPlacement(x, y)
}

let dragOffset = { x: 0, y: 0 }

function onGhostDown(event: PointerEvent) {
  const p = placement.value
  if (!p || !canvasEl.value) return

  const rect = canvasEl.value.getBoundingClientRect()
  dragOffset = {
    x: (event.clientX - rect.left) / rect.width - p.x,
    y: (event.clientY - rect.top) / rect.height - p.y,
  }
  ;(event.target as HTMLElement).setPointerCapture(event.pointerId)
}

function onGhostMove(event: PointerEvent) {
  if (!(event.target as HTMLElement).hasPointerCapture(event.pointerId) || !canvasEl.value) return

  const rect = canvasEl.value.getBoundingClientRect()
  setPlacement(
    (event.clientX - rect.left) / rect.width - dragOffset.x,
    (event.clientY - rect.top) / rect.height - dragOffset.y,
  )
}

function onGhostKey(event: KeyboardEvent) {
  const p = placement.value
  if (!p) return

  const step = event.shiftKey ? 0.05 : 0.01
  const moves: Record<string, [number, number]> = {
    ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step],
  }

  if (moves[event.key]) {
    event.preventDefault()
    setPlacement(p.x + moves[event.key][0], p.y + moves[event.key][1])
  }
}

watch(widthFrac, () => {
  const p = placement.value
  if (p) setPlacement(p.x, p.y)
})

watch(pageIndex, renderPage)
watch(() => props.blob, loadPdf)

let resizeObserver: ResizeObserver | null = null

onMounted(() => {
  loadPdf()
  resizeObserver = new ResizeObserver(() => renderPage())
  if (stageEl.value) resizeObserver.observe(stageEl.value)
})

onUnmounted(() => {
  resizeObserver?.disconnect()
  renderTask?.cancel()
  pdfDoc?.loadingTask.destroy()
})
</script>

<template>
  <div class="placer">
    <div class="placer-toolbar">
      <div class="row" style="gap: 4px">
        <button
          class="btn btn-secondary btn-page" type="button" aria-label="Página anterior"
          :disabled="pageIndex === 0" @click="goTo(-1)"
        >
          ‹
        </button>
        <span class="small mono">Página {{ pageIndex + 1 }} / {{ numPages || '…' }}</span>
        <button
          class="btn btn-secondary btn-page" type="button" aria-label="Página siguiente"
          :disabled="pageIndex >= numPages - 1" @click="goTo(1)"
        >
          ›
        </button>
      </div>

      <label class="row small" style="gap: 8px; flex: 1; min-width: 180px">
        Tamaño
        <input
          v-model.number="widthFrac" type="range" :min="MIN_W" :max="MAX_W" step="0.01"
          style="flex: 1" aria-label="Tamaño del sello"
        />
        <span class="mono secondary">{{ sizeCm }}</span>
      </label>
    </div>

    <div ref="stageEl" class="placer-stage" @click="onStageClick">
      <canvas ref="canvasEl" />

      <div v-if="loading" class="placer-loading"><span class="spinner" aria-hidden="true" /> Cargando PDF…</div>
      <p v-else-if="error" class="error-msg" role="alert">{{ error }}</p>

      <div
        v-if="ghostStyle"
        class="stamp-ghost"
        :style="ghostStyle"
        tabindex="0"
        role="button"
        aria-label="Sello de firma: arrastre o use las flechas para moverlo"
        @click.stop
        @pointerdown="onGhostDown"
        @pointermove="onGhostMove"
        @keydown="onGhostKey"
      >
        <svg class="ghost-qr" viewBox="0 0 24 24" aria-hidden="true">
          <path
            fill="currentColor"
            d="M2 2h8v8H2zm2 2v4h4V4zm10-2h8v8h-8zm2 2v4h4V4zM2 14h8v8H2zm2 2v4h4v-4zm12-2h2v2h-2zm4 0h2v2h-2zm-4 4h2v2h-2zm4 0h2v2h-2zm-2-2h2v2h-2zm-2 4h2v2h-2zm4 0h2v2h-2z"
          />
        </svg>
        <div class="ghost-text">
          <span>Firmado electrónicamente por:</span>
          <strong>{{ signerName.toUpperCase() }}</strong>
        </div>
      </div>
    </div>

    <p class="hint" style="margin: 8px 0 0">
      <template v-if="!placement">Haga clic sobre la página en el lugar donde irá el sello.</template>
      <template v-else>Arrastre el sello para ajustar su posición; el recuadro muestra el tamaño real que ocupará.</template>
    </p>
  </div>
</template>

<style scoped>
.placer-toolbar {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.btn-page {
  padding: 2px 10px;
  line-height: 1.2;
}

.placer-stage {
  position: relative;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  overflow: hidden;
  background: var(--surface-muted);
  cursor: crosshair;
  max-height: 480px;
  overflow-y: auto;
}

.placer-stage canvas {
  display: block;
}

.placer-loading {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 0.875rem;
  color: var(--text-secondary, inherit);
}

/* Marcador del sello: mismo layout que el sello real (QR izquierda + texto) */
.stamp-ghost {
  position: absolute;
  display: flex;
  align-items: center;
  gap: 0.5em;
  padding: 0.35em;
  background: color-mix(in oklab, var(--accent) 12%, transparent);
  border: 1.5px dashed var(--accent);
  border-radius: 2px;
  cursor: move;
  touch-action: none;
  user-select: none;
  overflow: hidden;
}

.stamp-ghost:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.ghost-qr {
  height: 100%;
  aspect-ratio: 1;
  color: var(--accent);
  flex-shrink: 0;
}

.ghost-text {
  display: flex;
  flex-direction: column;
  gap: 0.15em;
  min-width: 0;
  color: var(--accent);
  line-height: 1.25;
}

.ghost-text span {
  font-size: 0.8em;
}

.ghost-text strong {
  font-family: var(--font-mono, monospace);
  font-size: 1em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
