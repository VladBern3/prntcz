import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { i18n } from '../../i18n'
import AdminChatsView from './AdminChatsView.vue'
import AdminChatView from './AdminChatView.vue'
import { ms, usd } from './format'

const json = (body: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers({ 'content-type': 'application/json' }),
  json: async () => body,
})

const SUMMARY = {
  id: 'c1', started_at: '2026-12-07T10:00:00Z', last_at: '2026-12-07T10:05:00Z', customer: null,
  messages: 4, turns: 2, cost_usd: 0.0213, errors: 1, blocked: 0, tool_calls: 1,
  first_question: 'Máte fialová trička?', orders: [1001],
}
const TRACE = {
  outcome: 'end_turn', error: null, model: 'claude-opus-5-5', prompt: 'prnter@v6',
  input_tokens: 1200, output_tokens: 300, cache_read_tokens: 5000, cache_write_tokens: 0,
  cost_usd: 0.0123, latency_ms: 1800, first_token_ms: 600, steps: 2, fallback_used: false,
  tools: [{ name: 'check_stock', ok: false, error: 'invalid' }],
  retrieval: { status: 'ok', chunks: [{ id: 'PRNT-002#3', score: 0.71 }] },
  sources: [{ id: 'PRNT-002', question: 'Formáty?' }], proposals: 0,
  guard: { input: [], blocked: null }, trace_id: 't-123',
}
const DETAIL = {
  summary: SUMMARY,
  prompt_version: 'prnter@v6',
  messages: [
    { id: 1, role: 'user', content: 'Máte fialová trička?', created_at: '2026-12-07T10:00:00Z', trace: null },
    { id: 2, role: 'assistant', content: 'Fialová nemáme.', created_at: '2026-12-07T10:00:05Z', trace: TRACE },
  ],
  orders: [{ id: 'o1', number: 1001, status: 'new', total_minor: 1099300, currency: 'CZK', created_at: '2026-12-07T11:00:00Z' }],
}

const stub = { template: '<div />' }
async function mountAt(path: string, component: object, fetch: ReturnType<typeof vi.fn>) {
  vi.stubGlobal('fetch', fetch)
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/admin', name: 'admin', component: stub },
      { path: '/admin/orders/:id', name: 'admin-order', component: stub },
      { path: '/admin/chats', name: 'admin-chats', component: stub },
      { path: '/admin/chats/:id', name: 'admin-chat', component: stub },
    ],
  })
  await router.push(path)
  const w = mount(component, { global: { plugins: [i18n, router] } })
  await flushPromises()
  return w
}

afterEach(() => vi.unstubAllGlobals())

describe('admin chats', () => {
  it('formats costs and durations', () => {
    expect(usd(0)).toBe('$0')
    expect(usd(0.0213)).toBe('$0.021')
    expect(usd(0.00123)).toBe('$0.0012')
    expect(usd(12.5)).toBe('$12.50')
    expect(ms(850)).toBe('850 ms')
    expect(ms(1800)).toBe('1.8 s')
  })

  it('lists conversations with totals, cost, order links and flags; filters reload', async () => {
    const fetch = vi.fn<(url: string) => Promise<ReturnType<typeof json>>>(async () =>
      json({ totals: { days: 7, conversations: 1, turns: 2, cost_usd: 0.0213, cost_per_conversation: 0.0213 }, items: [SUMMARY] }),
    )
    const w = await mountAt('/admin/chats', AdminChatsView, fetch)
    expect(w.get('[data-testid=totals]').text()).toContain('$0.021')
    const row = w.get('[data-testid=chats] tbody tr')
    expect(row.text()).toContain('Máte fialová trička?')
    expect(row.text()).toContain('#1001')
    expect(row.text()).toContain('chyby: 1')
    expect(row.find('a[href="/admin/chats/c1"]').exists()).toBe(true)

    await w.get('[data-testid=flag-errors]').trigger('click')
    await flushPromises()
    expect(String(fetch.mock.calls.at(-1)![0])).toContain('flag=errors')
  })

  it('shows the conversation, a trace per answer and links to the customer orders', async () => {
    const fetch = vi.fn<(url: string) => Promise<ReturnType<typeof json>>>(async () => json(DETAIL))
    const w = await mountAt('/admin/chats/c1', AdminChatView, fetch)
    expect(String(fetch.mock.calls[0]![0])).toContain('/admin/chats/c1')
    expect(w.get('[data-testid=messages]').text()).toContain('Fialová nemáme.')
    const trace = w.get('[data-testid=trace]')
    expect(trace.text()).toContain('$0.012')
    expect(trace.text()).toContain('✗ check_stock')
    expect(w.find('[data-testid=trace-detail]').exists()).toBe(false)
    await trace.get('button').trigger('click')
    const detail = w.get('[data-testid=trace-detail]').text()
    expect(detail).toContain('PRNT-002#3')
    expect(detail).toContain('t-123')
    expect(w.get('[data-testid=chat-orders]').find('a[href="/admin/orders/o1"]').exists()).toBe(true)
  })

  it('explains a missing conversation', async () => {
    const w = await mountAt('/admin/chats/x', AdminChatView, vi.fn(async () => json({ detail: 'Not found' }, 404)))
    expect(w.text()).toContain('Konverzace nenalezena')
  })
})
