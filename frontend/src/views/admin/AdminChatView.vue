<script setup lang="ts">
/**
 * One prnter conversation as the customer saw it, with a trace under every answer: cost, tokens,
 * latency, tools, retrieved knowledge and guard flags; plus the customer's orders (M12).
 * Opening a conversation is audit-logged by the API.
 */
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import { api, ApiError } from '../../api/http'
import type { ChatDetail, TurnTrace } from '../../api/types'
import StatusBadge from '../../components/StatusBadge.vue'
import { formatPrice } from '../../composables/useLocalized'
import { count, ms, usd } from './format'

const { t, locale } = useI18n()
const route = useRoute()

const chat = ref<ChatDetail | null>(null)
const error = ref<string | null>(null)
const open = ref<Set<number>>(new Set())

onMounted(async () => {
  try {
    chat.value = await api<ChatDetail>(`/admin/chats/${route.params.id}`)
  } catch (e) {
    error.value = e instanceof ApiError && e.status === 404 ? t('chats.notFound') : t('admin.loadError')
  }
})

const tokens = computed(() =>
  (chat.value?.messages ?? []).reduce(
    (s, m) => s + (m.trace ? m.trace.input_tokens + m.trace.output_tokens + m.trace.cache_read_tokens + m.trace.cache_write_tokens : 0),
    0,
  ),
)

function toggle(id: number) {
  const next = new Set(open.value)
  if (next.has(id)) next.delete(id)
  else next.add(id)
  open.value = next
}

const date = (iso: string) =>
  new Date(iso).toLocaleString(locale.value === 'cs' ? 'cs-CZ' : 'en-GB', { dateStyle: 'medium', timeStyle: 'short' })
const time = (iso: string) =>
  new Date(iso).toLocaleTimeString(locale.value === 'cs' ? 'cs-CZ' : 'en-GB', { hour: '2-digit', minute: '2-digit' })

function outcomeClass(tr: TurnTrace) {
  if (tr.outcome === 'error') return 'bg-red-100 text-red-700'
  if (tr.outcome === 'blocked' || tr.guard?.blocked) return 'bg-amber-100 text-amber-800'
  if (tr.outcome === 'end_turn') return 'bg-emerald-100 text-emerald-800'
  return 'bg-neutral-100 text-neutral-700'
}
</script>

