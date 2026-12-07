<script setup lang="ts">
/**
 * 404 for unknown URLs and for pages above the visitor's role (the router guard shows this view
 * with the original URL kept, so restricted areas look like missing pages).
 */
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import { isAdminHost } from '../admin/host'

const { t } = useI18n()
const route = useRoute()
const onAdminHost = isAdminHost() // the admin host has no shop pages to point to
</script>

<template>
  <main class="page flex max-w-3xl flex-col items-center py-16 text-center" data-testid="not-found">
    <p class="font-wordmark text-[9rem] leading-none font-black text-coral italic select-none sm:text-[12rem]" aria-hidden="true">
      404
    </p>
    <h1 class="page-title mt-4">{{ t('notFound.title') }}</h1>
    <p class="mt-3 max-w-md text-neutral-600">{{ t('notFound.text') }}</p>
    <p class="mt-2 max-w-full truncate font-mono text-xs text-neutral-400">{{ route.fullPath }}</p>
    <div class="mt-8 flex flex-wrap justify-center gap-3">
      <RouterLink to="/" class="btn-primary">
        {{ onAdminHost ? t('notFound.toAdmin') : t('notFound.home') }} <span aria-hidden="true">›</span>
      </RouterLink>
      <RouterLink v-if="!onAdminHost" to="/feedback" class="btn-secondary">{{ t('notFound.contact') }}</RouterLink>
    </div>
  </main>
</template>
