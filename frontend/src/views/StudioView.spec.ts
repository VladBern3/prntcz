import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import type { Me } from '../api/types'
import { i18n } from '../i18n'
import StudioView from './StudioView.vue'
import { meAs } from '../test-me'

const json = (body: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers({ 'content-type': 'application/json' }),
  json: async () => body,
})

const doc = {
  color_code: 'black',
  quantities: { M: 10, L: 20 },
  placements: [{ asset_id: 'a1', area: 'left_chest', method: 'embroidery', x: 0, y: 0, width: 0.5, height: 0.5, rotation: 0 }],
}
const DESIGNS = [
  { id: 'd1', product_slug: 'classic-tshirt', revision: 2, document: doc, updated_at: '2026-12-07T10:00:00Z' },
  { id: 'd2', product_slug: 'classic-tshirt', revision: 1, document: { ...doc, placements: [] }, updated_at: '2026-12-06T10:00:00Z' },
]
const ORDERS = [
  {
    id: 'o1', number: 1001, status: 'in_production', created_at: '2026-12-07T10:00:00Z',
    product_slug: 'classic-tshirt', design_id: 'd1', document: doc,
    pricing: { lines: [], total_quantity: 30, discount_percent: 10, price_list: 'demo', indicative: true },
    total_minor: 1099300, currency: 'CZK', delivery_method: 'pickup', pickup_point: null,
  },
]
const PRODUCTS = [
  {
    slug: 'classic-tshirt', name_cs: 'Klasické tričko', name_en: 'Classic t-shirt',
    variants: [{ color_code: 'black', color_name_cs: 'Černá', color_name_en: 'Black', color_hex: '#111111' }],
    print_areas: [{ code: 'left_chest', name_cs: 'Levá hruď', name_en: 'Left chest' }],
  },
]

function server(me: Me = meAs('user', 'a@example.com')) {
  return vi.fn(async (url: string, init?: RequestInit) => {
    const u = String(url)
    if (u.endsWith('/auth/guest')) return json(me)
    if (u.endsWith('/designs') && init?.method !== 'DELETE') return json(DESIGNS)
    if (u.endsWith('/orders')) return json(ORDERS)
    if (u.endsWith('/products')) return json(PRODUCTS)
    if (init?.method === 'DELETE') return { ok: true, status: 204, headers: new Headers(), json: async () => null }
    return json({}, 404)
  })
}

async function mountIt() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', component: { template: '<div />' } },
      { path: '/login', component: { template: '<div />' } },
      { path: '/designer/:slug', name: 'designer', component: { template: '<div />' } },
      { path: '/order/:designId', name: 'checkout', component: { template: '<div />' } },
    ],
  })
  const w = mount(StudioView, { global: { plugins: [i18n, createPinia(), router] } })
  await flushPromises()
  return w
}

beforeEach(() => setActivePinia(createPinia()))
afterEach(() => vi.unstubAllGlobals())

describe('StudioView', () => {
  it('lists orders with status and designs with actions', async () => {
    vi.stubGlobal('fetch', server())
    const w = await mountIt()
    expect(w.get('[data-testid=orders]').text()).toContain('#1001')
    expect(w.get('[data-testid=orders]').text()).toContain('Ve výrobě')
    const cards = w.get('[data-testid=designs]').findAll('article')
    expect(cards).toHaveLength(2)
    expect(cards[0]!.text()).toContain('Klasické tričko')
    expect(cards[0]!.find('a[href="/order/d1"]').exists()).toBe(true)
    expect(cards[1]!.find('a[href="/order/d2"]').exists()).toBe(false) // no logo: cannot order
    expect(w.find('[data-testid=guest-note]').exists()).toBe(false)
  })

  it('reminds guests to register', async () => {
    vi.stubGlobal('fetch', server({ role: 'guest', email: null } as never))
    const w = await mountIt()
    expect(w.find('[data-testid=guest-note]').exists()).toBe(true)
  })

  it('deletes a design after confirmation', async () => {
    const fetchMock = server()
    vi.stubGlobal('fetch', fetchMock)
    vi.stubGlobal('confirm', () => true)
    const w = await mountIt()
    const del = w.get('[data-testid=designs]').findAll('button').find((b) => b.text() === 'Smazat')!
    await del.trigger('click')
    await flushPromises()
    expect(fetchMock.mock.calls.some(([u, i]) => String(u).endsWith('/designs/d1') && i?.method === 'DELETE')).toBe(true)
    expect(w.get('[data-testid=designs]').findAll('article')).toHaveLength(1)
  })
})
