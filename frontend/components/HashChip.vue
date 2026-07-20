<script setup lang="ts">
const props = defineProps<{ value: string; truncate?: boolean }>()

const copied = ref(false)
let timer: ReturnType<typeof setTimeout> | undefined

const display = computed(() => {
  const v = props.value

  if (props.truncate && v.length > 20) return `${v.slice(0, 8)}…${v.slice(-8)}`

  return v.replace(/(.{8})(?=.)/g, '$1 ')
})

async function copy() {
  await navigator.clipboard.writeText(props.value)
  copied.value = true
  clearTimeout(timer)
  timer = setTimeout(() => { copied.value = false }, 1500)
}

onUnmounted(() => clearTimeout(timer))
</script>

<template>
  <span class="hash-chip" :title="props.value">
    <code>{{ display }}</code>
    <button type="button" :aria-label="copied ? 'Copiado' : 'Copiar valor completo'" @click="copy">
      <AppIcon :name="copied ? 'check' : 'copy'" :size="13" :class="{ copied }" />
    </button>
  </span>
</template>
