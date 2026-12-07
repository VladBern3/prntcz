<script setup lang="ts">
/** Admin sign-in (today `/admin/login`, later admin.prnt.cz/login). Only admin accounts get in. */
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'

import { ApiError } from '../../api/http'
import WordmarkLogo from '../../components/WordmarkLogo.vue'
import { useSession } from '../../stores/session'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const session = useSession()

const email = ref('')
const password = ref('')
const busy = ref(false)
const error = ref<string | null>(null)

/** Only same-site paths inside the admin (no `//host` or `/\host` tricks). */
function safeNext(): string | null {
  const next = route.query.next
  return typeof next === 'string' && /^\/(?![/\\])/.test(next) ? next : null
}

async function submit() {
  if (busy.value) return
  busy.value = true
  error.value = null
  try {
    await session.login(email.value, password.value)
    if (session.me?.role !== 'admin') {
      await session.logout()
      error.value = t('admin.notAdmin')
      return
    }
    await router.replace(safeNext() ?? { name: 'admin' })
  } catch (e) {
    error.value = e instanceof ApiError && e.status === 401 ? t('auth.invalid') : t('auth.error')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main class="flex min-h-screen items-center justify-center bg-night px-6">
    <div class="w-full max-w-sm">
      <div class="mb-8 flex items-end justify-center gap-2 text-white">
        <span class="w-36"><WordmarkLogo /></span>
        <span class="mb-1 rounded-full bg-coral px-2 py-0.5 text-[10px] font-bold tracking-wider uppercase">admin</span>
      </div>
      <form class="card space-y-4" data-testid="admin-login" @submit.prevent="submit">
        <h1 class="text-2xl font-bold">{{ t('admin.signIn') }}</h1>
        <label class="block">
          <span class="text-sm">{{ t('auth.email') }}</span>
          <input v-model="email" name="email" type="email" required autocomplete="username" class="field mt-1 w-full">
        </label>
        <label class="block">
          <span class="text-sm">{{ t('auth.password') }}</span>
          <input v-model="password" name="password" type="password" required autocomplete="current-password" class="field mt-1 w-full">
        </label>
        <p v-if="error" class="text-sm text-red-700" role="alert">{{ error }}</p>
        <button type="submit" :disabled="busy" class="btn-primary w-full">{{ t('auth.submitLogin') }}</button>
      </form>
    </div>
  </main>
</template>
