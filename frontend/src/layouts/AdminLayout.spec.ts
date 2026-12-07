import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import type { Role } from '../api/types'
import { meAs } from '../test-me'
import { i18n } from '../i18n'
import { useSession } from '../stores/session'
import AdminLayout from './AdminLayout.vue'

const stub = { template: '<p data-testid="page">page</p>' }

async function mountAt(path: string, role: Role = 'admin') {
  const pinia = createPinia()
  setActivePinia(pinia)
  useSession().me = meAs(role, 'boss@example.com')
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      {
        path: '/admin',
        component: AdminLayout,
        children: [
          { path: '', name: 'admin', component: stub },
          { path: 'chats', name: 'admin-chats', component: stub },
          { path: 'knowledge', name: 'admin-knowledge', component: stub },
          { path: 'users', name: 'admin-users', component: stub },
          { path: 'login', name: 'admin-login', component: stub, meta: { public: true } },
        ],
      },
    ],
  })
  await router.push(path)
  const w = mount({ template: '<RouterView />' }, { global: { plugins: [i18n, pinia, router] } })
  await flushPromises()
  return { w, router }
}

afterEach(() => vi.unstubAllGlobals())

describe('AdminLayout', () => {
  it('shows the sidebar with the admin email, a shop link and no prnter chat', async () => {
    const { w } = await mountAt('/admin')
    const side = w.get('[data-testid=admin-sidebar]')
    expect(side.text()).toContain('boss@example.com')
    expect(side.find('a[href="/"]').exists()).toBe(true)
    expect(w.find('[data-testid=chat-toggle]').exists()).toBe(false)
    expect(w.find('[data-testid=page]').exists()).toBe(true)
  })

  it('shows only the sections the role may open, and the role name', async () => {
    i18n.global.locale.value = 'en'
    const nav = async (role: Role) => (await mountAt('/admin', role)).w.findAll('nav a').map((a) => a.text())
    expect(await nav('admin')).toEqual(['Orders', 'prnter chats', 'Knowledge', 'Users'])
    expect(await nav('worker')).toEqual(['Orders'])
    expect((await mountAt('/admin', 'worker')).w.get('[data-testid=admin-role]').text()).toBe('Worker')
  })

  it('renders the sign-in page without the sidebar', async () => {
    const { w } = await mountAt('/admin/login')
    expect(w.find('[data-testid=admin-sidebar]').exists()).toBe(false)
    expect(w.find('[data-testid=page]').exists()).toBe(true)
  })

  it('signs out to the admin sign-in page', async () => {
    vi.stubGlobal('fetch', vi.fn(async (url: string) => ({
      ok: true,
      status: 200,
      headers: new Headers({ 'content-type': 'application/json' }),
      json: async () => (String(url).endsWith('/auth/guest') ? { role: 'guest', email: null } : {}),
    })))
    const { w, router } = await mountAt('/admin')
    await w.get('[data-testid=admin-logout]').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.name).toBe('admin-login')
  })
})
