<script setup lang="ts">
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'

import { api, ApiError } from '../api/http'
import type { Asset, Design, DesignDocument, FieldError, Placement, Product } from '../api/types'
import { useLocalized } from '../composables/useLocalized'
import DesignerCanvas from '../designer/DesignerCanvas.vue'
import { initialPlacement, placementFits } from '../designer/geometry'
import { useOpenDesign } from '../stores/openDesign'
import { useSession } from '../stores/session'

const route = useRoute()
const router = useRouter()
const { t, te } = useI18n()
const loc = useLocalized()
const session = useSession()
const openDesign = useOpenDesign()

const product = ref<Product | null>(null)
const doc = reactive<DesignDocument>({ color_code: '', placements: [], quantities: {} })
const designId = ref<string | null>(null)
const revision = ref(0)
const areaCode = ref('front')
const busy = ref<'upload' | 'save' | null>(null)
const message = ref<{ kind: 'ok' | 'error'; text: string; errors?: FieldError[] } | null>(null)

const colors = computed(() => {
  const seen = new Map<string, { code: string; hex: string; label: string }>()
  for (const v of product.value?.variants ?? []) {
    if (!seen.has(v.color_code)) seen.set(v.color_code, { code: v.color_code, hex: v.color_hex, label: loc(v, 'color_name') })
  }
  return [...seen.values()]
})
const sizes = computed(() => product.value?.variants.filter((v) => v.color_code === doc.color_code) ?? [])
const area = computed(() => product.value?.print_areas.find((a) => a.code === areaCode.value))
const colorHex = computed(() => colors.value.find((c) => c.code === doc.color_code)?.hex ?? '#ffffff')
const total = computed(() => Object.values(doc.quantities).reduce((s, n) => s + (n || 0), 0))
const invalid = computed(() =>
  doc.placements.some((p) => {
    const a = product.value?.print_areas.find((x) => x.code === p.area)
    return !a || !placementFits(p, a.width_mm, a.height_mm)
  }),
)
// Ordering needs a saved, unchanged design with a logo and at least one item.
const canOrder = computed(
  () => !!designId.value && !dirty.value && !invalid.value && total.value > 0 && doc.placements.length > 0,
)
const areaPlacements = computed(() =>
  doc.placements.map((p, i) => ({ p, i })).filter(({ p }) => p.area === areaCode.value),
)

// Snapshot of the last saved/loaded document; "Saved" is shown only while nothing changed.
const savedSnapshot = ref<string | null>(null)
const dirty = computed(() => JSON.stringify(doc) !== savedSnapshot.value)

function applyDesign(d: Design) {
  designId.value = d.id
  revision.value = d.revision
  Object.assign(doc, structuredClone(d.document))
  savedSnapshot.value = JSON.stringify(doc)
  openDesign.open(d.id) // the chat may now read and propose changes to this design
}

watch(dirty, (v) => (openDesign.dirty = v), { immediate: true })

// A change the customer applied from a prnter proposal (or undid): show it here.
watch(
  () => openDesign.applied,
  (d) => {
    if (!d || d.id !== designId.value) return
    applyDesign(d)
    message.value = { kind: 'ok', text: t('designer.appliedFromChat', { revision: d.revision }) }
  },
)

onUnmounted(() => openDesign.close())

function errorText(e: unknown): string {
  const code = e instanceof ApiError ? (typeof e.detail === 'string' ? e.detail : (e.detail as { code?: string })?.code) : null
  const key = `designer.errors.${code}`
  return code && te(key) ? t(key) : t('designer.errors.generic')
}

onMounted(async () => {
  await session.ensure()
  product.value = await api<Product>(`/products/${route.params.slug}`)
  const id = route.query.design
  if (typeof id === 'string') {
    applyDesign(await api<Design>(`/designs/${id}`))
  } else {
    doc.color_code = colors.value[0]?.code ?? ''
  }
})

