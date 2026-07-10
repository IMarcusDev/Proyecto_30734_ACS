<script setup lang="ts">
const { toasts } = useToast()

// Tema dual: claro por defecto (UI_DESIGN §3), oscuro como opción persistida
onMounted(() => {
  const theme = localStorage.getItem('theme')

  if (theme === 'dark') {
    document.documentElement.dataset.theme = 'dark'
  }
})
</script>

<template>
  <div>
    <NuxtLayout>
      <NuxtPage />
    </NuxtLayout>

    <div class="toasts" role="status" aria-live="polite">
      <div v-for="t in toasts" :key="t.id" class="toast" :class="t.kind">
        <AppIcon :name="t.kind === 'error' ? 'x-circle' : t.kind === 'success' ? 'check-circle' : 'shield'" />
        <span class="small">{{ t.message }}</span>
      </div>
    </div>
  </div>
</template>
