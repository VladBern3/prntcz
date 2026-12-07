import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { meAs } from '../../test-me'
import { i18n } from '../../i18n'
import AdminLoginView from './AdminLoginView.vue'

const json = (body: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers({ 'content-type': 'application/json' }),
  json: async () => body,
})

function server(role: 'admin' | 'user') {
  return vi.fn(async (url: string) => {
    const u = String(url)
    if (u.endsWith('/auth/login')) return json(meAs(role, 'x@example.com'))
    if (u.endsWith('/auth/logout')) return json({})
    if (u.endsWith('/auth/guest')) return json({ role: 'guest', email: null })
    return json({}, 404)
  })
}

async function signIn(role: 'admin' | 'user', next?: string) {
  setActivePinia(createPinia())
  const fetch = server(role)
  vi.stubGlobal('fetch', fetch)
  const stub = { template: '<div />' }
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/admin', name: 'admin', component: stub },
      { path: '/admin/orders/:id', name: 'admin-order', component: stub },
      { path: '/admin/login', name: 'admin-login', component: AdminLoginView },
    ],
  })
  await router.push({ name: 'admin-login', query: next ? { next } : {} })
  const w = mount(AdminLoginView, { global: { plugins: [i18n, router] } })
  await w.get('[name=email]').setValue('x@example.com')
  await w.get('[name=password]').setValue('secret-password')
  await w.get('form').trigger('submit')
  await flushPromises()
  return { w, router, fetch }
}

afterEach(() => vi.unstubAllGlobals())

describe('AdminLoginView', () => {
  it('lets an admin in and goes to the requested admin page', async () => {
    const { router } = await signIn('admin', '/admin/orders/o1')
    expect(router.currentRoute.value.fullPath).toBe('/admin/orders/o1')
  })

  it('ignores an off-site next', async () => {
    const { router } = await signIn('admin', '//evil.example')
    expect(router.currentRoute.value.name).toBe('admin')
  })

  it('refuses a non-admin account and signs it out again', async () => {
    const { w, router, fetch } = await signIn('user')
    expect(w.get('[role=alert]').text()).toContain('nemá přístup')
    expect(router.currentRoute.value.name).toBe('admin-login')
    expect(fetch.mock.calls.some(([u]) => String(u).endsWith('/auth/logout'))).toBe(true)
  })
})
