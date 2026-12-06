<script setup lang="ts">
/**
 * Konva canvas for one print area. Renders the shirt silhouette, the print area and the
 * placements of that area; emits normalized geometry after drag/resize/rotate.
 * Konva is used imperatively (no wrapper library). Preview only — not production artwork.
 */
import Konva from 'konva'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

import type { Placement, PrintArea } from '../api/types'
import { fromStage, placementFits, type Rect, toStage } from './geometry'

const props = defineProps<{
  colorHex: string
  area: PrintArea
  placements: Placement[] // all placements; only those for `area` are drawn
}>()
const emit = defineEmits<{
  change: [index: number, geom: Pick<Placement, 'x' | 'y' | 'width' | 'height' | 'rotation'>]
}>()

const W = 400
const H = 460
const PX_PER_MM = 0.6

/** Where each print area sits on the silhouette (stage px). */
function areaRect(a: PrintArea): Rect {
  const width = a.width_mm * PX_PER_MM
  const height = a.height_mm * PX_PER_MM
  if (a.code === 'left_chest') return { x: 225, y: 105, width, height } // wearer's left
  return { x: (W - width) / 2, y: 110, width, height }
}

const SHIRT = [150, 30, 110, 40, 40, 90, 75, 160, 105, 140, 105, 440, 295, 440, 295, 140, 325, 160, 360, 90, 290, 40, 250, 30, 225, 50, 200, 55, 175, 50]

const container = ref<HTMLDivElement>()
let stage: Konva.Stage | null = null
let layer: Konva.Layer
let shirt: Konva.Line
let areaBox: Konva.Rect
let transformer: Konva.Transformer
const images = new Map<string, HTMLImageElement>()

function image(assetId: string): HTMLImageElement {
  let img = images.get(assetId)
  if (!img) {
    img = new window.Image()
    img.onload = () => layer?.batchDraw()
    img.src = `/api/v1/assets/${assetId}/content` // same-origin; session cookie authorizes
    images.set(assetId, img)
  }
  return img
}

function render() {
  if (!stage) return
  const rect = areaRect(props.area)
  shirt.fill(props.colorHex)
  const dark = parseInt(props.colorHex.slice(1, 3), 16) < 128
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
      image: image(p.asset_id),
      x: g.cx,
      y: g.cy,
      width: g.width,
      height: g.height,
      offsetX: g.width / 2,
      offsetY: g.height / 2,
      rotation: g.rotation,
      draggable: true,
      stroke: fits ? undefined : '#dc2626',
      strokeWidth: fits ? 0 : 2,
    })
    const commit = () => {
      const width = node.width() * node.scaleX()
      const height = node.height() * node.scaleY()
      emit('change', index, fromStage({ cx: node.x(), cy: node.y(), width, height, rotation: node.rotation() }, rect))
    }
    node.on('dragend transformend', commit)
    node.on('mousedown touchstart', () => transformer.nodes([node]))
    layer.add(node)
  })

  areaBox.stroke(anyInvalid ? '#dc2626' : dark ? '#e5e5e5' : '#737373')
  transformer.moveToTop()
  layer.batchDraw()
}

onMounted(() => {
  stage = new Konva.Stage({ container: container.value!, width: W, height: H })
  layer = new Konva.Layer()
  shirt = new Konva.Line({ points: SHIRT, closed: true, stroke: '#a3a3a3', strokeWidth: 2 })
  areaBox = new Konva.Rect({ dash: [6, 4], strokeWidth: 1.5, listening: false })
  transformer = new Konva.Transformer({
    keepRatio: true,
    enabledAnchors: ['top-left', 'top-right', 'bottom-left', 'bottom-right'],
    rotationSnaps: [0, 90, 180, 270],
  })
  layer.add(shirt, areaBox, transformer)
  stage.add(layer)
  // Click on empty space deselects.
  stage.on('mousedown touchstart', (e) => {
    if (e.target === stage || e.target === shirt) transformer.nodes([])
  })
  render()
})

watch(() => [props.colorHex, props.area, props.placements], render, { deep: true })

onBeforeUnmount(() => {
  stage?.destroy()
  stage = null
})
</script>

<template>
  <div ref="container" class="rounded-xl border border-neutral-200 bg-neutral-50" data-testid="designer-canvas" />
</template>
