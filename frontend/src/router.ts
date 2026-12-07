import { createRouter, createWebHistory, type RouteLocationNormalized, type RouteRecordRaw } from 'vue-router'

import { useSession } from './stores/session'
import CatalogView from './views/CatalogView.vue'

export const routes: RouteRecordRaw[] = [
  { path: '/', name: 'catalog', component: CatalogView },
  { path: '/designer/:slug', name: 'designer', component: () => import('./views/DesignerView.vue') },
  { path: '/order/:designId', name: 'checkout', component: () => import('./views/CheckoutView.vue') },
  { path: '/feedback', name: 'feedback', component: () => import('./views/FeedbackView.vue') },
  { path: '/login', name: 'login', component: () => import('./views/LoginView.vue') },
  { path: '/privacy', name: 'privacy', component: () => import('./views/PrivacyView.vue') },
  { path: '/studio', name: 'studio', component: () => import('./views/StudioView.vue') },
  {
    path: '/admin',
    name: 'admin',
    component: () => import('./views/admin/AdminOrdersView.vue'),
    meta: { admin: true },
  },
  {
    path: '/admin/orders/:id',
    name: 'admin-order',
    component: () => import('./views/admin/AdminOrderView.vue'),
    meta: { admin: true },
  },
  // Everything else, and pages the visitor's role may not see (see `guard`).
  { path: '/:pathMatch(.*)*', name: 'not-found', component: () => import('./views/NotFoundView.vue') },
]

/**
 * Pages above the visitor's role look exactly like a missing page: same 404 view, URL kept, so
 * the admin area does not reveal that it exists. UX only: the API enforces roles on every
 * /admin endpoint. Admins sign in via /login, then the "Administrace" link appears.
 */
export async function guard(to: RouteLocationNormalized) {
  if (!to.meta.admin) return true
  const me = await useSession()
    .ensure()
    .catch(() => null)
  if (me?.role === 'admin') return true
  return {
    name: 'not-found',
    params: { pathMatch: to.path.slice(1).split('/') },
    query: to.query,
    hash: to.hash,
    replace: true,
  }
}

export const router = createRouter({
  history: createWebHistory(),
  scrollBehavior(to, _from, saved) {
    if (saved) return saved
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
  routes,
})

router.beforeEach(guard)
