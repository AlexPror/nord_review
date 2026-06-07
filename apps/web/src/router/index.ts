import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../pages/HomePage.vue'),
    },
    {
      path: '/p/:token',
      name: 'field-landing',
      component: () => import('../pages/FieldLandingPage.vue'),
    },
    {
      path: '/doc/:token',
      name: 'document-session',
      component: () => import('../pages/DocumentSessionPage.vue'),
    },
    {
      path: '/admin/qr',
      name: 'admin-qr',
      component: () => import('../pages/AdminQrPage.vue'),
    },
    {
      path: '/log',
      name: 'log',
      component: () => import('../pages/LogPage.vue'),
    },
  ],
})

export default router
