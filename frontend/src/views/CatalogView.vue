<script setup lang="ts">
/**
 * Homepage (Juice design, design/juice/01-home.html): hero, how it works, the catalog with the
 * public price list (area prices, embroidery setup, quantity discounts from the API), the editor
 * teaser, benefits and FAQ. Copy states only what the shop really does.
 */
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { api } from '../api/http'
import type { DiscountTier, Product } from '../api/types'
import ApiStatus from '../components/ApiStatus.vue'
import { formatPrice, useLocalized } from '../composables/useLocalized'

const { t, locale } = useI18n()
const loc = useLocalized()
const products = ref<Product[] | null>(null)
const tiers = ref<DiscountTier[]>([])
const failed = ref(false)
const openFaq = ref<string | null>(null)

// Bound (not static) src: public/ files, so Vite does not try to import them as modules.
const IMG = { hero: '/home/hero.webp', product: '/home/product.webp', editor: '/home/editor.webp' }
const AREA_IMAGES = new Set(['front', 'back', 'left_chest'])
const STEPS = ['upload', 'design', 'order'] as const
const EDITOR_STEPS = ['upload', 'place', 'pick', 'ask'] as const
const BENEFITS = ['methods', 'delivery', 'ai'] as const
const FAQ = ['formats', 'payment', 'methods', 'change', 'quantity'] as const

onMounted(async () => {
  try {
    ;[products.value, tiers.value] = await Promise.all([
      api<Product[]>('/products'),
      api<DiscountTier[]>('/discount-tiers'),
    ])
  } catch {
    failed.value = true
  }
})

const money = (minor: number, currency = 'CZK') => formatPrice(minor, currency, locale.value)
const colors = (p: Product) => [...new Map(p.variants.map((v) => [v.color_code, v])).values()]
const sizes = (p: Product) => [...new Set(p.variants.map((v) => v.size))]
const firstSlug = () => products.value?.[0]?.slug
</script>

