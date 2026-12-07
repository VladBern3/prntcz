<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import type { OrderStatus } from '../../api/types'

defineProps<{ status: OrderStatus }>()
const { t } = useI18n()

const COLORS: Record<OrderStatus, string> = {
  new: 'bg-blue-100 text-blue-800',
  confirmed: 'bg-indigo-100 text-indigo-800',
  in_production: 'bg-amber-100 text-amber-800',
  dispatched: 'bg-teal-100 text-teal-800',
  completed: 'bg-emerald-100 text-emerald-800',
  cancelled: 'bg-neutral-200 text-neutral-600',
}
</script>

<template>
  <span :class="['rounded-full px-2 py-0.5 text-xs font-medium', COLORS[status]]">{{ t(`orderStatus.${status}`) }}</span>
</template>
