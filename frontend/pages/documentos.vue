<script setup lang="ts">
definePageMeta({ middleware: 'auth' })

interface DocItem {
  id: number
  filename: string
  sha256: string | null
  uploaded_at: string
  signed_at: string | null
  certificate_serial: string | null
}

interface CertItem { serial: string; common_name: string; status: string }

const { api } = useApi()
const toast = useToast()

const docs = ref<DocItem[]>([])
const certs = ref<CertItem[]>([])
const loading = ref(true)
const dragging = ref(false)
const busy = ref(false)
const query = ref('')

// Ceremonia de firma (UI_DESIGN_SYSTEM §11.2): documento → certificado → clave → sello
const signing = ref<DocItem | null>(null)
const selectedSerial = ref('')
const privateKeyPem = ref('')

// Sello visual (estilo FIRMAEC): QR + firmante incrustados en el PDF
const includeStamp = ref(true)
const stampPlacement = ref<{ page: number; x: number; y: number; width: number } | null>(null)
const signingBlob = ref<Blob | null>(null)

const validCerts = computed(() => certs.value.filter((c) => c.status === 'valid'))
const signerName = computed(
  () => certs.value.find((c) => c.serial === selectedSerial.value)?.common_name ?? '',
)

const kpiSigned = computed(() => docs.value.filter((d) => d.signed_at).length)
const kpiUnsigned = computed(() => docs.value.filter((d) => !d.signed_at).length)

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase()

  if (!q) return docs.value

  return docs.value.filter((d) => d.filename.toLowerCase().includes(q))
})

const CERT_UNAVAILABLE: Record<string, string> = {
  revoked: 'revocado',
  expired: 'expirado',
  invalid: 'inválido',
}

async function load() {
  try {
    docs.value = await api<DocItem[]>('/document/')
    certs.value = await api<CertItem[]>('/cert/')
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    loading.value = false
  }
}

async function upload(files: FileList | null) {
  if (!files || files.length === 0) return

  const form = new FormData()
  form.append('file', files[0])
  busy.value = true

  try {
    await api('/document/upload', { method: 'POST', body: form })
    toast.success('Documento subido')
    await load()
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    busy.value = false
  }
}

async function startSign(doc: DocItem) {
  signing.value = doc
  selectedSerial.value = validCerts.value[0]?.serial ?? ''
  privateKeyPem.value = ''
  includeStamp.value = true
  stampPlacement.value = null
  signingBlob.value = null

  try {
    signingBlob.value = await api<Blob>(`/document/${doc.filename}`, { responseType: 'blob' })
  } catch {
    // Sin vista previa se puede firmar igual, solo que sin sello visual
    includeStamp.value = false
    toast.info('No se pudo cargar la vista previa: se firmará sin sello visual')
  }
}

function onKeyFile(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]

  if (!file) return

  file.text().then((text) => {
    privateKeyPem.value = text
  })
}

async function sign() {
  if (!signing.value) return

  busy.value = true

  try {
    await api(`/document/${signing.value.filename.replace(/\.pdf$/, '')}/sign`, {
      method: 'POST',
      body: {
        private_key: privateKeyPem.value,
        certificate_serial: selectedSerial.value,
        ...(includeStamp.value && stampPlacement.value ? { stamp: stampPlacement.value } : {}),
      },
    })

    toast.success(
      includeStamp.value && stampPlacement.value
        ? 'Documento firmado con sello visual incrustado'
        : 'Documento firmado',
    )
    signing.value = null
    privateKeyPem.value = ''
    signingBlob.value = null
    await load()
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    busy.value = false
  }
}