<template>
  <main class="page max-w-6xl space-y-6">
    <RouterLink :to="{ name: 'admin-chats' }" class="text-sm hover:text-coral">← {{ t('chats.back') }}</RouterLink>
    <p v-if="error" class="text-red-700" role="alert">{{ error }}</p>

    <template v-if="chat">
      <header class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 class="page-title">{{ chat.summary.customer ?? t('admin.guest') }}</h1>
          <p class="mt-1 text-sm text-neutral-500">
            {{ date(chat.summary.started_at) }} – {{ date(chat.summary.last_at) }} · {{ chat.prompt_version }}
          </p>
        </div>
        <dl class="flex flex-wrap gap-3 text-sm" data-testid="chat-stats">
          <div class="card px-4 py-3">
            <dt class="text-xs text-neutral-500">{{ t('chats.cost') }}</dt>
            <dd class="text-xl font-bold">{{ usd(chat.summary.cost_usd) }}</dd>
          </div>
          <div class="card px-4 py-3">
            <dt class="text-xs text-neutral-500">{{ t('chats.answersLabel') }}</dt>
            <dd class="text-xl font-bold">{{ chat.summary.turns }}</dd>
          </div>
          <div class="card px-4 py-3">
            <dt class="text-xs text-neutral-500">{{ t('chats.tokens') }}</dt>
            <dd class="text-xl font-bold">{{ count(tokens) }}</dd>
          </div>
        </dl>
      </header>

      <div class="grid items-start gap-6 lg:grid-cols-[1fr_18rem]">
        <!-- Conversation with traces -->
        <ol class="space-y-4" data-testid="messages">
          <li v-for="m in chat.messages" :key="m.id" :class="m.role === 'user' ? 'pr-12' : 'pl-12'">
            <div class="mb-1 flex items-center gap-2 text-xs text-neutral-500" :class="m.role === 'assistant' ? 'justify-end' : ''">
              <span class="font-semibold">{{ m.role === 'user' ? (chat.summary.customer ?? t('admin.guest')) : 'prnter' }}</span>
              <span>{{ time(m.created_at) }}</span>
            </div>
            <div
              class="rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap"
              :class="m.role === 'user' ? 'bg-white ring-1 ring-neutral-200' : 'bg-sky-soft'"
            >
              {{ m.content }}
            </div>

            <div v-if="m.trace" class="mt-2 rounded-xl bg-white text-xs ring-1 ring-neutral-100" data-testid="trace">
              <button class="flex w-full flex-wrap items-center gap-x-3 gap-y-1 px-3 py-2 text-left" :aria-expanded="open.has(m.id)" @click="toggle(m.id)">
                <span class="rounded-full px-2 py-0.5 font-semibold" :class="outcomeClass(m.trace)">{{ m.trace.error ?? m.trace.outcome ?? '?' }}</span>
                <span class="font-semibold">{{ m.trace.cost_usd === null ? '–' : usd(m.trace.cost_usd) }}</span>
                <span class="text-neutral-500">
                  {{ t('chats.in') }} {{ count(m.trace.input_tokens) }} · {{ t('chats.out') }} {{ count(m.trace.output_tokens) }}
                  <template v-if="m.trace.cache_read_tokens"> · {{ t('chats.cache') }} {{ count(m.trace.cache_read_tokens) }}</template>
                </span>
                <span class="text-neutral-500">{{ ms(m.trace.latency_ms) }}</span>
                <span
                  v-for="(tool, i) in m.trace.tools"
                  :key="i"
                  class="rounded-full px-2 py-0.5"
                  :class="tool.ok ? 'bg-neutral-100 text-neutral-700' : 'bg-red-100 text-red-700'"
                >{{ tool.ok ? '✓' : '✗' }} {{ tool.name }}</span>
                <span v-if="m.trace.guard?.blocked" class="rounded-full bg-amber-100 px-2 py-0.5 text-amber-800">{{ t('chats.flags.blocked') }}</span>
                <span class="ml-auto text-neutral-400">{{ open.has(m.id) ? '▴' : '▾' }}</span>
              </button>
              <dl v-if="open.has(m.id)" class="grid gap-x-6 gap-y-2 border-t border-neutral-100 px-3 py-3 sm:grid-cols-2" data-testid="trace-detail">
                <div><dt class="text-neutral-500">{{ t('chats.model') }}</dt><dd>{{ m.trace.model ?? '–' }} · {{ m.trace.prompt ?? '–' }}</dd></div>
                <div>
                  <dt class="text-neutral-500">{{ t('chats.timing') }}</dt>
                  <dd>{{ t('chats.firstToken') }} {{ ms(m.trace.first_token_ms) }} · {{ t('chats.total') }} {{ ms(m.trace.latency_ms) }} · {{ t('chats.steps', { n: m.trace.steps }) }}</dd>
                </div>
                <div>
                  <dt class="text-neutral-500">{{ t('chats.tokens') }}</dt>
                  <dd>
                    {{ t('chats.in') }} {{ count(m.trace.input_tokens) }} · {{ t('chats.out') }} {{ count(m.trace.output_tokens) }} ·
                    {{ t('chats.cacheRead') }} {{ count(m.trace.cache_read_tokens) }} · {{ t('chats.cacheWrite') }} {{ count(m.trace.cache_write_tokens) }}
                  </dd>
                </div>
                <div>
                  <dt class="text-neutral-500">{{ t('chats.tools') }}</dt>
                  <dd v-if="m.trace.tools.length">
                    <span v-for="(tool, i) in m.trace.tools" :key="i" class="block">
                      {{ tool.name }}: {{ tool.ok ? 'ok' : tool.error ?? 'error' }}<template v-if="tool.authz === 'denied'"> ({{ t('chats.denied') }})</template>
                      <template v-if="tool.latency_ms != null"> · {{ ms(tool.latency_ms) }}</template>
                    </span>
                  </dd>
                  <dd v-else>–</dd>
                </div>
                <div>
                  <dt class="text-neutral-500">{{ t('chats.knowledge') }}</dt>
                  <dd>
                    {{ m.trace.retrieval?.status ?? '–' }}
                    <span v-for="c in m.trace.retrieval?.chunks ?? []" :key="c.id" class="mr-2 font-mono">{{ c.id }} ({{ c.score.toFixed(2) }})</span>
                  </dd>
                </div>
                <div>
                  <dt class="text-neutral-500">{{ t('chats.sources') }}</dt>
                  <dd v-if="m.trace.sources.length">
                    <span v-for="s in m.trace.sources" :key="s.id" class="block">{{ s.id }} — {{ s.question ?? s.title }}</span>
                  </dd>
                  <dd v-else>–</dd>
                </div>
                <div>
                  <dt class="text-neutral-500">{{ t('chats.guard') }}</dt>
                  <dd>
                    {{ t('chats.inputFlags') }}: {{ m.trace.guard?.input?.length ? m.trace.guard.input.join(', ') : '–' }} ·
                    {{ t('chats.blockedBy') }}: {{ m.trace.guard?.blocked ?? '–' }}
                  </dd>
                </div>
                <div>
                  <dt class="text-neutral-500">{{ t('chats.other') }}</dt>
                  <dd>
                    {{ t('chats.proposals', { n: m.trace.proposals }) }}<template v-if="m.trace.fallback_used"> · {{ t('chats.fallback') }}</template>
                    <template v-if="m.trace.trace_id"> · Langfuse <span class="font-mono">{{ m.trace.trace_id }}</span></template>
                  </dd>
                </div>
              </dl>
            </div>
          </li>
        </ol>

        <!-- The customer's orders -->
        <aside class="card space-y-3 lg:sticky lg:top-6" data-testid="chat-orders">
          <h2 class="font-semibold">{{ t('chats.customerOrders') }}</h2>
          <p v-if="!chat.orders.length" class="text-sm text-neutral-500">{{ t('chats.noOrders') }}</p>
          <RouterLink
            v-for="o in chat.orders"
            :key="o.id"
            :to="{ name: 'admin-order', params: { id: o.id } }"
            class="block rounded-xl bg-card px-3 py-2 text-sm transition hover:ring-2 hover:ring-coral"
          >
            <span class="flex items-center justify-between gap-2">
              <strong>#{{ o.number }}</strong>
              <StatusBadge :status="o.status" />
            </span>
            <span class="mt-1 flex justify-between text-xs text-neutral-500">
              <span>{{ date(o.created_at) }}</span>
              <span>{{ formatPrice(o.total_minor, o.currency, locale) }}</span>
            </span>
          </RouterLink>
          <p class="border-t border-neutral-100 pt-3 text-xs text-neutral-500">{{ t('chats.audited') }}</p>
        </aside>
      </div>
    </template>
  </main>
</template>
