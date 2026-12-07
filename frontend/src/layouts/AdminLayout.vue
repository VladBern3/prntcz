<script setup lang="ts">
/**
 * The admin area (today `/admin/*`, later the root of admin.prnt.cz): dark sidebar, no shop
 * header/footer and no prnter chat (admin operations stay outside the public assistant).
 */
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'

import { isAdminHost, shopHref } from '../admin/host'
import type { Permission } from '../api/types'
import LangSwitch from '../components/LangSwitch.vue'
import WordmarkLogo from '../components/WordmarkLogo.vue'
import { useSession } from '../stores/session'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const session = useSession()
const onAdminHost = isAdminHost()
const bare = computed(() => route.meta.public === true) // the admin sign-in page

/** Sections the signed-in staff member may open (the API checks the same permissions). */
const NAV: { to: string; label: string; perm: Permission; active: string[] }[] = [
  { to: 'admin', label: 'admin.ordersTitle', perm: 'orders.view', active: ['admin', 'admin-order'] },
  { to: 'admin-chats', label: 'chats.nav', perm: 'chats.view', active: ['admin-chats', 'admin-chat'] },
  { to: 'admin-knowledge', label: 'knowledge.nav', perm: 'knowledge.manage', active: ['admin-knowledge', 'admin-knowledge-doc'] },
  { to: 'admin-users', label: 'users.nav', perm: 'users.view', active: ['admin-users'] },
]
const nav = computed(() => NAV.filter((i) => session.can(i.perm)))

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
            v-for="item in nav"
            :key="item.to"
            :to="{ name: item.to }"
            class="rounded-xl px-3 py-2 text-sm text-white/80 transition hover:bg-white/10 hover:text-white"
            :class="item.active.includes(String(route.name)) ? 'bg-white/10 font-semibold text-white' : ''"
          >
            {{ t(item.label) }}
          </RouterLink>
        </nav>
        <div class="mt-auto space-y-3 text-sm">
          <LangSwitch dark />
          <p class="truncate text-white/60" :title="session.me?.email ?? ''">{{ session.me?.email }}</p>
          <p v-if="session.me" class="text-xs text-white/50" data-testid="admin-role">{{ t(`roles.${session.me.role}.name`) }}</p>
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
