import type { DesignDocument } from '../api/types'

/** Quote inputs implied by a design; mirrors backend pricing.request_from_design. */
export function quoteRequest(productSlug: string, doc: DesignDocument, designId?: string) {
  const decorations: Record<string, 'print' | 'embroidery'> = {}
  for (const p of doc.placements) {
    // Several logos in one area share one decoration; embroidery wins if methods differ.
    if (decorations[p.area] !== 'embroidery') decorations[p.area] = p.method
  }
  return {
    product_slug: productSlug,
    color_code: doc.color_code,
    quantities: Object.fromEntries(Object.entries(doc.quantities).filter(([, n]) => n > 0)),
    decorations: Object.entries(decorations).map(([area, method]) => ({ area, method })),
    ...(designId ? { design_id: designId } : {}),
  }
}