async function download(doc: DocItem) {
  try {
    const blob = await api<Blob>(`/document/${doc.filename}`, { responseType: 'blob' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')

    a.href = url
    a.download = doc.filename
    a.click()
    URL.revokeObjectURL(url)
  } catch (error) {
    toast.error(apiError(error))
  }
}

async function remove(doc: DocItem) {
  if (!confirm(`¿Eliminar ${doc.filename}? Se borrará también su firma. Esta acción no se puede deshacer.`)) return

  try {
    await api(`/document/${doc.filename}`, { method: 'DELETE' })
    toast.success('Documento eliminado')
    await load()
  } catch (error) {
    toast.error(apiError(error))
  }
}

function copyVerifyLink(doc: DocItem) {
  const url = `${location.origin}/verificar/${doc.id}`

  navigator.clipboard.writeText(url)
  toast.info('Enlace público de verificación copiado')
}

onMounted(load)
</script>

<template>
  <div>
    <header class="page-header">
      <div>
        <h1>Documentos</h1>
        <p class="secondary">
          Suba un PDF, fírmelo con su certificado y comparta el enlace público de verificación.
        </p>
      </div>

      <div class="search">
        <AppIcon name="search" :size="16" />
        <input
          v-model="query"
          type="search"
          class="input"
          placeholder="Buscar por nombre de archivo…"
          aria-label="Buscar documentos"
        />
      </div>
    </header>

    <!-- Resumen antes del detalle -->
    <section class="kpis kpis-3" aria-label="Resumen de documentos">
      <div class="kpi ok">
        <span class="kpi-icon"><AppIcon name="pen" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : kpiSigned }}</div>
          <div class="kpi-label">Firmados</div>
        </div>
      </div>
      <div class="kpi warn">
        <span class="kpi-icon"><AppIcon name="clock" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : kpiUnsigned }}</div>
          <div class="kpi-label">Pendientes de firma</div>
        </div>
      </div>
      <div class="kpi">
        <span class="kpi-icon"><AppIcon name="file-text" :size="20" /></span>
        <div>
          <div class="kpi-num">{{ loading ? '—' : docs.length }}</div>
          <div class="kpi-label">Documentos en total</div>
        </div>
      </div>
    </section>

    <div class="page-grid">
      <!-- Zona principal: ceremonia de firma (necesita ancho para el sello) + tabla -->
      <section aria-label="Lista de documentos">
        <section v-if="signing" class="card" style="border-color: var(--accent)" aria-labelledby="sign-title">
          <div class="row" style="margin-bottom: 4px">
            <AppIcon name="pen" />
            <h2 id="sign-title" style="margin: 0">Firmar {{ signing.filename }}</h2>
          </div>
          <p class="small secondary" style="margin-top: 0">
            La firma RSA-PSS se calcula sobre el hash SHA-256 del documento.
          </p>

          <div class="field">
            <label for="cert">1 · Certificado</label>
            <select id="cert" v-model="selectedSerial" class="input" required>
              <option v-for="c in certs" :key="c.serial" :value="c.serial" :disabled="c.status !== 'valid'">
                {{ c.common_name }} — {{ c.serial.slice(0, 16) }}…{{
                  c.status !== 'valid' ? ` (${CERT_UNAVAILABLE[c.status] ?? c.status})` : ''
                }}
              </option>
            </select>
            <span v-if="validCerts.length === 0" class="error-msg" role="alert">
              <AppIcon name="alert-triangle" :size="14" />
              No tiene certificados vigentes: emita uno en Certificados.
            </span>
          </div>

          <div class="field">
            <label for="key">2 · Clave privada (PEM)</label>
            <input type="file" accept=".pem" class="input" aria-label="Cargar archivo de clave privada" @change="onKeyFile" />
            <textarea id="key" v-model="privateKeyPem" class="input" placeholder="-----BEGIN PRIVATE KEY-----" />
            <span class="hint">Se usa solo en esta petición y nunca se almacena en el servidor.</span>
          </div>

          <div class="field">
            <label style="display: flex; align-items: center; gap: 8px">
              3 · Sello visual
              <input v-model="includeStamp" type="checkbox" :disabled="!signingBlob" />
              <span class="small secondary" style="font-weight: normal">
                Incrustar en el PDF un sello con QR de verificación y el nombre del firmante
              </span>
            </label>

            <ClientOnly>
              <PdfStampPlacer
                v-if="includeStamp && signingBlob"
                v-model="stampPlacement"
                :blob="signingBlob"
                :signer-name="signerName"
              />
            </ClientOnly>

            <span v-if="includeStamp && signingBlob && !stampPlacement" class="hint">
              Seleccione en la vista previa dónde se colocará el sello antes de firmar.
            </span>
            <span v-if="includeStamp && stampPlacement" class="hint">
              El QR del sello enlazará a la página pública de verificación de este documento.
            </span>
          </div>

          <div class="row">
            <button
              class="btn btn-primary"
              type="button"
              :disabled="busy || !selectedSerial || !privateKeyPem || (includeStamp && !stampPlacement)"
              @click="sign"
            >
              <span v-if="busy" class="spinner" aria-hidden="true" />
              <AppIcon v-else name="pen" :size="16" />
              {{ busy ? 'Firmando…' : 'Firmar documento' }}
            </button>
            <button class="btn btn-secondary" type="button" @click="signing = null; signingBlob = null">Cancelar</button>
          </div>
        </section>

        <div class="table-wrap">
          <table class="table">
            <thead>
              <tr>
                <th>Estado</th>
                <th>Documento</th>
                <th>SHA-256</th>
                <th>Subido</th>
                <th aria-label="Acciones" />
              </tr>
            </thead>
            <tbody>
              <template v-if="loading">
                <tr v-for="i in 3" :key="i">
                  <td v-for="j in 5" :key="j"><div class="skeleton" /></td>
                </tr>
              </template>

              <tr v-for="d in filtered" v-else :key="d.id">
                <td>
                  <StatusBadge :status="d.signed_at ? 'signed' : 'unsigned'" />
                  <div v-if="d.signed_at" class="date-note">
                    Firmado el {{ new Date(d.signed_at).toLocaleDateString() }}
                  </div>
                </td>
                <td>{{ d.filename }}</td>
                <td><HashChip v-if="d.sha256" :value="d.sha256" truncate /></td>
                <td class="small mono">{{ new Date(d.uploaded_at).toLocaleString() }}</td>
                <td style="text-align: right">
                  <div class="row" style="flex-wrap: nowrap; justify-content: flex-end">
                    <button v-if="!d.signed_at" class="btn btn-secondary" type="button" @click="startSign(d)">
                      <AppIcon name="pen" :size="14" /> Firmar
                    </button>
                    <button
                      v-if="d.signed_at"
                      class="btn btn-secondary"
                      type="button"
                      @click="copyVerifyLink(d)"
                    >
                      <AppIcon name="link" :size="14" /> Enlace
                    </button>
                    <button class="btn btn-secondary" type="button" aria-label="Descargar documento" @click="download(d)">
                      <AppIcon name="download" :size="14" />
                    </button>
                    <button class="btn btn-danger-soft" type="button" aria-label="Eliminar documento" @click="remove(d)">
                      <AppIcon name="trash" :size="14" />
                    </button>
                  </div>
                </td>
              </tr>

              <tr v-if="!loading && docs.length === 0">
                <td colspan="5" style="padding: 0">
                  <div class="empty-state">
                    <SelloVerificacion status="neutral" :size="220" class="sello-marca" />
                    <p class="empty-title">Aún no hay documentos</p>
                    <p class="small" style="margin: 0">
                      Suba un PDF con la zona de la derecha; después podrá firmarlo y compartir su
                      verificación pública.
                    </p>
                  </div>
                </td>
              </tr>

              <tr v-if="!loading && docs.length > 0 && filtered.length === 0">
                <td colspan="5">
                  <span class="secondary small">Sin resultados para «{{ query }}»</span>
                </td>
              </tr>
            </tbody>
          </table>

          <div v-if="!loading && docs.length > 0" class="table-foot">
            <span>
              {{ filtered.length === docs.length
                ? `${docs.length} ${docs.length === 1 ? 'documento' : 'documentos'}`
                : `${filtered.length} de ${docs.length} documentos` }}
            </span>
            <span v-if="kpiUnsigned > 0">{{ kpiUnsigned }} sin firmar</span>
          </div>
        </div>
      </section>

      <!-- Carril: subida + guía del flujo -->
      <aside class="rail" aria-label="Acciones y contexto">
        <section class="card" aria-labelledby="upload-title">
          <div class="row" style="margin-bottom: 4px">
            <AppIcon name="upload" />
            <h2 id="upload-title" style="margin: 0">Subir documento</h2>
          </div>
          <p class="small secondary" style="margin-top: 0">Solo PDF; el hash SHA-256 se calcula al subirlo.</p>

          <label
            class="dropzone"
            :class="{ drag: dragging }"
            style="display: block"
            @dragover.prevent="dragging = true"
            @dragleave="dragging = false"
            @drop.prevent="dragging = false; upload($event.dataTransfer?.files ?? null)"
          >
            <AppIcon name="upload" :size="28" />
            <p style="margin: 10px 0 0">Arrastre un PDF aquí o haga clic para seleccionarlo</p>
            <input
              type="file"
              accept="application/pdf"
              style="display: none"
              :disabled="busy"
              @change="upload(($event.target as HTMLInputElement).files)"
            />
          </label>
        </section>

        <section class="card" aria-labelledby="flow-title">
          <div class="row" style="margin-bottom: 4px">
            <AppIcon name="shield-check" />
            <h2 id="flow-title" style="margin: 0">Cómo funciona</h2>
          </div>

          <ol class="small secondary" style="margin: 8px 0 0; padding-left: 20px; display: grid; gap: 8px">
            <li>Suba el PDF: se registra su hash SHA-256.</li>
            <li>Fírmelo con un certificado vigente y su clave privada.</li>
            <li>Comparta el enlace público: cualquiera puede verificar integridad, firma y certificado sin cuenta.</li>
          </ol>
        </section>
      </aside>
    </div>
  </div>
</template>
