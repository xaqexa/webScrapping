<template>
  <div class="fade-in add-wrap">
    <div class="card add-card">
      <h1 class="page-title">Dodaj cytat</h1>
      <p class="page-sub">Podziel się swoim ulubionym cytatem</p>

      <div class="form-group">
        <label>Treść cytatu *</label>
        <textarea v-model="form.text" rows="4"
                  placeholder='"Przykładowy cytat…"' />
      </div>
      <div class="form-group">
        <label>Autor *</label>
        <input v-model="form.author" placeholder="np. Albert Einstein" />
      </div>
      <div class="form-group">
        <label>Tagi (oddzielone przecinkami)</label>
        <input v-model="tagsInput" placeholder="np. inspirational, life, wisdom" />
      </div>

      <p v-if="error"   class="error-msg">{{ error }}</p>
      <p v-if="success" style="color:var(--success)">✓ Cytat dodany! <router-link to="/">Wróć do listy</router-link></p>

      <button class="btn btn-gold" @click="submit" :disabled="loading">
        {{ loading ? 'Dodawanie…' : 'Dodaj cytat' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import api from '../api'

const form      = reactive({ text: '', author: '' })
const tagsInput = ref('')
const error     = ref('')
const success   = ref(false)
const loading   = ref(false)

async function submit() {
  error.value   = ''
  success.value = false

  if (!form.text.trim() || !form.author.trim()) {
    error.value = 'Treść i autor są wymagane.'
    return
  }

  const tags = tagsInput.value
    .split(',')
    .map(t => t.trim())
    .filter(Boolean)

  loading.value = true
  try {
    await api.post('/quotes/', { ...form, tags })
    success.value  = true
    form.text      = ''
    form.author    = ''
    tagsInput.value = ''
  } catch (e) {
    error.value = 'Błąd podczas dodawania cytatu.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.add-wrap  { display: flex; justify-content: center; padding: 2rem 1rem; }
.add-card  { width: 100%; max-width: 560px; }
.page-title { font-size: 1.8rem; color: var(--primary); margin-bottom: 4px; }
.page-sub   { color: var(--muted); margin-bottom: 1.5rem; }
</style>