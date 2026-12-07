<script setup lang="ts">
/**
 * Konva canvas for one print area. Renders the product photo (front or back, tinted for colors
 * without a photo), the print area in real proportions and the placements of that area; emits
 * normalized geometry after drag/resize/rotate.
 * Konva is used imperatively (no wrapper library). Preview only — not production artwork.
 */
import Konva from 'konva'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

import type { Placement, PrintArea } from '../api/types'
import { fromStage, placementFits, type Rect, toStage } from './geometry'
import { areaRectOnPhoto, areaSide, mockupFor, type Mockup } from './mockups'

const props = defineProps<{
  productSlug: string
  colorCode: string
  colorHex: string
  area: PrintArea
  placements: Placement[] // all placements; only those for `area` are drawn
  readonly?: boolean // admin/order preview: no dragging or resizing
  assetUrl?: (assetId: string) => string // admin reads order logos through the order
  fluid?: boolean // fill the parent (largest square that fits); otherwise a fixed SIZE square
}>()
const emit = defineEmits<{
  change: [index: number, geom: Pick<Placement, 'x' | 'y' | 'width' | 'height' | 'rotation'>]
}>()

const SIZE = 460 // logical stage size; all geometry is in this space and scaled for display

// Fallback for products without photos: a simple silhouette and fixed area positions.
const SILHOUETTE = [175, 30, 135, 40, 65, 90, 100, 160, 130, 140, 130, 440, 330, 440, 330, 140, 360, 160, 395, 90, 325, 40, 285, 30, 260, 50, 230, 55, 205, 50]
function fallbackRect(a: PrintArea): Rect {
  const width = a.width_mm * 0.6
  const height = a.height_mm * 0.6
  if (a.code === 'left_chest') return { x: 260, y: 105, width, height }
  return { x: (SIZE - width) / 2, y: 110, width, height }
}

const container = ref<HTMLDivElement>()
const wrapper = ref<HTMLDivElement>()
const side = ref(SIZE)
let observer: ResizeObserver | null = null
let stage: Konva.Stage | null = null
let layer: Konva.Layer
let photo: Konva.Image
let silhouette: Konva.Line
let areaBox: Konva.Rect
let transformer: Konva.Transformer

const images = new Map<string, HTMLImageElement>()
const tinted = new Map<string, HTMLCanvasElement>()

function loadImage(src: string): HTMLImageElement {
  let img = images.get(src)
  if (!img) {
    img = new window.Image()
    img.onload = () => render()
    img.src = src
    images.set(src, img)
  }
  return img
}

/** White photo x color (multiply), clipped back to the photo's alpha. Cached per src+color. */
function tintedPhoto(img: HTMLImageElement, hex: string): HTMLCanvasElement | null {
  if (!img.complete || !img.naturalWidth) return null
  const key = `${img.src}|${hex}`
  let canvas = tinted.get(key)
  if (!canvas) {
    canvas = document.createElement('canvas')
    canvas.width = img.naturalWidth
    canvas.height = img.naturalHeight
    const ctx = canvas.getContext('2d')!
    ctx.drawImage(img, 0, 0)
    ctx.globalCompositeOperation = 'multiply'
    ctx.fillStyle = hex
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    ctx.globalCompositeOperation = 'destination-in'
    ctx.drawImage(img, 0, 0)
    tinted.set(key, canvas)
  }
  return canvas
}

function drawGarment(mockup: Mockup | null) {
  silhouette.visible(!mockup)
  photo.visible(!!mockup)
  if (!mockup) {
    silhouette.fill(props.colorHex)
    return
  }
  const img = loadImage(mockup.src)
  photo.image(mockup.tint ? (tintedPhoto(img, mockup.tint) ?? undefined) : img)
}

