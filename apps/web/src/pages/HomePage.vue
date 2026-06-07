<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { checkHealth, logger } from '@nordreview/shared'
import NrLogo from '../components/NrLogo.vue'

const route = useRoute()

const health = ref<'loading' | 'ok' | 'error'>('loading')
const healthDetail = ref('')
const yadiskConnected = ref(false)
const yadiskConfigured = ref(false)
const yadiskBusy = ref(false)
const yadiskMessage = ref('')

async function loadYadiskStatus() {
  try {
    const r = await fetch('/api/yadisk/oauth/status', { credentials: 'include' })
    if (!r.ok) return
    const data = (await r.json()) as { connected?: boolean; configured?: boolean }
    yadiskConnected.value = Boolean(data.connected)
    yadiskConfigured.value = Boolean(data.configured)
  } catch {
    /* API offline */
  }
}

async function connectYadisk() {
  yadiskBusy.value = true
  yadiskMessage.value = ''
  try {
    const r = await fetch('/api/yadisk/oauth/url', { credentials: 'include' })
    if (!r.ok) {
      const text = await r.text()
      yadiskMessage.value = text.includes('YANDEX_CLIENT_SECRET')
        ? 'Добавьте YANDEX_CLIENT_SECRET в .env и перезапустите API'
        : 'Не удалось получить ссылку авторизации'
      return
    }
    const data = (await r.json()) as { authorize_url?: string }
    if (data.authorize_url) {
      window.location.href = data.authorize_url
      return
    }
    yadiskMessage.value = 'Нет ссылки авторизации'
  } catch {
    yadiskMessage.value = 'API недоступен'
  } finally {
    yadiskBusy.value = false
  }
}

async function logoutYadisk() {
  yadiskBusy.value = true
  try {
    await fetch('/api/yadisk/oauth/logout', { method: 'POST', credentials: 'include' })
    yadiskConnected.value = false
    yadiskMessage.value = 'Отключено'
  } finally {
    yadiskBusy.value = false
  }
}

onMounted(async () => {
  logger.info('HomePage', 'Mount')
  if (route.query.yadisk_oauth === '1') {
    yadiskMessage.value = 'Яндекс.Диск подключён'
  }
  if (typeof route.query.yadisk_err === 'string') {
    yadiskMessage.value = `Ошибка OAuth: ${route.query.yadisk_err}`
  }

  try {
    const res = await checkHealth()
    health.value = res.status === 'ok' ? 'ok' : 'error'
    healthDetail.value = JSON.stringify(res)
    logger.info('HomePage', `Health: ${res.status}`)
  } catch {
    health.value = 'error'
    healthDetail.value = 'API недоступен. Запустите docker-compose или apps/api.'
    logger.error('HomePage', 'API health check failed')
  }

  await loadYadiskStatus()
})
</script>

<template>
  <main class="home">
    <NrLogo large />
    <h1>NordReview</h1>
    <p class="home__subtitle">NordFox · полевой просмотр чертежей</p>
    <p class="home__hello">Hello NordReview</p>

    <div class="home__status" :class="`home__status--${health}`">
      API health:
      <strong>{{ health === 'loading' ? '…' : health === 'ok' ? 'OK' : 'Ошибка' }}</strong>
      <span v-if="healthDetail" class="home__detail">{{ healthDetail }}</span>
    </div>

    <section class="home__yadisk">
      <h2 class="home__yadisk-title">Яндекс.Диск (админ)</h2>
      <p v-if="!yadiskConfigured" class="home__yadisk-hint">
        Укажите <code>YANDEX_CLIENT_SECRET</code> в <code>.env</code> в корне проекта.
      </p>
      <p v-else class="home__yadisk-hint">
        Статус:
        <strong>{{ yadiskConnected ? 'подключён' : 'не подключён' }}</strong>
      </p>
      <div class="home__yadisk-actions">
        <button
          v-if="!yadiskConnected"
          type="button"
          class="home__btn"
          :disabled="yadiskBusy || !yadiskConfigured"
          @click="connectYadisk"
        >
          Подключить Диск
        </button>
        <button
          v-else
          type="button"
          class="home__btn home__btn--muted"
          :disabled="yadiskBusy"
          @click="logoutYadisk"
        >
          Отключить
        </button>
      </div>
      <p v-if="yadiskMessage" class="home__yadisk-msg">{{ yadiskMessage }}</p>
    </section>

    <RouterLink class="home__cta" to="/p/demo">Демо для начальника → /p/demo</RouterLink>
    <RouterLink class="home__cta home__cta--secondary" to="/admin/qr">QR-коды и импорт с Диска →</RouterLink>
    <RouterLink class="home__cta home__cta--secondary" to="/log">Лог выполнения →</RouterLink>
  </main>
</template>

<style scoped>
.home {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 100dvh;
  padding: 24px;
  text-align: center;
  gap: 12px;
}

h1 {
  margin: 0;
  font-size: 1.75rem;
  font-weight: 700;
}

.home__subtitle {
  margin: 0;
  color: var(--nr-text-muted);
}

.home__hello {
  margin: 8px 0;
  font-size: 1.125rem;
  color: var(--nr-accent);
}

.home__status {
  margin-top: 16px;
  padding: 12px 16px;
  border-radius: var(--nr-radius);
  background: var(--nr-bg-surface);
  font-size: 0.875rem;
  max-width: 360px;
}

.home__status--ok strong {
  color: var(--nr-success);
}

.home__status--error strong {
  color: var(--nr-error);
}

.home__detail {
  display: block;
  margin-top: 6px;
  color: var(--nr-text-muted);
  font-size: 0.75rem;
  word-break: break-all;
}

.home__yadisk {
  margin-top: 8px;
  padding: 16px;
  border-radius: var(--nr-radius);
  background: var(--nr-bg-surface);
  max-width: 360px;
  width: 100%;
}

.home__yadisk-title {
  margin: 0 0 8px;
  font-size: 1rem;
  font-weight: 600;
}

.home__yadisk-hint {
  margin: 0 0 12px;
  font-size: 0.8125rem;
  color: var(--nr-text-muted);
  line-height: 1.4;
}

.home__yadisk-hint code {
  font-size: 0.75rem;
}

.home__yadisk-actions {
  display: flex;
  justify-content: center;
  gap: 8px;
}

.home__btn {
  min-height: var(--nr-touch-min);
  padding: 0 16px;
  border: none;
  border-radius: var(--nr-radius);
  background: var(--nr-accent);
  color: #fff;
  font-weight: 600;
  cursor: pointer;
}

.home__btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.home__btn--muted {
  background: rgba(255, 255, 255, 0.12);
  color: var(--nr-text-primary);
}

.home__yadisk-msg {
  margin: 10px 0 0;
  font-size: 0.8125rem;
  color: var(--nr-accent);
}

.home__cta {
  margin-top: 16px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--nr-touch-min);
  padding: 0 24px;
  border-radius: var(--nr-radius);
  background: var(--nr-accent);
  color: #fff;
  text-decoration: none;
  font-weight: 600;
}

.home__cta:hover {
  background: var(--nr-accent-hover);
}

.home__cta--secondary {
  background: rgba(255, 255, 255, 0.12);
  color: var(--nr-text-primary);
}

.home__cta--secondary:hover {
  background: rgba(255, 255, 255, 0.18);
}
</style>
