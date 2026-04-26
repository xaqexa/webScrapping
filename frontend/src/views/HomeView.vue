<template>
  <div class="fade-in">
    <!-- Header -->
    <div class="page-header">
      <div>
        <h1 class="page-title">Biblioteka Cytatów</h1>
        <p class="page-sub">Scraping · Filtrowanie · Eksport</p>
      </div>
      <div class="header-actions">
        <button class="btn btn-ghost btn-sm" @click="scrapeQuotes" :disabled="scraping">
          {{ scraping ? '⏳ Scrapuję...' : '🔄 Importuj ze strony' }}
        </button>
        <a class="btn btn-ghost btn-sm" href="/api/export/csv/"  target="_blank">⬇ CSV</a>
        <a class="btn btn-ghost btn-sm" href="/api/export/json/" target="_blank">⬇ JSON</a>
      </div>
    </div>

    <!-- Stats -->
    <div class="stats-row">
      <div class="stat-card" v-for="s in statsCards" :key="s.label">
        <div class="stat-num">{{ s.value }}</div>
        <div class="stat-lbl">{{ s.label }}</div>
      </div>
    </div>

    <!-- Filters -->
    <div class="filters card">
      <div class="filter-group">
        <label>🔍 Szukaj w tekście</label>
        <input v-model="filters.search" placeholder="np. life, truth, love…"
               @keydown.enter="loadQuotes" />
      </div>
      <div class="filter-group">
        <label>👤 Autor</label>
        <input v-model="filters.author" placeholder="np. Einstein" @keydown.enter="loadQuotes" />
      </div>
      <div class="filter-group">
        <label>🏷️ Tag</label>
        <input v-model="filters.tag" placeholder="np. inspirational" @keydown.enter="loadQuotes" />
      </div>
      <div class="filter-actions">
        <button class="btn btn-gold" @click="loadQuotes">Filtruj</button>
        <button class="btn btn-outline" @click="resetFilters">Reset</button>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="loading-state">⏳ Ładowanie cytatów…</div>

    <!-- Table -->
    <div v-else-if="quotes.length" class="table-wrap card">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Cytat</th>
            <th>Autor</th>
            <th>Tagi</th>
            <th>Źródło</th>
            <th>Akcje</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(q, i) in quotes" :key="q.id" class="quote-row">
            <td class="num-cell">{{ i + 1 }}</td>
            <td class="text-cell">
              <div class="quote-text">{{ q.text }}</div>
              <!-- Comments toggle -->
              <button class="comments-toggle" @click="toggleComments(q)">
                💬 {{ q.comments_count }} komentarz{{q.comments_count === 1 ? '' : 'y'}}
              </button>
              <!-- Comments section -->
              <div v-if="openComments === q.id" class="comments-section">
                <div v-for="c in q.comments" :key="c.id" class="comment">
                  <span class="comment-avatar">{{ c.avatar }}</span>
                  <div class="comment-body">
                    <span class="comment-user">{{ c.username }}</span>
                    <span class="comment-text">{{ c.text }}</span>
                  </div>
                  <button v-if="auth.username === c.username"
                          class="btn btn-danger btn-sm"
                          @click="deleteComment(q, c.id)">✕</button>
                </div>
                <div v-if="auth.isLoggedIn" class="comment-form">
                  <input v-model="newComment[q.id]" placeholder="Dodaj komentarz…"
                         @keydown.enter="addComment(q)" />
                  <button class="btn btn-gold btn-sm" @click="addComment(q)">Wyślij</button>
                </div>
                <p v-else class="muted-hint">Zaloguj się, aby skomentować.</p>
              </div>
            </td>
            <td class="author-cell">{{ q.author }}</td>
            <td class="tags-cell">
              <span v-for="t in q.tags" :key="t" class="badge badge-gold tag-badge">{{ t }}</span>
            </td>
            <td>
              <span class="badge" :class="q.source === 'scraped' ? 'badge-scraped' : 'badge-user'">
                {{ q.source === 'scraped' ? '🌐 web' : '✍️ user' }}
              </span>
            </td>
            <td class="actions-cell">
              <button v-if="auth.isLoggedIn"
                      class="fav-btn"
                      :class="{ active: q.is_favourite }"
                      @click="toggleFav(q)"
                      title="Ulubione">
                {{ q.is_favourite ? '♥' : '♡' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else class="empty-state">
      <p>Brak cytatów. Kliknij <b>"Importuj ze strony"</b> aby pobrać dane.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import api from '../api'
import { useAuthStore } from '../stores/auth'

const auth   = useAuthStore()
const quotes = ref([])
const loading = ref(false)
const scraping = ref(false)
const openComments = ref(null)
const newComment = reactive({})

const filters = reactive({ search: '', author: '', tag: '' })

const statsData = ref({ total_quotes: 0, total_comments: 0, total_users: 0, total_favourites: 0 })
const statsCards = ref([])

async function loadStats() {
  const { data } = await api.get('/stats/')
  statsData.value = data
  statsCards.value = [
    { label: 'Cytatów',      value: data.total_quotes },
    { label: 'Komentarzy',   value: data.total_comments },
    { label: 'Użytkowników', value: data.total_users },
    { label: 'Ulubionych',   value: data.total_favourites },
  ]
}

async function loadQuotes() {
  loading.value = true
  const params = {}
  if (filters.search) params.search = filters.search
  if (filters.author) params.author = filters.author
  if (filters.tag)    params.tag    = filters.tag
  const { data } = await api.get('/quotes/', { params })
  quotes.value = data
  loading.value = false
}

function resetFilters() {
  filters.search = filters.author = filters.tag = ''
  loadQuotes()
}

async function scrapeQuotes() {
  if (!auth.isLoggedIn) { alert('Zaloguj się, aby importować cytaty.'); return }
  scraping.value = true
  const { data } = await api.post('/scrape/')
  alert(`Zescrapowano: ${data.scraped}, dodano do bazy: ${data.added_to_db}`)
  scraping.value = false
  loadQuotes()
  loadStats()
}

async function toggleFav(q) {
  const { data } = await api.post(`/quotes/${q.id}/favourite/`)
  q.is_favourite = data.status === 'added'
  loadStats()
}

function toggleComments(q) {
  openComments.value = openComments.value === q.id ? null : q.id
}

async function addComment(q) {
  const text = newComment[q.id]?.trim()
  if (!text) return
  const { data } = await api.post(`/quotes/${q.id}/comments/`, { text })
  q.comments.push(data)
  q.comments_count++
  newComment[q.id] = ''
}

async function deleteComment(q, commentId) {
  await api.delete(`/comments/${commentId}/delete/`)
  q.comments = q.comments.filter(c => c.id !== commentId)
  q.comments_count--
}

onMounted(() => {
  loadQuotes()
  loadStats()
})
</script>

<style scoped>
.page-header {
  display: flex; justify-content: space-between; align-items: flex-start;
  margin-bottom: 1.5rem; flex-wrap: wrap; gap: 1rem;
}
.page-title { font-size: 2.2rem; color: var(--primary); }
.page-sub   { color: var(--muted); font-size: 0.9rem; margin-top: 4px; }
.header-actions { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }

.stats-row {
  display: grid; grid-template-columns: repeat(4, 1fr);
  gap: 1rem; margin-bottom: 1.5rem;
}
.stat-card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 1.2rem 1.5rem;
  text-align: center;
}
.stat-num { font-size: 2rem; font-weight: 700; color: var(--primary); font-family: var(--font-head); }
.stat-lbl { font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }

.filters {
  display: flex; gap: 1rem; flex-wrap: wrap;
  align-items: flex-end; margin-bottom: 1.5rem;
}
.filter-group { display: flex; flex-direction: column; gap: 6px; flex: 1; min-width: 180px; }
.filter-group label { font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }
.filter-actions { display: flex; gap: 0.5rem; align-items: flex-end; padding-bottom: 0; }

.loading-state, .empty-state {
  text-align: center; padding: 3rem; color: var(--muted);
}

.table-wrap { padding: 0; overflow: hidden; }
table { width: 100%; border-collapse: collapse; }
thead { background: var(--surface); }
thead th {
  padding: 12px 16px; text-align: left;
  font-size: 0.72rem; color: var(--muted);
  text-transform: uppercase; letter-spacing: .06em;
  border-bottom: 1px solid var(--border);
}
.quote-row { border-bottom: 1px solid var(--border); transition: background .15s; }
.quote-row:hover { background: rgba(201,168,76,0.04); }
.quote-row td { padding: 14px 16px; vertical-align: top; }
.num-cell   { color: var(--muted); font-size: 0.8rem; width: 40px; }
.text-cell  { max-width: 400px; }
.author-cell { font-weight: 600; white-space: nowrap; color: var(--primary); }
.tags-cell  { max-width: 200px; }
.actions-cell { width: 60px; text-align: center; }

.quote-text { font-style: italic; color: var(--text); line-height: 1.6; margin-bottom: 8px; }

.tag-badge { margin: 2px; cursor: default; }

.fav-btn {
  background: none; border: none; font-size: 1.3rem;
  color: var(--muted); cursor: pointer; transition: color .2s, transform .2s;
}
.fav-btn:hover, .fav-btn.active { color: var(--danger); transform: scale(1.2); }

.comments-toggle {
  background: none; border: none; color: var(--muted);
  font-size: 0.8rem; cursor: pointer; padding: 0;
  transition: color .2s;
}
.comments-toggle:hover { color: var(--primary); }

.comments-section {
  margin-top: 10px; padding: 10px;
  background: var(--surface); border-radius: 8px;
  border: 1px solid var(--border);
}
.comment {
  display: flex; align-items: flex-start; gap: 8px;
  padding: 6px 0; border-bottom: 1px solid var(--border);
}
.comment:last-child { border-bottom: none; }
.comment-avatar { font-size: 1.1rem; }
.comment-body   { flex: 1; }
.comment-user   { font-weight: 600; font-size: 0.8rem; color: var(--primary); margin-right: 8px; }
.comment-text   { font-size: 0.85rem; color: var(--text); }
.comment-form   { display: flex; gap: 8px; margin-top: 10px; }
.comment-form input { flex: 1; }
.muted-hint     { color: var(--muted); font-size: 0.8rem; margin-top: 8px; }

@media (max-width: 768px) {
  .stats-row { grid-template-columns: repeat(2, 1fr); }
  .filters { flex-direction: column; }
}
</style>