<script setup lang="ts">
const { resetPassword } = useApi()
const toast = useToast()
const route = useRoute()
const router = useRouter()

const token = computed(() => String(route.query.token ?? ''))
const password = ref('')
const confirm = ref('')
const busy = ref(false)
const showPassword = ref(false)

const mismatch = computed(() => confirm.value.length > 0 && password.value !== confirm.value)

async function submit() {
  if (password.value !== confirm.value) {
    toast.error('Las contraseñas no coinciden')

    return
  }

  busy.value = true

  try {
    await resetPassword(token.value, password.value)
    toast.success('Contraseña restablecida, ahora puede ingresar')
    router.push('/login')
  } catch (error) {
    toast.error(apiError(error))
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <div class="guilloche" aria-hidden="true" />

    <div class="login-box">
      <div style="text-align: center; margin-bottom: 32px">
        <p class="eyebrow" style="margin-bottom: 8px">SelloDigital</p>
        <h1>Nueva contraseña</h1>
        <p class="secondary small" style="margin: 4px 0 0">
          Defina la nueva contraseña de su cuenta
        </p>
      </div>

      <div v-if="!token" class="card" style="padding: 32px; text-align: center">
        <AppIcon name="alert-triangle" :size="32" aria-hidden="true" />
        <p style="margin: 16px 0 8px"><strong>Enlace incompleto</strong></p>
        <p class="secondary small" style="margin: 0 0 16px">
          Falta el token de recuperación. Abra el enlace completo del correo o
          solicite uno nuevo.
        </p>
        <NuxtLink class="btn btn-primary" to="/recuperar">Solicitar enlace</NuxtLink>
      </div>

      <form v-else class="card" style="padding: 32px" @submit.prevent="submit">
        <div class="field">
          <label for="password">Nueva contraseña</label>
          <div class="input-group">
            <input
              id="password"
              v-model="password"
              class="input"
              :type="showPassword ? 'text' : 'password'"
              required
              minlength="8"
              autocomplete="new-password"
            />
            <button
              type="button"
              class="input-affix"
              :aria-label="showPassword ? 'Ocultar contraseña' : 'Mostrar contraseña'"
              @click="showPassword = !showPassword"
            >
              <AppIcon :name="showPassword ? 'eye-off' : 'eye'" :size="18" />
            </button>
          </div>
          <span class="hint">Mínimo 8 caracteres</span>
        </div>

        <div class="field">
          <label for="confirm">Confirmar contraseña</label>
          <input
            id="confirm"
            v-model="confirm"
            class="input"
            :type="showPassword ? 'text' : 'password'"
            required
            minlength="8"
            autocomplete="new-password"
          />
          <span v-if="mismatch" class="hint" style="color: var(--danger, #b3261e)">
            Las contraseñas no coinciden
          </span>
        </div>

        <button
          class="btn btn-primary"
          type="submit"
          :disabled="busy || mismatch"
          style="width: 100%; margin-top: 8px"
        >
          <span v-if="busy" class="spinner" aria-hidden="true" />
          {{ busy ? 'Guardando…' : 'Restablecer contraseña' }}
        </button>
      </form>

      <p style="text-align: center" class="small secondary">
        <NuxtLink to="/login">Volver a ingresar</NuxtLink>
      </p>
    </div>
  </div>
</template>

<style scoped>
.login-page { position: relative; }
.login-page .guilloche { position: fixed; inset: 0; }
.login-box { position: relative; max-width: 420px; margin: 48px auto 0; }
</style>
