// Mirrors backend Pydantic schemas (app/schemas/*). Keep in sync.

/** Least to most trusted. What each role may do is decided by the API (core/permissions.py). */
export type Role = 'guest' | 'user' | 'worker' | 'admin' | 'super_admin'
export type AssignableRole = Exclude<Role, 'guest'>
export type Permission =
  | 'admin.access'
  | 'orders.view'
  | 'orders.manage'
  | 'catalog.manage'
  | 'chats.view'
  | 'metrics.view'
  | 'knowledge.manage'
  | 'users.view'
  | 'roles.assign'
export interface Me {
  role: Role
  email: string | null
  /** For showing UI only; the API checks every request. */
  permissions?: Permission[]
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

// --- Admin: prnter conversation review (M12) ---
export type ChatFlag = 'errors' | 'blocked' | 'tools' | 'ordered'
export type ChatSort = 'recent' | 'cost'

export interface ChatSummary {
  id: string
  started_at: string
  last_at: string
  customer: string | null // account email; null = guest
  messages: number
  turns: number
  cost_usd: number
  errors: number
  blocked: number
  tool_calls: number
  first_question: string
  orders: number[]
}

export interface ChatList {
  totals: { days: number; conversations: number; turns: number; cost_usd: number; cost_per_conversation: number | null }
  items: ChatSummary[]
}

export interface ToolTrace {
  name: string
  ok: boolean
  error?: string | null
  authz?: string | null
  latency_ms?: number | null
}

export interface TurnTrace {
  outcome: string | null
  error: string | null
  model: string | null
  prompt: string | null
  input_tokens: number
  output_tokens: number
  cache_read_tokens: number
  cache_write_tokens: number
  cost_usd: number | null
  latency_ms: number | null
  first_token_ms: number | null
  steps: number
  fallback_used: boolean
  tools: ToolTrace[]
  retrieval: { status?: string; best_score?: number | null; chunks?: { id: string; score: number }[]; latency_ms?: number } | null
  sources: { id: string; title?: string; question?: string }[]
  proposals: number
  guard: { input?: string[]; blocked?: string | null; flags?: string[] } | null
  trace_id: string | null
}

export interface ChatDetail {
  summary: ChatSummary
  prompt_version: string
  messages: { id: number; role: 'user' | 'assistant'; content: string; created_at: string; trace: TurnTrace | null }[]
  orders: { id: string; number: number; status: OrderStatus; total_minor: number; currency: string; created_at: string }[]
}

// --- Knowledge base (M13) ---

export type KnowledgeStatus = 'draft' | 'published' | 'archived'

export interface KnowledgeItem { question: string; answer: string }
export interface KnowledgeSection { title: string; intro: string; items: KnowledgeItem[] }
export interface KnowledgeMeta {
  title: string
  language: 'cs' | 'en'
  category: string
  visibility: 'public' | 'internal'
  source: string
}
export interface KnowledgeContent { meta: KnowledgeMeta; sections: KnowledgeSection[]; notes: string }

export interface KnowledgeSummary {
  id: string
  title: string
  status: KnowledgeStatus
  version: string
  has_draft: boolean
  questions: number
  updated_at: string
  published_at: string | null
}

export interface KnowledgeDetail {
  summary: KnowledgeSummary
  content: KnowledgeContent
  is_draft: boolean
  updated: string | null
  revisions: { id: number; version: string; note: string; created_by: string | null; created_at: string }[]
}

export interface KnowledgePreview {
  changes: { chunk_id: string; question: string; change: 'added' | 'changed' | 'removed' | 'unchanged' }[]
  rejected: Record<string, string[]>
  errors: string[]
  to_embed: number
}

export interface IndexReport {
  indexed: boolean
  added: number
  updated: number
  deleted: number
  unchanged: number
  error: string | null
}

export interface ImportResult {
  id: string
  method: 'markdown' | 'claude'
  questions: number
  cost_usd: number | null
  model: string | null
  warnings: string[]
}
