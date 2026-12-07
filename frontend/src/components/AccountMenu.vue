<script setup lang="ts">
/**
 * Header account control. Guests: a "Sign in" pill. Signed-in users: an avatar pill with the
 * initial that opens a small menu (email, My Studio, My data, admin link, sign out).
 */
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import { ADMIN_HOST, adminHref } from '../admin/host'
import { useSession } from '../stores/session'

const { t } = useI18n()
const session = useSession()
const route = useRoute()
const open = ref(false)
const root = ref<HTMLElement>()

const email = computed(() => session.me?.email ?? '')
const initial = computed(() => email.value.charAt(0).toUpperCase() || '?')

function onDocClick(e: MouseEvent) {
  if (open.value && root.value && !root.value.contains(e.target as Node)) open.value = false
}
function onKey(e: KeyboardEvent) {
  if (e.key === 'Escape') open.value = false
}
onMounted(() => {
  document.addEventListener('click', onDocClick)
  document.addEventListener('keydown', onKey)
})
onBeforeUnmount(() => {
  document.removeEventListener('click', onDocClick)
  document.removeEventListener('keydown', onKey)
})
watch(() => route.fullPath, () => (open.value = false))

async function logout() {
  open.value = false
  await session.logout()
}
</script>

<template>
  <div ref="root" class="relative">
    <RouterLink
      v-if="!email"
      to="/login"
      class="flex h-10 items-center gap-2 rounded-full bg-ink px-4 text-sm font-medium text-white transition hover:bg-neutral-800"
      data-testid="login-link"
    >
      <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
        <circle cx="12" cy="8" r="4" />
        <path d="M4 21c0-4 4-6 8-6s8 2 8 6" />
      </svg>
      {{ t('nav.login') }}
    </RouterLink>

    <template v-else>
      <button
        class="flex h-10 items-center gap-2 rounded-full bg-white/70 py-1 pr-3 pl-1 text-sm backdrop-blur transition hover:bg-white"
        :aria-expanded="open"
        aria-haspopup="menu"
        data-testid="account-button"
        @click="open = !open"
      >
        <span class="flex h-8 w-8 items-center justify-center rounded-full bg-coral font-bold text-white">{{ initial }}</span>
        <span class="hidden max-w-40 truncate sm:inline">{{ email }}</span>
        <svg viewBox="0 0 24 24" class="h-4 w-4 transition" :class="open ? 'rotate-180' : ''" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <path d="M6 9l6 6 6-6" />
        </svg>
      </button>
      <Transition name="pop">
        <div
          v-if="open"
          role="menu"
          class="absolute right-0 z-40 mt-2 w-64 origin-top-right overflow-hidden rounded-2xl bg-white text-sm shadow-[0_10px_30px_rgba(17,17,17,0.15)] ring-1 ring-neutral-100"
          data-testid="account-menu"
        >
          <div class="border-b border-neutral-100 px-4 py-3">
            <p class="text-xs text-neutral-500">{{ t('nav.signedInAs') }}</p>
            <p class="truncate font-medium">{{ email }}</p>
          </div>
          <RouterLink to="/studio" role="menuitem" class="block px-4 py-2.5 hover:bg-card">{{ t('nav.studio') }}</RouterLink>
          <RouterLink to="/privacy" role="menuitem" class="block px-4 py-2.5 hover:bg-card">{{ t('nav.privacy') }}</RouterLink>
          <template v-if="session.me?.role === 'admin'">
            <a v-if="ADMIN_HOST" :href="adminHref()" role="menuitem" class="block px-4 py-2.5 font-semibold text-coral hover:bg-card">
              {{ t('nav.admin') }} ↗
            </a>
            <RouterLink v-else :to="{ name: 'admin' }" role="menuitem" class="block px-4 py-2.5 font-semibold text-coral hover:bg-card">
              {{ t('nav.admin') }}
            </RouterLink>
          </template>
          <button role="menuitem" class="block w-full border-t border-neutral-100 px-4 py-2.5 text-left hover:bg-card" data-testid="logout" @click="logout">
            {{ t('nav.logout') }}
          </button>
        </div>
      </Transition>
    </template>
  </div>
</template>
