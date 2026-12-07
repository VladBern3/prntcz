<script setup lang="ts">
/** The shop: header, page transitions, footer and the prnter chat. */
import { computed, onBeforeUnmount, watchEffect } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import ChatWidget from '../chat/ChatWidget.vue'
import AccountMenu from '../components/AccountMenu.vue'
import LangSwitch from '../components/LangSwitch.vue'
import WordmarkLogo from '../components/WordmarkLogo.vue'

const { t } = useI18n()
const year = new Date().getFullYear()
const route = useRoute()
const isHome = computed(() => route.name === 'catalog')

// The wash lives on <html> so it also paints the reserved scrollbar gutter.
watchEffect(() => {
  const html = document.documentElement
  html.classList.toggle('wash-hero', isHome.value)
  html.classList.toggle('wash-page', !isHome.value)
})
onBeforeUnmount(() => document.documentElement.classList.remove('wash-hero', 'wash-page'))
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
      </nav>
      <div class="flex items-center gap-3">
        <LangSwitch />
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
