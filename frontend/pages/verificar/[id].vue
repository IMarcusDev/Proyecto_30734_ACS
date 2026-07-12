<script setup lang="ts">
// Portal público de verificación (UI_DESIGN_SYSTEM §11.3): la única superficie
// de registro "brand". Guilloché + tarjeta de vidrio + ceremonia del sello.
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

const verdictKind = computed(() => {
  if (!result.value) return 'neutral'
  if (result.value.is_valid) return 'ok'

  return result.value.signed ? 'bad' : 'neutral'
})

const verdictTitle = computed(() => {
  if (!result.value) return ''
  if (result.value.is_valid) return 'Firma válida'

  return result.value.signed ? 'Verificación fallida' : 'Documento sin firmar'
})

const verdictSub = computed(() => {
  const r = result.value

  if (!r) return ''
  if (r.is_valid) return 'El documento es auténtico y no fue modificado después de firmarse.'
  if (!r.signed) return 'Este documento aún no tiene una firma digital que verificar.'
  if (!r.integrity_ok) return 'El documento fue modificado después de firmarse.'
  if (!r.signature_valid) return 'La firma no corresponde al contenido del documento.'

  return 'El certificado del firmante no es confiable en este momento.'
})

const CERT_DESC: Record<string, string> = {
  valid: 'Emitido por la CA, vigente y sin revocar.',
  revoked: 'El certificado fue revocado por su titular o un administrador.',
  expired: 'El certificado ya superó su fecha de expiración.',
  invalid: 'El certificado no supera la validación de la cadena de confianza.',
}
</script>

<template>
  <div class="verify-page">
    <div class="guilloche" aria-hidden="true" />

    <div class="verify-content">
      <header class="page-header">
        <p class="eyebrow">Verificación pública · SelloDigital</p>
        <h1>Acta de verificación</h1>
        <p class="secondary small">
          Comprobación de integridad, firma digital y estado del certificado. No requiere cuenta.
        </p>
      </header>

      <div v-if="error" class="verdict-card rise-in" role="alert">
        <div class="verdict bad">
          <AppIcon name="x-circle" :size="36" />
          <div>
            No se pudo verificar
            <span class="verdict-sub">{{ error }}</span>
          </div>
        </div>
      </div>

      <template v-else-if="result">
        <div class="verdict-card glass rise-in" role="status">
          <div class="verdict" :class="verdictKind === 'neutral' ? 'neutral' : verdictKind">
            <div style="flex: 1; min-width: 0">
              {{ verdictTitle }}
              <span class="verdict-sub">{{ verdictSub }}</span>
            </div>
            <SelloVerificacion :status="verdictKind" :size="132" class="stamp-in verdict-sello" />
          </div>

          <div class="verdict-body">
            <p class="small secondary" style="margin: 0 0 4px">
              <strong style="color: var(--text-primary)">{{ result.filename }}</strong>
              <template v-if="result.signed_at">
                · firmado el {{ new Date(result.signed_at).toLocaleString() }}
              </template>
            </p>

            <!-- Los tres chequeos, en lenguaje llano -->
            <div class="check-item check-reveal" style="--i: 0">
              <StatusBadge :status="result.integrity_ok ? 'valid' : 'invalid'" />
              <div class="check-text">
                <div class="check-name">Integridad del archivo</div>
                <p class="check-desc">
                  {{ result.integrity_ok
                    ? 'El contenido coincide exactamente con el registrado al firmar.'
                    : 'El contenido no coincide con el registrado: el documento fue alterado.' }}
                </p>
              </div>
            </div>

            <div class="check-item check-reveal" style="--i: 1">
              <StatusBadge :status="result.signed ? (result.signature_valid ? 'valid' : 'invalid') : 'unsigned'" />
              <div class="check-text">
                <div class="check-name">Firma criptográfica</div>
                <p class="check-desc">
                  {{ !result.signed
                    ? 'El documento no tiene firma digital.'
                    : result.signature_valid
                      ? 'La firma RSA-PSS se verifica con la clave pública del certificado.'
                      : 'La firma no se pudo verificar con el certificado declarado.' }}
                </p>
              </div>
            </div>

            <div v-if="result.certificate" class="check-item check-reveal" style="--i: 2">
              <StatusBadge :status="result.certificate.status" />
              <div class="check-text">
                <div class="check-name">Certificado del firmante</div>
                <p class="check-desc">
                  CN={{ result.certificate.common_name }} ·
                  {{ CERT_DESC[result.certificate.status] ?? 'Estado desconocido.' }}
                </p>
              </div>
            </div>

            <!-- Evidencia técnica plegada: primero el veredicto, después el detalle -->
            <details class="evidence">
              <summary>
                <AppIcon name="chevron-down" :size="16" />
                Ver evidencia técnica
              </summary>
              <dl class="kv" style="padding-bottom: 16px">
                <dt>SHA-256</dt>
                <dd><HashChip :value="result.sha256" /></dd>

                <template v-if="result.certificate">
                  <dt>Serial del certificado</dt>
                  <dd><HashChip :value="result.certificate.serial" truncate /></dd>
                </template>

                <dt>Algoritmos</dt>
                <dd class="secondary">
                  Firma RSA-PSS sobre hash SHA-256, verificada contra la cadena de confianza de la
                  CA simulada y su lista de revocación (CRL).
                </dd>
              </dl>
            </details>
          </div>
        </div>
      </template>

      <!-- Esqueleto que reserva el espacio del veredicto -->
      <div v-else class="verdict-card" aria-hidden="true">
        <div class="skeleton" style="height: 148px; border-radius: 0" />
        <div style="padding: 20px 28px; display: grid; gap: 12px">
          <div class="skeleton" style="width: 60%" />
          <div class="skeleton" style="width: 85%" />
          <div class="skeleton" style="width: 72%" />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.verify-page { position: relative; }
.verify-page .guilloche { position: fixed; inset: 0; }
.verify-content { position: relative; max-width: 760px; margin: 0 auto; }
.verdict-body { padding: 16px 28px 8px; }

.verdict-sello { opacity: 0.9; }

@media (max-width: 640px) {
  .verdict { flex-direction: column; align-items: flex-start; }
  .verdict-sello { align-self: flex-end; margin-top: -24px; }
}
</style>
