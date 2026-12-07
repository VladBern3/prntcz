import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { i18n } from '../../i18n'
import AdminKnowledgeDocView from './AdminKnowledgeDocView.vue'
import AdminKnowledgeView from './AdminKnowledgeView.vue'

const json = (body: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers({ 'content-type': 'application/json' }),
  json: async () => body,
})

const SUMMARY = {
  id: 'PRNT-003', title: 'Pricing and delivery', status: 'published', version: '1.0', has_draft: false,
  questions: 12, updated_at: '2026-12-07T10:00:00Z', published_at: '2026-12-07T10:00:00Z',
}
const DETAIL = {
  summary: SUMMARY,
  content: {
    meta: { title: 'Pricing and delivery', language: 'en', category: 'ordering', visibility: 'public', source: '' },
    sections: [{ title: 'Delivery', intro: '', items: [{ question: 'Do you ship?', answer: 'CONFIRMED. Yes.' }] }],
    notes: '',
  },
  is_draft: false,
  updated: '2026-12-07',
  revisions: [{ id: 1, version: '1.0', note: 'imported', created_by: 'knowledge/', created_at: '2026-12-07T10:00:00Z' }],
}
const PREVIEW = { changes: [{ chunk_id: 'PRNT-003#do-you-ship', question: 'Do you ship?', change: 'changed' }], rejected: {}, errors: [], to_embed: 1 }

const stub = { template: '<div />' }
async function mountAt(path: string, component: object, fetch: ReturnType<typeof vi.fn>) {
  vi.stubGlobal('fetch', fetch)
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/admin/knowledge', name: 'admin-knowledge', component: stub },
      { path: '/admin/knowledge/:id', name: 'admin-knowledge-doc', component: stub },
    ],
  })
  await router.push(path)
  const w = mount(component, { global: { plugins: [i18n, router] } })
  await flushPromises()
  return w
}

const calls = (fetch: ReturnType<typeof vi.fn>) =>
  fetch.mock.calls.map(([url, init]) => `${(init as RequestInit | undefined)?.method ?? 'GET'} ${url}`)

afterEach(() => vi.unstubAllGlobals())

describe('AdminKnowledgeView', () => {
  it('lists documents and uploads a PDF as a draft, showing the conversion cost', async () => {
    i18n.global.locale.value = 'en'
    const fetch = vi.fn<(url: string, init?: RequestInit) => Promise<ReturnType<typeof json>>>(async (url) =>
      url.endsWith('/import')
        ? json({ id: 'PRNT-005', method: 'claude', questions: 9, cost_usd: 0.0412, model: 'claude-sonnet-5-5', warnings: ['Check the table'] }, 201)
        : json([SUMMARY]),
    )
    const w = await mountAt('/admin/knowledge', AdminKnowledgeView, fetch)
    expect(w.get('[data-testid="docs"]').text()).toContain('Pricing and delivery')

    const input = w.get('input[type="file"]')
    const file = new File(['%PDF-1.7'], 'rules.pdf', { type: 'application/pdf' })
    Object.defineProperty(input.element, 'files', { value: [file] })
    await input.trigger('change')
    await w.get('[data-testid="upload"] form').trigger('submit')
    await flushPromises()

    const [, init] = fetch.mock.calls.find(([url]) => url.endsWith('/import'))!
    const form = init!.body as FormData
    expect(form.get('file')).toBe(file)
    expect(form.get('doc_id')).toBeNull()
    expect(form.get('language')).toBe('cs')
    const result = w.get('[data-testid="import-result"]').text()
    expect(result).toContain('PRNT-005')
    expect(result).toContain('$0.041')
    expect(result).toContain('Check the table')
  })

  it('explains a rejected upload', async () => {
    i18n.global.locale.value = 'en'
    const fetch = vi.fn<(url: string) => Promise<ReturnType<typeof json>>>(async (url) =>
      url.endsWith('/import') ? json({ detail: 'no_text' }, 422) : json([SUMMARY]),
    )
    const w = await mountAt('/admin/knowledge', AdminKnowledgeView, fetch)
    const input = w.get('input[type="file"]')
    Object.defineProperty(input.element, 'files', { value: [new File(['x'], 'scan.pdf')] })
    await input.trigger('change')
    await w.get('[data-testid="upload"] form').trigger('submit')
    await flushPromises()
    expect(w.get('[role="alert"]').text()).toContain('scanned PDF')
  })
})

describe('AdminKnowledgeDocView', () => {
  it('saves the edit as a draft, previews and publishes it', async () => {
    i18n.global.locale.value = 'en'
    const drafted = { ...DETAIL, is_draft: true, summary: { ...SUMMARY, has_draft: true } }
    const fetch = vi.fn<(url: string, init?: RequestInit) => Promise<ReturnType<typeof json>>>(async (url, init) => {
      if (url.endsWith('/draft')) return json({ ...drafted, content: JSON.parse(String(init!.body)) })
      if (url.endsWith('/preview')) return json(PREVIEW)
      if (url.endsWith('/publish')) return json({ version: '1.1', index: { indexed: true, added: 0, updated: 1, deleted: 0, unchanged: 11, error: null } })
      return json(DETAIL)
    })
    const w = await mountAt('/admin/knowledge/PRNT-003', AdminKnowledgeDocView, fetch)
    expect(w.get('[data-testid="publish"]').attributes('disabled')).toBeDefined() // nothing to publish

    await w.get('textarea[aria-label="Answer"]').setValue('CONFIRMED. Yes, to CZ and SK.')
    expect(w.get('[data-testid="state"]').text()).toContain('Unsaved changes')
    await w.get('[data-testid="publish"]').trigger('click')
    await flushPromises()

    expect(calls(fetch)).toEqual([
      'GET /api/v1/admin/knowledge/PRNT-003',
      'PATCH /api/v1/admin/knowledge/PRNT-003/draft',
      'POST /api/v1/admin/knowledge/PRNT-003/preview',
      'POST /api/v1/admin/knowledge/PRNT-003/publish',
      'GET /api/v1/admin/knowledge/PRNT-003',
    ])
    const saved = JSON.parse(String(fetch.mock.calls[1]![1]!.body))
    expect(saved.sections[0].items[0].answer).toBe('CONFIRMED. Yes, to CZ and SK.')
    expect(w.get('[data-testid="notice"]').text()).toContain('Published as version 1.1')
  })

  it('does not publish what the guard rejected', async () => {
    i18n.global.locale.value = 'en'
    const fetch = vi.fn<(url: string, init?: RequestInit) => Promise<ReturnType<typeof json>>>(async (url, init) => {
      if (url.endsWith('/draft')) return json({ ...DETAIL, is_draft: true, content: JSON.parse(String(init!.body)) })
      if (url.endsWith('/preview')) return json({ ...PREVIEW, rejected: { 'PRNT-003#do-you-ship': ['override'] } })
      return json(DETAIL)
    })
    const w = await mountAt('/admin/knowledge/PRNT-003', AdminKnowledgeDocView, fetch)
    await w.get('[data-testid="add-item"]').trigger('click')
    await w.get('[data-testid="publish"]').trigger('click')
    await flushPromises()
    expect(calls(fetch).some((c) => c.endsWith('/publish'))).toBe(false)
    expect(w.get('[data-testid="preview-panel"]').text()).toContain('prompt-injection guard')
    expect(w.findAll('[data-testid="item"]')).toHaveLength(2)
  })
})
