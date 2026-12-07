<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import type { Locale } from '../i18n'

defineProps<{ dark?: boolean }>()
const { t, locale } = useI18n()
const locales: Locale[] = ['cs', 'en']
</script>

<template>
  <div
    class="flex h-10 items-center rounded-full p-1 text-xs font-semibold"
    :class="dark ? 'bg-white/10' : 'bg-white/70 backdrop-blur'"
    role="group"
    :aria-label="t('nav.language')"
  >
    <button
      v-for="l in locales"
      :key="l"
      class="h-8 rounded-full px-3 transition"
      :class="
        locale === l
          ? dark ? 'bg-white text-night' : 'bg-ink text-white'
          : dark ? 'text-white/70 hover:text-white' : 'text-neutral-600 hover:text-ink'
      "
      :aria-pressed="locale === l"
      @click="locale = l"
    >
      {{ l.toUpperCase() }}
    </button>
  </div>
</template>
