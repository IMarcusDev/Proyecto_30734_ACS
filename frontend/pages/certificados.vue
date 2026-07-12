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

const { api, base } = useApi()
const toast = useToast()

const certs = ref<CertItem[]>([])
const loading = ref(true)
const commonName = ref('')
const organization = ref('')
const busy = ref(false)
const query = ref('')

// Ceremonia de clave privada (UI_DESIGN_SYSTEM §11.1): se muestra una única vez
const issued = ref<{ private_key: string; certificate: string; serial_number: string } | null>(null)
const keyVisible = ref(false)
const keySaved = ref(false) // habilita el checkbox tras descargar o copiar
const keyConfirmed = ref(false)

// Revocación con doble fricción (§11.4)
const revoking = ref<CertItem | null>(null)
const revokeReason = ref('')
const revokeChallenge = ref('')
const revokeBusy = ref(false)

const revokeMatch = computed(
  () => revoking.value !== null && revokeChallenge.value.trim().toLowerCase() === revoking.value.serial.slice(0, 8).toLowerCase(),
)

const EXPIRING_DAYS = 30

function daysLeft(c: CertItem): number {
  return Math.ceil((new Date(c.expires_at).getTime() - Date.now()) / 86_400_000)
}

function displayStatus(c: CertItem): string {
  if (c.status === 'valid') {
    const days = daysLeft(c)

    if (days < 0) return 'expired'
    if (days < EXPIRING_DAYS) return 'expiring'
  }

  return c.status
}

// Resumen antes del detalle: el estado de salud de los certificados en un vistazo
const kpiVigentes = computed(() => certs.value.filter((c) => displayStatus(c) === 'valid').length)
const kpiExpiring = computed(() => certs.value.filter((c) => displayStatus(c) === 'expiring').length)
const kpiRevoked = computed(() => certs.value.filter((c) => c.status === 'revoked').length)

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase()

  if (!q) return certs.value

  return certs.value.filter(
    (c) =>
      c.common_name.toLowerCase().includes(q) ||
      c.organization.toLowerCase().includes(q) ||
      c.serial.toLowerCase().includes(q),
  )
})

async function load() {
  try {
    certs.value = await api<CertItem[]>('/cert/')
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    loading.value = false
  }
}

