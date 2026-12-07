import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { meAs } from '../test-me'
import { i18n } from '../i18n'
import { useSession } from '../stores/session'
import PrivacyView from './PrivacyView.vue'

const ok = (body: unknown) => ({
  ok: true,
  status: 200,
  headers: new Headers({ 'content-type': 'application/json' }),
  json: async () => body,
  text: async () => JSON.stringify(body),
})

let pinia: ReturnType<typeof createPinia>
beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
  vi.stubGlobal('location', { assign: vi.fn() })
})
afterEach(() => vi.unstubAllGlobals())

const mountIt = () => mount(PrivacyView, { global: { plugins: [i18n, pinia] } })

describe('PrivacyView', () => {
  it('needs the confirmation before deleting', async () => {
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    const w = mountIt()
    expect(w.get('button[type=submit]').attributes('disabled')).toBeDefined()
    await w.get('form').trigger('submit')
    await flushPromises()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('guest erase sends no password and clears the chat', async () => {
    localStorage.setItem('prnter.conversation', 'abc')
    const fetchMock = vi.fn().mockResolvedValue(ok({ deleted: { designs: 1 } }))
    vi.stubGlobal('fetch', fetchMock)
    const w = mountIt()
    await w.get('[name=confirm]').setValue(true)
    await w.get('form').trigger('submit')
    await flushPromises()
    const [url, init] = fetchMock.mock.calls[0]
    expect(String(url)).toContain('/auth/erase')
    expect(JSON.parse(init.body)).toEqual({})
    expect(localStorage.getItem('prnter.conversation')).toBeNull()
    expect(w.find('[data-testid=erased]').exists()).toBe(true)
  })

  it('signed-in customer confirms with the password', async () => {
    useSession().me = meAs('user', 'a@example.com')
    const fetchMock = vi.fn().mockResolvedValue(ok({ deleted: { users: 1 } }))
    vi.stubGlobal('fetch', fetchMock)
    const w = mountIt()
    await w.get('[name=password]').setValue('secret-password')
    await w.get('[name=confirm]').setValue(true)
    await w.get('form').trigger('submit')
    await flushPromises()
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({ password: 'secret-password' })
  })
})
