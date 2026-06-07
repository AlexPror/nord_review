<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { logger } from '@nordreview/shared'
import NrLogo from '../components/NrLogo.vue'
import ErrorPanel from '../components/ErrorPanel.vue'

interface TokenItem {
  token: string
  label: string
  projectName: string
  moduleLabel: string
  profileSlot?: string
  landingUrl: string
  qrImageUrl: string
}

const loading = ref(true)
const importing = ref(false)
const downloadingCatalog = ref(false)
const error = ref<string | null>(null)
const publicWebUrl = ref('')
const items = ref<TokenItem[]>([])
const importResult = ref<string | null>(null)

const mokapItems = computed(() => items.value.filter((t) => t.token !== 'demo'))
const demoItem = computed(() => items.value.find((t) => t.token === 'demo'))
const canDownloadCatalog = computed(() => mokapItems.value.length > 0)
const qrPointsToLocalhost = computed(() =>
  /localhost|127\.0\.0\.1/i.test(publicWebUrl.value),
)

async function loadTokens() {
  loading.value = true
  error.value = null
  logger.info('AdminQr', 'Load tokens')
  try {
    const r = await fetch('/api/admin/tokens')
    if (!r.ok) throw new Error(await r.text())
    const data = (await r.json()) as { publicWebUrl?: string; items?: TokenItem[] }
    publicWebUrl.value = data.publicWebUrl ?? ''
    items.value = data.items ?? []
    logger.info('AdminQr', `Tokens loaded: ${items.value.length}`)
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Не удалось загрузить токены'
    logger.error('AdminQr', 'Load tokens failed', e)
  } finally {
    loading.value = false
  }
}

async function importFromDisk(replace = false) {
  importing.value = true
  importResult.value = null
  error.value = null
  logger.info('AdminQr', `Import from disk replace=${replace}`)
  try {
    const r = await fetch('/api/admin/disk/import', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        public_url: 'https://disk.yandex.ru/d/USQWzoE6sP0i4A',
        project_path: 'МОКАП - 04.06.26',
        project_code: 'MOKAP-040626',
        project_name: 'МОКАП - 04.06.26',
        replace_existing: replace,
      }),
    })
    if (!r.ok) {
      const body = await r.json().catch(() => null)
      throw new Error(body?.error?.message ?? `Import failed (${r.status})`)
    }
    const data = (await r.json()) as { created?: number; total_pdfs?: number; modules?: number }
    importResult.value = `Импорт: ${data.created ?? 0} новых, всего PDF: ${data.total_pdfs ?? 0}, модулей: ${data.modules ?? 0}`
    logger.info('AdminQr', importResult.value)
    await loadTokens()
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Ошибка импорта'
    logger.error('AdminQr', 'Import failed', e)
  } finally {
    importing.value = false
  }
}

function qrSrc(item: TokenItem) {
  return item.qrImageUrl.startsWith('http') ? item.qrImageUrl : item.qrImageUrl
}

function catalogFilenameFromResponse(res: Response): string {
  const cd = res.headers.get('Content-Disposition') ?? ''
  const m = /filename="([^"]+)"/i.exec(cd)
  return m?.[1] ?? `NordReview-QR-${new Date().toISOString().slice(0, 10)}.pdf`
}

async function downloadCatalog() {
  downloadingCatalog.value = true
  error.value = null
  logger.info('AdminQr', 'Download QR catalog PDF')
  try {
    const r = await fetch('/api/admin/qr/catalog.pdf')
    if (!r.ok) {
      const body = await r.json().catch(() => null)
      throw new Error(body?.error?.message ?? `Не удалось сформировать PDF (${r.status})`)
    }
    const blob = await r.blob()
    const filename = catalogFilenameFromResponse(r)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    a.click()
    URL.revokeObjectURL(url)
    logger.info('AdminQr', `Catalog downloaded: ${filename}`)
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Ошибка формирования PDF'
    logger.error('AdminQr', 'Catalog download failed', e)
  } finally {
    downloadingCatalog.value = false
  }
}

onMounted(loadTokens)
</script>

