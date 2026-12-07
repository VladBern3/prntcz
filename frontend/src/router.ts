import {
  createRouter,
  createWebHistory,
  type RouteLocationNormalized,
  type RouteRecordRaw,
} from 'vue-router'

import { ADMIN_HOST, adminBase, isAdminHost } from './admin/host'
import ShopLayout from './layouts/ShopLayout.vue'
import type { Permission } from './api/types'
import { useSession } from './stores/session'
import CatalogView from './views/CatalogView.vue'

/** Which route trees this host serves (see admin/host.ts). */
export type Mode = 'shop+admin' | 'shop' | 'admin'

export function currentMode(): Mode {
  if (isAdminHost()) return 'admin'
  return ADMIN_HOST ? 'shop' : 'shop+admin'
}

const NotFoundView = () => import('./views/NotFoundView.vue')

function adminTree(onAdminHost: boolean): RouteRecordRaw {
  const children: RouteRecordRaw[] = [
    // `perm`: the permission the page needs (staff without it land on the orders page).
    { path: '', name: 'admin', component: () => import('./views/admin/AdminOrdersView.vue'), meta: { perm: 'orders.view' } },
    { path: 'orders/:id', name: 'admin-order', component: () => import('./views/admin/AdminOrderView.vue'), meta: { perm: 'orders.view' } },
    { path: 'chats', name: 'admin-chats', component: () => import('./views/admin/AdminChatsView.vue'), meta: { perm: 'chats.view' } },
    { path: 'chats/:id', name: 'admin-chat', component: () => import('./views/admin/AdminChatView.vue'), meta: { perm: 'chats.view' } },
    { path: 'knowledge', name: 'admin-knowledge', component: () => import('./views/admin/AdminKnowledgeView.vue'), meta: { perm: 'knowledge.manage' } },
    { path: 'knowledge/:id', name: 'admin-knowledge-doc', component: () => import('./views/admin/AdminKnowledgeDocView.vue'), meta: { perm: 'knowledge.manage' } },
    { path: 'users', name: 'admin-users', component: () => import('./views/admin/AdminUsersView.vue'), meta: { perm: 'users.view' } },
    { path: 'login', name: 'admin-login', component: () => import('./views/admin/AdminLoginView.vue'), meta: { public: true } },
  ]
  if (onAdminHost) {
    children.push({ path: ':pathMatch(.*)*', name: 'not-found', component: NotFoundView, meta: { admin: false, public: true } })
  }
  return {
    path: adminBase(onAdminHost) || '/',
    component: () => import('./layouts/AdminLayout.vue'),
    meta: { admin: true },
    children,
  }
}

const shopTree: RouteRecordRaw = {
  path: '/',
  component: ShopLayout,
  children: [
    { path: '', name: 'catalog', component: CatalogView },
    { path: 'designer/:slug', name: 'designer', component: () => import('./views/DesignerView.vue') },
    { path: 'order/:designId', name: 'checkout', component: () => import('./views/CheckoutView.vue') },
    { path: 'feedback', name: 'feedback', component: () => import('./views/FeedbackView.vue') },
    { path: 'login', name: 'login', component: () => import('./views/LoginView.vue') },
    { path: 'privacy', name: 'privacy', component: () => import('./views/PrivacyView.vue') },
    { path: 'studio', name: 'studio', component: () => import('./views/StudioView.vue') },
    // Everything else, and admin pages for non-admins (see `makeGuard`).
    { path: ':pathMatch(.*)*', name: 'not-found', component: NotFoundView },
  ],
}

export function buildRoutes(mode: Mode): RouteRecordRaw[] {
  if (mode === 'admin') return [adminTree(true)]
  if (mode === 'shop') return [shopTree]
  return [adminTree(false), shopTree] // admin first: `/admin/*` must win over the shop catch-all
}

/**
 * UX only: the API enforces permissions on every /admin endpoint.
 * - Staff (worker and up) enter the admin; a page they lack the permission for opens the orders.
 * - On the shop host (`/admin` prefix) admin pages look exactly like a missing page to
 *   non-admins: same 404 view, URL kept. Admins use `/admin/login`.
 * - On the dedicated admin host everyone who is not an admin is sent to its sign-in page.
 */
export function makeGuard(mode: Mode) {
  return async (to: RouteLocationNormalized) => {
    if (!to.meta.admin) return true
    const session = useSession()
    await session.ensure().catch(() => null)
    const isStaff = session.can('admin.access')
    if (to.meta.public) return to.name === 'admin-login' && isStaff ? { name: 'admin' } : true
    if (isStaff) {
      const perm = to.meta.perm as Permission | undefined
      return !perm || session.can(perm) || to.name === 'admin' ? true : { name: 'admin', replace: true }
    }
    if (mode === 'admin') return { name: 'admin-login', query: { next: to.fullPath } }
    return {
      name: 'not-found',
      params: { pathMatch: to.path.slice(1).split('/') },
      query: to.query,
      hash: to.hash,
      replace: true,
    }
  }
}

const mode = currentMode()

export const router = createRouter({
  history: createWebHistory(),
  scrollBehavior(to, _from, saved) {
    if (saved) return saved
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
  routes: buildRoutes(mode),
})

router.beforeEach(makeGuard(mode))
