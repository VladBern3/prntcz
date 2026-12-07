import { createRouter, createWebHistory } from 'vue-router'

import CatalogView from './views/CatalogView.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'catalog', component: CatalogView },
    { path: '/designer/:slug', name: 'designer', component: () => import('./views/DesignerView.vue') },
    { path: '/feedback', name: 'feedback', component: () => import('./views/FeedbackView.vue') },
    { path: '/login', name: 'login', component: () => import('./views/LoginView.vue') },
    { path: '/privacy', name: 'privacy', component: () => import('./views/PrivacyView.vue') },
  ],
})