<template>
  <main class="admin">
    <header class="admin__header">
      <NrLogo />
      <div>
        <h1>QR-коды</h1>
        <p class="admin__sub">МОКАП · NordReview admin</p>
      </div>
    </header>

    <ErrorPanel v-if="error" :message="error" />

    <section class="admin__card" :class="{ 'admin__card--warn': qrPointsToLocalhost }">
      <h2>Тест с телефона</h2>
      <p v-if="qrPointsToLocalhost" class="admin__warn">
        QR ведут на localhost — телефон не подключится. Задайте IP ПК в
        <code>NORDREVIEW_PUBLIC_WEB_URL</code> и перезапустите API.
      </p>
      <p class="admin__hint">
        Телефон и ПК — одна Wi‑Fi. QR должны вести на IP ПК, порт <strong>5173</strong>.
        Сейчас: <strong>{{ publicWebUrl || '…' }}</strong>
      </p>
      <p class="admin__hint">
        На телефоне вручную: тот же URL, что в QR. API идёт через proxy <code>/api</code>.
      </p>
    </section>

    <section class="admin__card">
      <h2>Импорт с Яндекс.Диска</h2>
      <p class="admin__hint">
        Папка <code>МОКАП - 04.06.26</code> — 4 модуля × 4 PDF. Имена читаются автоматически.
      </p>
      <div class="admin__actions">
        <button type="button" class="admin__btn" :disabled="importing" @click="importFromDisk(false)">
          {{ importing ? 'Импорт…' : 'Сканировать и импортировать' }}
        </button>
        <button
          type="button"
          class="admin__btn admin__btn--muted"
          :disabled="importing"
          @click="importFromDisk(true)"
        >
          Пересоздать все QR
        </button>
      </div>
      <p v-if="importResult" class="admin__ok">{{ importResult }}</p>
    </section>

    <section v-if="canDownloadCatalog" class="admin__card">
      <h2>Лист для цеха</h2>
      <p class="admin__hint">
        PDF: модули «по полкам», в каждой строке до 4 профилей (P1–P4) с QR, подписью и именем файла на
        Диске. Распечатайте A4 или отправьте начальнику / мастеру.
      </p>
      <div class="admin__actions">
        <button
          type="button"
          class="admin__btn"
          :disabled="downloadingCatalog"
          @click="downloadCatalog"
        >
          {{ downloadingCatalog ? 'Формируем PDF…' : 'Скачать лист QR (PDF)' }}
        </button>
      </div>
    </section>

    <p v-if="loading" class="admin__loading">Загрузка…</p>

    <section v-if="demoItem" class="admin__card">
      <h2>Демо</h2>
      <div class="admin__row">
        <img :src="qrSrc(demoItem)" width="120" height="120" alt="QR demo" />
        <div>
          <p class="admin__label">{{ demoItem.label }}</p>
          <a :href="demoItem.landingUrl" target="_blank" rel="noopener">{{ demoItem.landingUrl }}</a>
        </div>
      </div>
    </section>

    <section v-if="mokapItems.length" class="admin__card">
      <h2>МОКАП ({{ mokapItems.length }} QR)</h2>
      <ul class="admin__list">
        <li v-for="item in mokapItems" :key="item.token" class="admin__row">
          <img :src="qrSrc(item)" width="120" height="120" :alt="`QR ${item.token}`" />
          <div>
            <p class="admin__module">{{ item.moduleLabel }} · {{ item.profileSlot }}</p>
            <p class="admin__label">{{ item.label }}</p>
            <a :href="item.landingUrl" target="_blank" rel="noopener">{{ item.landingUrl }}</a>
            <p class="admin__token">token: {{ item.token }}</p>
          </div>
        </li>
      </ul>
    </section>

    <RouterLink to="/" class="admin__back">← На главную</RouterLink>
  </main>
</template>

<style scoped>
.admin {
  max-width: 720px;
  margin: 0 auto;
  padding: 20px 16px 48px;
}

.admin__header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.admin__header h1 {
  margin: 0;
  font-size: 1.35rem;
}

.admin__sub {
  margin: 4px 0 0;
  color: var(--nr-text-muted);
  font-size: 0.875rem;
}

.admin__card {
  background: var(--nr-bg-surface);
  border-radius: var(--nr-radius);
  padding: 16px;
  margin-bottom: 16px;
}

.admin__card h2 {
  margin: 0 0 10px;
  font-size: 1rem;
}

.admin__card--warn {
  border: 1px solid rgba(255, 180, 80, 0.45);
}

.admin__warn {
  margin: 0 0 10px;
  padding: 8px 10px;
  border-radius: var(--nr-radius);
  background: rgba(255, 180, 80, 0.12);
  color: #ffc966;
  font-size: 0.8125rem;
  line-height: 1.4;
}

.admin__hint {
  margin: 0 0 10px;
  font-size: 0.8125rem;
  color: var(--nr-text-muted);
  line-height: 1.45;
}

.admin__hint code {
  font-size: 0.75rem;
}

.admin__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.admin__btn {
  min-height: var(--nr-touch-min);
  padding: 0 14px;
  border: none;
  border-radius: var(--nr-radius);
  background: var(--nr-accent);
  color: #fff;
  font-weight: 600;
  cursor: pointer;
}

.admin__btn:disabled {
  opacity: 0.5;
}

.admin__btn--muted {
  background: rgba(255, 255, 255, 0.12);
  color: var(--nr-text-primary);
}

.admin__ok {
  margin: 10px 0 0;
  color: var(--nr-success);
  font-size: 0.875rem;
}

.admin__loading {
  text-align: center;
  color: var(--nr-text-muted);
}

.admin__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.admin__row {
  display: flex;
  gap: 14px;
  align-items: flex-start;
}

.admin__row img {
  flex-shrink: 0;
  background: #fff;
  border-radius: 8px;
  padding: 4px;
}

.admin__module {
  margin: 0;
  font-size: 0.75rem;
  color: var(--nr-accent);
  font-weight: 600;
}

.admin__label {
  margin: 4px 0;
  font-weight: 600;
  font-size: 0.875rem;
  word-break: break-word;
}

.admin__row a {
  font-size: 0.75rem;
  color: var(--nr-text-muted);
  word-break: break-all;
}

.admin__token {
  margin: 4px 0 0;
  font-size: 0.6875rem;
  color: var(--nr-text-muted);
  font-family: monospace;
}

.admin__back {
  display: inline-block;
  margin-top: 8px;
  color: var(--nr-accent);
}
</style>
