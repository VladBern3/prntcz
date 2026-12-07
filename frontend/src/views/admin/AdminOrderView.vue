<script setup lang="ts">
/**
 * One order for production: customer and delivery, the frozen design (read-only preview per
 * decorated area), logo specs in mm with source DPI, original files, status workflow and an
 * internal note.
 */
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import { api, ApiError } from '../../api/http'
import type { AdminOrderDetail, OrderStatus, PrintArea, Product } from '../../api/types'
import { formatPrice } from '../../composables/useLocalized'
import DesignerCanvas from '../../designer/DesignerCanvas.vue'
import StatusBadge from '../../components/StatusBadge.vue'

const { t, locale } = useI18n()
const route = useRoute()

const order = ref<AdminOrderDetail | null>(null)
const product = ref<Product | null>(null)
const note = ref('')
const busy = ref(false)
const error = ref<string | null>(null)
const saved = ref(false)

const MIN_DPI = 150 // below this a print gets blurry; embroidery needs digitizing anyway

const url = () => `/admin/orders/${route.params.id}`
const assetUrl = (assetId: string) => `/api/v1${url()}/assets/${assetId}`
const money = (minor: number) => formatPrice(minor, order.value?.currency ?? 'CZK', locale.value)
const date = (iso: string) =>
  new Date(iso).toLocaleString(locale.value === 'cs' ? 'cs-CZ' : 'en-GB', { dateStyle: 'medium', timeStyle: 'short' })

const areas = computed<PrintArea[]>(() => {
  const used = new Set(order.value?.document.placements.map((p) => p.area))
  return product.value?.print_areas.filter((a) => used.has(a.code)) ?? []
})
const sizes = computed(() => Object.entries(order.value?.document.quantities ?? {}).filter(([, n]) => n > 0))

function show(o: AdminOrderDetail) {
  order.value = o
  note.value = o.admin_note ?? ''
}

onMounted(async () => {
  try {
    show(await api<AdminOrderDetail>(url()))
    product.value = await api<Product>(`/products/${order.value!.product_slug}`)
  } catch (e) {
    error.value = e instanceof ApiError && e.status === 404 ? t('admin.notFound') : t('admin.loadError')
  }
})

async function patch(body: { status?: OrderStatus; admin_note?: string }) {
  busy.value = true
  error.value = null
  saved.value = false
  try {
    show(await api<AdminOrderDetail>(url(), { method: 'PATCH', json: body }))
    saved.value = body.admin_note !== undefined
  } catch (e) {
    error.value = e instanceof ApiError && e.status === 409 ? t('admin.transitionConflict') : t('admin.saveError')
  } finally {
    busy.value = false
  }
}

function move(status: OrderStatus) {
  if (status === 'cancelled' && !window.confirm(t('admin.confirmCancel'))) return
  void patch({ status })
}
</script>

