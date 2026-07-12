<script setup lang="ts">
const { toasts, dismiss, pause, resume } = useToast()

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

    <div class="toasts" role="status" aria-live="polite" @mouseenter="pause()" @mouseleave="resume()">
      <TransitionGroup name="toast">
        <div v-for="t in toasts" :key="t.id" class="toast" :class="t.kind">
          <AppIcon :name="t.kind === 'error' ? 'x-circle' : t.kind === 'success' ? 'check-circle' : 'shield'" :size="20" />
          <span class="toast-message">{{ t.message }}</span>
          <button type="button" class="toast-close" aria-label="Cerrar notificación" @click="dismiss(t.id)">
            <AppIcon name="x" :size="16" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </div>
</template>
