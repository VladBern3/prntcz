<script setup lang="ts">
/**
 * Checkout for a saved design: price summary (from the pricing API, indicative demo prices),
 * contact and delivery. No online payment: the shop confirms the order and arranges payment.
 */
import { onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import { api, ApiError } from '../api/http'
import type { DeliveryMethod, Design, FieldError, Order, Quote } from '../api/types'
import { formatPrice } from '../composables/useLocalized'
import { quoteRequest } from '../designer/quoteRequest'
import { useSession } from '../stores/session'

const { t, locale } = useI18n()
const route = useRoute()
const session = useSession()

const design = ref<Design | null>(null)
const quote = ref<Quote | null>(null)
const loadError = ref<string | null>(null)
const form = reactive({
  name: '',
  email: '',
  phone: '',
  delivery_method: 'pickup' as DeliveryMethod,
  pickup_point: '',
  note: '',
})
const busy = ref(false)
const error = ref<string | null>(null)
const fieldErrors = ref<FieldError[]>([])
const placed = ref<Order | null>(null)

const money = (minor: number) => formatPrice(minor, quote.value?.currency ?? 'CZK', locale.value)

onMounted(async () => {
  try {
    const me = await session.ensure()
    form.email = me.email ?? ''
    design.value = await api<Design>(`/designs/${route.params.designId}`)
    quote.value = await api<Quote>('/quotes', {
      json: quoteRequest(design.value.product_slug, design.value.document, design.value.id),
    })
  } catch (e) {
    loadError.value = e instanceof ApiError && e.status === 404 ? t('checkout.notFound') : t('checkout.loadError')
  }
})

async function submit() {
  if (!design.value || busy.value) return
  busy.value = true
  error.value = null
  fieldErrors.value = []
  try {
    placed.value = await api<Order>('/orders', {
      json: {
        design_id: design.value.id,
        expected_revision: design.value.revision,
        name: form.name,
        email: form.email,
        phone: form.phone,
        delivery_method: form.delivery_method,
        pickup_point: form.delivery_method === 'zasilkovna' ? form.pickup_point : null,
        note: form.note || null,
      },
    })
  } catch (e) {
    const status = e instanceof ApiError ? e.status : 0
    const detail = e instanceof ApiError ? (e.detail as { errors?: FieldError[] } | unknown) : null
    if (status === 409) error.value = t('checkout.conflict')
    else if (status === 422 && detail && typeof detail === 'object' && 'errors' in detail) {
      fieldErrors.value = (detail as { errors: FieldError[] }).errors
      error.value = t('checkout.cannotOrder')
    } else if (status === 422) error.value = t('checkout.invalid')
    else error.value = t('checkout.error')
  } finally {
    busy.value = false
  }
}

function fieldError(e: FieldError): string {
  if (e.code === 'out_of_stock') return t('checkout.outOfStock', { size: e.field.split('.').pop() })
  if (e.code === 'no_logo') return t('checkout.noLogo')
  if (e.code === 'no_items') return t('checkout.noItems')
  return `${e.field}: ${e.code}`
}
</script>

<template>
  <main class="mx-auto max-w-2xl space-y-6 p-8">
    <h1 class="text-2xl font-bold">{{ t('checkout.title') }}</h1>
    <p v-if="loadError" class="text-red-700" role="alert">{{ loadError }}</p>

    <section v-if="placed" class="space-y-3 rounded-lg border border-emerald-300 bg-emerald-50 p-6" data-testid="placed">
      <h2 class="text-xl font-semibold">{{ t('checkout.thanks', { number: placed.number }) }}</h2>
      <p>{{ t('checkout.next') }}</p>
      <p class="flex gap-4">
        <RouterLink to="/studio" class="underline">{{ t('checkout.toStudio') }}</RouterLink>
        <RouterLink to="/" class="underline">{{ t('checkout.backToCatalog') }}</RouterLink>
      </p>
    </section>

    <template v-else-if="design && quote">
      <section class="rounded-lg border border-neutral-200 p-4">
        <h2 class="mb-2 font-semibold">{{ t('checkout.summary') }}</h2>
        <table class="w-full text-sm">
          <tbody>
            <tr v-for="l in quote.lines" :key="l.label + l.code">
              <td class="py-1">{{ l.label }}</td>
              <td class="py-1 text-right text-neutral-500">{{ l.quantity }}×</td>
              <td class="py-1 text-right">{{ money(l.total_minor) }}</td>
            </tr>
          </tbody>
          <tfoot>
            <tr class="border-t font-semibold">
              <td class="pt-2">{{ t('checkout.total') }}</td>
              <td />
              <td class="pt-2 text-right" data-testid="total">{{ money(quote.total_minor) }}</td>
            </tr>
          </tfoot>
        </table>
        <p class="mt-2 text-xs text-neutral-500">
          {{ t('checkout.vatNote') }}<span v-if="quote.indicative"> {{ t('checkout.indicative') }}</span>
        </p>
        <RouterLink
          :to="{ name: 'designer', params: { slug: design.product_slug }, query: { design: design.id } }"
          class="mt-2 inline-block text-sm underline"
        >{{ t('checkout.editDesign') }}</RouterLink>
      </section>

      <form class="space-y-4" @submit.prevent="submit">
        <label class="block">
          <span class="text-sm">{{ t('checkout.name') }}</span>
          <input v-model="form.name" name="name" required maxlength="120" autocomplete="name" class="mt-1 w-full rounded border border-neutral-300 px-3 py-2">
        </label>
        <div class="grid gap-4 sm:grid-cols-2">
          <label class="block">
            <span class="text-sm">{{ t('checkout.email') }}</span>
            <input v-model="form.email" name="email" type="email" required autocomplete="email" class="mt-1 w-full rounded border border-neutral-300 px-3 py-2">
          </label>
          <label class="block">
            <span class="text-sm">{{ t('checkout.phone') }}</span>
            <input v-model="form.phone" name="phone" type="tel" required placeholder="+420 777 123 456" autocomplete="tel" class="mt-1 w-full rounded border border-neutral-300 px-3 py-2">
          </label>
        </div>

        <fieldset class="space-y-2">
          <legend class="text-sm font-medium">{{ t('checkout.delivery') }}</legend>
          <label class="flex items-center gap-2">
            <input v-model="form.delivery_method" type="radio" name="delivery_method" value="pickup">
            {{ t('checkout.pickup') }}
          </label>
          <label class="flex items-center gap-2">
            <input v-model="form.delivery_method" type="radio" name="delivery_method" value="zasilkovna">
            {{ t('checkout.zasilkovna') }}
          </label>
          <label v-if="form.delivery_method === 'zasilkovna'" class="block">
            <span class="text-sm">{{ t('checkout.pickupPoint') }}</span>
            <input v-model="form.pickup_point" name="pickup_point" required maxlength="300" class="mt-1 w-full rounded border border-neutral-300 px-3 py-2">
          </label>
          <p class="text-xs text-neutral-500">{{ t('checkout.deliveryNote') }}</p>
        </fieldset>

        <label class="block">
          <span class="text-sm">{{ t('checkout.note') }}</span>
          <textarea v-model="form.note" name="note" maxlength="1000" rows="3" class="mt-1 w-full rounded border border-neutral-300 px-3 py-2" />
        </label>

        <p class="text-xs text-neutral-500">{{ t('checkout.paymentNote') }}</p>
        <div v-if="error" class="text-sm text-red-700" role="alert">
          {{ error }}
          <ul v-if="fieldErrors.length" class="list-disc pl-5">
            <li v-for="e in fieldErrors" :key="e.field + e.code">{{ fieldError(e) }}</li>
          </ul>
        </div>
        <button type="submit" :disabled="busy" class="rounded-lg bg-neutral-900 px-6 py-2 text-white hover:bg-neutral-700 disabled:opacity-40">
          {{ busy ? t('checkout.sending') : t('checkout.submit') }}
        </button>
      </form>
    </template>
  </main>
</template>
