<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { locale } = useI18n()
</script>

<template>
  <div class="min-h-screen bg-white text-neutral-900">
    <nav class="flex justify-end gap-2 p-4 text-sm">
      <button
        v-for="l in ['cs', 'en']"
        :key="l"
        :class="locale === l ? 'font-bold underline' : 'text-neutral-500'"
        @click="locale = l"
      >
        {{ l.toUpperCase() }}
      </button>
    </nav>
    <RouterView />
    <!-- M2: <ChatWidget /> (prnter, bottom-right) -->
  </div>
</template>