function render() {
  if (!stage) return
  const mockup = mockupFor(props.productSlug, props.colorCode, props.colorHex, areaSide(props.area.code))
  drawGarment(mockup)
  const rect = mockup ? areaRectOnPhoto(props.area, mockup.calibration, SIZE) : fallbackRect(props.area)
  areaBox.setAttrs({ ...rect })

  layer.find('.placement').forEach((n) => n.destroy())
  transformer.nodes([])
  let anyInvalid = false

  props.placements.forEach((p, index) => {
    if (p.area !== props.area.code) return
    const fits = placementFits(p, props.area.width_mm, props.area.height_mm)
    anyInvalid ||= !fits
    const g = toStage(p, rect)
    const node = new Konva.Image({
      name: 'placement',
      // same-origin; the cookie authorizes (owner, or admin through the order)
      image: loadImage(props.assetUrl?.(p.asset_id) ?? `/api/v1/assets/${p.asset_id}/content`),
      x: g.cx,
      y: g.cy,
      width: g.width,
      height: g.height,
      offsetX: g.width / 2,
      offsetY: g.height / 2,
      rotation: g.rotation,
      draggable: !props.readonly,
      stroke: fits ? undefined : '#dc2626',
      strokeWidth: fits ? 0 : 2,
    })
    const commit = () => {
      const width = node.width() * node.scaleX()
      const height = node.height() * node.scaleY()
      emit('change', index, fromStage({ cx: node.x(), cy: node.y(), width, height, rotation: node.rotation() }, rect))
    }
    if (!props.readonly) {
      node.on('dragend transformend', commit)
      node.on('mousedown touchstart', () => transformer.nodes([node]))
    }
    layer.add(node)
  })

  const dark = parseInt(props.colorHex.slice(1, 3), 16) < 128
  areaBox.stroke(anyInvalid ? '#dc2626' : dark ? 'rgba(255,255,255,0.7)' : 'rgba(0,0,0,0.45)')
  transformer.moveToTop()
  layer.batchDraw()
}

onMounted(() => {
  stage = new Konva.Stage({ container: container.value!, width: SIZE, height: SIZE })
  layer = new Konva.Layer()
  photo = new Konva.Image({ image: undefined, x: 0, y: 0, width: SIZE, height: SIZE, listening: false })
  silhouette = new Konva.Line({ points: SILHOUETTE, closed: true, stroke: '#a3a3a3', strokeWidth: 2 })
  areaBox = new Konva.Rect({ dash: [6, 4], strokeWidth: 1.5, listening: false })
  transformer = new Konva.Transformer({
    keepRatio: true,
    enabledAnchors: ['top-left', 'top-right', 'bottom-left', 'bottom-right'],
    rotationSnaps: [0, 90, 180, 270],
  })
  layer.add(photo, silhouette, areaBox, transformer)
  stage.add(layer)
  // Click on empty space deselects.
  stage.on('mousedown touchstart', (e) => {
    if (e.target === stage || e.target === silhouette) transformer.nodes([])
  })
  render()
  if (props.fluid && wrapper.value && typeof ResizeObserver !== 'undefined') {
    observer = new ResizeObserver(([entry]) => {
      const { width, height } = entry!.contentRect
      resize(Math.max(200, Math.floor(Math.min(width, height))))
    })
    observer.observe(wrapper.value)
  }
})

/** Display size only: the stage is scaled, so geometry and pointer handling stay in SIZE space. */
function resize(px: number) {
  if (!stage || px === side.value) return
  side.value = px
  stage.size({ width: px, height: px })
  stage.scale({ x: px / SIZE, y: px / SIZE })
  stage.batchDraw()
}

watch(() => [props.productSlug, props.colorCode, props.colorHex, props.area, props.placements], render, {
  deep: true,
})

onBeforeUnmount(() => {
  observer?.disconnect()
  stage?.destroy()
  stage = null
})
</script>

<template>
  <div ref="wrapper" :class="fluid ? 'flex h-full w-full items-center justify-center' : 'inline-block'">
    <div
      ref="container"
      :class="fluid ? '' : 'rounded-xl border border-neutral-200 bg-neutral-100'"
      :style="{ width: `${side}px`, height: `${side}px` }"
      data-testid="designer-canvas"
    />
  </div>
</template>