<template>
  <main class="page max-w-6xl space-y-6">
    <RouterLink :to="{ name: 'admin' }" class="text-sm hover:text-coral">← {{ t('admin.back') }}</RouterLink>
    <p v-if="error" class="text-red-700" role="alert">{{ error }}</p>

    <template v-if="order">
      <header class="flex flex-wrap items-center gap-4">
        <h1 class="page-title">{{ t('admin.order') }} #{{ order.number }}</h1>
        <StatusBadge :status="order.status" />
        <span class="text-sm text-neutral-500">{{ date(order.created_at) }}</span>
      </header>

      <section class="flex flex-wrap gap-2" data-testid="transitions">
        <button
          v-for="s in order.allowed_transitions"
          :key="s"
          :disabled="busy"
          :class="[
            'rounded-lg px-4 py-2 text-sm disabled:opacity-40',
            s === 'cancelled' ? 'border border-red-300 text-red-700 hover:bg-red-50' : 'bg-coral text-white hover:bg-coral-dark',
          ]"
          @click="move(s)"
        >
          {{ t(`admin.to.${s}`) }}
        </button>
      </section>

      <div class="grid gap-6 lg:grid-cols-2">
        <section class="card space-y-1 text-sm">
          <h2 class="mb-2 font-semibold">{{ t('admin.customer') }}</h2>
          <p class="text-base">{{ order.customer_name }}</p>
          <p><a :href="`mailto:${order.email}`" class="underline">{{ order.email }}</a></p>
          <p><a :href="`tel:${order.phone}`" class="underline">{{ order.phone }}</a></p>
          <p class="text-neutral-500">{{ t('admin.account') }}: {{ order.owner === 'guest' ? t('admin.guest') : order.owner }}</p>
          <h2 class="mb-1 mt-4 font-semibold">{{ t('admin.delivery') }}</h2>
          <p>{{ t(`checkout.${order.delivery_method}`) }}</p>
          <p v-if="order.pickup_point">{{ order.pickup_point }}</p>
          <template v-if="order.customer_note">
            <h2 class="mb-1 mt-4 font-semibold">{{ t('admin.customerNote') }}</h2>
            <p class="whitespace-pre-wrap">{{ order.customer_note }}</p>
          </template>
        </section>

        <section class="card space-y-2 text-sm">
          <h2 class="font-semibold">{{ t('admin.product') }}</h2>
          <p class="flex items-center gap-2">
            {{ order.product_name }} —
            <span class="inline-block h-4 w-4 rounded-full border" :style="{ backgroundColor: order.color_hex }" />
            {{ order.color_name }}
          </p>
          <p data-testid="sizes">
            <span v-for="[size, n] in sizes" :key="size" class="mr-3"><strong>{{ size }}</strong> × {{ n }}</span>
            ({{ t('admin.items') }}: {{ order.total_quantity }})
          </p>
          <table class="mt-2 w-full">
            <tbody>
              <tr v-for="l in order.pricing.lines" :key="l.label + l.code">
                <td>{{ l.label }}</td>
                <td class="text-right text-neutral-500">{{ l.quantity }}×</td>
                <td class="text-right">{{ money(l.total_minor) }}</td>
              </tr>
            </tbody>
            <tfoot>
              <tr class="border-t font-semibold">
                <td class="pt-1">{{ t('admin.total') }}</td>
                <td />
                <td class="pt-1 text-right">{{ money(order.total_minor) }}</td>
              </tr>
            </tfoot>
          </table>
          <p class="text-xs text-neutral-500">
            {{ order.pricing.price_list }}<span v-if="order.pricing.indicative"> · {{ t('admin.indicative') }}</span>
          </p>
        </section>
      </div>

      <section class="space-y-4">
        <h2 class="text-xl font-semibold">{{ t('admin.production') }}</h2>
        <div class="flex flex-wrap gap-6">
          <figure v-for="a in areas" :key="a.code" class="card space-y-2 p-3">
            <DesignerCanvas
              :product-slug="order.product_slug"
              :color-code="order.color_code"
              :color-hex="order.color_hex"
              :area="a"
              :placements="order.document.placements"
              :asset-url="assetUrl"
              readonly
            />
            <figcaption class="text-sm text-neutral-500">{{ a.name_cs }} ({{ a.width_mm }}×{{ a.height_mm }} mm)</figcaption>
          </figure>
        </div>
        <div class="card overflow-x-auto p-0">
          <table class="w-full text-left text-sm [&_td]:px-4 [&_th]:px-4" data-testid="production">
            <thead class="border-b border-neutral-100 bg-card text-neutral-500">
              <tr>
                <th class="py-2">{{ t('admin.logo') }}</th>
                <th>{{ t('admin.area') }}</th>
                <th>{{ t('admin.method') }}</th>
                <th>{{ t('admin.size') }}</th>
                <th>{{ t('admin.position') }}</th>
                <th>{{ t('admin.source') }}</th>
                <th />
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in order.production" :key="p.index" class="border-b border-neutral-100">
                <td class="py-2"><img :src="assetUrl(p.asset_id)" :alt="p.original_filename" class="h-12 w-12 rounded border object-contain"></td>
                <td>{{ p.area_name }}</td>
                <td>{{ t(`designer.${p.method}`) }}</td>
                <td>{{ p.width_mm }} × {{ p.height_mm }} mm<span v-if="p.rotation">, {{ p.rotation }}°</span></td>
                <td>{{ t('admin.fromTopLeft', { x: p.x_mm, y: p.y_mm }) }}</td>
                <td>
                  {{ p.width_px }}×{{ p.height_px }} px,
                  <span :class="p.dpi < MIN_DPI ? 'font-semibold text-red-700' : ''">{{ p.dpi }} DPI</span>
                  <div v-if="p.dpi < MIN_DPI" class="text-xs text-red-700">{{ t('admin.lowDpi') }}</div>
                </td>
                <td>
                  <a :href="`${assetUrl(p.asset_id)}?download=true`" class="underline">{{ t('admin.download') }}</a>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="space-y-2">
        <h2 class="font-semibold">{{ t('admin.internalNote') }}</h2>
        <textarea v-model="note" name="admin_note" rows="3" maxlength="5000" class="field w-full text-sm" />
        <div class="flex items-center gap-3">
          <button :disabled="busy" class="btn-secondary text-sm" @click="patch({ admin_note: note })">
            {{ t('admin.saveNote') }}
          </button>
          <span v-if="saved" class="text-sm text-emerald-700" role="status">{{ t('admin.saved') }}</span>
        </div>
        <p class="text-xs text-neutral-500">{{ t('admin.statusChanged') }}: {{ date(order.status_changed_at) }}</p>
      </section>
    </template>
  </main>
</template>
