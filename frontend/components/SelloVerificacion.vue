<script setup lang="ts">
// El sello (UI_DESIGN_SYSTEM §7.1): firma visual del sistema. Hereda el color
// semántico vía currentColor; aparece solo en veredictos y como marca de agua.
const props = defineProps<{ status?: 'ok' | 'bad' | 'revoked' | 'neutral'; size?: number }>()

const uid = useId()

const WORD: Record<string, string> = {
  ok: 'VERIFICADO',
  bad: 'NO VÁLIDO',
  revoked: 'REVOCADO',
  neutral: 'SIN FIRMA',
}

// Trazos centrados en 24x24 (mismo lenguaje que AppIcon)
const CENTER: Record<string, string> = {
  ok: 'M20 6 9 17l-5-5',
  bad: 'M18 6 6 18 M6 6l12 12',
  revoked: 'M4.9 4.9l14.2 14.2',
  neutral: 'M5 12h14',
}

const status = computed(() => props.status ?? 'ok')
// Compuesto para llenar el anillo (~46 caracteres) sin cortar palabras en la costura
const ringText = computed(() => `${WORD[status.value]} · CA RAÍZ SIMULADA · ${WORD[status.value]} ·`)
</script>

<template>
  <svg
    :width="props.size ?? 148"
    :height="props.size ?? 148"
    viewBox="0 0 160 160"
    fill="none"
    aria-hidden="true"
  >
    <circle cx="80" cy="80" r="76" stroke="currentColor" stroke-width="2.5" />
    <circle cx="80" cy="80" r="70" stroke="currentColor" stroke-width="1" />
    <circle cx="80" cy="80" r="46" stroke="currentColor" stroke-width="1" stroke-dasharray="2.5 5" />
    <path :id="`ring-${uid}`" d="M 80 22 A 58 58 0 1 1 79.99 22" fill="none" />
    <text
      fill="currentColor"
      font-size="9.5"
      font-weight="600"
      letter-spacing="2.2"
      style="font-family: var(--font-mono)"
    >
      <textPath :href="`#ring-${uid}`">{{ ringText }}</textPath>
    </text>
    <g transform="translate(80 80) scale(1.9) translate(-12 -12)">
      <path
        :d="CENTER[status]"
        stroke="currentColor"
        stroke-width="2.2"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
    </g>
  </svg>
</template>
