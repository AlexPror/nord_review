<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { onBeforeRouteLeave, useRoute } from 'vue-router'
import { PdfViewerMobile } from '@nordreview/pdf-viewer'
import { useDrawOverlayStore } from '@nordreview/draw-overlay'
import { pdfUrlForToken, fetchNav, NordReviewApiError, logger } from '@nordreview/shared'
import { createScreenshotItem } from '@nordreview/screenshot'
import { buildScreenshotReportPdf, downloadReportPdf, shareReportPdf } from '@nordreview/report'
import { useScreenshotBasketStore } from '../stores/screenshotBasket'
import ErrorPanel from '../components/ErrorPanel.vue'

const route = useRoute()
const token = computed(() => String(route.params.token ?? ''))
const pdfUrl = computed(() => pdfUrlForToken(token.value))
const workerUrl = `${import.meta.env.BASE_URL}pdf.worker.min.mjs`

onMounted(() => {
  logger.info('DocumentSession', `Open doc token=${token.value} pdf=${pdfUrl.value}`)
})

const viewerRef = ref<InstanceType<typeof PdfViewerMobile> | null>(null)
const basket = useScreenshotBasketStore()
const drawStore = useDrawOverlayStore()
const metaLabel = ref('')
const metaProject = ref('')
const metaModule = ref('')
const pageError = ref<{ message: string; requestId?: string } | null>(null)
const exporting = ref(false)
const shareStatus = ref('')
const leaveToast = ref('')

onBeforeRouteLeave((_to, _from, next) => {
  if (drawStore.hasMarkup) {
    leaveToast.value = 'Разметка не сохраняется'
  }
  next()
})

onUnmounted(() => {
  drawStore.reset()
})

async function loadMeta() {
  try {
    const meta = await fetchNav(token.value)
    metaLabel.value = meta.label
    metaProject.value = meta.project
    metaModule.value = meta.module
  } catch {
    /* optional for doc view */
  }
}

void loadMeta()

function onViewerError(message: string) {
  logger.error('DocumentSession', `Viewer: ${message}`)
  pageError.value = { message }
}

async function takeScreenshot() {
  const viewer = viewerRef.value
  if (!viewer) return
  const dataUrl = await viewer.captureCurrentPage()
  if (!dataUrl) {
    pageError.value = { message: 'Не удалось сделать скриншот страницы.' }
    return
  }
  const page = typeof viewer.currentPage === 'number' ? viewer.currentPage : 1
  basket.add(
    createScreenshotItem(dataUrl, token.value, page, metaProject.value || undefined),
  )
  shareStatus.value = 'Скриншот добавлен в корзину'
  setTimeout(() => {
    if (shareStatus.value === 'Скриншот добавлен в корзину') shareStatus.value = ''
  }, 2000)
}

async function exportReport() {
  if (basket.items.length === 0) {
    pageError.value = { message: 'Корзина пуста. Сначала сделайте скриншот.' }
    return
  }
  exporting.value = true
  shareStatus.value = ''
  try {
    const blob = await buildScreenshotReportPdf(basket.items, {
      project: metaProject.value,
      module: metaModule.value,
      label: metaLabel.value,
    })
    const filename = `nordreview-report-${token.value}-${Date.now()}.pdf`
    const shared = await shareReportPdf(blob, filename)
    if (!shared) {
      await downloadReportPdf(blob, filename)
      shareStatus.value = 'PDF сохранён (Web Share недоступен)'
    } else {
      shareStatus.value = 'Отчёт отправлен через Share'
    }
  } catch (e) {
    if (e instanceof NordReviewApiError) {
      pageError.value = { message: e.message, requestId: e.requestId }
    } else {
      pageError.value = { message: 'Ошибка экспорта отчёта.' }
    }
  } finally {
    exporting.value = false
  }
}
</script>

<template>
  <div class="doc-session">
    <header class="doc-session__header">
      <RouterLink :to="`/p/${token}`" class="doc-session__back">←</RouterLink>
      <span class="doc-session__title">{{ metaLabel || 'Чертёж' }}</span>
      <button type="button" class="doc-session__hdr-btn" title="Скриншот" @click="takeScreenshot">📷</button>
      <button
        type="button"
        class="doc-session__hdr-btn"
        title="Отчёт PDF"
        :disabled="exporting || basket.count === 0"
        @click="exportReport"
      >
        {{ exporting ? '…' : '📄' }}
      </button>
      <span v-if="basket.count" class="doc-session__badge">{{ basket.count }}</span>
    </header>

    <ErrorPanel
      v-if="pageError"
      :message="pageError.message"
      :request-id="pageError.requestId"
      class="doc-session__error"
    />

    <p v-if="shareStatus || leaveToast" class="doc-session__toast">{{ shareStatus || leaveToast }}</p>

    <PdfViewerMobile
      ref="viewerRef"
      class="doc-session__viewer"
      :pdf-url="pdfUrl"
      :worker-url="workerUrl"
      enable-draw
      @error="onViewerError"
    />
  </div>
</template>

<style scoped>
.doc-session {
  display: flex;
  flex-direction: column;
  height: 100dvh;
  min-height: 0;
}

.doc-session__header {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 8px;
  background: var(--nr-bg-surface);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  min-height: 40px;
  flex-shrink: 0;
}

.doc-session__hdr-btn {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  border: none;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.08);
  font-size: 1rem;
  cursor: pointer;
}

.doc-session__hdr-btn:disabled {
  opacity: 0.4;
}

.doc-session__back {
  color: var(--nr-text-muted);
  text-decoration: none;
  font-size: 0.875rem;
  padding: 8px;
}

.doc-session__title {
  flex: 1;
  font-weight: 600;
  font-size: 0.9375rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.doc-session__badge {
  background: var(--nr-screenshot-badge);
  color: #fff;
  font-size: 0.75rem;
  font-weight: 700;
  min-width: 1.5rem;
  height: 1.5rem;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 6px;
}

.doc-session__viewer {
  flex: 1;
  min-height: 0;
}

.doc-session__error {
  margin: 8px 12px 0;
}

.doc-session__toast {
  margin: 2px 8px;
  font-size: 0.75rem;
  color: var(--nr-success);
  text-align: center;
  flex-shrink: 0;
}
</style>

