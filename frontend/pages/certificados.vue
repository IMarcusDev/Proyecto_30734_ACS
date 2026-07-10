<script setup lang="ts">
definePageMeta({ middleware: 'auth' })

interface CertItem {
  serial: string
  common_name: string
  organization: string
  country: string
  status: string
  issued_at: string
  expires_at: string
}

const { api } = useApi()
const toast = useToast()

const certs = ref<CertItem[]>([])
const commonName = ref('')
const organization = ref('')
const busy = ref(false)

// La clave privada se muestra una única vez (nunca se persiste en el servidor)
const issued = ref<{ private_key: string; certificate: string; serial_number: string } | null>(null)

const EXPIRING_DAYS = 30

function displayStatus(c: CertItem): string {
  if (c.status === 'valid') {
    const days = (new Date(c.expires_at).getTime() - Date.now()) / 86_400_000

    if (days < 0) return 'expired'
    if (days < EXPIRING_DAYS) return 'expiring'
  }

  return c.status
}

async function load() {
  try {
    certs.value = await api<CertItem[]>('/cert/')
  } catch (error) {
    toast.error(apiError(error))
  }
}

async function issue() {
  busy.value = true

  try {
    issued.value = await api('/cert/', {
      method: 'POST',
      body: { common_name: commonName.value, organization: organization.value },
    })

    commonName.value = ''
    organization.value = ''
    toast.success('Certificado emitido por la CA')
    await load()
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    busy.value = false
  }
}

async function revoke(serial: string) {
  const reason = prompt('Motivo de la revocación (opcional):')

  if (reason === null) return

  try {
    await api(`/cert/${serial}?reason=${encodeURIComponent(reason)}`, { method: 'DELETE' })
    toast.success('Certificado revocado')
    await load()
  } catch (error) {
    toast.error(apiError(error))
  }
}

function download(content: string, filename: string) {
  const url = URL.createObjectURL(new Blob([content], { type: 'application/x-pem-file' }))
  const a = document.createElement('a')

  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

onMounted(load)
</script>

<template>
  <div>
    <div class="spread" style="margin-bottom: 16px">
      <div>
        <h1>Certificados</h1>
        <p class="secondary small">Emitidos y firmados por la CA simulada</p>
      </div>
    </div>

    <!-- Clave privada: se entrega una sola vez -->
    <div v-if="issued" class="card" style="border-color: var(--warning)">
      <div class="row" style="margin-bottom: 8px">
        <AppIcon name="key" />
        <h2 style="margin: 0">Guarde su clave privada ahora</h2>
      </div>
      <p class="small secondary">
        El servidor <strong>no conserva</strong> su clave privada. Descárguela y guárdela en un lugar
        seguro: la necesitará para firmar y descifrar. No volverá a mostrarse.
      </p>
      <div class="row">
        <button class="btn btn-primary" type="button" @click="download(issued.private_key, `clave-${issued.serial_number}.pem`)">
          <AppIcon name="download" :size="16" /> Clave privada
        </button>
        <button class="btn btn-secondary" type="button" @click="download(issued.certificate, `cert-${issued.serial_number}.pem`)">
          <AppIcon name="download" :size="16" /> Certificado
        </button>
        <button class="btn btn-secondary" type="button" @click="issued = null">Ya la guardé</button>
      </div>
    </div>

    <div class="card">
      <h2>Emitir certificado</h2>
      <form class="row" style="align-items: flex-end" @submit.prevent="issue">
        <div class="field" style="flex: 1; min-width: 200px; margin-bottom: 0">
          <label for="cn">Nombre común (CN)</label>
          <input id="cn" v-model="commonName" class="input" required maxlength="100" />
        </div>
        <div class="field" style="flex: 1; min-width: 200px; margin-bottom: 0">
          <label for="org">Organización</label>
          <input id="org" v-model="organization" class="input" required maxlength="100" />
        </div>
        <button class="btn btn-primary" type="submit" :disabled="busy">
          <AppIcon name="medal" :size="16" /> Emitir
        </button>
      </form>
    </div>

    <div class="table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>Estado</th>
            <th>CN</th>
            <th>Serial</th>
            <th>Vigencia</th>
            <th aria-label="Acciones" />
          </tr>
        </thead>
        <tbody>
          <tr v-for="c in certs" :key="c.serial">
            <td><StatusBadge :status="displayStatus(c)" /></td>
            <td>{{ c.common_name }} <span class="muted small">· {{ c.organization }}</span></td>
            <td class="mono small">{{ c.serial.slice(0, 18) }}…</td>
            <td class="small">
              {{ new Date(c.issued_at).toLocaleDateString() }} —
              {{ new Date(c.expires_at).toLocaleDateString() }}
            </td>
            <td>
              <button
                v-if="c.status === 'valid'"
                class="btn btn-secondary"
                type="button"
                @click="revoke(c.serial)"
              >
                <AppIcon name="ban" :size="14" /> Revocar
              </button>
            </td>
          </tr>
          <tr v-if="certs.length === 0">
            <td colspan="5" class="muted" style="text-align: center; padding: 24px">
              Sin certificados. Emita el primero arriba.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
