// Mirrors backend Pydantic schemas (app/schemas/*). Keep in sync.

export type Role = 'guest' | 'customer' | 'admin'
export interface Me {
  role: Role
  email: string | null
}

export interface Variant {
  id: number
  sku: string
  color_code: string
  color_name_cs: string
  color_name_en: string
  color_hex: string
  size: string
  in_stock: boolean
}

export interface PrintArea {
  code: string
  name_cs: string
  name_en: string
  width_mm: number
  height_mm: number
  methods: ('print' | 'embroidery')[]
}

export interface Product {
  id: number
  slug: string
  name_cs: string
  name_en: string
  description_cs: string
  description_en: string
  base_price_minor: number
  currency: string
  variants: Variant[]
  print_areas: PrintArea[]
}

export interface Asset {
  id: string
  original_filename: string
  width_px: number
  height_px: number
}

export interface Placement {
  asset_id: string
  area: string
  method: 'print' | 'embroidery'
  x: number
  y: number
  width: number
  height: number
  rotation: number
}

export interface DesignDocument {
  color_code: string
  placements: Placement[]
  quantities: Record<string, number>
}

export interface Design {
  id: string
  product_slug: string
  revision: number
  document: DesignDocument
  updated_at: string
}

export interface FieldError {
  field: string
  code: string
}
