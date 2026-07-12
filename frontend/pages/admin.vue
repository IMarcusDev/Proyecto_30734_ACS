<script setup lang="ts">
definePageMeta({ middleware: 'admin' })

interface UserRow {
  id: number
  username: string
  email: string | null
  name: string
  role: string
}

interface AuditEntry {
  outcome: string
}

const { api, userId } = useApi()
const toast = useToast()

const users = ref<UserRow[]>([])
const loading = ref(true)
const query = ref('')

// KPIs de auditoría: solo necesitamos los totales para el panel
const auditTotal = ref(0)
const auditFailures = ref(0)

const busyRole = ref<number | null>(null)

// Ceremonia de borrado con fricción: se escribe el usuario para confirmar (§11.4)
const deleting = ref<UserRow | null>(null)
const deleteChallenge = ref('')
const deleteBusy = ref(false)

const deleteMatch = computed(
  () => deleting.value !== null && deleteChallenge.value.trim() === deleting.value.username,
)

const kpiUsers = computed(() => users.value.length)
const kpiAdmins = computed(() => users.value.filter((u) => u.role === 'admin').length)

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase()

  if (!q) return users.value

  return users.value.filter(
    (u) =>
      u.username.toLowerCase().includes(q) ||
      u.name.toLowerCase().includes(q) ||
      (u.email ?? '').toLowerCase().includes(q),
  )
})

async function load() {
  loading.value = true

  try {
    const [userList, audit] = await Promise.all([
      api<UserRow[]>('/users/'),
      api<AuditEntry[]>('/audit/'),
    ])

    users.value = userList
    auditTotal.value = audit.length
    auditFailures.value = audit.filter((e) => e.outcome !== 'success').length
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    loading.value = false
  }
}

async function toggleRole(u: UserRow) {
  const next = u.role === 'admin' ? 'firmante' : 'admin'

  busyRole.value = u.id

  try {
    await api(`/users/${u.id}/role`, { method: 'PATCH', body: { role: next } })
    u.role = next
    toast.success(`Rol de ${u.username} actualizado a ${next}`)
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    busyRole.value = null
  }
}

function askDelete(u: UserRow) {
  deleting.value = u
  deleteChallenge.value = ''
}

async function confirmDelete() {
  if (!deleting.value || !deleteMatch.value) return

  deleteBusy.value = true

  try {
    await api(`/users/${deleting.value.id}`, { method: 'DELETE' })
    users.value = users.value.filter((u) => u.id !== deleting.value!.id)
    toast.success(`Usuario ${deleting.value.username} eliminado`)
    deleting.value = null
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    deleteBusy.value = false
  }
}

onMounted(load)
</script>

