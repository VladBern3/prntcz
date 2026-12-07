<script setup lang="ts">
/**
 * My Studio: the customer's saved designs (edit, order, delete) and their orders with status.
 * Guests have a studio too (session-bound, 7 days); registering keeps everything.
 */
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { api } from '../api/http'
import type { Design, Order, Product } from '../api/types'
import StatusBadge from '../components/StatusBadge.vue'
import { formatPrice, useLocalized } from '../composables/useLocalized'
import { useSession } from '../stores/session'

const { t, locale } = useI18n()
const loc = useLocalized()
const session = useSession()

const designs = ref<Design[]>([])
const orders = ref<Order[]>([])
const products = ref<Product[]>([])
const loading = ref(true)
const error = ref(false)
const openOrder = ref<string | null>(null)

const isGuest = computed(() => !session.me?.email)

onMounted(async () => {
  try {
    await session.ensure()
    ;[designs.value, orders.value, products.value] = await Promise.all([
      api<Design[]>('/designs'),
      api<Order[]>('/orders'),
      api<Product[]>('/products'),
    ])
  } catch {
    error.value = true
  } finally {
    loading.value = false
  }
})

function productOf(slug: string) {
  return products.value.find((p) => p.slug === slug)
}
function colorOf(slug: string, code: string) {
  return productOf(slug)?.variants.find((v) => v.color_code === code)
}
function areaName(slug: string, code: string) {
  const a = productOf(slug)?.print_areas.find((x) => x.code === code)
  return a ? loc(a, 'name') : code
}
const pieces = (d: { document: { quantities: Record<string, number> } }) =>
  Object.values(d.document.quantities).reduce((s, n) => s + n, 0)
const logos = (d: Design) => [...new Set(d.document.placements.map((p) => p.asset_id))].slice(0, 3)
const canOrder = (d: Design) => d.document.placements.length > 0 && pieces(d) > 0
const date = (iso: string) =>
  new Date(iso).toLocaleDateString(locale.value === 'cs' ? 'cs-CZ' : 'en-GB', { dateStyle: 'medium' })

async function remove(d: Design) {
  if (!window.confirm(t('studio.confirmDelete'))) return
  await api(`/designs/${d.id}`, { method: 'DELETE' })
  designs.value = designs.value.filter((x) => x.id !== d.id)
}
</script>

<template>
  <main class="mx-auto max-w-5xl space-y-8 p-8">
    <h1 class="text-2xl font-bold">{{ t('studio.title') }}</h1>

    <p v-if="isGuest" class="rounded-lg bg-amber-50 p-4 text-sm" data-testid="guest-note">
      {{ t('studio.guestNote') }}
      <RouterLink to="/login" class="font-medium underline">{{ t('studio.register') }}</RouterLink>
    </p>
    <p v-if="error" class="text-red-700" role="alert">{{ t('studio.loadError') }}</p>

    <section v-if="orders.length" class="space-y-3" data-testid="orders">
      <h2 class="text-lg font-semibold">{{ t('studio.orders') }}</h2>
      <article v-for="o in orders" :key="o.id" class="rounded-lg border border-neutral-200">
        <button
          class="flex w-full flex-wrap items-center gap-4 p-4 text-left hover:bg-neutral-50"
          :aria-expanded="openOrder === o.id"
          @click="openOrder = openOrder === o.id ? null : o.id"
        >
          <strong>#{{ o.number }}</strong>
          <span class="text-sm text-neutral-500">{{ date(o.created_at) }}</span>
          <StatusBadge :status="o.status" />
          <span class="flex-1" />
          <span class="text-sm">{{ o.pricing.total_quantity }} {{ t('studio.pcs') }}</span>
          <span class="font-medium">{{ formatPrice(o.total_minor, o.currency, locale) }}</span>
        </button>
        <div v-if="openOrder === o.id" class="space-y-2 border-t p-4 text-sm">
          <p>
            <span
              class="mr-1 inline-block h-3 w-3 rounded-full border align-middle"
              :style="{ backgroundColor: colorOf(o.product_slug, o.document.color_code)?.color_hex }"
            />
            {{ colorOf(o.product_slug, o.document.color_code) ? loc(colorOf(o.product_slug, o.document.color_code)!, 'color_name') : o.document.color_code }}
            ·
            <span v-for="(n, size) in o.document.quantities" :key="size" class="mr-2">{{ size }} × {{ n }}</span>
          </p>
          <p>
            <span v-for="(p, i) in o.document.placements" :key="i" class="mr-3">
              {{ areaName(o.product_slug, p.area) }} ({{ t(`designer.${p.method}`) }})
            </span>
          </p>
          <p>{{ t(`checkout.${o.delivery_method}`) }}<span v-if="o.pickup_point">: {{ o.pickup_point }}</span></p>
          <p class="text-xs text-neutral-500">{{ t('studio.orderNote') }}</p>
        </div>
      </article>
    </section>

    <section class="space-y-3">
      <h2 class="text-lg font-semibold">{{ t('studio.designs') }}</h2>
      <p v-if="!loading && !designs.length" class="text-neutral-500" data-testid="empty">
        {{ t('studio.empty') }} <RouterLink to="/" class="underline">{{ t('studio.start') }}</RouterLink>
      </p>
      <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3" data-testid="designs">
        <article v-for="d in designs" :key="d.id" class="space-y-3 rounded-lg border border-neutral-200 p-4">
          <div class="flex items-center gap-3">
            <span
              class="h-10 w-10 shrink-0 rounded-full border"
              :style="{ backgroundColor: colorOf(d.product_slug, d.document.color_code)?.color_hex ?? '#fff' }"
            />
            <div class="min-w-0">
              <p class="truncate font-medium">{{ productOf(d.product_slug) ? loc(productOf(d.product_slug)!, 'name') : d.product_slug }}</p>
              <p class="text-xs text-neutral-500">{{ t('studio.updated') }} {{ date(d.updated_at) }}</p>
            </div>
          </div>
          <div class="flex gap-2">
            <img
              v-for="id in logos(d)"
              :key="id"
              :src="`/api/v1/assets/${id}/content`"
              alt=""
              class="h-14 w-14 rounded border bg-neutral-50 object-contain"
            >
            <span v-if="!logos(d).length" class="text-sm text-neutral-400">{{ t('studio.noLogo') }}</span>
          </div>
          <p class="text-sm">
            {{ pieces(d) }} {{ t('studio.pcs') }}
            <span v-if="d.document.placements.length" class="text-neutral-500">
              · {{ [...new Set(d.document.placements.map((p) => areaName(d.product_slug, p.area)))].join(', ') }}
            </span>
          </p>
          <div class="flex flex-wrap gap-2 text-sm">
            <RouterLink
              :to="{ name: 'designer', params: { slug: d.product_slug }, query: { design: d.id } }"
              class="rounded-full border border-neutral-300 bg-white px-4 py-1 hover:border-coral hover:text-coral"
            >{{ t('studio.edit') }}</RouterLink>
            <RouterLink
              v-if="canOrder(d)"
              :to="{ name: 'checkout', params: { designId: d.id } }"
              class="rounded-full bg-coral px-4 py-1 text-white hover:bg-coral-dark"
            >{{ t('designer.order') }}</RouterLink>
            <button class="ml-auto text-red-700 hover:underline" @click="remove(d)">{{ t('studio.delete') }}</button>
          </div>
        </article>
      </div>
    </section>
  </main>
</template>
