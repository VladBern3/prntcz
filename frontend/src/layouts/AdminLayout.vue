<script setup lang="ts">
/**
 * The admin area (today `/admin/*`, later the root of admin.prnt.cz): dark sidebar, no shop
 * header/footer and no prnter chat (admin operations stay outside the public assistant).
 */
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'

import { isAdminHost, shopHref } from '../admin/host'
import LangSwitch from '../components/LangSwitch.vue'
import WordmarkLogo from '../components/WordmarkLogo.vue'
import { useSession } from '../stores/session'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const session = useSession()
const onAdminHost = isAdminHost()
const bare = computed(() => route.meta.public === true) // the admin sign-in page

async function logout() {
  await session.logout()
  await router.push({ name: 'admin-login' })
}
</script>

<template>
  <div class="min-h-screen bg-card">
    <RouterView v-if="bare" />
    <div v-else class="flex min-h-screen flex-col lg:flex-row">
      <aside class="flex shrink-0 flex-col gap-6 bg-night px-5 py-6 text-white lg:sticky lg:top-0 lg:h-screen lg:w-64" data-testid="admin-sidebar">
        <RouterLink :to="{ name: 'admin' }" class="flex items-end gap-2" :aria-label="t('admin.home')">
          <span class="w-28"><WordmarkLogo /></span>
          <span class="mb-1 rounded-full bg-coral px-2 py-0.5 text-[10px] font-bold tracking-wider uppercase">admin</span>
        </RouterLink>
        <nav class="flex gap-1 lg:flex-col" :aria-label="t('admin.nav')">
          <RouterLink
            :to="{ name: 'admin' }"
            class="rounded-xl px-3 py-2 text-sm text-white/80 transition hover:bg-white/10 hover:text-white"
            :class="route.name === 'admin' || route.name === 'admin-order' ? 'bg-white/10 font-semibold text-white' : ''"
          >
            {{ t('admin.ordersTitle') }}
          </RouterLink>
          <RouterLink
            :to="{ name: 'admin-chats' }"
            class="rounded-xl px-3 py-2 text-sm text-white/80 transition hover:bg-white/10 hover:text-white"
            :class="route.name === 'admin-chats' || route.name === 'admin-chat' ? 'bg-white/10 font-semibold text-white' : ''"
          >
            {{ t('chats.nav') }}
          </RouterLink>
          <RouterLink
            :to="{ name: 'admin-knowledge' }"
            class="rounded-xl px-3 py-2 text-sm text-white/80 transition hover:bg-white/10 hover:text-white"
            :class="route.name === 'admin-knowledge' || route.name === 'admin-knowledge-doc' ? 'bg-white/10 font-semibold text-white' : ''"
          >
            {{ t('knowledge.nav') }}
          </RouterLink>
        </nav>
        <div class="mt-auto space-y-3 text-sm">
          <LangSwitch dark />
          <p class="truncate text-white/60" :title="session.me?.email ?? ''">{{ session.me?.email }}</p>
          <div class="flex flex-wrap gap-4">
            <a :href="shopHref(onAdminHost)" class="text-white/80 hover:text-white">{{ t('admin.toShop') }} ↗</a>
            <button class="text-white/80 hover:text-white" data-testid="admin-logout" @click="logout">{{ t('nav.logout') }}</button>
          </div>
        </div>
      </aside>
      <div class="min-w-0 flex-1">
        <RouterView v-slot="{ Component, route: r }">
          <Transition name="page" mode="out-in">
            <component :is="Component" :key="r.path" />
          </Transition>
        </RouterView>
      </div>
    </div>
  </div>
</template>
