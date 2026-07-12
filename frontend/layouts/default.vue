<script setup lang="ts">
const { isLoggedIn, role, logout } = useApi()
const router = useRouter()

const dark = ref(false)

onMounted(() => {
  dark.value = document.documentElement.dataset.theme === 'dark'
})

function toggleTheme() {
  dark.value = !dark.value
  document.documentElement.dataset.theme = dark.value ? 'dark' : ''
  localStorage.setItem('theme', dark.value ? 'dark' : 'light')
}

async function onLogout() {
  await logout()
  router.push('/login')
}
</script>

<template>
  <div>
    <nav class="nav glass" aria-label="Navegación principal">
      <div class="nav-inner">
        <NuxtLink to="/" class="nav-brand">
          <AppIcon name="shield" :size="20" />
          SelloDigital
        </NuxtLink>

        <template v-if="isLoggedIn">
          <NuxtLink to="/certificados" class="nav-link">
            <AppIcon name="medal" :size="16" /> Certificados
          </NuxtLink>
          <NuxtLink to="/documentos" class="nav-link">
            <AppIcon name="file-text" :size="16" /> Documentos
          </NuxtLink>
          <NuxtLink to="/cifrado" class="nav-link">
            <AppIcon name="lock" :size="16" /> Cifrado
          </NuxtLink>

          <!-- Auditoría y panel son exclusivos de admin -->
          <template v-if="role === 'admin'">
            <NuxtLink to="/admin" class="nav-link">
              <AppIcon name="shield" :size="16" /> Panel
            </NuxtLink>
            <NuxtLink to="/auditoria" class="nav-link">
              <AppIcon name="scroll-text" :size="16" /> Auditoría
            </NuxtLink>
          </template>
        </template>

        <div style="margin-left: auto" class="row">
          <button
            class="btn btn-secondary"
            type="button"
            :aria-label="dark ? 'Cambiar a tema claro' : 'Cambiar a tema oscuro'"
            @click="toggleTheme"
          >
            <AppIcon :name="dark ? 'sun' : 'moon'" :size="16" />
          </button>

          <span v-if="isLoggedIn && role === 'admin'" class="badge badge-muted">admin</span>

          <button v-if="isLoggedIn" class="btn btn-secondary" type="button" @click="onLogout">
            <AppIcon name="logout" :size="16" />
            Salir
          </button>

          <NuxtLink v-else to="/login" class="btn btn-primary" style="text-decoration: none">
            Ingresar
          </NuxtLink>
        </div>
      </div>
    </nav>

    <main class="container">
      <slot />
    </main>
  </div>
</template>
