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

const { api, base } = useApi()
const toast = useToast()

const docs = ref<DocItem[]>([])
const certs = ref<CertItem[]>([])
const dragging = ref(false)
const busy = ref(false)

// firma
const signing = ref<DocItem | null>(null)
const selectedSerial = ref('')
const privateKeyPem = ref('')

async function load() {
  try {
    docs.value = await api<DocItem[]>('/document/')
    certs.value = (await api<CertItem[]>('/cert/')).filter((c) => c.status === 'valid')
  } catch (error) {
    toast.error(apiError(error))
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
      body: { private_key: privateKeyPem.value, certificate_serial: selectedSerial.value },
    })

    toast.success('Documento firmado (RSA-PSS sobre SHA-256)')
    signing.value = null
    privateKeyPem.value = ''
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
  if (!confirm(`¿Eliminar ${doc.filename}? Se borrará también su firma.`)) return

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
    <h1>Documentos</h1>
    <p class="secondary small" style="margin-bottom: 16px">
      Suba un PDF, fírmelo con su certificado y comparta el enlace público de verificación.
    </p>

    <label
      class="dropzone"
      :class="{ drag: dragging }"
      style="display: block; margin-bottom: 16px"
      @dragover.prevent="dragging = true"
      @dragleave="dragging = false"
      @drop.prevent="dragging = false; upload($event.dataTransfer?.files ?? null)"
    >
      <AppIcon name="upload" :size="24" />
      <p style="margin: 8px 0 0">Arrastre un PDF aquí o haga clic para seleccionarlo</p>
      <input
        type="file"
        accept="application/pdf"
        style="display: none"
        :disabled="busy"
        @change="upload(($event.target as HTMLInputElement).files)"
      />
    </label>

    <!-- Modal de firma -->
    <div v-if="signing" class="card" style="border-color: var(--accent)">
      <h2>Firmar {{ signing.filename }}</h2>

      <div class="field">
        <label for="cert">Certificado (vigente)</label>
        <select id="cert" v-model="selectedSerial" class="input" required>
          <option v-for="c in certs" :key="c.serial" :value="c.serial">
            {{ c.common_name }} — {{ c.serial.slice(0, 16) }}…
          </option>
        </select>
        <span v-if="certs.length === 0" class="small" style="color: var(--warning)">
          No tiene certificados vigentes: emita uno en la pestaña Certificados.
        </span>
      </div>

      <div class="field">
        <label for="key">Clave privada (PEM) — se usa solo en esta petición, nunca se almacena</label>
        <input type="file" accept=".pem" class="input" @change="onKeyFile" />
        <textarea id="key" v-model="privateKeyPem" class="input" placeholder="-----BEGIN PRIVATE KEY-----" />
      </div>

      <div class="row">
        <button class="btn btn-primary" type="button" :disabled="busy || !selectedSerial || !privateKeyPem" @click="sign">
          <AppIcon name="pen" :size="16" /> Firmar
        </button>
        <button class="btn btn-secondary" type="button" @click="signing = null">Cancelar</button>
      </div>
    </div>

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
          <tr v-for="d in docs" :key="d.id">
            <td><StatusBadge :status="d.signed_at ? 'signed' : 'unsigned'" /></td>
            <td>{{ d.filename }}</td>
            <td class="mono small">{{ d.sha256?.slice(0, 16) }}…</td>
            <td class="small">{{ new Date(d.uploaded_at).toLocaleString() }}</td>
            <td>
              <div class="row">
                <button v-if="!d.signed_at" class="btn btn-secondary" type="button" @click="signing = d; selectedSerial = certs[0]?.serial ?? ''">
                  <AppIcon name="pen" :size="14" /> Firmar
                </button>
                <button v-if="d.signed_at" class="btn btn-secondary" type="button" @click="copyVerifyLink(d)">
                  <AppIcon name="copy" :size="14" /> Enlace
                </button>
                <button class="btn btn-secondary" type="button" @click="download(d)">
                  <AppIcon name="download" :size="14" />
                </button>
                <button class="btn btn-secondary" type="button" aria-label="Eliminar" @click="remove(d)">
                  <AppIcon name="trash" :size="14" />
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="docs.length === 0">
            <td colspan="5" class="muted" style="text-align: center; padding: 24px">
              Sin documentos todavía.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
