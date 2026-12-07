<script setup lang="ts">
import { computed, onMounted, watchEffect } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import type { Locale } from './i18n'
import ChatWidget from './chat/ChatWidget.vue'
import AccountMenu from './components/AccountMenu.vue'
import WordmarkLogo from './components/WordmarkLogo.vue'
import { useSession } from './stores/session'

const { t, locale } = useI18n()
const session = useSession()
const locales: Locale[] = ['cs', 'en']
const year = new Date().getFullYear()
const route = useRoute()
const isHome = computed(() => route.name === 'catalog')
watchEffect(() => {
  const html = document.documentElement
  html.classList.toggle('wash-hero', isHome.value)
  html.classList.toggle('wash-page', !isHome.value)
})

onMounted(() => {
  session.ensure().catch(() => {
    /* API down: ApiStatus on the catalog page shows it */
  })
})
</script>

<template>
  <div class="flex min-h-screen flex-col">
    <header class="mx-auto flex w-full max-w-6xl flex-wrap items-center justify-between gap-4 px-6 pt-4">
      <RouterLink to="/" class="w-36 shrink-0" :aria-label="t('nav.home')">
        <WordmarkLogo />
      </RouterLink>
      <nav
        class="order-last flex w-full flex-wrap items-center justify-center gap-x-6 gap-y-1 rounded-full bg-white/70 px-5 py-2.5 text-sm backdrop-blur lg:order-none lg:w-auto lg:min-w-[36rem]"
        :aria-label="t('nav.main')"
      >
        <RouterLink :to="{ name: 'catalog', hash: '#katalog' }" class="hover:text-coral">{{ t('nav.catalog') }}</RouterLink>
        <RouterLink to="/studio" class="hover:text-coral" active-class="font-semibold">{{ t('nav.studio') }}</RouterLink>
        <RouterLink to="/feedback" class="hover:text-coral" active-class="font-semibold">{{ t('nav.feedback') }}</RouterLink>
        <RouterLink to="/privacy" class="hover:text-coral" active-class="font-semibold">{{ t('nav.privacy') }}</RouterLink>
        <RouterLink v-if="session.me?.role === 'admin'" to="/admin" class="font-semibold text-coral hover:underline">{{ t('nav.admin') }}</RouterLink>
      </nav>
      <div class="flex items-center gap-3">
        <div class="flex h-10 items-center rounded-full bg-white/70 p-1 text-xs font-semibold backdrop-blur" role="group" :aria-label="t('nav.language')">
          <button
            v-for="l in locales"
            :key="l"
            class="h-8 rounded-full px-3 transition"
            :class="locale === l ? 'bg-ink text-white' : 'text-neutral-600 hover:text-ink'"
            :aria-pressed="locale === l"
            @click="locale = l"
          >
            {{ l.toUpperCase() }}
          </button>
        </div>
        <AccountMenu />
      </div>
    </header>

    <RouterView v-slot="{ Component, route: r }">
      <Transition name="page" mode="out-in">
        <component :is="Component" :key="r.path" class="flex-1" />
      </Transition>
    </RouterView>

    <footer class="mx-auto w-full max-w-6xl px-6 pb-8" :class="isHome ? 'mt-24' : 'mt-16'">
      <div v-if="isHome" class="text-coral">
        <WordmarkLogo big />
      </div>
      <div class="mt-8 flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-night px-8 py-6 text-sm text-white">
        <span>© {{ year }} prnt.cz</span>
        <span class="flex gap-6">
          <RouterLink to="/feedback" class="underline">{{ t('nav.feedback') }}</RouterLink>
          <RouterLink to="/privacy" class="underline">{{ t('nav.privacy') }}</RouterLink>
        </span>
      </div>
    </footer>

    <ChatWidget />
  </div>
</template>
