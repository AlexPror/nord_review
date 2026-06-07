<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchNav, type NavMeta, NordReviewApiError, logger } from '@nordreview/shared'
import NrLogo from '../components/NrLogo.vue'
import ErrorPanel from '../components/ErrorPanel.vue'

const route = useRoute()
const router = useRouter()
const token = computed(() => String(route.params.token ?? ''))

const loading = ref(true)
const meta = ref<NavMeta | null>(null)
const error = ref<{ message: string; requestId?: string; code?: string } | null>(null)

function formatDate(iso?: string) {
  if (!iso) return '—'
  try {
    return new Date(iso).toLocaleDateString('ru-RU')
  } catch {
    return iso
  }
}

onMounted(async () => {
  logger.info('FieldLanding', `Load token=${token.value}`)
  loading.value = true
  error.value = null
  try {
    meta.value = await fetchNav(token.value)
    logger.info('FieldLanding', `OK: ${meta.value.label}`)
  } catch (e) {
    if (e instanceof NordReviewApiError) {
      error.value = { message: e.message, requestId: e.requestId, code: e.code }
      logger.warn('FieldLanding', `API error ${e.code} requestId=${e.requestId}`)
    } else {
      error.value = { message: 'Нет сети. Проверьте подключение и попробуйте снова.' }
      logger.error('FieldLanding', 'Network error', e)
    }
  } finally {
    loading.value = false
  }
})

function openDrawing() {
  const url = meta.value?.openUrl ?? `/doc/${token.value}`
  logger.info('FieldLanding', `Open drawing → ${url}`)
  router.push(url)
}
</script>

<template>
  <main class="landing">
    <header class="landing__header">
      <NrLogo />
      <div>
        <div class="landing__brand">NordReview</div>
        <div class="landing__fox">NordFox</div>
      </div>
    </header>

    <ErrorPanel v-if="error" :message="error.message" :request-id="error.requestId" :code="error.code" />

    <section v-else-if="loading" class="landing__card">Загрузка…</section>

    <section v-else-if="meta" class="landing__card">
      <p class="landing__project">{{ meta.project }}</p>
      <h1 class="landing__title">{{ meta.label }}</h1>
      <dl class="landing__meta">
        <div v-if="meta.module">
          <dt>Модуль</dt>
          <dd>{{ meta.module }}</dd>
        </div>
        <div v-if="meta.profileSlot">
          <dt>Профиль</dt>
          <dd>{{ meta.profileSlot }}</dd>
        </div>
        <div>
          <dt>Ревизия</dt>
          <dd>v{{ meta.documentVersion }} · {{ formatDate(meta.documentDate) }}</dd>
        </div>
        <div v-if="meta.pdfSizeMb">
          <dt>Размер PDF</dt>
          <dd>{{ meta.pdfSizeMb }} МБ</dd>
        </div>
      </dl>

      <button type="button" class="landing__cta" @click="openDrawing">Открыть чертёж</button>
      <p class="landing__hint">Разметка не сохраняется. Используйте скриншот для фиксации.</p>
    </section>

    <footer class="landing__footer">
      NordReview · NordFox
      <span v-if="meta?.supportPhone"> · {{ meta.supportPhone }}</span>
    </footer>
  </main>
</template>

<style scoped>
.landing {
  min-height: 100dvh;
  display: flex;
  flex-direction: column;
  padding: 16px;
  padding-bottom: calc(16px + env(safe-area-inset-bottom));
}

.landing__header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}

.landing__brand {
  font-weight: 600;
  font-size: 1.125rem;
}

.landing__fox {
  color: var(--nr-text-muted);
  font-size: 0.875rem;
}

.landing__card {
  flex: 1;
  background: var(--nr-bg-surface);
  border-radius: var(--nr-radius);
  padding: 20px;
}

.landing__project {
  margin: 0 0 4px;
  color: var(--nr-text-muted);
  font-size: 0.875rem;
}

.landing__title {
  margin: 0 0 20px;
  font-size: 1.375rem;
  line-height: 1.3;
}

.landing__meta {
  display: grid;
  gap: 12px;
  margin: 0 0 24px;
}

.landing__meta dt {
  font-size: 0.75rem;
  color: var(--nr-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.landing__meta dd {
  margin: 2px 0 0;
  font-weight: 600;
}

.landing__cta {
  width: 100%;
  min-height: var(--nr-touch-min);
  border: none;
  border-radius: var(--nr-radius);
  background: var(--nr-accent);
  color: #fff;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
}

.landing__cta:active {
  background: var(--nr-accent-hover);
}

.landing__hint {
  margin: 12px 0 0;
  font-size: 0.8125rem;
  color: var(--nr-text-muted);
  text-align: center;
}

.landing__footer {
  margin-top: 24px;
  text-align: center;
  font-size: 0.75rem;
  color: var(--nr-text-muted);
}
</style>