async function onUpload(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file || !area.value) return
  busy.value = 'upload'
  message.value = null
  try {
    const form = new FormData()
    form.append('file', file)
    const asset = await api<Asset>('/assets', { form })
    doc.placements.push({
      asset_id: asset.id,
      area: area.value.code,
      method: area.value.methods[0],
      ...initialPlacement(asset.width_px, asset.height_px, { width: area.value.width_mm, height: area.value.height_mm }),
    })
  } catch (e) {
    message.value = { kind: 'error', text: errorText(e) }
  } finally {
    busy.value = null
  }
}

function onCanvasChange(index: number, geom: Pick<Placement, 'x' | 'y' | 'width' | 'height' | 'rotation'>) {
  Object.assign(doc.placements[index], geom)
}

function setQty(size: string, value: string) {
  const n = Math.max(0, Math.min(10000, Math.floor(Number(value) || 0)))
  if (n) doc.quantities[size] = n
  else delete doc.quantities[size]
}

async function save() {
  if (!product.value || invalid.value) return
  busy.value = 'save'
  message.value = null
  try {
    const d = designId.value
      ? await api<Design>(`/designs/${designId.value}`, {
          method: 'PATCH',
          json: { expected_revision: revision.value, document: doc },
        })
      : await api<Design>('/designs', { json: { product_slug: product.value.slug, document: doc } })
    applyDesign(d)
    if (route.query.design !== d.id) router.replace({ query: { design: d.id } })
    message.value = { kind: 'ok', text: t('designer.saved', { revision: d.revision }) }
  } catch (e) {
    if (e instanceof ApiError && e.status === 409 && designId.value) {
      applyDesign(await api<Design>(`/designs/${designId.value}`))
      message.value = { kind: 'error', text: t('designer.conflict') }
    } else {
      const errors = e instanceof ApiError ? (e.detail as { errors?: FieldError[] })?.errors : undefined
      message.value = { kind: 'error', text: errorText(e), errors }
    }
  } finally {
    busy.value = null
  }
}
</script>

