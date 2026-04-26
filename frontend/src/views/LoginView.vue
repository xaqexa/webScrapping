<template>
  <div class="auth-wrap fade-in">
    <div class="auth-card card">
      <div class="auth-icon">❝</div>
      <h2 class="auth-title">Zaloguj się</h2>
      <p class="auth-sub">do QuoteVault</p>

      <div class="form-group">
        <label>Login</label>
        <input v-model="form.username" placeholder="Twój login" @keydown.enter="submit" />
      </div>
      <div class="form-group">
        <label>Hasło</label>
        <input v-model="form.password" type="password" placeholder="••••••" @keydown.enter="submit" />
      </div>

      <p v-if="error" class="error-msg">{{ error }}</p>

      <button class="btn btn-gold" style="width:100%" @click="submit" :disabled="loading">
        {{ loading ? 'Logowanie…' : 'Zaloguj się' }}
      </button>

      <p class="auth-footer">
        Nie masz konta?
        <router-link to="/register">Zarejestruj się</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'

const auth   = useAuthStore()
const router = useRouter()
const form   = reactive({ username: '', password: '' })
const error  = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(form.username, form.password)
    router.push('/')
  } catch (e) {
    error.value = e.response?.data?.error || 'Błąd logowania.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-wrap  { display: flex; justify-content: center; padding: 4rem 1rem; }
.auth-card  { width: 100%; max-width: 420px; text-align: center; }
.auth-icon  { font-size: 3rem; color: var(--primary); font-family: var(--font-head); margin-bottom: .5rem; }
.auth-title { font-size: 1.8rem; color: var(--text); }
.auth-sub   { color: var(--muted); margin-bottom: 2rem; }
.auth-footer { margin-top: 1.5rem; color: var(--muted); font-size: 0.9rem; }
.auth-footer a { color: var(--primary); text-decoration: none; }
.form-group { text-align: left; margin-bottom: 1rem; }
</style>