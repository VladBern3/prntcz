import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { i18n } from '../i18n'
import { useOpenDesign } from '../stores/openDesign'
import ProposalCard from './ProposalCard.vue'
import type { Proposal } from './sse'

const doc = (color: string) => ({ color_code: color, placements: [], quantities: { M: 5 } })
const design = (revision: number, color: string) => ({
  id: 'd1',
  product_slug: 'classic-tshirt',
  revision,
  document: doc(color),
  updated_at: '2026-12-07T10:00:00Z',
})

const proposal: Proposal = {
  proposal_id: 'p1',
  design_id: 'd1',
  expected_revision: 1,
  document: doc('black'),
  changes: [
    { field: 'color_code', from: 'white', to: 'black' },
    { field: 'placements.0.method', from: 'print', to: 'embroidery' },
  ],
}

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } })

let pinia: ReturnType<typeof createPinia>
beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
})
afterEach(() => vi.unstubAllGlobals())

const mountIt = () => mount(ProposalCard, { props: { proposal }, global: { plugins: [i18n, pinia] } })

describe('ProposalCard', () => {
  it('lists the changes in plain words', () => {
    const text = mountIt().text()
    expect(text).toContain('Barva: bílá → černá')
    expect(text).toContain('Logo 1: Potisk → Výšivka')
  })

  it('applies through the design API and can undo', async () => {
    const calls: [string, RequestInit | undefined][] = []
    let revision = 1
    vi.stubGlobal(
      'fetch',
      vi.fn((url: string, init?: RequestInit) => {
        calls.push([url, init])
        if (!init?.method || init.method === 'GET') return Promise.resolve(json(design(revision, 'white')))
        revision += 1
        const body = JSON.parse(init.body as string)
        return Promise.resolve(json(design(revision, body.document.color_code)))
      }),
    )
    const w = mountIt()
    await w.get('[data-testid=proposal-apply]').trigger('click')
    await flushPromises()

    const patch = calls.find(([, i]) => i?.method === 'PATCH')!
    expect(patch[0]).toBe('/api/v1/designs/d1')
    expect(JSON.parse(patch[1]!.body as string)).toEqual({ expected_revision: 1, document: doc('black') })
    expect(useOpenDesign().applied?.revision).toBe(2)
    expect(w.get('[data-testid=proposal-status]').text()).toBe('Použito v návrhu.')

    await w.get('[data-testid=proposal-undo]').trigger('click')
    await flushPromises()
    const undo = calls.filter(([, i]) => i?.method === 'PATCH')[1]!
    expect(JSON.parse(undo[1]!.body as string)).toEqual({ expected_revision: 2, document: doc('white') })
    expect(useOpenDesign().applied?.document.color_code).toBe('white')
  })

  it('does not apply over a newer revision', async () => {
    const fetchMock = vi.fn(() => Promise.resolve(json(design(3, 'white'))))
    vi.stubGlobal('fetch', fetchMock)
    const w = mountIt()
    await w.get('[data-testid=proposal-apply]').trigger('click')
    await flushPromises()
    expect(fetchMock).toHaveBeenCalledTimes(1) // GET only, no PATCH
    expect(w.get('[data-testid=proposal-status]').text()).toContain('změnil')
  })

  it('never overwrites unsaved designer edits', async () => {
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    const store = useOpenDesign()
    store.open('d1')
    store.dirty = true
    const w = mountIt()
    await w.get('[data-testid=proposal-apply]').trigger('click')
    await flushPromises()
    expect(fetchMock).not.toHaveBeenCalled()
    expect(w.get('[data-testid=proposal-status]').text()).toContain('uložte')
  })
})