<template>
  <main
    v-if="product"
    class="grid gap-6 px-6 pt-6 pb-10 lg:h-[calc(100dvh-5rem)] lg:min-h-[36rem] lg:grid-cols-[minmax(22rem,26rem)_1fr]"
  >
    <!-- Shirt: the whole right side -->
    <section class="relative flex min-h-[70vw] flex-col overflow-hidden rounded-3xl bg-card sm:min-h-[28rem] lg:order-2 lg:min-h-0">
      <div class="min-h-0 flex-1 p-4">
        <DesignerCanvas
          v-if="area"
          fluid
          :product-slug="product.slug"
          :color-code="doc.color_code"
          :color-hex="colorHex"
          :area="area"
          :placements="doc.placements"
          @change="onCanvasChange"
        />
      </div>
      <p class="px-6 pb-4 text-center text-xs text-neutral-500">{{ t('designer.hint') }} {{ t('designer.preview') }}</p>
    </section>

    <!-- Configuration -->
    <section class="card flex flex-col gap-6 lg:order-1 lg:overflow-y-auto">
      <h1 class="text-3xl font-bold tracking-tight">{{ loc(product, 'name') }}</h1>

      <div>
        <h2 class="mb-2 text-sm font-semibold">{{ t('designer.color') }}</h2>
        <div class="flex gap-3">
          <button
            v-for="c in colors"
            :key="c.code"
            :title="c.label"
            :aria-label="c.label"
            :aria-pressed="c.code === doc.color_code"
            :class="[
              'h-10 w-10 rounded-full border border-neutral-300 ring-offset-2 transition',
              c.code === doc.color_code ? 'ring-2 ring-coral' : 'hover:ring-2 hover:ring-neutral-300',
            ]"
            :style="{ backgroundColor: c.hex }"
            data-testid="color"
            @click="doc.color_code = c.code; doc.quantities = {}"
          />
        </div>
      </div>

      <div>
        <h2 class="mb-2 text-sm font-semibold">{{ t('designer.area') }}</h2>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="a in product.print_areas"
            :key="a.code"
            :class="['chip', a.code === areaCode && 'chip-active']"
            :aria-pressed="a.code === areaCode"
            @click="areaCode = a.code"
          >
            {{ loc(a, 'name') }} <span class="opacity-70">{{ a.width_mm }}×{{ a.height_mm }}</span>
          </button>
        </div>
      </div>

      <div class="space-y-3">
        <label
          class="flex cursor-pointer flex-col items-center gap-1 rounded-2xl border-2 border-dashed border-coral/40 bg-card px-4 py-5 text-center text-sm transition hover:border-coral"
        >
          <svg viewBox="0 0 24 24" class="h-6 w-6 text-coral" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M12 16V4" /><polyline points="7 9 12 4 17 9" /><path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3" />
          </svg>
          <span class="font-medium">{{ busy === 'upload' ? t('designer.uploading') : t('designer.upload') }}</span>
          <input
            type="file"
            accept="image/png,image/jpeg,image/webp"
            class="hidden"
            :disabled="busy !== null"
            data-testid="upload"
            @change="onUpload"
          >
        </label>
        <ul class="space-y-2 text-sm">
          <li v-for="{ p, i } in areaPlacements" :key="i" class="flex items-center gap-3 rounded-xl bg-card px-3 py-2">
            <span class="font-semibold text-coral">#{{ i + 1 }}</span>
            <select v-model="p.method" class="field flex-1 px-3 py-1.5" :aria-label="t('designer.method')">
              <option v-for="m in area?.methods" :key="m" :value="m">{{ t(`designer.${m}`) }}</option>
            </select>
            <button class="text-red-700 hover:underline" @click="doc.placements.splice(i, 1)">{{ t('designer.remove') }}</button>
          </li>
        </ul>
        <p v-if="invalid" class="text-sm text-red-700" data-testid="outside">{{ t('designer.outside') }}</p>
      </div>

      <div>
        <h2 class="mb-2 text-sm font-semibold">{{ t('designer.quantities') }}</h2>
        <div class="grid grid-cols-5 gap-2">
          <label v-for="v in sizes" :key="v.size" class="flex flex-col text-center text-sm">
            <span class="mb-1 font-medium">{{ v.size }}</span>
            <input
              type="number"
              min="0"
              max="10000"
              class="field w-full px-1 py-2 text-center"
              :disabled="!v.in_stock"
              :value="doc.quantities[v.size] ?? ''"
              @input="setQty(v.size, ($event.target as HTMLInputElement).value)"
            >
            <small v-if="!v.in_stock" class="mt-1 text-red-700">{{ t('designer.outOfStock') }}</small>
          </label>
        </div>
        <p class="mt-3 text-sm">{{ t('designer.total') }}: <strong>{{ total }}</strong></p>
      </div>

      <div class="mt-auto space-y-3 border-t border-neutral-100 pt-5">
        <div class="flex flex-wrap gap-3">
          <button
            class="btn-secondary"
            :disabled="busy !== null || invalid"
            data-testid="save"
            @click="save"
          >
            {{ busy === 'save' ? t('designer.saving') : t('designer.save') }}
          </button>
          <RouterLink
            v-if="canOrder"
            :to="{ name: 'checkout', params: { designId } }"
            class="btn-primary flex-1"
            data-testid="order"
          >
            {{ t('designer.order') }} <span aria-hidden="true">›</span>
          </RouterLink>
        </div>
        <p v-if="!canOrder && designId && dirty" class="text-xs text-neutral-500">{{ t('designer.saveToOrder') }}</p>
        <div v-if="message && !(message.kind === 'ok' && dirty)" :class="message.kind === 'ok' ? 'text-emerald-700' : 'text-red-700'" class="text-sm" role="status">
          {{ message.text }}
          <ul v-if="message.errors" class="list-disc pl-5">
            <li v-for="e in message.errors" :key="e.field + e.code"><code>{{ e.field }}</code>: {{ e.code }}</li>
          </ul>
        </div>
      </div>
    </section>
  </main>
</template>
