import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { buildRoutes, makeGuard, type Mode } from './router'
import { useSession } from './stores/session'

type Role = 'guest' | 'customer' | 'admin' | null

async function visit(path: string, role: Role, mode: Mode = 'shop+admin') {
  setActivePinia(createPinia())
  if (role) useSession().me = { role, email: role === 'guest' ? null : `${role}@example.com` } as never
  const router = createRouter({ history: createMemoryHistory(), routes: buildRoutes(mode) })
  router.beforeEach(makeGuard(mode))
  await router.push(path)
  return router.currentRoute.value
}

beforeEach(() => setActivePinia(createPinia()))

describe('router, shop host with the /admin prefix (today)', () => {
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
    expect((await visit('/admin', null)).name).toBe('not-found')
  })

  it('lets admins in; the admin sign-in page is reachable; shop pages unaffected', async () => {
    expect((await visit('/admin/orders/abc', 'admin')).name).toBe('admin-order')
    expect((await visit('/admin/login', 'guest')).name).toBe('admin-login')
    expect((await visit('/admin/login', 'admin')).name).toBe('admin') // already signed in
    expect((await visit('/studio', 'customer')).name).toBe('studio')
    expect((await visit('/', 'guest')).name).toBe('catalog')
  })
})

describe('router, separate admin host configured', () => {
  it('the shop host has no admin at all', async () => {
    const r = await visit('/admin', 'admin', 'shop')
    expect(r.name).toBe('not-found')
  })

  it('the admin host serves the admin at its root and no shop pages', async () => {
    expect((await visit('/', 'admin', 'admin')).name).toBe('admin')
    expect((await visit('/orders/abc', 'admin', 'admin')).name).toBe('admin-order')
    expect((await visit('/studio', 'admin', 'admin')).name).toBe('not-found')
  })

  it('sends non-admins on the admin host to its sign-in, remembering the page', async () => {
    const r = await visit('/orders/abc', 'customer', 'admin')
    expect(r.name).toBe('admin-login')
    expect(r.query.next).toBe('/orders/abc')
  })
})
