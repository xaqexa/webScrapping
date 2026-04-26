<template>
  <div id="app-root">
    <!-- Navbar -->
    <nav class="navbar">
      <router-link to="/" class="nav-brand">
        <span class="brand-icon">❝</span>
        <span class="brand-name">QuoteVault</span>
      </router-link>

      <div class="nav-links">
        <router-link to="/" class="nav-link">Cytaty</router-link>
        <template v-if="auth.isLoggedIn">
          <router-link to="/add"        class="nav-link">+ Dodaj</router-link>
          <router-link to="/favourites" class="nav-link">♥ Ulubione</router-link>
          <router-link to="/profile"    class="nav-link">
            {{ auth.username }}
          </router-link>
          <button class="btn btn-outline btn-sm" @click="handleLogout">Wyloguj</button>
        </template>
        <template v-else>
          <router-link to="/login"    class="btn btn-outline btn-sm">Logowanie</router-link>
          <router-link to="/register" class="btn btn-gold btn-sm">Rejestracja</router-link>
        </template>
      </div>
    </nav>

    <!-- Page -->
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useAuthStore } from './stores/auth'
import { useRouter } from 'vue-router'

const auth   = useAuthStore()
const router = useRouter()

async function handleLogout() {
  await auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.navbar {
  position: sticky; top: 0; z-index: 100;
  background: rgba(12,15,26,0.95);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
  padding: 0 2rem;
  height: 64px;
  display: flex; align-items: center; justify-content: space-between;
}
.nav-brand {
  display: flex; align-items: center; gap: 10px;
  text-decoration: none;
}
.brand-icon {
  font-size: 1.8rem; color: var(--primary);
  font-family: var(--font-head); line-height: 1;
}
.brand-name {
  font-family: var(--font-head); font-size: 1.3rem;
  color: var(--text); font-weight: 700;
}
.nav-links {
  display: flex; align-items: center; gap: 1rem;
}
.nav-link {
  color: var(--muted); text-decoration: none;
  font-size: 0.9rem; font-weight: 500;
  transition: color 0.2s;
}
.nav-link:hover, .nav-link.router-link-active { color: var(--primary); }
.main-content { max-width: 1200px; margin: 0 auto; padding: 2rem; }
</style>