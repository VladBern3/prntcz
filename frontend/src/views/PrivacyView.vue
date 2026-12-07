<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { ApiError } from '../api/http'
import { useSession } from '../stores/session'

const { t } = useI18n()
const session = useSession()
const signedIn = computed(() => Boolean(session.me?.email))
const password = ref('')
const confirmed = ref(false)
const busy = ref(false)
const error = ref<string | null>(null)
const done = ref(false)

async function erase() {
  if (!confirmed.value || busy.value) return // Enter in the password field submits the form too
  busy.value = true
  error.value = null
  try {
    await session.erase(signedIn.value ? password.value : undefined)
    done.value = true
    // Fresh start: new guest session, empty chat and designer state.
    setTimeout(() => window.location.assign('/'), 1500)
  } catch (e) {
    const status = e instanceof ApiError ? e.status : 0
    error.value = status === 401 ? t('privacy.wrongPassword') : status === 403 ? t('privacy.admin') : t('privacy.error')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main class="page max-w-2xl space-y-6">
    <h1 class="page-title">{{ t('privacy.title') }}</h1>
    <p class="text-sm text-neutral-700">{{ t('privacy.intro') }}</p>

    <section class="card space-y-4 ring-red-200">
      <h2 class="font-semibold">{{ t('privacy.eraseTitle') }}</h2>
      <p v-if="done" class="text-sm text-green-700" role="status" data-testid="erased">{{ t('privacy.done') }}</p>
      <form v-else class="space-y-3" @submit.prevent="erase">
        <p class="text-sm">{{ signedIn ? t('privacy.eraseUser') : t('privacy.eraseGuest') }}</p>
        <label v-if="signedIn" class="block">
          <span class="text-sm">{{ t('privacy.password') }}</span>
          <input
            v-model="password"
            name="password"
            type="password"
            required
            autocomplete="current-password"
            class="field mt-1 w-full"
          >
        </label>
        <label class="flex items-center gap-2 text-sm">
          <input v-model="confirmed" name="confirm" type="checkbox">
          {{ t('privacy.confirm') }}
        </label>
        <p v-if="error" class="text-sm text-red-700" role="alert">{{ error }}</p>
        <button
          type="submit"
          :disabled="!confirmed || busy"
          class="inline-flex rounded-full bg-red-700 px-6 py-2.5 font-semibold text-white transition hover:bg-red-600 disabled:opacity-40"
        >
          {{ t('privacy.submit') }}
        </button>
      </form>
    </section>
  </main>
</template>
