interface Toast {
  id: number
  message: string
  kind: 'success' | 'error' | 'info'
}

const toasts = ref<Toast[]>([])
// Auto-descarte pausable en hover (UI_DESIGN_SYSTEM §9.2)
const timers = new Map<number, { handle: ReturnType<typeof setTimeout>; expiresAt: number }>()
let nextId = 1

// Los errores requieren lectura: permanecen más tiempo
const DURATION: Record<Toast['kind'], number> = {
  success: 4500,
  info: 4500,
  error: 7000,
}

function schedule(id: number, ms: number) {
  timers.set(id, {
    handle: setTimeout(() => dismiss(id), ms),
    expiresAt: Date.now() + ms,
  })
}

function dismiss(id: number) {
  const timer = timers.get(id)

  if (timer) {
    clearTimeout(timer.handle)
    timers.delete(id)
  }

  toasts.value = toasts.value.filter((t) => t.id !== id)
}

function pause() {
  for (const timer of timers.values()) {
    clearTimeout(timer.handle)
  }
}

function resume() {
  for (const [id, timer] of timers) {
    // Garantiza un margen mínimo para que no desaparezca bajo el cursor
    schedule(id, Math.max(timer.expiresAt - Date.now(), 1200))
  }
}

export function useToast() {
  function push(message: string, kind: Toast['kind'] = 'info') {
    const id = nextId++

    toasts.value.push({ id, message, kind })
    schedule(id, DURATION[kind])
  }

  return {
    toasts,
    dismiss,
    pause,
    resume,
    success: (m: string) => push(m, 'success'),
    error: (m: string) => push(m, 'error'),
    info: (m: string) => push(m, 'info'),
  }
}
