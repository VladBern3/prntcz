import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import type { Me } from '../api/types'
import { i18n } from '../i18n'
import { useSession } from '../stores/session'
import AccountMenu from './AccountMenu.vue'
import { meAs } from '../test-me'

const stub = { template: '<div />' }

async function mountAs(me: Me) {
  const pinia = createPinia()
  setActivePinia(pinia)
  useSession().me = me as never
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      ...['/', '/login', '/studio', '/privacy'].map((path) => ({ path, component: stub })),
      { path: '/admin', name: 'admin', component: stub },
    ],
  })
  const w = mount(AccountMenu, { global: { plugins: [i18n, pinia, router] }, attachTo: document.body })
  await flushPromises()
  return w
}

beforeEach(() => setActivePinia(createPinia()))
afterEach(() => {
  vi.unstubAllGlobals()
  document.body.innerHTML = ''
})

describe('AccountMenu', () => {
  it('shows a sign-in pill to guests', async () => {
    const w = await mountAs({ role: 'guest', email: null })
    expect(w.get('[data-testid=login-link]').attributes('href')).toBe('/login')
    expect(w.find('[data-testid=account-button]').exists()).toBe(false)
  })

  it('opens the menu with the email, admin link and sign out; closes on Escape', async () => {
    const w = await mountAs(meAs('admin', 'boss@example.com'))
    await w.get('[data-testid=account-button]').trigger('click')
    const menu = w.get('[data-testid=account-menu]')
    expect(menu.text()).toContain('boss@example.com')
    expect(menu.find('a[href="/admin"]').exists()).toBe(true)
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))
    await flushPromises()
    expect(w.find('[data-testid=account-menu]').exists()).toBe(false)
  })

  it('signs out from the menu', async () => {
    const fetch = vi.fn(async (url: string) => ({
      ok: true,
      status: 200,
      headers: new Headers({ 'content-type': 'application/json' }),
      json: async () => (String(url).endsWith('/auth/guest') ? { role: 'guest', email: null } : {}),
    }))
    vi.stubGlobal('fetch', fetch)
    const w = await mountAs(meAs('user', 'a@example.com'))
    await w.get('[data-testid=account-button]').trigger('click')
    await w.get('[data-testid=logout]').trigger('click')
    await flushPromises()
    expect(fetch.mock.calls.some(([u]) => String(u).endsWith('/auth/logout'))).toBe(true)
    expect(w.find('[data-testid=login-link]').exists()).toBe(true)
  })
})
