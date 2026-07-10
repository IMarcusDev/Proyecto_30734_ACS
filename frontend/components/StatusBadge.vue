<script setup lang="ts">
// Patrón de UI_DESIGN §9: siempre color + icono + etiqueta de texto
const props = defineProps<{ status: string }>()

const MAP: Record<string, { cls: string; icon: string; label: string }> = {
  valid: { cls: 'badge-success', icon: 'check-circle', label: 'Válido' },
  invalid: { cls: 'badge-danger', icon: 'x-circle', label: 'Inválido' },
  expired: { cls: 'badge-expired', icon: 'clock', label: 'Expirado' },
  revoked: { cls: 'badge-revoked', icon: 'ban', label: 'Revocado' },
  expiring: { cls: 'badge-warning', icon: 'alert-triangle', label: 'Expira pronto' },
  signed: { cls: 'badge-success', icon: 'pen', label: 'Firmado' },
  unsigned: { cls: 'badge-muted', icon: 'file', label: 'Sin firmar' },
}

const info = computed(() => MAP[props.status] ?? MAP.invalid)
</script>

<template>
  <span class="badge" :class="info.cls">
    <AppIcon :name="info.icon" :size="14" />
    {{ info.label }}
  </span>
</template>
