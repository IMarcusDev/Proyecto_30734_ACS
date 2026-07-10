<script setup lang="ts">
const { isLoggedIn } = useApi()

onMounted(() => {
  navigateTo(isLoggedIn.value ? '/documentos' : '/login')
})
</script>

<template>
  <div class="card" style="text-align: center">
    <p class="muted">Redirigiendo…</p>
  </div>
</template>
