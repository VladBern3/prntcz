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
  prices_minor: Partial<Record<'print' | 'embroidery', number>>
}

export interface DiscountTier {
  min_quantity: number
  percent_bp: number
}

export interface Product {
  id: number
  slug: string
  name_cs: string
  name_en: string
  description_cs: string
  description_en: string
  base_price_minor: number
  embroidery_setup_minor: number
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

export interface QuoteLine {
  code: 'garment' | 'decoration' | 'discount' | 'setup'
  label: string
  quantity: number
  unit_minor: number
  total_minor: number
}

export interface Quote {
  id: string
  lines: QuoteLine[]
  total_quantity: number
  discount_percent: number
  total_minor: number
  currency: string
  indicative: boolean
  stock: { size: string; requested: number; available: boolean }[]
}

export type OrderStatus = 'new' | 'confirmed' | 'in_production' | 'dispatched' | 'completed' | 'cancelled'
export type DeliveryMethod = 'pickup' | 'zasilkovna'

export interface Pricing {
  lines: QuoteLine[]
  total_quantity: number
  discount_percent: number
  price_list: string
  indicative: boolean
}

export interface Order {
  id: string
  number: number
  status: OrderStatus
  created_at: string
  product_slug: string
  design_id: string | null
  document: DesignDocument
  pricing: Pricing
  total_minor: number
  currency: string
  delivery_method: DeliveryMethod
  pickup_point: string | null
}

export interface AdminOrderSummary {
  id: string
  number: number
  status: OrderStatus
  created_at: string
  customer_name: string
  email: string
  phone: string
  delivery_method: DeliveryMethod
  total_quantity: number
  total_minor: number
  currency: string
}

export interface ProductionPlacement {
  index: number
  area: string
  area_name: string
  method: 'print' | 'embroidery'
  asset_id: string
  original_filename: string
  width_px: number
  height_px: number
  width_mm: number
  height_mm: number
  x_mm: number
  y_mm: number
  rotation: number
  dpi: number
}

export interface AdminOrderDetail extends AdminOrderSummary {
  owner: string
  pickup_point: string | null
  customer_note: string | null
  admin_note: string | null
  status_changed_at: string
  product_slug: string
  product_name: string
  color_code: string
  color_name: string
  color_hex: string
  document: DesignDocument
  pricing: Pricing
  production: ProductionPlacement[]
  allowed_transitions: OrderStatus[]
}
