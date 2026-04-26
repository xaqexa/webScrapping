<template>
  <div class="auth-wrap fade-in">
    <div class="auth-card card">
      <div class="auth-icon">✦</div>
      <h2 class="auth-title">Rejestracja</h2>
      <p class="auth-sub">Dołącz do QuoteVault</p>

      <div class="form-group">
        <label>Login</label>
        <input v-model="form.username" placeholder="Wybierz login" />
      </div>
      <div class="form-group">
        <label>E-mail</label>
        <input v-model="form.email" type="email" placeholder="adres@email.com" />
      </div>
      <div class="form-group">
        <label>Hasło</label>
        <input v-model="form.password" type="password" placeholder="Min. 6 znaków" />
      </div>
      <div class="form-group">
        <label>Powtórz hasło</label>
        <input v-model="form.password2" type="password" placeholder="••••••"
               @keydown.enter="submit" />
      </div>

      <p v-if="error" class="error-msg">{{ error }}</p>

      <button class="btn btn-gold" style="width:100%" @click="submit" :disabled="loading">
        {{ loading ? 'Rejestracja…' : 'Zarejestruj się' }}
      </button>

      <p class="auth-footer">
        Masz już konto?
        <router-link to="/login">Zaloguj się</router-link>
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
const form   = reactive({ username: '', email: '', password: '', password2: '' })
const error  = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await auth.register(form.username, form.email, form.password, form.password2)
    router.push('/')
  } catch (e) {
    const errs = e.response?.data
    error.value = errs
      ? Object.values(errs).flat().join(' ')
      : 'Błąd rejestracji.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-wrap  { display: flex; justify-content: center; padding: 4rem 1rem; }
.auth-card  { width: 100%; max-width: 420px; text-align: center; }
.auth-icon  { font-size: 2.5rem; color: var(--primary); margin-bottom: .5rem; }
.auth-title { font-size: 1.8rem; }
.auth-sub   { color: var(--muted); margin-bottom: 2rem; }
.auth-footer { margin-top: 1.5rem; color: var(--muted); font-size: 0.9rem; }
.auth-footer a { color: var(--primary); text-decoration: none; }
.form-group { text-align: left; }
</style>