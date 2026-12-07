import { createRouter, createWebHistory } from 'vue-router'

import { useSession } from './stores/session'
import CatalogView from './views/CatalogView.vue'

export const router = createRouter({
  history: createWebHistory(),
  scrollBehavior(to, _from, saved) {
    if (saved) return saved
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
  routes: [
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
  ],
})

// UX only: the API enforces the admin role on every /admin endpoint.
router.beforeEach(async (to) => {
  if (!to.meta.admin) return true
  const me = await useSession()
    .ensure()
    .catch(() => null)
  if (me?.role === 'admin') return true
  return { name: 'login', query: { next: to.fullPath } }
})
