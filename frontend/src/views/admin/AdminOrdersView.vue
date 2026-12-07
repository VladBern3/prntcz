<script setup lang="ts">
/** Order desk: newest first, filter by status, search by name, email or #number. */
import { onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import { api } from '../../api/http'
import type { AdminOrderSummary, OrderStatus } from '../../api/types'
import { formatPrice } from '../../composables/useLocalized'
import StatusBadge from '../../components/StatusBadge.vue'

const { t, locale } = useI18n()
const STATUSES: OrderStatus[] = ['new', 'confirmed', 'in_production', 'dispatched', 'completed', 'cancelled']

const orders = ref<AdminOrderSummary[]>([])
const status = ref<OrderStatus | ''>('')
const route = useRoute()
const q = ref(typeof route.query.q === 'string' ? route.query.q : '') // e.g. from a chat's order link
const loading = ref(false)
const error = ref(false)

async function load() {
  loading.value = true
  error.value = false
  const params = new URLSearchParams()
  if (status.value) params.set('status', status.value)
  if (q.value.trim()) params.set('q', q.value.trim())
  try {
    orders.value = await api<AdminOrderSummary[]>(`/admin/orders?${params}`)
  } catch {
    error.value = true
  } finally {
    loading.value = false
  }
}

onMounted(load)
watch(status, load)

const date = (iso: string) =>
  new Date(iso).toLocaleString(locale.value === 'cs' ? 'cs-CZ' : 'en-GB', { dateStyle: 'short', timeStyle: 'short' })
</script>

<template>
  <main class="page max-w-6xl space-y-6">
    <h1 class="page-title">{{ t('admin.ordersTitle') }}</h1>

    <div class="flex flex-wrap items-center gap-3">
      <select v-model="status" name="status" class="field text-sm">
        <option value="">{{ t('admin.allStatuses') }}</option>
        <option v-for="s in STATUSES" :key="s" :value="s">{{ t(`orderStatus.${s}`) }}</option>
      </select>
      <form class="flex gap-2" @submit.prevent="load">
        <input v-model="q" name="q" :placeholder="t('admin.search')" class="field w-64 text-sm">
        <button class="btn-secondary text-sm">{{ t('admin.find') }}</button>
      </form>
    </div>

    <p v-if="error" class="text-red-700" role="alert">{{ t('admin.loadError') }}</p>
    <p v-else-if="!loading && !orders.length" class="text-neutral-500">{{ t('admin.noOrders') }}</p>

    <div v-if="orders.length" class="card overflow-x-auto p-0">
      <table class="w-full text-left text-sm [&_td]:px-4 [&_th]:px-4" data-testid="orders">
        <thead class="border-b border-neutral-100 bg-card text-neutral-500">
          <tr>
            <th class="py-3">#</th>
            <th>{{ t('admin.date') }}</th>
            <th>{{ t('admin.customer') }}</th>
            <th class="text-right">{{ t('admin.items') }}</th>
            <th class="text-right">{{ t('admin.total') }}</th>
            <th>{{ t('admin.delivery') }}</th>
            <th>{{ t('admin.status') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="o in orders" :key="o.id" class="border-b border-neutral-100 transition hover:bg-card">
            <td class="py-2">
              <RouterLink :to="{ name: 'admin-order', params: { id: o.id } }" class="font-semibold underline">
                {{ o.number }}
              </RouterLink>
            </td>
            <td>{{ date(o.created_at) }}</td>
            <td>
              {{ o.customer_name }}
              <div class="text-xs text-neutral-500">{{ o.email }} · {{ o.phone }}</div>
            </td>
            <td class="text-right">{{ o.total_quantity }}</td>
            <td class="text-right">{{ formatPrice(o.total_minor, o.currency, locale) }}</td>
            <td>{{ t(`checkout.${o.delivery_method}`) }}</td>
            <td><StatusBadge :status="o.status" /></td>
          </tr>
        </tbody>
      </table>
    </div>
  </main>
</template>
