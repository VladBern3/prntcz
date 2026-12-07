import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { i18n } from '../i18n'
import CheckoutView from './CheckoutView.vue'

const json = (body: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers({ 'content-type': 'application/json' }),
  json: async () => body,
})

const DESIGN = {
  id: 'd1',
  product_slug: 'classic-tshirt',
  revision: 3,
  document: {
    color_code: 'black',
    quantities: { M: 10, L: 20 },
    placements: [{ asset_id: 'a1', area: 'left_chest', method: 'embroidery', x: 0, y: 0, width: 0.5, height: 0.5, rotation: 0 }],
  },
}
const QUOTE = {
  id: 'q1',
  lines: [{ code: 'garment', label: 'T-shirt', quantity: 30, unit_minor: 29900, total_minor: 897000 }],
  total_quantity: 30,
  discount_percent: 10,
  total_minor: 1099300,
  currency: 'CZK',
  indicative: true,
  stock: [],
}

function server(order: unknown, status = 201) {
  return vi.fn(async (url: string, init?: RequestInit) => {
    if (url.endsWith('/auth/guest')) return json({ role: 'guest', email: null })
    if (url.endsWith('/designs/d1')) return json(DESIGN)
    if (url.endsWith('/quotes')) return json(QUOTE, 201)
    if (url.endsWith('/orders') && init?.method === 'POST') return json(order, status)
    return json({}, 404)
  })
}

async function mountIt() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/order/:designId', component: CheckoutView },
      { path: '/', component: { template: '<div />' } },
      { path: '/designer/:slug', name: 'designer', component: { template: '<div />' } },
    ],
  })
  await router.push('/order/d1')
  const w = mount(CheckoutView, { global: { plugins: [i18n, createPinia(), router] } })
  await flushPromises()
  return w
}

beforeEach(() => setActivePinia(createPinia()))
afterEach(() => vi.unstubAllGlobals())

describe('CheckoutView', () => {
  it('prices the design from its own quote request', async () => {
    const fetchMock = server({})
    vi.stubGlobal('fetch', fetchMock)
    const w = await mountIt()
    const quoteCall = fetchMock.mock.calls.find(([u]) => String(u).endsWith('/quotes'))!
    expect(JSON.parse(String(quoteCall[1]!.body))).toEqual({
      product_slug: 'classic-tshirt',
      color_code: 'black',
      quantities: { M: 10, L: 20 },
      decorations: [{ area: 'left_chest', method: 'embroidery' }],
      design_id: 'd1',
    })
    expect(w.get('[data-testid=total]').text()).toContain('10')
  })

  it('sends the order with the reviewed revision and Zásilkovna point', async () => {
    const fetchMock = server({ id: 'o1', number: 1001 })
    vi.stubGlobal('fetch', fetchMock)
    const w = await mountIt()
    await w.get('[name=name]').setValue('Jana')
    await w.get('[name=email]').setValue('jana@example.com')
    await w.get('[name=phone]').setValue('+420777123456')
    await w.get('input[value=zasilkovna]').setValue(true)
    await w.get('[name=pickup_point]').setValue('Praha 2')
    await w.get('form').trigger('submit')
    await flushPromises()
    const call = fetchMock.mock.calls.find(([u, i]) => String(u).endsWith('/orders') && i?.method === 'POST')!
    expect(JSON.parse(String(call[1]!.body))).toMatchObject({
      design_id: 'd1',
      expected_revision: 3,
      delivery_method: 'zasilkovna',
      pickup_point: 'Praha 2',
      note: null,
    })
    expect(w.get('[data-testid=placed]').text()).toContain('1001')
  })

  it('explains why a design cannot be ordered', async () => {
    const detail = { code: 'invalid_order', errors: [{ field: 'quantities.L', code: 'out_of_stock' }] }
    vi.stubGlobal('fetch', server({ detail }, 422))
    const w = await mountIt()
    await w.get('[name=name]').setValue('Jana')
    await w.get('[name=email]').setValue('jana@example.com')
    await w.get('[name=phone]').setValue('+420777123456')
    await w.get('form').trigger('submit')
    await flushPromises()
    expect(w.get('[role=alert]').text()).toContain('L')
  })
})