<template>
  <main>
    <!-- HERO -->
    <section class="mx-auto max-w-6xl px-6 pt-12 text-center">
      <h1 class="text-5xl font-bold tracking-tight sm:text-6xl">{{ t('home.title') }}</h1>
      <p class="mx-auto mt-6 max-w-xl text-lg">{{ t('home.lead') }}</p>
      <RouterLink
        :to="firstSlug() ? { name: 'designer', params: { slug: firstSlug() } } : { hash: '#katalog' }"
        class="btn-primary mt-8 px-8 py-3"
        data-testid="hero-cta"
      >
        {{ t('home.cta') }} <span aria-hidden="true">›</span>
      </RouterLink>
      <img
        :src="IMG.hero"
        :alt="t('home.heroAlt')"
        width="600"
        height="510"
        class="mx-auto mt-10 w-full max-w-[600px] [mask-image:linear-gradient(to_bottom,black_80%,transparent)]"
        fetchpriority="high"
      >
    </section>

    <!-- HOW IT WORKS -->
    <section class="mx-auto mt-20 max-w-6xl px-6">
      <h2 class="section-heading">{{ t('home.how') }}<span class="accent">{{ t('home.howAccent') }}</span></h2>
      <div class="mt-10 grid gap-10 sm:grid-cols-3">
        <article v-for="s in STEPS" :key="s">
          <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-coral-soft text-coral" aria-hidden="true">
            <svg viewBox="0 0 24 24" class="h-6 w-6" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <template v-if="s === 'upload'"><path d="M12 16V4" /><polyline points="7 9 12 4 17 9" /><path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3" /></template>
              <path v-else-if="s === 'design'" d="M5 4l7 16 2.5-6.5L21 11 5 4z" />
              <template v-else><rect x="3" y="7" width="13" height="10" rx="1" /><path d="M16 10h3l2 3v4h-5" /><circle cx="7" cy="18" r="1.5" /><circle cx="18" cy="18" r="1.5" /></template>
            </svg>
          </div>
          <h3 class="mt-4 text-lg font-semibold">{{ t(`home.steps.${s}.title`) }}</h3>
          <p class="mt-1 text-neutral-600">{{ t(`home.steps.${s}.text`) }}</p>
        </article>
      </div>
    </section>

    <!-- CATALOG -->
    <section id="katalog" class="mt-20 scroll-mt-4 bg-band py-16">
      <div class="mx-auto max-w-6xl space-y-6 px-6">
        <h2 class="section-heading">{{ t('home.catalog') }}</h2>
        <p v-if="failed" class="text-red-700">{{ t('catalog.error') }}</p>
        <p v-else-if="!products">{{ t('catalog.loading') }}</p>

        <template v-for="p in products ?? []" :key="p.id">
          <article class="grid gap-8 rounded-2xl bg-white p-8 shadow-[0_5px_20px_rgba(17,17,17,0.08)] md:grid-cols-[1fr_320px]" data-testid="product-card">
            <div>
              <h3 class="text-2xl font-semibold">{{ loc(p, 'name') }}</h3>
              <p class="mt-1 font-semibold text-coral" data-testid="product-price">
                {{ t('home.priceFrom', { price: money(p.base_price_minor, p.currency) }) }}
              </p>
              <p class="mt-2 text-sm text-neutral-600">{{ loc(p, 'description') }}</p>
              <p class="mt-6 text-sm font-medium">{{ t('home.colors') }}</p>
              <ul class="mt-2 flex flex-wrap gap-3">
                <li v-for="v in colors(p)" :key="v.color_code" class="flex items-center gap-1.5 text-sm">
                  <span class="h-6 w-6 rounded-full border border-neutral-300" :style="{ backgroundColor: v.color_hex }" />
                  {{ loc(v, 'color_name') }}
                </li>
              </ul>
              <p class="mt-5 text-sm font-medium">{{ t('home.sizes') }}</p>
              <ul class="mt-2 flex flex-wrap gap-2">
                <li v-for="s in sizes(p)" :key="s" class="rounded-full bg-card px-3 py-1 text-sm">{{ s }}</li>
              </ul>
              <RouterLink :to="{ name: 'designer', params: { slug: p.slug } }" class="btn-primary mt-8 w-full sm:w-auto sm:px-10">
                {{ t('catalog.customize') }} <span aria-hidden="true">›</span>
              </RouterLink>
            </div>
            <img
              v-if="p.slug === 'classic-tshirt'"
              :src="IMG.product"
              :alt="loc(p, 'name')"
              width="320"
              height="320"
              loading="lazy"
              class="aspect-square w-full rounded-xl bg-card object-contain"
              data-testid="product-image"
            >
          </article>

          <h3 class="pt-4 text-xl font-semibold">{{ t('home.areas') }}</h3>
          <div class="grid gap-6 md:grid-cols-3" data-testid="areas">
            <article v-for="a in p.print_areas" :key="a.code" class="flex flex-col rounded-2xl bg-white p-6 shadow-[0_5px_20px_rgba(17,17,17,0.08)]">
              <h4 class="font-semibold">{{ loc(a, 'name') }}</h4>
              <p class="text-sm text-neutral-500">{{ a.width_mm }}×{{ a.height_mm }} mm</p>
              <img
                v-if="AREA_IMAGES.has(a.code)"
                :src="`/home/area-${a.code}.webp`"
                alt=""
                width="480"
                height="355"
                loading="lazy"
                class="my-4 w-full rounded-lg"
              >
              <dl class="mt-auto space-y-1 text-sm">
                <div v-for="m in a.methods" :key="m" class="flex justify-between">
                  <dt>{{ t(`designer.${m}`) }}</dt>
                  <dd v-if="a.prices_minor[m] !== undefined">{{ money(a.prices_minor[m], p.currency) }} {{ t('home.perPiece') }}</dd>
                </div>
              </dl>
            </article>
          </div>
          <div class="space-y-1 text-sm text-neutral-600">
            <p>{{ t('home.setupNote', { price: money(p.embroidery_setup_minor, p.currency) }) }}</p>
            <p v-if="tiers.length" data-testid="discounts">
              {{ t('home.discounts') }}:
              <span v-for="(d, i) in tiers" :key="d.min_quantity">{{ i ? ' · ' : '' }}{{ d.min_quantity }}+ {{ t('home.pcs') }} {{ d.percent_bp / 100 }} %</span>
            </p>
          </div>
        </template>
      </div>
    </section>

    <!-- EDITOR TEASER -->
    <section class="mx-auto mt-20 max-w-6xl px-6">
      <h2 class="section-heading">{{ t('home.editor') }}<span class="accent">{{ t('home.editorAccent') }}</span></h2>
      <div class="mt-10 grid items-start gap-10 md:grid-cols-[1fr_320px]">
        <div class="overflow-hidden rounded-xl border border-neutral-900 bg-white shadow-[0_10px_20px_rgba(17,17,17,0.13)]">
          <div class="flex items-center gap-4 border-b border-neutral-200 px-4 py-2 text-sm" aria-hidden="true">
            <span class="font-semibold">{{ t('designer.area') }}</span>
            <span class="text-neutral-500">{{ t('designer.color') }}</span>
            <span class="text-neutral-500">{{ t('designer.quantities') }}</span>
          </div>
          <img :src="IMG.editor" :alt="t('home.editorAlt')" width="300" height="340" loading="lazy" class="mx-auto h-80 w-auto py-4">
          <RouterLink
            v-if="firstSlug()"
            :to="{ name: 'designer', params: { slug: firstSlug() } }"
            class="flex h-13 items-center justify-center gap-1.5 bg-coral text-sm text-white hover:bg-coral-dark"
          >
            {{ t('home.continue') }} <span aria-hidden="true">›</span>
          </RouterLink>
        </div>
        <ol class="space-y-7">
          <li v-for="(s, i) in EDITOR_STEPS" :key="s">
            <h3 class="font-semibold" :class="i === 0 ? 'text-coral' : ''">{{ i + 1 }}. {{ t(`home.editorSteps.${s}.title`) }}</h3>
            <p class="mt-1 text-sm text-neutral-600">{{ t(`home.editorSteps.${s}.text`) }}</p>
          </li>
        </ol>
      </div>
    </section>

    <!-- BENEFITS -->
    <section class="mx-auto mt-24 max-w-6xl px-6">
      <h2 class="section-heading">{{ t('home.why') }}<span class="accent">{{ t('home.whyAccent') }}</span></h2>
      <div class="mt-10 grid gap-10 sm:grid-cols-3">
        <article v-for="b in BENEFITS" :key="b">
          <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-coral-soft text-coral" aria-hidden="true">
            <svg viewBox="0 0 24 24" class="h-6 w-6" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <template v-if="b === 'methods'"><path d="M8 3l-5 4 3 3 2-1v12h8V9l2 1 3-3-5-4a4 4 0 0 1-8 0z" /></template>
              <template v-else-if="b === 'delivery'"><path d="M21 8l-9-5-9 5v8l9 5 9-5z" /><path d="M3 8l9 5 9-5M12 13v8" /></template>
              <template v-else><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z" /></template>
            </svg>
          </div>
          <h3 class="mt-4 text-lg font-semibold">{{ t(`home.benefits.${b}.title`) }}</h3>
          <p class="mt-1 text-neutral-600">{{ t(`home.benefits.${b}.text`) }}</p>
        </article>
      </div>
    </section>

    <!-- FAQ -->
    <section id="faq" class="mx-auto mt-24 max-w-6xl px-6">
      <h2 class="section-heading">{{ t('home.faq') }}<span class="accent">{{ t('home.faqAccent') }}</span></h2>
      <div class="mt-10 space-y-3" data-testid="faq">
        <div v-for="f in FAQ" :key="f" class="rounded-xl bg-card">
          <button
            class="flex w-full items-center justify-between gap-4 px-6 py-4 text-left font-medium"
            :aria-expanded="openFaq === f"
            @click="openFaq = openFaq === f ? null : f"
          >
            {{ t(`home.faqItems.${f}.q`) }}
            <span class="text-xl text-coral transition" :class="openFaq === f ? 'rotate-45' : ''" aria-hidden="true">+</span>
          </button>
          <p v-if="openFaq === f" class="px-6 pb-5 text-neutral-700">{{ t(`home.faqItems.${f}.a`) }}</p>
        </div>
      </div>
      <RouterLink to="/feedback" class="btn-secondary mt-8">{{ t('home.contact') }}</RouterLink>
    </section>

    <div class="mx-auto mt-16 max-w-6xl px-6">
      <ApiStatus />
    </div>
  </main>
</template>
