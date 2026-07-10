<script setup lang="ts">
definePageMeta({ middleware: 'auth' })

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

const { api, role } = useApi()
const toast = useToast()

const entries = ref<AuditEntry[]>([])
const showAll = ref(false)

async function load() {
  try {
    entries.value = await api<AuditEntry[]>(`/audit/${showAll.value ? '?all=1' : ''}`)
  } catch (error) {
    toast.error(apiError(error))
  }
}

watch(showAll, load)
onMounted(load)
</script>

<template>
  <div>
    <div class="spread" style="margin-bottom: 16px">
      <div>
        <h1>Auditoría</h1>
        <p class="secondary small">Eventos de acceso y operaciones criptográficas</p>
      </div>

      <label v-if="role === 'admin'" class="row small secondary" style="cursor: pointer">
        <input v-model="showAll" type="checkbox" />
        Ver auditoría global (admin)
      </label>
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
            <th v-if="showAll">Usuario</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="e in entries" :key="e.id">
            <td class="mono small">{{ new Date(e.created_at).toLocaleString() }}</td>
            <td class="mono small">{{ e.action }}</td>
            <td class="mono small">{{ e.resource ?? '—' }}</td>
            <td>
              <StatusBadge :status="e.outcome === 'success' ? 'valid' : 'invalid'" />
            </td>
            <td class="mono small">{{ e.ip_address ?? '—' }}</td>
            <td v-if="showAll" class="mono small">{{ e.user_id ?? 'anónimo' }}</td>
          </tr>
          <tr v-if="entries.length === 0">
            <td :colspan="showAll ? 6 : 5" class="muted" style="text-align: center; padding: 24px">
              Sin eventos registrados.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
