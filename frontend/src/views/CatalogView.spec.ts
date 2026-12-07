import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { i18n } from '../i18n'
import CatalogView from './CatalogView.vue'

const json = (body: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers({ 'content-type': 'application/json' }),
  json: async () => body,
})

const PRODUCT = {
  id: 1,
  slug: 'classic-tshirt',
  name_cs: 'Klasické tričko',
  name_en: 'Classic t-shirt',
  description_cs: '100% bavlna',
  description_en: '100% cotton',
  base_price_minor: 29900,
  embroidery_setup_minor: 49000,
  currency: 'CZK',
  variants: [
    { color_code: 'white', color_name_cs: 'Bílá', color_name_en: 'White', color_hex: '#ffffff', size: 'M' },
    { color_code: 'black', color_name_cs: 'Černá', color_name_en: 'Black', color_hex: '#111111', size: 'L' },
  ],
  print_areas: [
    { code: 'front', name_cs: 'Přední strana', name_en: 'Front', width_mm: 300, height_mm: 400, methods: ['print', 'embroidery'], prices_minor: { print: 12000, embroidery: 18000 } },
  ],
}

function server(fail = false) {
  return vi.fn(async (url: string) => {
    const u = String(url)
    if (fail) return json({}, 500)
    if (u.endsWith('/products')) return json([PRODUCT])
    if (u.endsWith('/discount-tiers')) return json([{ min_quantity: 10, percent_bp: 500 }, { min_quantity: 25, percent_bp: 1000 }])
    return json({}, 404)
  })
}

async function mountIt() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'catalog', component: { template: '<div />' } },
      { path: '/feedback', component: { template: '<div />' } },
      { path: '/designer/:slug', name: 'designer', component: { template: '<div />' } },
    ],
  })
  const w = mount(CatalogView, { global: { plugins: [i18n, router] } })
  await flushPromises()
  return w
}

afterEach(() => vi.unstubAllGlobals())

describe('CatalogView (homepage)', () => {
  it('shows the product with prices from the API and links to the designer', async () => {
    vi.stubGlobal('fetch', server())
    const w = await mountIt()
    const card = w.get('[data-testid=product-card]')
    expect(card.text()).toContain('Klasické tričko')
    expect(w.get('[data-testid=product-price]').text()).toMatch(/299/)
    expect(card.text()).toContain('Černá')
    expect(card.find('a[href="/designer/classic-tshirt"]').exists()).toBe(true)
    expect(w.get('[data-testid=hero-cta]').attributes('href')).toBe('/designer/classic-tshirt')
    const areas = w.get('[data-testid=areas]').text()
    expect(areas).toContain('300×400 mm')
    expect(areas).toMatch(/120/)
    expect(areas).toMatch(/180/)
    expect(w.text()).toMatch(/490/) // embroidery setup
    expect(w.get('[data-testid=discounts]').text()).toContain('10+ ks 5 %')
  })

  it('opens one FAQ answer at a time', async () => {
    vi.stubGlobal('fetch', server())
    const w = await mountIt()
    const buttons = w.get('[data-testid=faq]').findAll('button')
    await buttons[1]!.trigger('click')
    expect(buttons[1]!.attributes('aria-expanded')).toBe('true')
    expect(w.text()).toContain('Na webu se neplatí')
    await buttons[0]!.trigger('click')
    expect(buttons[1]!.attributes('aria-expanded')).toBe('false')
  })

  it('reports a catalog failure', async () => {
    vi.stubGlobal('fetch', server(true))
    const w = await mountIt()
    expect(w.text()).toContain('Katalog se nepodařilo načíst.')
  })
})
