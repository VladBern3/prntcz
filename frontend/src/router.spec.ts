import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { guard, routes } from './router'
import { useSession } from './stores/session'

async function visit(path: string, role: 'guest' | 'customer' | 'admin' | null) {
  setActivePinia(createPinia())
  if (role) useSession().me = { role, email: role === 'guest' ? null : `${role}@example.com` } as never
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.beforeEach(guard)
  await router.push(path)
  return router.currentRoute.value
}

beforeEach(() => setActivePinia(createPinia()))

describe('router: 404', () => {
  it('shows 404 for unknown URLs, keeping the URL', async () => {
    const r = await visit('/nope/deeper?x=1', 'guest')
    expect(r.name).toBe('not-found')
    expect(r.fullPath).toBe('/nope/deeper?x=1')
  })

  it.each(['guest', 'customer'] as const)('shows 404 for admin pages to a %s, keeping the URL', async (role) => {
    for (const path of ['/admin', '/admin/orders/abc']) {
      const r = await visit(path, role)
      expect(r.name).toBe('not-found')
      expect(r.fullPath).toBe(path)
    }
  })

  it('shows 404 for admin pages when the session cannot be checked', async () => {
    // no session and no fetch stub: ensure() fails -> treated as not an admin
    const r = await visit('/admin', null)
    expect(r.name).toBe('not-found')
  })

  it('lets admins in and leaves normal pages alone', async () => {
    expect((await visit('/admin/orders/abc', 'admin')).name).toBe('admin-order')
    expect((await visit('/studio', 'customer')).name).toBe('studio')
    expect((await visit('/', 'guest')).name).toBe('catalog')
  })
})
