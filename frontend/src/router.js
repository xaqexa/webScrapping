import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from './stores/auth'

import HomeView     from './views/HomeView.vue'
import LoginView    from './views/LoginView.vue'
import RegisterView from './views/RegisterView.vue'
import ProfileView  from './views/ProfileView.vue'
import FavouritesView from './views/FavouritesView.vue'
import AddQuoteView from './views/AddQuoteView.vue'

const routes = [
  { path: '/',           component: HomeView },
  { path: '/login',      component: LoginView },
  { path: '/register',   component: RegisterView },
  { path: '/profile',    component: ProfileView,    meta: { requiresAuth: true } },
  { path: '/favourites', component: FavouritesView, meta: { requiresAuth: true } },
  { path: '/add',        component: AddQuoteView,   meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    next('/login')
  } else {
    next()
  }
})

export default router