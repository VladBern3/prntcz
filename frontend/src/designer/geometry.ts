/**
 * Pure geometry shared by the designer UI. Must match backend
 * app/services/designs.py::placement_fits (the backend is authoritative).
 */
import type { Placement } from '../api/types'

const EPS = 1e-6

export interface Rect {
  x: number
  y: number
  width: number
  height: number
}

/** True if the rotated placement lies fully inside a print area of widthMm x heightMm. */
export function placementFits(p: Placement, widthMm: number, heightMm: number): boolean {
  const cx = (p.x + p.width / 2) * widthMm
  const cy = (p.y + p.height / 2) * heightMm
  const a = (p.width * widthMm) / 2
  const b = (p.height * heightMm) / 2
  const t = (p.rotation * Math.PI) / 180
  const ex = Math.abs(a * Math.cos(t)) + Math.abs(b * Math.sin(t))
  const ey = Math.abs(a * Math.sin(t)) + Math.abs(b * Math.cos(t))
  return cx - ex >= -EPS && cy - ey >= -EPS && cx + ex <= widthMm + EPS && cy + ey <= heightMm + EPS
}

/** Node geometry on stage (center-anchored, as Konva nodes use offset = size / 2). */
export interface NodeGeom {
  cx: number
  cy: number
  width: number
  height: number
  rotation: number
}

export function toStage(p: Placement, area: Rect): NodeGeom {
  return {
    cx: area.x + (p.x + p.width / 2) * area.width,
    cy: area.y + (p.y + p.height / 2) * area.height,
    width: p.width * area.width,
    height: p.height * area.height,
    rotation: p.rotation,
  }
}

const round = (v: number) => Math.round(v * 10000) / 10000

export function fromStage(g: NodeGeom, area: Rect): Pick<Placement, 'x' | 'y' | 'width' | 'height' | 'rotation'> {
  const width = g.width / area.width
  const height = g.height / area.height
  let rotation = g.rotation % 360
  if (rotation > 180) rotation -= 360
  if (rotation < -180) rotation += 360
  return {
    x: round((g.cx - area.x) / area.width - width / 2),
    y: round((g.cy - area.y) / area.height - height / 2),
    width: round(width),
    height: round(height),
    rotation: round(rotation),
  }
}

/** Initial placement: centered, 60% of the area width, keeping the image aspect ratio. */
export function initialPlacement(
  imgW: number,
  imgH: number,
  areaMm: { width: number; height: number },
): Pick<Placement, 'x' | 'y' | 'width' | 'height' | 'rotation'> {
  let width = 0.6
  let height = (width * areaMm.width * (imgH / imgW)) / areaMm.height
  if (height > 0.9) {
    width *= 0.9 / height
    height = 0.9
  }
  return { x: round((1 - width) / 2), y: round((1 - height) / 2), width: round(width), height: round(height), rotation: 0 }
}
