import { useI18n } from 'vue-i18n'

/** Pick `field_cs` / `field_en` from API objects based on the current locale. */
export function useLocalized() {
  const { locale } = useI18n()
  return <T extends object>(obj: T, field: string): string => {
    const rec = obj as Record<string, unknown>
    return String(rec[`${field}_${locale.value}`] ?? rec[`${field}_cs`] ?? '')
  }
}

export function formatPrice(minor: number, currency: string, locale: string): string {
  return new Intl.NumberFormat(locale === 'cs' ? 'cs-CZ' : 'en-GB', { style: 'currency', currency }).format(
    minor / 100,
  )
}