async function issue() {
  busy.value = true

  try {
    issued.value = await api('/cert/', {
      method: 'POST',
      body: { common_name: commonName.value, organization: organization.value },
    })

    keyVisible.value = false
    keySaved.value = false
    keyConfirmed.value = false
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

function startRevoke(cert: CertItem) {
  revoking.value = cert
  revokeReason.value = ''
  revokeChallenge.value = ''
}

async function confirmRevoke() {
  if (!revoking.value || !revokeMatch.value) return

  revokeBusy.value = true

  try {
    await api(`/cert/${revoking.value.serial}?reason=${encodeURIComponent(revokeReason.value)}`, { method: 'DELETE' })
    toast.success('Certificado revocado')
    revoking.value = null
    await load()
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    revokeBusy.value = false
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

function downloadKey() {
  if (!issued.value) return

  download(issued.value.private_key, `clave-${issued.value.serial_number}.pem`)
  keySaved.value = true
}

async function copyKey() {
  if (!issued.value) return

  await navigator.clipboard.writeText(issued.value.private_key)
  toast.success('Clave privada copiada al portapapeles')
  keySaved.value = true
}

// Cadena de confianza: ancla pública de la CA + registro de revocación
async function downloadCa() {
  try {
    const { ca_certificate } = await api<{ ca_certificate: string }>('/cert/ca')

    download(ca_certificate, 'ca-raiz-simulada.pem')
  } catch (error) {
    toast.error(apiError(error))
  }
}

function openCrl() {
  window.open(`${base}/cert/crl`, '_blank', 'noopener')
}

const maskedKey = computed(() => {
  const key = issued.value?.private_key ?? ''

  if (keyVisible.value) return key

  return key
    .split('\n')
    .map((line) => (line.startsWith('-----') ? line : line.replace(/[^\s]/g, '•')))
    .join('\n')
})

onMounted(load)
</script>

<template>
  <div>
    <header class="page-header">
      <div>
        <h1>Certificados</h1>
        <p class="secondary">Emitidos y firmados por la CA simulada · su clave privada nunca se guarda en el servidor</p>
      </div>

      <div class="search">
        <AppIcon name="search" :size="16" />
        <input
          v-model="query"
          type="search"
          class="input"
          placeholder="Buscar por CN, organización o serial…"
          aria-label="Buscar certificados"
        />
      </div>
    </header>

    <!-- Ceremonia: la clave privada se entrega una sola vez -->
    <section v-if="issued" class="card key-ceremony" aria-labelledby="key-title">
      <div class="row" style="margin-bottom: 8px">
        <AppIcon name="key" />
        <h2 id="key-title" style="margin: 0">Guarde su clave privada ahora</h2>
      </div>

      <p class="small secondary" style="margin-top: 0">
        Esta clave privada se muestra <strong>una sola vez</strong> y no se guarda en el servidor.
        Si la pierde, no podrá firmar ni descifrar con este certificado.
      </p>

      <pre class="key-view" :aria-label="keyVisible ? 'Clave privada visible' : 'Clave privada oculta'">{{ maskedKey }}</pre>

      <div class="row" style="margin-top: 12px">
        <button class="btn btn-primary" type="button" @click="downloadKey">
          <AppIcon name="download" :size="16" /> Descargar clave privada
        </button>
        <button class="btn btn-secondary" type="button" @click="copyKey">
          <AppIcon name="copy" :size="16" /> Copiar
        </button>
        <button class="btn btn-secondary" type="button" @click="keyVisible = !keyVisible">
          <AppIcon :name="keyVisible ? 'eye-off' : 'eye'" :size="16" />
          {{ keyVisible ? 'Ocultar' : 'Mostrar' }}
        </button>
        <button
          class="btn btn-secondary"
          type="button"
          @click="download(issued.certificate, `cert-${issued.serial_number}.pem`)"
        >
          <AppIcon name="medal" :size="16" /> Certificado
        </button>
      </div>

      <div class="row" style="margin-top: 16px; justify-content: space-between">
        <label class="row small" :class="keySaved ? 'secondary' : 'muted'" style="cursor: pointer; gap: 8px">
          <input v-model="keyConfirmed" type="checkbox" :disabled="!keySaved" />
          Descargué mi clave privada y la guardé en un lugar seguro
        </label>

        <button class="btn btn-primary" type="button" :disabled="!keyConfirmed" @click="issued = null">
          Continuar
        </button>
      </div>
    </section>

    <!-- Resumen antes del detalle -->
    <section class="kpis" aria-label="Resumen de certificados">
      <div class="kpi ok">
        <span class="kpi-icon"><AppIcon name="check-circle" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : kpiVigentes }}</div>
          <div class="kpi-label">Vigentes</div>
        </div>
      </div>
      <div class="kpi warn">
        <span class="kpi-icon"><AppIcon name="clock" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : kpiExpiring }}</div>
          <div class="kpi-label">Por expirar ({{ EXPIRING_DAYS }} días)</div>
        </div>
      </div>
      <div class="kpi rev">
        <span class="kpi-icon"><AppIcon name="ban" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : kpiRevoked }}</div>
          <div class="kpi-label">Revocados</div>
        </div>
      </div>
      <div class="kpi">
        <span class="kpi-icon"><AppIcon name="medal" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : certs.length }}</div>
          <div class="kpi-label">Emitidos en total</div>
        </div>
      </div>
    </section>

    <div class="page-grid">
      <!-- Zona principal: la tabla es la protagonista -->
      <section aria-label="Lista de certificados">
        <!-- Confirmación de revocación: consecuencia explícita + reto del serial -->
        <section v-if="revoking" class="card danger-panel" aria-labelledby="revoke-title">
          <h2 id="revoke-title">Revocar certificado CN={{ revoking.common_name }}</h2>
          <p class="small secondary" style="margin-top: 0">
            Las firmas futuras con este certificado serán inválidas y aparecerá en la CRL pública.
            <strong>Esta acción no se puede deshacer.</strong>
          </p>

          <div class="field">
            <label for="rv-reason">Motivo (opcional)</label>
            <input id="rv-reason" v-model="revokeReason" class="input" maxlength="200" />
          </div>

          <div class="field">
            <label for="rv-serial">
              Para confirmar, escriba los 8 primeros caracteres del serial
              (<span class="mono">{{ revoking.serial.slice(0, 8) }}</span>)
            </label>
            <input
              id="rv-serial"
              v-model="revokeChallenge"
              class="input mono"
              style="max-width: 260px"
              autocomplete="off"
              spellcheck="false"
            />
          </div>

          <div class="row">
            <button class="btn btn-danger" type="button" :disabled="!revokeMatch || revokeBusy" @click="confirmRevoke">
              <span v-if="revokeBusy" class="spinner" aria-hidden="true" />
              <AppIcon v-else name="ban" :size="16" />
              {{ revokeBusy ? 'Revocando…' : 'Revocar definitivamente' }}
            </button>
            <button class="btn btn-secondary" type="button" @click="revoking = null">Cancelar</button>
          </div>
        </section>

        <div class="table-wrap">
          <table class="table">
            <thead>
              <tr>
                <th>Estado</th>
                <th>Titular</th>
                <th>Serial</th>
                <th>Emisión</th>
                <th>Expira</th>
                <th aria-label="Acciones" />
              </tr>
            </thead>
            <tbody>
              <template v-if="loading">
                <tr v-for="i in 3" :key="i">
                  <td v-for="j in 6" :key="j"><div class="skeleton" /></td>
                </tr>
              </template>

              <tr v-for="c in filtered" v-else :key="c.serial">
                <td><StatusBadge :status="displayStatus(c)" /></td>
                <td>
                  {{ c.common_name }}
                  <div class="cell-sub">{{ c.organization }}</div>
                </td>
                <td><HashChip :value="c.serial" truncate /></td>
                <td class="small mono">{{ new Date(c.issued_at).toLocaleDateString() }}</td>
                <td class="small mono">
                  {{ new Date(c.expires_at).toLocaleDateString() }}
                  <div v-if="displayStatus(c) === 'expiring'" class="date-note warn">
                    {{ daysLeft(c) === 1 ? 'Falta 1 día' : `Faltan ${daysLeft(c)} días` }}
                  </div>
                </td>
                <td style="text-align: right">
                  <button
                    v-if="c.status === 'valid'"
                    class="btn btn-danger-soft"
                    type="button"
                    @click="startRevoke(c)"
                  >
                    <AppIcon name="ban" :size="14" /> Revocar
                  </button>
                </td>
              </tr>

              <tr v-if="!loading && certs.length === 0">
                <td colspan="6" style="padding: 0">
                  <div class="empty-state">
                    <SelloVerificacion status="neutral" :size="220" class="sello-marca" />
                    <p class="empty-title">Aún no hay certificados</p>
                    <p class="small" style="margin: 0">
                      Emita el primero con el formulario de la derecha para poder firmar documentos.
                    </p>
                  </div>
                </td>
              </tr>

              <tr v-if="!loading && certs.length > 0 && filtered.length === 0">
                <td colspan="6">
                  <span class="secondary small">Sin resultados para «{{ query }}»</span>
                </td>
              </tr>
            </tbody>
          </table>

          <div v-if="!loading && certs.length > 0" class="table-foot">
            <span>
              {{ filtered.length === certs.length
                ? `${certs.length} ${certs.length === 1 ? 'certificado' : 'certificados'}`
                : `${filtered.length} de ${certs.length} certificados` }}
            </span>
            <span v-if="kpiRevoked > 0">{{ kpiRevoked }} en la CRL pública</span>
          </div>
        </div>
      </section>

      <!-- Carril: acción de emisión + contexto de la CA, siempre a la vista -->
      <aside class="rail" aria-label="Acciones y contexto">
        <section class="card" aria-labelledby="issue-title">
          <div class="row" style="margin-bottom: 4px">
            <AppIcon name="medal" />
            <h2 id="issue-title" style="margin: 0">Emitir certificado</h2>
          </div>
          <p class="small secondary" style="margin-top: 0">La CA firma un certificado X.509 a su nombre.</p>

          <form @submit.prevent="issue">
            <div class="field">
              <label for="cn">Nombre común (CN)</label>
              <input id="cn" v-model="commonName" class="input" required maxlength="100" />
            </div>
            <div class="field">
              <label for="org">Organización</label>
              <input id="org" v-model="organization" class="input" required maxlength="100" />
            </div>

            <p class="small muted row" style="margin: 0 0 16px; gap: 8px; flex-wrap: nowrap; align-items: flex-start">
              <AppIcon name="key" :size="15" style="flex: none; margin-top: 2px; color: var(--warning)" />
              <span>La clave privada se mostrará <strong>una sola vez</strong> al emitir. Descárguela antes de continuar.</span>
            </p>

            <button class="btn btn-primary" type="submit" :disabled="busy" style="width: 100%">
              <span v-if="busy" class="spinner" aria-hidden="true" />
              <AppIcon v-else name="medal" :size="16" />
              {{ busy ? 'Emitiendo…' : 'Emitir certificado' }}
            </button>
          </form>
        </section>

        <section class="card" aria-labelledby="ca-title">
          <div class="row" style="margin-bottom: 4px">
            <AppIcon name="shield-check" />
            <h2 id="ca-title" style="margin: 0">Cadena de confianza</h2>
          </div>
          <p class="small secondary" style="margin-top: 0">
            La CA raíz simulada respalda todos los certificados; su registro de revocación (CRL) es público.
          </p>

          <div class="row">
            <button class="btn btn-ghost" type="button" @click="downloadCa">
              <AppIcon name="download" :size="15" /> Descargar CA (.pem)
            </button>
            <button class="btn btn-ghost" type="button" @click="openCrl">
              <AppIcon name="scroll-text" :size="15" /> Ver CRL pública
            </button>
          </div>
        </section>
      </aside>
    </div>
  </div>
</template>