<template>
  <div>
    <header class="page-header">
      <div>
        <h1>Panel de administración</h1>
        <p class="secondary">Gestión de usuarios, roles y visión global del sistema</p>
      </div>
    </header>

    <!-- Resumen antes del detalle -->
    <section class="kpis" aria-label="Resumen del sistema">
      <div class="kpi">
        <span class="kpi-icon"><AppIcon name="shield" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : kpiUsers }}</div>
          <div class="kpi-label">Usuarios registrados</div>
        </div>
      </div>
      <div class="kpi">
        <span class="kpi-icon"><AppIcon name="shield-check" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : kpiAdmins }}</div>
          <div class="kpi-label">Administradores</div>
        </div>
      </div>
      <div class="kpi">
        <span class="kpi-icon"><AppIcon name="scroll-text" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : auditTotal }}</div>
          <div class="kpi-label">Eventos auditados</div>
        </div>
      </div>
      <div class="kpi bad">
        <span class="kpi-icon"><AppIcon name="x-circle" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : auditFailures }}</div>
          <div class="kpi-label">Eventos fallidos</div>
        </div>
      </div>
    </section>

    <div class="row" style="margin: 8px 0 20px">
      <NuxtLink to="/auditoria" class="btn btn-secondary" style="text-decoration: none">
        <AppIcon name="scroll-text" :size="16" /> Ver auditoría global
      </NuxtLink>
    </div>

    <!-- Ceremonia de borrado: acción irreversible con confirmación explícita -->
    <section v-if="deleting" class="card danger-panel" aria-labelledby="del-title">
      <h2 id="del-title">Eliminar usuario {{ deleting.username }}</h2>
      <p class="secondary small">
        Esta acción es irreversible. Los certificados y documentos del usuario quedarán huérfanos y
        sus eventos de auditoría se conservarán anonimizados.
      </p>

      <label class="field">
        Escribe <span class="mono">{{ deleting.username }}</span> para confirmar
        <input v-model="deleteChallenge" class="input" autocomplete="off" />
      </label>

      <div class="row">
        <button class="btn btn-danger" type="button" :disabled="!deleteMatch || deleteBusy" @click="confirmDelete">
          <span v-if="deleteBusy" class="spinner" aria-hidden="true" />
          {{ deleteBusy ? 'Eliminando…' : 'Eliminar definitivamente' }}
        </button>
        <button class="btn btn-secondary" type="button" @click="deleting = null">Cancelar</button>
      </div>
    </section>

    <section aria-label="Gestión de usuarios">
      <div class="row" style="margin-bottom: 16px">
        <div class="search" style="flex: 1; max-width: 420px">
          <AppIcon name="search" :size="16" />
          <input
            v-model="query"
            type="search"
            class="input"
            placeholder="Filtrar por usuario, nombre o email…"
            aria-label="Filtrar usuarios"
          />
        </div>
      </div>

      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>Usuario</th>
              <th>Nombre</th>
              <th>Email</th>
              <th>Rol</th>
              <th style="text-align: right">Acciones</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="loading">
              <tr v-for="i in 4" :key="i">
                <td v-for="j in 5" :key="j"><div class="skeleton" /></td>
              </tr>
            </template>

            <tr v-for="u in filtered" v-else :key="u.id">
              <td class="mono small">{{ u.username }}</td>
              <td>{{ u.name }}</td>
              <td class="mono small">{{ u.email ?? '—' }}</td>
              <td>
                <span class="badge" :class="u.role === 'admin' ? 'badge-success' : 'badge-muted'">
                  <AppIcon :name="u.role === 'admin' ? 'shield-check' : 'pen'" :size="14" />
                  {{ u.role }}
                </span>
              </td>
              <td>
                <div class="row" style="justify-content: flex-end; gap: 8px">
                  <template v-if="u.id === userId">
                    <span class="secondary small">Tu cuenta</span>
                  </template>
                  <template v-else>
                    <button
                      class="btn btn-secondary btn-sm"
                      type="button"
                      :disabled="busyRole === u.id"
                      @click="toggleRole(u)"
                    >
                      {{ u.role === 'admin' ? 'Quitar admin' : 'Hacer admin' }}
                    </button>
                    <button class="btn btn-danger btn-sm" type="button" @click="askDelete(u)">
                      <AppIcon name="trash" :size="14" /> Eliminar
                    </button>
                  </template>
                </div>
              </td>
            </tr>

            <tr v-if="!loading && users.length === 0">
              <td colspan="5">
                <div class="empty-state">
                  <p class="empty-title">Sin usuarios</p>
                </div>
              </td>
            </tr>

            <tr v-if="!loading && users.length > 0 && filtered.length === 0">
              <td colspan="5">
                <span class="secondary small">Sin usuarios que coincidan con el filtro</span>
              </td>
            </tr>
          </tbody>
        </table>

        <div v-if="!loading && users.length > 0" class="table-foot">
          <span>
            {{ filtered.length === users.length
              ? `${users.length} ${users.length === 1 ? 'usuario' : 'usuarios'}`
              : `${filtered.length} de ${users.length} usuarios` }}
          </span>
        </div>
      </div>
    </section>
  </div>
</template>
