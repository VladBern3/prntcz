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
  <main v-if="product" class="mx-auto grid max-w-6xl gap-8 p-8 lg:grid-cols-[auto_1fr]">
    <section class="space-y-2">
      <DesignerCanvas
        v-if="area"
        :product-slug="product.slug"
        :color-code="doc.color_code"
        :color-hex="colorHex"
        :area="area"
        :placements="doc.placements"
        @change="onCanvasChange"
      />
      <p class="text-xs text-neutral-500">{{ t('designer.hint') }} {{ t('designer.preview') }}</p>
    </section>

    <section class="space-y-6">
      <h1 class="text-2xl font-bold">{{ loc(product, 'name') }}</h1>

      <div>
        <h2 class="mb-2 font-medium">{{ t('designer.color') }}</h2>
        <div class="flex gap-2">
          <button
            v-for="c in colors"
            :key="c.code"
            :title="c.label"
            :aria-label="c.label"
            :class="['h-9 w-9 rounded-full border-2', c.code === doc.color_code ? 'border-neutral-900' : 'border-neutral-300']"
            :style="{ backgroundColor: c.hex }"
            data-testid="color"
            @click="doc.color_code = c.code; doc.quantities = {}"
          />
        </div>
      </div>

      <div>
        <h2 class="mb-2 font-medium">{{ t('designer.area') }}</h2>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="a in product.print_areas"
            :key="a.code"
            :class="['rounded-lg border px-3 py-1.5 text-sm', a.code === areaCode ? 'border-neutral-900 bg-neutral-900 text-white' : 'border-neutral-300']"
            @click="areaCode = a.code"
          >
            {{ loc(a, 'name') }} ({{ a.width_mm }}×{{ a.height_mm }} mm)
          </button>
        </div>
      </div>

      <div class="space-y-2">
        <label class="inline-block cursor-pointer rounded-lg border border-dashed border-neutral-400 px-4 py-2 text-sm hover:bg-neutral-50">
          {{ busy === 'upload' ? t('designer.uploading') : t('designer.upload') }}
          <input
            type="file"
            accept="image/png,image/jpeg,image/webp"
            class="hidden"
            :disabled="busy !== null"
            data-testid="upload"
            @change="onUpload"
          >
        </label>
        <ul class="space-y-1 text-sm">
          <li v-for="{ p, i } in areaPlacements" :key="i" class="flex items-center gap-3">
            <span class="text-neutral-500">#{{ i + 1 }}</span>
            <select v-model="p.method" class="rounded border border-neutral-300 px-2 py-1" :aria-label="t('designer.method')">
              <option v-for="m in area?.methods" :key="m" :value="m">{{ t(`designer.${m}`) }}</option>
            </select>
            <button class="text-red-700 hover:underline" @click="doc.placements.splice(i, 1)">{{ t('designer.remove') }}</button>
          </li>
        </ul>
        <p v-if="invalid" class="text-sm text-red-700" data-testid="outside">{{ t('designer.outside') }}</p>
      </div>

      <div>
        <h2 class="mb-2 font-medium">{{ t('designer.quantities') }}</h2>
        <div class="flex flex-wrap gap-3">
          <label v-for="v in sizes" :key="v.size" class="flex flex-col text-sm">
            <span>{{ v.size }} <small v-if="!v.in_stock" class="text-red-700">{{ t('designer.outOfStock') }}</small></span>
            <input
              type="number"
              min="0"
              max="10000"
              class="w-20 rounded border border-neutral-300 px-2 py-1"
              :disabled="!v.in_stock"
              :value="doc.quantities[v.size] ?? ''"
              @input="setQty(v.size, ($event.target as HTMLInputElement).value)"
            >
          </label>
        </div>
        <p class="mt-2 text-sm">{{ t('designer.total') }}: <strong>{{ total }}</strong></p>
      </div>

      <div class="space-y-2">
        <button
          class="rounded-lg bg-neutral-900 px-5 py-2 text-white hover:bg-neutral-700 disabled:opacity-40"
          :disabled="busy !== null || invalid"
          data-testid="save"
          @click="save"
        >
          {{ busy === 'save' ? t('designer.saving') : t('designer.save') }}
        </button>
        <RouterLink
          v-if="canOrder"
          :to="{ name: 'checkout', params: { designId } }"
          class="ml-3 inline-block rounded-lg bg-emerald-700 px-5 py-2 text-white hover:bg-emerald-600"
          data-testid="order"
        >
          {{ t('designer.order') }}
        </RouterLink>
        <p v-else-if="designId && dirty" class="text-xs text-neutral-500">{{ t('designer.saveToOrder') }}</p>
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
