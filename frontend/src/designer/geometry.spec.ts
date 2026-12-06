import { describe, expect, it } from 'vitest'

import type { Placement } from '../api/types'
import { fromStage, initialPlacement, placementFits, toStage } from './geometry'

const p = (o: Partial<Placement> = {}): Placement => ({
  asset_id: 'a',
  area: 'front',
  method: 'print',
  x: 0.1,
  y: 0.1,
  width: 0.8,
  height: 0.8,
  rotation: 0,
  ...o,
})

describe('placementFits (mirrors backend)', () => {
  it('accepts a centered placement and rejects it rotated 45°', () => {
    expect(placementFits(p(), 100, 100)).toBe(true)
    expect(placementFits(p({ rotation: 45 }), 100, 100)).toBe(false)
  })
  it('accepts a small rotated placement', () => {
    expect(placementFits(p({ x: 0.3, y: 0.3, width: 0.4, height: 0.4, rotation: 45 }), 100, 100)).toBe(true)
  })
  it('rejects overflow on the right', () => {
    expect(placementFits(p({ x: 0.7, width: 0.5 }), 300, 400)).toBe(false)
  })
})

describe('stage conversion', () => {
  const area = { x: 100, y: 50, width: 200, height: 300 }
  it('round-trips', () => {
    const original = p({ x: 0.2, y: 0.3, width: 0.4, height: 0.25, rotation: -30 })
    const back = fromStage(toStage(original, area), area)
    expect(back).toEqual({ x: 0.2, y: 0.3, width: 0.4, height: 0.25, rotation: -30 })
  })
  it('normalizes rotation into [-180, 180]', () => {
    expect(fromStage({ cx: 200, cy: 200, width: 20, height: 20, rotation: 270 }, area).rotation).toBe(-90)
  })
})

describe('initialPlacement', () => {
  it('keeps aspect ratio and fits the area', () => {
    const ip = initialPlacement(400, 200, { width: 300, height: 400 })
    expect(ip.width).toBe(0.6)
    expect(ip.height).toBeCloseTo((0.6 * 300 * 0.5) / 400, 3)
    expect(placementFits({ ...p(), ...ip }, 300, 400)).toBe(true)
  })
  it('scales down very tall images', () => {
    const ip = initialPlacement(100, 1000, { width: 100, height: 100 })
    expect(ip.height).toBeLessThanOrEqual(0.9)
    expect(placementFits({ ...p(), ...ip }, 100, 100)).toBe(true)
  })
})
