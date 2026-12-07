<script setup lang="ts">
import { onMounted } from 'vue'
import { useI18n } from 'vue-i18n'

import type { Locale } from './i18n'
import ChatWidget from './chat/ChatWidget.vue'
import { useSession } from './stores/session'

const { t, locale } = useI18n()
const session = useSession()
const locales: Locale[] = ['cs', 'en']

onMounted(() => {
  session.ensure().catch(() => {
    /* API down: ApiStatus on the catalog page shows it */
  })
})
</script>

<template>
  <div class="min-h-screen bg-white text-neutral-900">
    <nav class="flex items-center gap-4 border-b border-neutral-200 px-6 py-3 text-sm">
      <RouterLink to="/" class="font-bold">PRNT.CZ</RouterLink>
      <RouterLink to="/" class="hover:underline">{{ t('nav.catalog') }}</RouterLink>
      <RouterLink to="/studio" class="hover:underline">{{ t('nav.studio') }}</RouterLink>
      <RouterLink to="/feedback" class="hover:underline">{{ t('nav.feedback') }}</RouterLink>
      <RouterLink to="/privacy" class="hover:underline">{{ t('nav.privacy') }}</RouterLink>
      <RouterLink v-if="session.me?.role === 'admin'" to="/admin" class="font-semibold hover:underline">{{ t('nav.admin') }}</RouterLink>
      <span class="flex-1" />
      <template v-if="session.me?.email">
        <span class="text-neutral-500">{{ session.me.email }}</span>
        <button class="hover:underline" @click="session.logout()">{{ t('nav.logout') }}</button>
      </template>
      <RouterLink v-else to="/login" class="hover:underline">{{ t('nav.login') }}</RouterLink>
      <button
        v-for="l in locales"
        :key="l"
        :class="locale === l ? 'font-bold underline' : 'text-neutral-500'"
        @click="locale = l"
      >
        {{ l.toUpperCase() }}
      </button>
    </nav>
    <RouterView />
    <ChatWidget />
  </div>
</template>
