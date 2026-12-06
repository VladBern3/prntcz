import { createI18n } from 'vue-i18n'

export const messages = {
  cs: {
    tagline: 'Potisk a vlastní výšivky na trička',
    status: {
      title: 'Stav systému',
      loading: 'Kontroluji…',
      ok: 'Vše funguje',
      degraded: 'Částečně omezeno',
      unavailable: 'Nedostupné',
      error: 'API neodpovídá',
    },
  },
  en: {
    tagline: 'Prints and custom embroidery on t-shirts',
    status: {
      title: 'System status',
      loading: 'Checking…',
      ok: 'All systems operational',
      degraded: 'Partially degraded',
      unavailable: 'Unavailable',
      error: 'API is not responding',
    },
  },
} as const

export const i18n = createI18n({
  legacy: false,
  locale: 'cs',
  fallbackLocale: 'en',
  messages,
})
