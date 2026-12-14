import { createRouter, createWebHistory } from 'vue-router'
import { authState, initAuth, isAdmin } from '../services/auth'
import { notify } from '../stores/notifications'

import LoginView from '../views/LoginView.vue'
import DashboardView from '../views/DashboardView.vue'
import ProductsView from '../views/ProductsView.vue'
import ProductFormView from '../views/ProductFormView.vue'
import MovementFormView from '../views/MovementFormView.vue'
import MovementsHistoryView from '../views/MovementsHistoryView.vue'

const routes = [
  { path: '/login', name: 'login', component: LoginView, meta: { public: true } },
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', name: 'dashboard', component: DashboardView, meta: { requiresAuth: true } },
  { path: '/products', name: 'products', component: ProductsView, meta: { requiresAuth: true } },
  {
    path: '/products/new',
    name: 'product-create',
    component: ProductFormView,
    meta: { requiresAuth: true, adminOnly: true },
  },
  {
    path: '/products/:id/edit',
    name: 'product-edit',
    component: ProductFormView,
    meta: { requiresAuth: true, adminOnly: true },
  },
  {
    path: '/movements/new',
    name: 'movement-create',
    component: MovementFormView,
    meta: { requiresAuth: true },
  },
  {
    path: '/movements',
    name: 'movements-history',
    component: MovementsHistoryView,
    meta: { requiresAuth: true },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  await initAuth()

  if (to.meta.requiresAuth && !authState.authenticated) {
    return { name: 'login' }
  }

  if (to.name === 'login' && authState.authenticated) {
    return { name: 'dashboard' }
  }

  if (to.meta.adminOnly && !isAdmin()) {
    notify('Solo el rol ADMINISTRADOR puede crear o editar productos.', 'error')
    return { name: 'products' }
  }

  return true
})

export default router
