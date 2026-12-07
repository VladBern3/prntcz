import { describe, expect, it } from 'vitest'

import { clampSize, DEFAULT_SIZE, MIN_SIZE, parseSize } from './resize'

const VP = { width: 1440, height: 900 }

describe('chat panel size', () => {
  it('keeps a minimum and stays inside the viewport', () => {
    expect(clampSize({ width: 10, height: 10 }, VP)).toEqual(MIN_SIZE)
    expect(clampSize({ width: 5000, height: 5000 }, VP)).toEqual({ width: 1440 - 32, height: 900 - 32 - 72 })
    expect(clampSize({ width: 500.4, height: 600.6 }, VP)).toEqual({ width: 500, height: 601 })
  })

  it('never goes below the minimum on a tiny screen', () => {
    expect(clampSize({ width: 400, height: 400 }, { width: 200, height: 200 })).toEqual(MIN_SIZE)
  })

  it('falls back to the default for malformed storage', () => {
    expect(parseSize(null)).toEqual(DEFAULT_SIZE)
    expect(parseSize('nope')).toEqual(DEFAULT_SIZE)
    expect(parseSize('{"width":"x"}')).toEqual(DEFAULT_SIZE)
    expect(parseSize('{"width":500,"height":600}')).toEqual({ width: 500, height: 600 })
  })
})
