<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { api } from '../api/http'

const { t } = useI18n()
const form = reactive({ name: '', email: '', phone: '', message: '', whatsapp_consent: false })
const state = ref<'idle' | 'sending' | 'sent' | 'error'>('idle')
const consentNeedsPhone = computed(() => form.whatsapp_consent && !form.phone.trim())

async function submit() {
  if (consentNeedsPhone.value) return
  state.value = 'sending'
  try {
    await api('/feedback', { json: { ...form, phone: form.phone.trim() || null } })
    state.value = 'sent'
  } catch {
    state.value = 'error'
  }
}
</script>

<template>
  <main class="mx-auto max-w-xl p-8">
    <h1 class="mb-6 text-2xl font-bold">{{ t('feedback.title') }}</h1>
    <p v-if="state === 'sent'" class="text-emerald-700" role="status" data-testid="sent">{{ t('feedback.sent') }}</p>
    <form v-else class="space-y-4" @submit.prevent="submit">
      <label class="block">
        <span class="text-sm">{{ t('feedback.name') }}</span>
        <input v-model="form.name" required maxlength="120" class="mt-1 w-full rounded border border-neutral-300 px-3 py-2" name="name">
      </label>
      <label class="block">
        <span class="text-sm">{{ t('feedback.email') }}</span>
        <input v-model="form.email" type="email" required class="mt-1 w-full rounded border border-neutral-300 px-3 py-2" name="email">
      </label>
      <label class="block">
        <span class="text-sm">{{ t('feedback.phone') }}</span>
        <input v-model="form.phone" type="tel" class="mt-1 w-full rounded border border-neutral-300 px-3 py-2" name="phone">
      </label>
      <label class="block">
        <span class="text-sm">{{ t('feedback.message') }}</span>
        <textarea v-model="form.message" required minlength="5" maxlength="5000" rows="5" class="mt-1 w-full rounded border border-neutral-300 px-3 py-2" name="message" />
      </label>
      <label class="flex items-start gap-2 text-sm">
        <input v-model="form.whatsapp_consent" type="checkbox" class="mt-1" name="whatsapp_consent">
        <span>{{ t('feedback.consent') }}</span>
      </label>
      <p v-if="consentNeedsPhone" class="text-sm text-red-700" data-testid="consent-error">{{ t('feedback.consentNeedsPhone') }}</p>
      <p v-if="state === 'error'" class="text-sm text-red-700" role="alert">{{ t('feedback.error') }}</p>
      <button
        type="submit"
        class="rounded-lg bg-neutral-900 px-5 py-2 text-white hover:bg-neutral-700 disabled:opacity-40"
        :disabled="state === 'sending' || consentNeedsPhone"
      >
        {{ t('feedback.send') }}
      </button>
    </form>
  </main>
</template>
