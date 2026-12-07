import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { i18n } from '../../i18n'
import AdminOrderView from './AdminOrderView.vue'

const json = (body: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers({ 'content-type': 'application/json' }),
  json: async () => body,
})

const ORDER = {
  id: 'o1',
  number: 1001,
  status: 'new',
  created_at: '2026-12-07T10:00:00Z',
  status_changed_at: '2026-12-07T10:00:00Z',
  customer_name: 'Jana Nováková',
  email: 'jana@example.com',
  phone: '+420777123456',
  owner: 'guest',
  delivery_method: 'zasilkovna',
  pickup_point: 'Praha 2',
  customer_note: null,
  admin_note: null,
  total_quantity: 30,
  total_minor: 1099300,
  currency: 'CZK',
  product_slug: 'classic-tshirt',
  product_name: 'Tričko',
  color_code: 'black',
  color_name: 'Černá',
  color_hex: '#111111',
  document: { color_code: 'black', quantities: { M: 10, L: 20 }, placements: [] },
  pricing: { lines: [], total_quantity: 30, discount_percent: 10, price_list: 'demo', indicative: true },
  production: [
    {
      index: 0, area: 'left_chest', area_name: 'Levá hruď', method: 'embroidery', asset_id: 'a1',
      original_filename: 'logo.png', width_px: 200, height_px: 200, width_mm: 60, height_mm: 60,
      x_mm: 20, y_mm: 20, rotation: 0, dpi: 85,
    },
  ],
  allowed_transitions: ['cancelled', 'confirmed'],
}

const PRODUCT = { slug: 'classic-tshirt', variants: [], print_areas: [] }

async function mountIt(fetchMock: (url: string, init?: RequestInit) => unknown) {
  vi.stubGlobal('fetch', async (url: string, init?: RequestInit) =>
    String(url).includes('/products/') ? json(PRODUCT) : fetchMock(url, init),
  )
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/admin/orders/:id', component: AdminOrderView },
      { path: '/admin', name: 'admin', component: { template: '<div />' } },
    ],
  })
  await router.push('/admin/orders/o1')
  const w = mount(AdminOrderView, {
    global: { plugins: [i18n, router], stubs: { DesignerCanvas: true } },
  })
  await flushPromises()
  return w
}

afterEach(() => vi.unstubAllGlobals())

describe('AdminOrderView', () => {
  it('shows the production spec and warns about low DPI', async () => {
    const w = await mountIt(vi.fn(async () => json(ORDER)))
    const spec = w.get('[data-testid=production]').text()
    expect(spec).toContain('60 × 60 mm')
    expect(spec).toContain('85 DPI')
    expect(w.get('[data-testid=sizes]').text()).toContain('L')
    expect(w.find('a[href*="/assets/a1?download=true"]').exists()).toBe(true)
  })

  it('moves the order to the next status', async () => {
    const fetchMock = vi.fn(async (_url: string, init?: RequestInit) =>
      init?.method === 'PATCH'
        ? json({ ...ORDER, status: 'confirmed', allowed_transitions: ['cancelled', 'in_production'] })
        : json(ORDER),
    )
    const w = await mountIt(fetchMock)
    const confirm = w.findAll('[data-testid=transitions] button').find((b) => b.text() === 'Potvrdit')!
    await confirm.trigger('click')
    await flushPromises()
    const patch = fetchMock.mock.calls.find(([, i]) => i?.method === 'PATCH')!
    expect(JSON.parse(String(patch[1]!.body))).toEqual({ status: 'confirmed' })
    expect(w.text()).toContain('Zahájit výrobu')
  })
})
