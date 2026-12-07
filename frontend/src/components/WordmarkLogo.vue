<script setup lang="ts">
/** PRNT.CZ wordmark (Archivo 900 italic), as in the Juice design. Colour follows `currentColor`. */
defineProps<{ big?: boolean }>()
</script>

<template>
  <svg
    v-if="big"
    viewBox="0 0 1082 305"
    class="block h-auto w-full"
    fill="currentColor"
    aria-hidden="true"
  >
    <text x="0" y="265" font-family="Archivo, sans-serif" font-weight="900" font-style="italic" font-size="330" letter-spacing="-14">PRNT</text>
    <text x="895" y="295" font-family="Archivo, sans-serif" font-weight="900" font-style="italic" font-size="88" transform="rotate(-8 895 295)">CZ</text>
  </svg>
  <svg v-else viewBox="0 0 180 48" class="block h-auto w-full" fill="currentColor" role="img" aria-label="PRNT.CZ">
    <text x="0" y="38" font-family="Archivo, sans-serif" font-weight="900" font-style="italic" font-size="44" letter-spacing="-2">PRNT</text>
    <text x="136" y="45" font-family="Archivo, sans-serif" font-weight="900" font-style="italic" font-size="14" transform="rotate(-8 136 45)">CZ</text>
  </svg>
</template>
