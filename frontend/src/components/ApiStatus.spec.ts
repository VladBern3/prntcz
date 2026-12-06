import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { i18n } from '../i18n'
import ApiStatus from './ApiStatus.vue'

function mockFetch(status: number, body: unknown) {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue({ status, json: () => Promise.resolve(body) }),
  )
}

const mountIt = () => mount(ApiStatus, { global: { plugins: [i18n] } })

afterEach(() => vi.unstubAllGlobals())

describe('ApiStatus', () => {
  it('shows ok when all components are healthy', async () => {
    mockFetch(200, { status: 'ok', components: { database: 'ok', qdrant: 'ok' } })
    const w = mountIt()
    await flushPromises()
    expect(w.get('[data-testid=overall]').text()).toBe('Vše funguje')
  })

  it('shows degraded when Qdrant is down', async () => {
    mockFetch(200, { status: 'degraded', components: { database: 'ok', qdrant: 'unavailable' } })
    const w = mountIt()
    await flushPromises()
    expect(w.get('[data-testid=overall]').text()).toBe('Částečně omezeno')
  })

  it('parses the 503 body when the database is down', async () => {
    mockFetch(503, { status: 'unavailable', components: { database: 'unavailable' } })
    const w = mountIt()
    await flushPromises()
    expect(w.get('[data-testid=overall]').text()).toBe('Nedostupné')
  })

  it('shows an error when the API is unreachable', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network')))
    const w = mountIt()
    await flushPromises()
    expect(w.text()).toContain('API neodpovídá')
  })
})
