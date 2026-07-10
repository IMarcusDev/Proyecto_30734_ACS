<script setup lang="ts">
// Portal público de verificación: sin autenticación (mejora vs FIRMAEC)
interface VerifyResult {
  document_id: number
  filename: string
  sha256: string
  signed: boolean
  signed_at: string | null
  integrity_ok: boolean
  signature_valid: boolean
  certificate: { serial: string; common_name: string; status: string } | null
  is_valid: boolean
}

const route = useRoute()
const { base } = useApi()

const result = ref<VerifyResult | null>(null)
const error = ref('')

onMounted(async () => {
  try {
    result.value = await $fetch<VerifyResult>(`${base}/verify/${route.params.id}`)
  } catch (e: any) {
    error.value = apiError(e)
  }
})
</script>

<template>
  <div style="max-width: 720px; margin: 0 auto">
    <h1>Verificación de documento</h1>
    <p class="secondary small" style="margin-bottom: 24px">
      Comprobación pública de integridad, firma digital y estado del certificado.
    </p>

    <div v-if="error" class="verdict bad" role="alert">
      <AppIcon name="x-circle" :size="28" />
      {{ error }}
    </div>

    <template v-else-if="result">
      <!-- Veredicto grande y claro (UI_DESIGN §7) -->
      <div class="verdict" :class="result.is_valid ? 'ok' : 'bad'" role="status">
        <AppIcon :name="result.is_valid ? 'check-circle' : 'x-circle'" :size="28" />
        {{ result.is_valid ? 'Firma válida' : result.signed ? 'Verificación fallida' : 'Documento sin firmar' }}
      </div>

      <div class="card" style="margin-top: 16px">
        <h2>Detalle</h2>
        <dl class="kv">
          <dt>Documento</dt>
          <dd>{{ result.filename }}</dd>

          <dt>SHA-256</dt>
          <dd class="mono">{{ result.sha256 }}</dd>

          <dt>Integridad</dt>
          <dd>
            <StatusBadge :status="result.integrity_ok ? 'valid' : 'invalid'" />
            <span class="muted small"> hash actual vs hash registrado</span>
          </dd>

          <dt>Firma digital</dt>
          <dd>
            <StatusBadge :status="result.signed ? (result.signature_valid ? 'valid' : 'invalid') : 'unsigned'" />
            <span v-if="result.signed_at" class="muted small">
              firmado el {{ new Date(result.signed_at).toLocaleString() }}</span>
          </dd>

          <template v-if="result.certificate">
            <dt>Certificado</dt>
            <dd>
              <StatusBadge :status="result.certificate.status" />
              <span class="small"> CN={{ result.certificate.common_name }}</span>
            </dd>

            <dt>Serial</dt>
            <dd class="mono">{{ result.certificate.serial }}</dd>
          </template>
        </dl>
      </div>

      <p class="muted small">
        La firma se verifica con RSA-PSS sobre el hash SHA-256 del documento, contra la cadena de
        confianza de la CA simulada y su registro de revocación (CRL).
      </p>
    </template>

    <div v-else class="card" style="text-align: center">
      <p class="muted">Verificando…</p>
    </div>
  </div>
</template>
