<script setup lang="ts">
const { login, register } = useApi()
const toast = useToast()
const router = useRouter()

const mode = ref<'login' | 'register'>('login')
const username = ref('')
const password = ref('')
const name = ref('')
const busy = ref(false)

async function submit() {
  busy.value = true

  try {
    if (mode.value === 'register') {
      await register(username.value, password.value, name.value)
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
  <div style="max-width: 420px; margin: 48px auto">
    <div style="text-align: center; margin-bottom: 24px">
      <h1>{{ mode === 'login' ? 'Ingresar' : 'Crear cuenta' }}</h1>
      <p class="secondary small">Plataforma de firma digital y validación criptográfica</p>
    </div>

    <form class="card" @submit.prevent="submit">
      <div v-if="mode === 'register'" class="field">
        <label for="name">Nombre</label>
        <input id="name" v-model="name" class="input" required maxlength="30" autocomplete="name" />
      </div>

      <div class="field">
        <label for="username">Usuario</label>
        <input id="username" v-model="username" class="input" required minlength="3" autocomplete="username" />
      </div>

      <div class="field">
        <label for="password">Contraseña</label>
        <input
          id="password"
          v-model="password"
          class="input"
          type="password"
          required
          minlength="8"
          :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
        />
        <span v-if="mode === 'register'" class="muted small">Mínimo 8 caracteres</span>
      </div>

      <button class="btn btn-primary" type="submit" :disabled="busy" style="width: 100%; justify-content: center">
        {{ mode === 'login' ? 'Ingresar' : 'Registrarse' }}
      </button>
    </form>

    <p style="text-align: center" class="small secondary">
      <template v-if="mode === 'login'">
        ¿Sin cuenta?
        <a href="#" @click.prevent="mode = 'register'">Regístrese</a>
      </template>
      <template v-else>
        ¿Ya tiene cuenta?
        <a href="#" @click.prevent="mode = 'login'">Ingrese</a>
      </template>
    </p>
  </div>
</template>
