import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { i18n } from '../i18n'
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

const mountIt = () => mount(ChatWidget, { global: { plugins: [i18n, createPinia()] } })

beforeEach(() => localStorage.clear())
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
})
