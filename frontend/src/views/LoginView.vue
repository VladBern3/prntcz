<script setup lang="ts">
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'

import { ApiError } from '../api/http'
import { useSession } from '../stores/session'

const { t } = useI18n()
const router = useRouter()
const route = useRoute()
const session = useSession()
const mode = ref<'login' | 'register'>('login')
const email = ref('')
const password = ref('')
const error = ref<string | null>(null)
const busy = ref(false)

async function submit() {
  busy.value = true
  error.value = null
  try {
    if (mode.value === 'login') await session.login(email.value, password.value)
    else await session.register(email.value, password.value)
    // Only same-site paths: never redirect to another origin.
    const next = typeof route.query.next === 'string' && /^\/(?![/\\])/.test(route.query.next) ? route.query.next : '/'
    router.push(next)
  } catch (e) {
    const status = e instanceof ApiError ? e.status : 0
    error.value = status === 401 ? t('auth.invalid') : status === 409 ? t('auth.taken') : t('auth.error')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main class="page max-w-md">
    <h1 class="page-title mb-6">{{ mode === 'login' ? t('auth.login') : t('auth.register') }}</h1>
    <form class="card space-y-4" @submit.prevent="submit">
      <label class="block">
        <span class="text-sm">{{ t('auth.email') }}</span>
        <input v-model="email" type="email" required autocomplete="email" class="field mt-1 w-full">
      </label>
      <label class="block">
        <span class="text-sm">{{ t('auth.password') }}</span>
        <input
          v-model="password"
          type="password"
          required
          minlength="8"
          maxlength="128"
          :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
          class="field mt-1 w-full"
        >
      </label>
      <p class="text-xs text-neutral-500">{{ t('auth.keepDesigns') }}</p>
      <p v-if="error" class="text-sm text-red-700" role="alert">{{ error }}</p>
      <button type="submit" :disabled="busy" class="btn-primary w-full">
        {{ mode === 'login' ? t('auth.submitLogin') : t('auth.submitRegister') }}
      </button>
    </form>
    <button class="mt-4 text-sm underline hover:text-coral" @click="mode = mode === 'login' ? 'register' : 'login'">
      {{ mode === 'login' ? t('auth.switchToRegister') : t('auth.switchToLogin') }}
    </button>
  </main>
</template>
