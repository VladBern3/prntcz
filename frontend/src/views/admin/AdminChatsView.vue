<script setup lang="ts">
/** prnter conversations: what was spent in the period, filters, and the list (M12). */
import { onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'

import { api } from '../../api/http'
import type { ChatFlag, ChatList, ChatSort } from '../../api/types'
import { usd } from './format'

const { t, locale } = useI18n()
const PERIODS = [1, 7, 30, 90]
const FLAGS: ChatFlag[] = ['errors', 'blocked', 'tools', 'ordered']

const data = ref<ChatList | null>(null)
const days = ref(7)
const flag = ref<ChatFlag | ''>('')
const sort = ref<ChatSort>('recent')
const q = ref('')
const loading = ref(false)
const error = ref(false)

async function load() {
  loading.value = true
  error.value = false
  const params = new URLSearchParams({ days: String(days.value), sort: sort.value })
  if (flag.value) params.set('flag', flag.value)
  if (q.value.trim()) params.set('q', q.value.trim())
  try {
    data.value = await api<ChatList>(`/admin/chats?${params}`)
  } catch {
    error.value = true
  } finally {
    loading.value = false
  }
}

onMounted(load)
watch([days, flag, sort], load)

const date = (iso: string) =>
  new Date(iso).toLocaleString(locale.value === 'cs' ? 'cs-CZ' : 'en-GB', { dateStyle: 'short', timeStyle: 'short' })
</script>

<template>
  <main class="page max-w-6xl space-y-6">
    <h1 class="page-title">{{ t('chats.title') }}</h1>

    <section v-if="data" class="grid gap-4 sm:grid-cols-3" data-testid="totals">
      <div class="card">
        <p class="text-sm text-neutral-500">{{ t('chats.spent', { days: data.totals.days }) }}</p>
        <p class="mt-1 text-3xl font-bold">{{ usd(data.totals.cost_usd) }}</p>
      </div>
      <div class="card">
        <p class="text-sm text-neutral-500">{{ t('chats.conversations') }}</p>
        <p class="mt-1 text-3xl font-bold">{{ data.totals.conversations }}</p>
        <p class="text-xs text-neutral-500">{{ t('chats.answers', { n: data.totals.turns }) }}</p>
      </div>
      <div class="card">
        <p class="text-sm text-neutral-500">{{ t('chats.perConversation') }}</p>
        <p class="mt-1 text-3xl font-bold">{{ data.totals.cost_per_conversation === null ? '–' : usd(data.totals.cost_per_conversation) }}</p>
      </div>
    </section>

    <div class="flex flex-wrap items-center gap-3">
      <select v-model.number="days" name="days" class="field text-sm" :aria-label="t('chats.period')">
        <option v-for="d in PERIODS" :key="d" :value="d">{{ t('chats.lastDays', { n: d }) }}</option>
      </select>
      <select v-model="sort" name="sort" class="field text-sm" :aria-label="t('chats.sort')">
        <option value="recent">{{ t('chats.sortRecent') }}</option>
        <option value="cost">{{ t('chats.sortCost') }}</option>
      </select>
      <div class="flex flex-wrap gap-2" role="group" :aria-label="t('chats.filter')">
        <button :class="['chip', !flag && 'chip-active']" @click="flag = ''">{{ t('chats.all') }}</button>
        <button v-for="f in FLAGS" :key="f" :class="['chip', flag === f && 'chip-active']" :data-testid="`flag-${f}`" @click="flag = f">
          {{ t(`chats.flags.${f}`) }}
        </button>
      </div>
      <form class="ml-auto flex gap-2" @submit.prevent="load">
        <input v-model="q" name="q" :placeholder="t('chats.search')" class="field w-64 text-sm">
        <button class="btn-secondary text-sm">{{ t('admin.find') }}</button>
      </form>
    </div>

    <p v-if="error" class="text-red-700" role="alert">{{ t('admin.loadError') }}</p>
    <p v-else-if="data && !data.items.length && !loading" class="text-neutral-500">{{ t('chats.empty') }}</p>

    <div v-if="data?.items.length" class="card overflow-x-auto p-0">
      <table class="w-full text-left text-sm [&_td]:px-4 [&_th]:px-4" data-testid="chats">
        <thead class="border-b border-neutral-100 bg-card text-neutral-500">
          <tr>
            <th class="py-3">{{ t('chats.last') }}</th>
            <th>{{ t('admin.customer') }}</th>
            <th>{{ t('chats.firstQuestion') }}</th>
            <th class="text-right">{{ t('chats.messages') }}</th>
            <th class="text-right">{{ t('chats.cost') }}</th>
            <th>{{ t('chats.ordersCol') }}</th>
            <th />
          </tr>
        </thead>
        <tbody>
          <tr v-for="c in data.items" :key="c.id" class="border-b border-neutral-100 transition hover:bg-card">
            <td class="py-3 whitespace-nowrap">
              <RouterLink :to="{ name: 'admin-chat', params: { id: c.id } }" class="font-semibold hover:text-coral">{{ date(c.last_at) }}</RouterLink>
            </td>
            <td>{{ c.customer ?? t('admin.guest') }}</td>
            <td class="max-w-sm truncate text-neutral-600" :title="c.first_question">
              <RouterLink :to="{ name: 'admin-chat', params: { id: c.id } }">{{ c.first_question || '–' }}</RouterLink>
            </td>
            <td class="text-right">{{ c.messages }}</td>
            <td class="text-right font-medium whitespace-nowrap">{{ usd(c.cost_usd) }}</td>
            <td>
              <RouterLink
                v-for="n in c.orders"
                :key="n"
                :to="{ name: 'admin', query: { q: String(n) } }"
                class="mr-1 rounded-full bg-sky-soft px-2 py-0.5 text-xs font-semibold text-indigo"
              >#{{ n }}</RouterLink>
            </td>
            <td class="space-x-1 whitespace-nowrap">
              <span v-if="c.errors" class="rounded-full bg-red-100 px-2 py-0.5 text-xs text-red-700">{{ t('chats.badge.errors', { n: c.errors }) }}</span>
              <span v-if="c.blocked" class="rounded-full bg-amber-100 px-2 py-0.5 text-xs text-amber-800">{{ t('chats.badge.blocked', { n: c.blocked }) }}</span>
              <span v-if="c.tool_calls" class="rounded-full bg-neutral-100 px-2 py-0.5 text-xs text-neutral-700">{{ t('chats.badge.tools', { n: c.tool_calls }) }}</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="text-xs text-neutral-500">{{ t('chats.privacy') }}</p>
  </main>
</template>
