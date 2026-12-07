<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { api } from '../api/http'
import type { Product } from '../api/types'
import ApiStatus from '../components/ApiStatus.vue'
import { formatPrice, useLocalized } from '../composables/useLocalized'
import { catalogImage } from '../designer/mockups'

const { t, locale } = useI18n()
const loc = useLocalized()
const products = ref<Product[] | null>(null)
const failed = ref(false)

onMounted(async () => {
  try {
    products.value = await api<Product[]>('/products')
  } catch {
    failed.value = true
  }
})

const colors = (p: Product) => [...new Map(p.variants.map((v) => [v.color_code, v.color_hex])).values()]
const image = (p: Product) => catalogImage(p.slug, [...new Set(p.variants.map((v) => v.color_code))])
</script>

<template>
  <main class="mx-auto max-w-5xl space-y-8 p-8">
    <header>
      <h1 class="text-3xl font-bold tracking-tight">PRNT.CZ</h1>
      <p class="text-neutral-600">{{ t('tagline') }}</p>
    </header>

    <p v-if="failed" class="text-red-700">{{ t('catalog.error') }}</p>
    <p v-else-if="!products">{{ t('catalog.loading') }}</p>
    <div v-else class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
      <article v-for="p in products" :key="p.id" class="rounded-xl border border-neutral-200 p-5" data-testid="product-card">
        <img
          v-if="image(p)"
          :src="image(p)!"
          :alt="loc(p, 'name')"
          width="460"
          height="460"
          loading="lazy"
          class="mb-4 aspect-square w-full rounded-lg bg-neutral-100 object-contain"
          data-testid="product-image"
        >
        <h2 class="text-lg font-semibold">{{ loc(p, 'name') }}</h2>
        <p class="mt-1 text-sm text-neutral-600">{{ loc(p, 'description') }}</p>
        <div class="mt-3 flex gap-1.5">
          <span
            v-for="hex in colors(p)"
            :key="hex"
            class="h-5 w-5 rounded-full border border-neutral-300"
            :style="{ backgroundColor: hex }"
          />
        </div>
        <p class="mt-3 font-medium">{{ t('catalog.from') }} {{ formatPrice(p.base_price_minor, p.currency, locale) }}</p>
        <RouterLink
          :to="{ name: 'designer', params: { slug: p.slug } }"
          class="mt-4 inline-block rounded-lg bg-neutral-900 px-4 py-2 text-white hover:bg-neutral-700"
        >
          {{ t('catalog.customize') }}
        </RouterLink>
      </article>
    </div>

    <ApiStatus />
  </main>
</template>
