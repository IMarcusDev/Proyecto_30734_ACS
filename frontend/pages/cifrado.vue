<script setup lang="ts">
definePageMeta({ middleware: 'auth' })

interface CertItem { serial: string; common_name: string; status: string }

const { api } = useApi()
const toast = useToast()

const certs = ref<CertItem[]>([])
const encrypting = ref(false)
const decrypting = ref(false)

// cifrar
const encryptFile = ref<File | null>(null)
const targetSerial = ref('')

// descifrar
const envelopeText = ref('')
const privateKeyPem = ref('')

onMounted(async () => {
  try {
    certs.value = (await api<CertItem[]>('/cert/')).filter((c) => c.status === 'valid')
    targetSerial.value = certs.value[0]?.serial ?? ''
  } catch (error) {
    toast.error(apiError(error))
  }
})

async function encrypt() {
  if (!encryptFile.value) return

  const form = new FormData()
  form.append('file', encryptFile.value)
  form.append('certificate_serial', targetSerial.value)
  encrypting.value = true

  try {
    const result = await api<{ envelope: Record<string, string> }>('/crypt/encrypt', {
      method: 'POST',
      body: form,
    })

    const blob = new Blob([JSON.stringify(result, null, 2)], { type: 'application/json' })
    const a = document.createElement('a')

    a.href = URL.createObjectURL(blob)
    a.download = `${encryptFile.value.name}.sobre.json`
    a.click()
    URL.revokeObjectURL(a.href)

    toast.success('Archivo cifrado (AES-256-GCM + RSA-OAEP); sobre descargado')
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    encrypting.value = false
  }
}

async function decrypt() {
  decrypting.value = true

  try {
    const parsed = JSON.parse(envelopeText.value)
    const envelope = parsed.envelope ?? parsed

    const blob = await api<Blob>('/crypt/decrypt', {
      method: 'POST',
      body: { envelope, private_key: privateKeyPem.value },
      responseType: 'blob',
    })

    const a = document.createElement('a')

    a.href = URL.createObjectURL(blob)
    a.download = envelope.filename || 'archivo.bin'
    a.click()
    URL.revokeObjectURL(a.href)

    toast.success('Archivo descifrado')
  } catch (error: any) {
    toast.error(error instanceof SyntaxError ? 'El sobre no es un JSON válido' : apiError(error))
  } finally {
    decrypting.value = false
  }
}

function onKeyFile(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]

  if (file) file.text().then((t) => { privateKeyPem.value = t })
}

function onEnvelopeFile(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]

  if (file) file.text().then((t) => { envelopeText.value = t })
}
</script>

<template>
  <div>
    <header class="page-header">
      <div>
        <h1>Cifrado de archivos</h1>
        <p class="secondary">
          Cifrado híbrido: AES-256-GCM para el contenido y RSA-OAEP para la clave, envuelta con la
          clave pública del certificado del destinatario. Solo su clave privada podrá descifrar.
        </p>
      </div>
    </header>

    <div class="page-grid-split" style="max-width: 1400px">
    <div class="card">
      <div class="row" style="margin-bottom: 8px">
        <AppIcon name="lock" />
        <h2 style="margin: 0">Cifrar para un destinatario</h2>
      </div>

      <div class="field">
        <label for="efile">Archivo</label>
        <input
          id="efile"
          type="file"
          class="input"
          @change="encryptFile = ($event.target as HTMLInputElement).files?.[0] ?? null"
        />
      </div>

      <div class="field">
        <label for="target">Certificado destinatario (vigente)</label>
        <select id="target" v-model="targetSerial" class="input">
          <option v-for="c in certs" :key="c.serial" :value="c.serial">
            {{ c.common_name }} — {{ c.serial.slice(0, 16) }}…
          </option>
        </select>
      </div>

      <button class="btn btn-primary" type="button" :disabled="encrypting || !encryptFile || !targetSerial" @click="encrypt">
        <span v-if="encrypting" class="spinner" aria-hidden="true" />
        <AppIcon v-else name="lock" :size="16" />
        {{ encrypting ? 'Cifrando…' : 'Cifrar y descargar sobre' }}
      </button>
    </div>

    <div class="card">
      <div class="row" style="margin-bottom: 8px">
        <AppIcon name="key" />
        <h2 style="margin: 0">Descifrar un sobre</h2>
      </div>

      <div class="field">
        <label for="envfile">Sobre cifrado (.sobre.json)</label>
        <input id="envfile" type="file" accept=".json" class="input" @change="onEnvelopeFile" />
        <textarea v-model="envelopeText" class="input" placeholder='{"alg": "AES-256-GCM+RSA-OAEP-SHA256", ...}' />
      </div>

      <div class="field">
        <label for="dkey">Su clave privada (PEM) — solo viaja en esta petición</label>
        <input type="file" accept=".pem" class="input" @change="onKeyFile" />
        <textarea id="dkey" v-model="privateKeyPem" class="input" placeholder="-----BEGIN PRIVATE KEY-----" />
      </div>

      <button class="btn btn-primary" type="button" :disabled="decrypting || !envelopeText || !privateKeyPem" @click="decrypt">
        <span v-if="decrypting" class="spinner" aria-hidden="true" />
        <AppIcon v-else name="download" :size="16" />
        {{ decrypting ? 'Descifrando…' : 'Descifrar y descargar' }}
      </button>
    </div>
    </div>
  </div>
</template>
