<template>
  <div class="fade-in" v-if="profile">
    <h1 class="page-title">Mój profil</h1>

    <div class="profile-grid">
      <!-- Avatar & info -->
      <div class="card profile-card">
        <div class="avatar-pick">
          <button v-for="e in avatars" :key="e"
                  class="avatar-btn" :class="{ active: profile.avatar === e }"
                  @click="profile.avatar = e">{{ e }}</button>
        </div>
        <h2 class="profile-name">{{ profile.username }}</h2>
        <p class="profile-email">{{ profile.email }}</p>
        <p class="profile-joined">Dołączył: {{ formatDate(profile.date_joined) }}</p>

        <div class="profile-stats">
          <div class="pstat">
            <div class="pstat-num">{{ profile.quotes_count }}</div>
            <div class="pstat-lbl">Cytaty</div>
          </div>
          <div class="pstat">
            <div class="pstat-num">{{ profile.favourites_count }}</div>
            <div class="pstat-lbl">Ulubione</div>
          </div>
          <div class="pstat">
            <div class="pstat-num">{{ profile.comments_count }}</div>
            <div class="pstat-lbl">Komentarze</div>
          </div>
        </div>
      </div>

      <!-- Edit -->
      <div class="card edit-card">
        <h3 class="section-title">Edytuj profil</h3>
        <div class="form-group">
          <label>Bio</label>
          <textarea v-model="profile.bio" rows="4"
                    placeholder="Napisz coś o sobie…" />
        </div>
        <p v-if="saved" style="color:var(--success);margin-bottom:.5rem">✓ Zapisano!</p>
        <button class="btn btn-gold" @click="saveProfile">Zapisz zmiany</button>
      </div>
    </div>
  </div>
  <div v-else class="loading-state">Ładowanie profilu…</div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const profile = ref(null)
const saved   = ref(false)
const avatars = ['🧑','👩','🧔','👩‍💻','🧑‍🎓','🦉','🐉','🌟','📚','✍️']

async function loadProfile() {
  const { data } = await api.get('/profile/')
  profile.value = data
}

async function saveProfile() {
  await api.patch('/profile/', {
    bio: profile.value.bio,
    avatar: profile.value.avatar,
  })
  saved.value = true
  setTimeout(() => saved.value = false, 2000)
}

function formatDate(d) {
  return new Date(d).toLocaleDateString('pl-PL')
}

onMounted(loadProfile)
</script>

<style scoped>
.page-title { font-size: 2rem; color: var(--primary); margin-bottom: 1.5rem; }
.profile-grid { display: grid; grid-template-columns: 300px 1fr; gap: 1.5rem; }
.profile-card { text-align: center; }
.avatar-pick  { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin-bottom: 1rem; }
.avatar-btn   {
  background: var(--surface); border: 2px solid transparent;
  border-radius: 8px; font-size: 1.4rem; padding: 6px;
  cursor: pointer; transition: all .2s;
}
.avatar-btn.active { border-color: var(--primary); }
.avatar-btn:hover  { border-color: var(--muted); }
.profile-name   { font-size: 1.5rem; color: var(--text); }
.profile-email  { color: var(--muted); font-size: 0.9rem; margin: 4px 0; }
.profile-joined { color: var(--muted); font-size: 0.8rem; margin-bottom: 1.5rem; }
.profile-stats  { display: flex; justify-content: center; gap: 1.5rem; }
.pstat          { text-align: center; }
.pstat-num      { font-size: 1.6rem; font-weight: 700; color: var(--primary); }
.pstat-lbl      { font-size: 0.75rem; color: var(--muted); }
.section-title  { font-size: 1.2rem; margin-bottom: 1rem; color: var(--text); }
.loading-state  { text-align: center; padding: 3rem; color: var(--muted); }
@media (max-width: 768px) {
  .profile-grid { grid-template-columns: 1fr; }
}
</style>