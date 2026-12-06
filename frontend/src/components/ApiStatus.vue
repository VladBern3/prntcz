<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { fetchReadiness, type Readiness } from '../api/health'

const { t } = useI18n()
const state = ref<'loading' | 'error' | Readiness>('loading')
const controller = new AbortController()

onMounted(async () => {
  try {
    state.value = await fetchReadiness(controller.signal)
  } catch {
    if (!controller.signal.aborted) state.value = 'error'
  }
})
onUnmounted(() => controller.abort())

const badge: Record<string, string> = {
  ok: 'bg-emerald-100 text-emerald-800',
  degraded: 'bg-amber-100 text-amber-800',
  unavailable: 'bg-red-100 text-red-800',
}
</script>

<template>
  <section class="rounded-xl border border-neutral-200 p-4" data-testid="api-status">
    <h2 class="mb-2 font-semibold">{{ t('status.title') }}</h2>
    <p v-if="state === 'loading'">{{ t('status.loading') }}</p>
    <p v-else-if="state === 'error'" class="text-red-700">{{ t('status.error') }}</p>
    <template v-else>
      <span :class="['rounded px-2 py-0.5 text-sm', badge[state.status]]" data-testid="overall">
        {{ t(`status.${state.status}`) }}
      </span>
      <ul class="mt-3 space-y-1 text-sm">
        <li v-for="(value, name) in state.components" :key="name">
          <code>{{ name }}</code>: {{ value }}
        </li>
      </ul>
    </template>
  </section>
</template>
