/** Small formatters for the admin AI views. */

/** USD with enough precision for per-answer costs (cents of a cent). */
export function usd(value: number): string {
  if (value === 0) return '$0'
  const digits = value >= 1 ? 2 : value >= 0.01 ? 3 : 4
  return `$${value.toFixed(digits)}`
}

/** 1234 -> "1 234" (thin grouping, locale-neutral for token counts). */
export function count(n: number): string {
  return n.toLocaleString('cs-CZ')
}

/** Milliseconds as "850 ms" or "1.8 s". */
export function ms(value: number | null | undefined): string {
  if (value == null) return '–'
  return value < 1000 ? `${value} ms` : `${(value / 1000).toFixed(1)} s`
}
