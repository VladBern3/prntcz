import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { i18n } from '../i18n'
import { useOpenDesign } from '../stores/openDesign'
import ChatWidget from './ChatWidget.vue'

const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } })

const sse = (wire: string) =>
  new Response(wire, { status: 200, headers: { 'content-type': 'text/event-stream' } })

function router(routes: Record<string, () => Response>) {
  return vi.fn((url: string, init?: RequestInit) => {
    const key = `${init?.method ?? 'GET'} ${url}`
    const hit = Object.entries(routes).find(([k]) => key.startsWith(k))
    if (!hit) throw new Error(`unexpected ${key}`)
    return Promise.resolve(hit[1]())
  })
}

let pinia: ReturnType<typeof createPinia>
const mountIt = () => mount(ChatWidget, { global: { plugins: [i18n, pinia] } })

beforeEach(() => {
  localStorage.clear()
  pinia = createPinia()
})
afterEach(() => vi.unstubAllGlobals())

async function ask(w: ReturnType<typeof mountIt>, text: string) {
  await w.get('[data-testid=chat-toggle]').trigger('click')
  await flushPromises()
  await w.get('[name=message]').setValue(text)
  await w.get('form').trigger('submit')
  await flushPromises()
  await new Promise((r) => setTimeout(r, 0))
  await flushPromises()
}

describe('ChatWidget', () => {
  it('streams an answer as plain text', async () => {
    const fetchMock = router({
      'POST /api/v1/auth/guest': () => json(200, { role: 'guest', email: null }),
      'POST /api/v1/chat/sessions/c1/messages': () =>
        sse(
          'event: start\ndata: {"conversation_id":"c1"}\n\n' +
            'event: sources\ndata: {"sources":[{"id":"PRNT-004#q","title":"FAQ","question":"Can I cancel?"}]}\n\n' +
            'event: delta\ndata: {"text":"<b>Ahoj</b>"}\n\n' +
            'event: done\ndata: {"message_id":2,"stop_reason":"end_turn","text":"<b>Ahoj</b>"}\n\n',
        ),
      'POST /api/v1/chat/sessions': () => json(201, { id: 'c1' }),
    })
    vi.stubGlobal('fetch', fetchMock)
    const w = mountIt()
    await ask(w, 'Dobrý den')

    const bubbles = w.findAll('[data-role]')
    expect(bubbles.map((b) => b.attributes('data-role'))).toEqual(['user', 'assistant'])
    expect(bubbles[1]!.text()).toContain('<b>Ahoj</b>') // escaped, not rendered as HTML
    expect(w.get('[data-testid=chat-sources]').text()).toContain('FAQ — Can I cancel?')
    expect(bubbles[1]!.find('b').exists()).toBe(false)
    expect(localStorage.getItem('prnter.conversation')).toBe('c1')
  })

  it('sends the open design and shows a proposal card', async () => {
    useOpenDesign(pinia).open('d1')
    const proposal = {
      proposal_id: 'p1',
      design_id: 'd1',
      expected_revision: 1,
      document: { color_code: 'black', placements: [], quantities: {} },
      changes: [{ field: 'color_code', from: 'white', to: 'black' }],
    }
    const fetchMock = router({
      'POST /api/v1/auth/guest': () => json(200, { role: 'guest', email: null }),
      'POST /api/v1/chat/sessions/c1/messages': () =>
        sse(
          'event: tool\ndata: {"name":"propose_design_change","ok":true}\n\n' +
            `event: design_patch_proposed\ndata: ${JSON.stringify(proposal)}\n\n` +
            'event: delta\ndata: {"text":"Připraveno, klikněte na Použít."}\n\n' +
            'event: done\ndata: {"message_id":2,"stop_reason":"end_turn","text":"Připraveno, klikněte na Použít."}\n\n',
        ),
      'POST /api/v1/chat/sessions': () => json(201, { id: 'c1' }),
    })
    vi.stubGlobal('fetch', fetchMock)
    const w = mountIt()
    await ask(w, 'Udělej ho černé')

    const post = fetchMock.mock.calls.find(([url]) => url === '/api/v1/chat/sessions/c1/messages')!
    expect(JSON.parse(post[1]!.body as string)).toEqual({ content: 'Udělej ho černé', design_id: 'd1' })
    expect(w.get('[data-testid=chat-proposal]').text()).toContain('Barva: bílá → černá')
    expect(w.find('[data-testid=chat-tool]').exists()).toBe(false) // only while waiting for text
  })

  it('shows a friendly error when rate limited', async () => {
    localStorage.setItem('prnter.conversation', 'c1')
    vi.stubGlobal(
      'fetch',
      router({
        'POST /api/v1/auth/guest': () => json(200, { role: 'guest', email: null }),
        'GET /api/v1/chat/sessions/c1/messages': () => json(200, []),
        'POST /api/v1/chat/sessions/c1/messages': () => json(429, { detail: { code: 'rate_limited' } }),
      }),
    )
    const w = mountIt()
    await ask(w, 'hi')
    expect(w.get('[data-testid=chat-error]').text()).toContain('Příliš mnoho zpráv')
    expect(w.findAll('[data-role=assistant]')).toHaveLength(0)
  })

  it('starts a new conversation when the old one is outdated', async () => {
    localStorage.setItem('prnter.conversation', 'old')
    vi.stubGlobal(
      'fetch',
      router({
        'POST /api/v1/auth/guest': () => json(200, { role: 'guest', email: null }),
        'GET /api/v1/chat/sessions/old/messages': () => json(200, []),
        'POST /api/v1/chat/sessions/old/messages': () =>
          json(409, { detail: { code: 'conversation_outdated' } }),
        'POST /api/v1/chat/sessions/new/messages': () =>
          sse('event: done\ndata: {"message_id":1,"stop_reason":"end_turn","text":"OK"}\n\n'),
        'POST /api/v1/chat/sessions': () => json(201, { id: 'new' }),
      }),
    )
    const w = mountIt()
    await ask(w, 'hi')
    await flushPromises()
    expect(w.findAll('[data-role]').map((b) => b.text())).toEqual(['hi', 'OK'])
    expect(localStorage.getItem('prnter.conversation')).toBe('new')
  })

  it('resizes from the grip (drag, keyboard), remembers the size and resets on double-click', async () => {
    const w = mountIt()
    await w.get('[data-testid=chat-toggle]').trigger('click')
    await flushPromises()
    const panel = () => w.get('[data-testid=chat-panel]').element as HTMLElement
    expect(panel().style.width).toBe('352px')

    const grip = w.get('[data-testid=chat-resize]')
    grip.element.dispatchEvent(new MouseEvent('pointerdown', { clientX: 500, clientY: 300, bubbles: true }))
    window.dispatchEvent(new MouseEvent('pointermove', { clientX: 400, clientY: 250 }))
    window.dispatchEvent(new MouseEvent('pointerup'))
    await flushPromises()
    expect(panel().style.width).toBe('452px') // dragged 100 px to the left
    expect(panel().style.height).toBe('562px') // and 50 px up
    expect(JSON.parse(localStorage.getItem('prnter.size')!)).toEqual({ width: 452, height: 562 })

    await grip.trigger('keydown', { key: 'ArrowRight' })
    expect(panel().style.width).toBe('420px')

    await grip.trigger('dblclick')
    expect(panel().style.width).toBe('352px')
    expect(panel().style.height).toBe('512px')
  })
})
