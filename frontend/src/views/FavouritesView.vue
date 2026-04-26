<template>
  <div class="fade-in">
    <h1 class="page-title">♥ Ulubione cytaty</h1>

    <div v-if="loading" class="empty">Ładowanie…</div>
    <div v-else-if="!favourites.length" class="empty">
      Nie masz jeszcze żadnych ulubionych cytatów.<br>
      <router-link to="/" class="btn btn-gold" style="margin-top:1rem;display:inline-flex">
        Przeglądaj cytaty
      </router-link>
    </div>

    <div v-else class="fav-grid">
      <div v-for="f in favourites" :key="f.id" class="fav-card card fade-in">
        <div class="fav-text">{{ f.quote.text }}</div>
        <div class="fav-footer">
          <span class="fav-author">— {{ f.quote.author }}</span>
          <div class="fav-tags">
            <span v-for="t in f.quote.tags" :key="t" class="badge badge-gold">{{ t }}</span>
          </div>
          <button class="btn btn-danger btn-sm" @click="removeFav(f)">✕ Usuń</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const favourites = ref([])
const loading    = ref(false)

async function loadFavs() {
  loading.value = true
  const { data } = await api.get('/favourites/')
  favourites.value = data
  loading.value = false
}

async function removeFav(f) {
  await api.post(`/quotes/${f.quote.id}/favourite/`)
  favourites.value = favourites.value.filter(x => x.id !== f.id)
}

onMounted(loadFavs)
</script>

<style scoped>
.page-title { font-size: 2rem; color: var(--primary); margin-bottom: 1.5rem; }
.empty { text-align: center; padding: 3rem; color: var(--muted); }
.fav-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px,1fr)); gap: 1rem; }
.fav-card { display: flex; flex-direction: column; gap: .75rem; }
.fav-text { font-style: italic; line-height: 1.7; color: var(--text); flex: 1; }
.fav-footer { display: flex; align-items: center; gap: .75rem; flex-wrap: wrap; }
.fav-author { color: var(--primary); font-weight: 600; font-size: .9rem; margin-right: auto; }
.fav-tags   { display: flex; gap: 4px; flex-wrap: wrap; }
</style>