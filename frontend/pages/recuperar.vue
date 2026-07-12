<script setup lang="ts">
const { forgotPassword } = useApi()
const toast = useToast()

const email = ref('')
const busy = ref(false)
const sent = ref(false)

async function submit() {
  busy.value = true

  try {
    await forgotPassword(email.value)
    sent.value = true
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
        <h1>Recuperar contraseña</h1>
        <p class="secondary small" style="margin: 4px 0 0">
          Le enviaremos un enlace de recuperación por correo
        </p>
      </div>

      <div v-if="sent" class="card" style="padding: 32px; text-align: center">
        <AppIcon name="mail" :size="32" aria-hidden="true" />
        <p style="margin: 16px 0 8px"><strong>Revise su correo</strong></p>
        <p class="secondary small" style="margin: 0">
          Si <strong>{{ email }}</strong> está registrado, recibirá un enlace
          para restablecer su contraseña. El enlace vence en 15 minutos y solo
          puede usarse una vez.
        </p>
      </div>

      <form v-else class="card" style="padding: 32px" @submit.prevent="submit">
        <div class="field">
          <label for="email">Correo electrónico</label>
          <input
            id="email"
            v-model="email"
            class="input"
            type="email"
            required
            maxlength="255"
            autocomplete="email"
          />
          <span class="hint">El correo con el que se registró</span>
        </div>

        <button class="btn btn-primary" type="submit" :disabled="busy" style="width: 100%; margin-top: 8px">
          <span v-if="busy" class="spinner" aria-hidden="true" />
          {{ busy ? 'Enviando…' : 'Enviar enlace' }}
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
