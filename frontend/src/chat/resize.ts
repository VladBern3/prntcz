/**
 * Size of the prnter chat panel. The panel is anchored bottom-right, so it grows to the left and
 * upwards. Sizes are clamped to a minimum and to the viewport; the user's choice is remembered.
 */
export interface Size {
  width: number
  height: number
}

export const DEFAULT_SIZE: Size = { width: 352, height: 512 }
export const MIN_SIZE: Size = { width: 288, height: 320 }
const MARGIN = 32 // free space kept around the panel (left + right / top + bottom)
const BUBBLE = 72 // the chat bubble and gap below the panel

export function clampSize(s: Size, viewport: Size): Size {
  const maxW = Math.max(MIN_SIZE.width, viewport.width - MARGIN)
  const maxH = Math.max(MIN_SIZE.height, viewport.height - MARGIN - BUBBLE)
  return {
    width: Math.round(Math.min(maxW, Math.max(MIN_SIZE.width, s.width))),
    height: Math.round(Math.min(maxH, Math.max(MIN_SIZE.height, s.height))),
  }
}

/** Parse a stored size; anything malformed falls back to the default. */
export function parseSize(raw: string | null): Size {
  try {
    const v = JSON.parse(raw ?? '') as Partial<Size>
    if (Number.isFinite(v.width) && Number.isFinite(v.height)) return { width: v.width!, height: v.height! }
  } catch {
    /* fall through */
  }
  return { ...DEFAULT_SIZE }
}
