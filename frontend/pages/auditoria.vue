<script setup lang="ts">
definePageMeta({ middleware: 'admin' })

interface AuditEntry {
  id: number
  user_id: number | null
  action: string
  resource: string | null
  outcome: string
  detail: string | null
  ip_address: string | null
  created_at: string
}

const { api } = useApi()
const toast = useToast()

const entries = ref<AuditEntry[]>([])
const loading = ref(true)
const query = ref('')
const outcomeFilter = ref<'all' | 'success' | 'failure'>('all')

const kpiSuccess = computed(() => entries.value.filter((e) => e.outcome === 'success').length)
const kpiFailure = computed(() => entries.value.filter((e) => e.outcome !== 'success').length)

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase()

  return entries.value.filter((e) => {
    if (outcomeFilter.value === 'success' && e.outcome !== 'success') return false
    if (outcomeFilter.value === 'failure' && e.outcome === 'success') return false
    if (!q) return true

    return (
      e.action.toLowerCase().includes(q) ||
      (e.resource ?? '').toLowerCase().includes(q) ||
      (e.ip_address ?? '').toLowerCase().includes(q)
    )
  })
})

async function load() {
  try {
    entries.value = await api<AuditEntry[]>('/audit/')
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div>
    <header class="page-header">
      <div>
        <h1>Auditoría</h1>
        <p class="secondary">Eventos de acceso y operaciones criptográficas de todos los usuarios</p>
      </div>
    </header>

    <!-- Resumen antes del detalle -->
    <section class="kpis kpis-3" aria-label="Resumen de eventos">
      <div class="kpi ok">
        <span class="kpi-icon"><AppIcon name="check-circle" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : kpiSuccess }}</div>
          <div class="kpi-label">Operaciones exitosas</div>
        </div>
      </div>
      <div class="kpi bad">
        <span class="kpi-icon"><AppIcon name="x-circle" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : kpiFailure }}</div>
          <div class="kpi-label">Rechazadas o fallidas</div>
        </div>
      </div>
      <div class="kpi">
        <span class="kpi-icon"><AppIcon name="scroll-text" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : entries.length }}</div>
          <div class="kpi-label">Eventos registrados</div>
        </div>
      </div>
    </section>

    <!-- Barra de filtros: filtrar una tabla no merece ninguna fricción -->
    <div class="row" style="margin-bottom: 16px; gap: 12px">
      <div class="search" style="flex: 1; max-width: 420px">
        <AppIcon name="search" :size="16" />
        <input
          v-model="query"
          type="search"
          class="input"
          placeholder="Filtrar por acción, recurso o IP…"
          aria-label="Filtrar eventos de auditoría"
        />
      </div>

      <select v-model="outcomeFilter" class="input" style="width: auto; min-width: 180px" aria-label="Filtrar por resultado">
        <option value="all">Todos los resultados</option>
        <option value="success">Solo exitosos</option>
        <option value="failure">Solo fallidos</option>
      </select>
    </div>

    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>Fecha</th>
            <th>Acción</th>
            <th>Recurso</th>
            <th>Resultado</th>
            <th>IP</th>
            <th>Usuario</th>
          </tr>
        </thead>
        <tbody>
          <template v-if="loading">
            <tr v-for="i in 5" :key="i">
              <td v-for="j in 6" :key="j"><div class="skeleton" /></td>
            </tr>
          </template>

          <tr v-for="e in filtered" v-else :key="e.id">
            <td class="mono small">{{ new Date(e.created_at).toLocaleString() }}</td>
            <td class="mono small">{{ e.action }}</td>
            <td class="mono small">{{ e.resource ?? '—' }}</td>
            <td>
              <StatusBadge :status="e.outcome === 'success' ? 'valid' : 'invalid'" />
            </td>
            <td class="mono small">{{ e.ip_address ?? '—' }}</td>
            <td class="mono small">{{ e.user_id ?? 'anónimo' }}</td>
          </tr>

          <tr v-if="!loading && entries.length === 0">
            <td colspan="6" style="padding: 0">
              <div class="empty-state">
                <p class="empty-title">Sin eventos registrados</p>
                <p class="small" style="margin: 0">
                  Los accesos y operaciones criptográficas aparecerán aquí a medida que ocurran.
                </p>
              </div>
            </td>
          </tr>

          <tr v-if="!loading && entries.length > 0 && filtered.length === 0">
            <td colspan="6">
              <span class="secondary small">Sin eventos que coincidan con el filtro</span>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="!loading && entries.length > 0" class="table-foot">
        <span>
          {{ filtered.length === entries.length
            ? `${entries.length} ${entries.length === 1 ? 'evento' : 'eventos'}`
            : `${filtered.length} de ${entries.length} eventos` }}
        </span>
        <span>Vista global de todos los usuarios</span>
      </div>
    </div>
  </div>
</template>
