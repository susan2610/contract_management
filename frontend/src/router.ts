
import { createRouter, createWebHistory } from 'vue-router'
import { frappeRequest } from 'frappe-ui'

export const router = createRouter({
  history: createWebHistory('/'),
  routes: [
    {
      path: '/counterparty-login',
      component: () => import('./pages/Login.vue'),
      meta: { requiresGuest: true },
    },
    {
      path: '/my-contracts',
      component: () => import('./pages/Home.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/contract-details/:name',
      component: () => import('./pages/ContractDetails.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/',
      redirect: '/counterparty-login',
    },
    {
      path: '/:pathMatch(.*)*',
      component: () => import('./pages/NotFound.vue'),
    },
  ],
})

router.beforeEach(async (to) => {
  if (!to.meta.requiresAuth && !to.meta.requiresGuest) {
    return true
  }

  let loggedIn = false

  try {
    const user = await frappeRequest<string>({
      url: '/api/method/frappe.auth.get_logged_user',
      method: 'GET',
    })

    loggedIn = Boolean(user && user !== 'Guest')
  } catch {
    loggedIn = false
  }

  if (to.meta.requiresAuth && !loggedIn) {
    return '/counterparty-login'
  }

  if (to.meta.requiresGuest && loggedIn) {
    return '/my-contracts'
  }

  return true
})
