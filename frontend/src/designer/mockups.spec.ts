import { describe, expect, it } from 'vitest'

import type { PrintArea } from '../api/types'
import { areaRectOnPhoto, areaSide, catalogImage, mockupFor } from './mockups'

const area = (code: string, w: number, h: number): PrintArea => ({
  code,
  name_cs: code,
  name_en: code,
  width_mm: w,
  height_mm: h,
  methods: ['print'],
  prices_minor: {},
})

describe('mockups', () => {
  it('uses real photos for black and white', () => {
    expect(mockupFor('classic-tshirt', 'black', '#111111', 'back')).toMatchObject({
      src: '/mockups/classic-tshirt/black-back.webp',
      tint: null,
    })
  })

  it('tints the white photo for colors without a photo', () => {
    expect(mockupFor('classic-tshirt', 'navy', '#1f2a44', 'front')).toMatchObject({
      src: '/mockups/classic-tshirt/white-front.webp',
      tint: '#1f2a44',
    })
  })

  it('has no mockup for unknown products', () => {
    expect(mockupFor('cap', 'black', '#000', 'front')).toBeNull()
    expect(catalogImage('cap', ['black'])).toBeNull()
  })

  it('maps areas to the right side', () => {
    expect(areaSide('front')).toBe('front')
    expect(areaSide('left_chest')).toBe('front')
    expect(areaSide('back')).toBe('back')
  })

  it('places every print area inside the photo, between collar and hem', () => {
    for (const color of ['white', 'black']) {
      for (const [code, w, h] of [['front', 300, 400], ['back', 300, 400], ['left_chest', 100, 100]] as const) {
        const m = mockupFor('classic-tshirt', color, '#fff', areaSide(code))!
        const r = areaRectOnPhoto(area(code, w, h), m.calibration, 460)
        expect(r.x).toBeGreaterThan(0)
        expect(r.x + r.width).toBeLessThan(460)
        expect(r.y).toBeGreaterThan(m.calibration.top * 460)
        expect(r.y + r.height).toBeLessThan(m.calibration.hem * 460)
      }
    }
  })

  it('keeps physical proportions (300x400 mm stays 3:4)', () => {
    const m = mockupFor('classic-tshirt', 'white', '#fff', 'front')!
    const r = areaRectOnPhoto(area('front', 300, 400), m.calibration, 460)
    expect(r.width / r.height).toBeCloseTo(0.75, 5)
  })
})
