<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import ApiStatus from '../components/ApiStatus.vue'

const { t } = useI18n()
</script>

<template>
  <main class="mx-auto max-w-3xl space-y-6 p-8">
    <header>
      <h1 class="text-3xl font-bold tracking-tight">PRNT.CZ</h1>
      <p class="text-neutral-600">{{ t('tagline') }}</p>
    </header>
    <ApiStatus />
  </main>
</template>
