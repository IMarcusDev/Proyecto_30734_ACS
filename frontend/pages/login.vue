<script setup lang="ts">
const { login, register } = useApi()
const toast = useToast()
const router = useRouter()

const mode = ref<'login' | 'register'>('login')
const username = ref('')
const password = ref('')
const name = ref('')
const email = ref('')
const busy = ref(false)
const showPassword = ref(false)

async function submit() {
  busy.value = true

  try {
    if (mode.value === 'register') {
      await register(username.value, password.value, name.value, email.value)
      toast.success('Cuenta creada, ahora puede ingresar')
      mode.value = 'login'
    } else {
      await login(username.value, password.value)
      router.push('/documentos')
    }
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
        <h1>{{ mode === 'login' ? 'Ingresar' : 'Crear cuenta' }}</h1>
        <p class="secondary small" style="margin: 4px 0 0">
          Firma digital y validación criptográfica
        </p>
      </div>

      <form class="card" style="padding: 32px" @submit.prevent="submit">
        <div v-if="mode === 'register'" class="field">
          <label for="name">Nombre</label>
          <input id="name" v-model="name" class="input" required maxlength="30" autocomplete="name" />
        </div>

        <div v-if="mode === 'register'" class="field">
          <label for="email">Correo electrónico</label>
          <input id="email" v-model="email" class="input" type="email" required maxlength="255" autocomplete="email" />
          <span class="hint">Se usa para recuperar la contraseña</span>
        </div>

        <div class="field">
          <label for="username">Usuario</label>
          <input id="username" v-model="username" class="input" required minlength="3" autocomplete="username" />
        </div>

        <div class="field">
          <label for="password">Contraseña</label>
          <div class="input-group">
            <input
              id="password"
              v-model="password"
              class="input"
              :type="showPassword ? 'text' : 'password'"
              required
              minlength="8"
              :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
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
          <span v-if="mode === 'register'" class="hint">Mínimo 8 caracteres</span>
        </div>

        <button class="btn btn-primary" type="submit" :disabled="busy" style="width: 100%; margin-top: 8px">
          <span v-if="busy" class="spinner" aria-hidden="true" />
          {{ busy ? (mode === 'login' ? 'Ingresando…' : 'Creando cuenta…') : mode === 'login' ? 'Ingresar' : 'Crear cuenta' }}
        </button>
      </form>

      <p style="text-align: center" class="small secondary">
        <template v-if="mode === 'login'">
          ¿Sin cuenta?
          <a href="#" @click.prevent="mode = 'register'">Cree una</a>
          ·
          <NuxtLink to="/recuperar">¿Olvidó su contraseña?</NuxtLink>
        </template>
        <template v-else>
          ¿Ya tiene cuenta?
          <a href="#" @click.prevent="mode = 'login'">Ingrese</a>
        </template>
      </p>
    </div>
  </div>
</template>

<style scoped>
.login-page { position: relative; }
.login-page .guilloche { position: fixed; inset: 0; }
.login-box { position: relative; max-width: 420px; margin: 48px auto 0; }
</style>
