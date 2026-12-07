<script setup lang="ts">
/** Root: the shop or the admin layout, chosen by the route tree (see router.ts). */
import { onMounted } from 'vue'

import { useSession } from './stores/session'

const session = useSession()

onMounted(() => {
  session.ensure().catch(() => {
    /* API down: ApiStatus on the catalog page shows it */
  })
})
</script>

<template>
  <RouterView />
</template>
