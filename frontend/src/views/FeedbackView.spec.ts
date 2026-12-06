import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { i18n } from '../i18n'
import FeedbackView from './FeedbackView.vue'

const mountIt = () => mount(FeedbackView, { global: { plugins: [i18n] } })
afterEach(() => vi.unstubAllGlobals())

async function fill(w: ReturnType<typeof mountIt>, extra: Record<string, string> = {}) {
  const values = { name: 'Jana', email: 'jana@example.com', message: 'Chci 30 triček.', ...extra }
  for (const [k, v] of Object.entries(values)) await w.get(`[name=${k}]`).setValue(v)
}

describe('FeedbackView', () => {
  it('blocks WhatsApp consent without a phone number', async () => {
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    const w = mountIt()
    await fill(w)
    await w.get('[name=whatsapp_consent]').setValue(true)
    expect(w.find('[data-testid=consent-error]').exists()).toBe(true)
    await w.get('form').trigger('submit')
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('submits and shows confirmation', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 201,
      headers: new Headers({ 'content-type': 'application/json' }),
      json: () => Promise.resolve({ id: 1 }),
    })
    vi.stubGlobal('fetch', fetchMock)
    const w = mountIt()
    await fill(w, { phone: '+420777123456' })
    await w.get('[name=whatsapp_consent]').setValue(true)
    await w.get('form').trigger('submit')
    await flushPromises()
    const body = JSON.parse(fetchMock.mock.calls[0][1].body)
    expect(body).toMatchObject({ phone: '+420777123456', whatsapp_consent: true })
    expect(w.find('[data-testid=sent]').exists()).toBe(true)
  })
})
