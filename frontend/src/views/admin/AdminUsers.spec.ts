import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { i18n } from '../../i18n'
import { useSession } from '../../stores/session'
import { meAs } from '../../test-me'
import AdminUsersView from './AdminUsersView.vue'

const json = (body: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers({ 'content-type': 'application/json' }),
  json: async () => body,
})

const row = (email: string, role: string, manageable: boolean) => ({
  id: `id-${email}`, email, role, created_at: '2026-12-01T10:00:00Z', last_login: null, manageable,
})
const LIST = {
  items: [
    row('boss@example.com', 'admin', false),
    row('other@example.com', 'super_admin', false),
    row('anna@example.com', 'user', true),
  ],
  total: 3,
  assignable_roles: ['worker', 'user'],
}

type Fetch = (url: string, init?: RequestInit) => Promise<ReturnType<typeof json>>

async function mountWith(fetch: ReturnType<typeof vi.fn<Fetch>>) {
  setActivePinia(createPinia())
  useSession().me = meAs('admin', 'boss@example.com')
  vi.stubGlobal('fetch', fetch)
  const w = mount(AdminUsersView, { global: { plugins: [i18n] } })
  await flushPromises()
  return w
}

afterEach(() => vi.unstubAllGlobals())

describe('AdminUsersView', () => {
  it('offers only the roles the admin may give, and only on manageable rows', async () => {
    i18n.global.locale.value = 'en'
    const w = await mountWith(vi.fn<Fetch>(async () => json(structuredClone(LIST))))
    expect(w.get('[data-testid="user-boss@example.com"]').text()).toContain('(you)')
    expect(w.get('[data-testid="user-boss@example.com"]').find('select').exists()).toBe(false)
    expect(w.get('[data-testid="user-other@example.com"]').text()).toContain('Super admin')
    const options = w.get('[data-testid="user-anna@example.com"] select').findAll('option').map((o) => o.text())
    expect(options).toEqual(['Worker', 'User'])
    expect(w.get('[data-testid="roles-legend"]').text()).toContain('Production')
  })

  it('changes a role after confirmation', async () => {
    i18n.global.locale.value = 'en'
    const fetch = vi.fn<Fetch>(async (_url, init) =>
      init?.method === 'PATCH' ? json(row('anna@example.com', 'worker', true)) : json(structuredClone(LIST)),
    )
    vi.stubGlobal('confirm', vi.fn(() => true))
    const w = await mountWith(fetch)
    await w.get('[data-testid="user-anna@example.com"] select').setValue('worker')
    await w.get('[data-testid="save-role"]').trigger('click')
    await flushPromises()

    const [url, init] = fetch.mock.calls.at(-1)!
    expect(url).toBe('/api/v1/admin/users/id-anna@example.com/role')
    expect(JSON.parse(String(init!.body))).toEqual({ role: 'worker' })
    expect(w.get('[data-testid="notice"]').text()).toBe('anna@example.com is now Worker.')
    expect(w.find('[data-testid="save-role"]').exists()).toBe(false)
  })

  it('explains a refused change and filters by role', async () => {
    i18n.global.locale.value = 'en'
    const fetch = vi.fn<Fetch>(async (_url, init) =>
      init?.method === 'PATCH' ? json({ detail: 'not_allowed' }, 403) : json(structuredClone(LIST)),
    )
    vi.stubGlobal('confirm', vi.fn(() => true))
    const w = await mountWith(fetch)
    await w.get('[data-testid="user-anna@example.com"] select').setValue('worker')
    await w.get('[data-testid="save-role"]').trigger('click')
    await flushPromises()
    expect(w.get('[data-testid="notice"]').text()).toContain('not allowed')

    await w.get('[data-testid="filter-worker"]').trigger('click')
    await flushPromises()
    expect(fetch.mock.calls.at(-1)![0]).toBe('/api/v1/admin/users?role=worker')
  })
})
