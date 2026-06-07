<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import {
  DrawOverlayLayer,
  DrawToolbarMobile,
  compositePageWithOverlay,
  useDrawOverlayStore,
  viewportWidthMm,
} from '@nordreview/draw-overlay'
import { configurePdfWorker, usePdfDocument } from './usePdfDocument'

const MAX_RELATIVE_ZOOM = 64
const MIN_RELATIVE_ZOOM = 0.25
const MAX_CANVAS_EDGE = 8192

const props = withDefaults(
  defineProps<{
    pdfUrl: string
    workerUrl: string
    enableDraw?: boolean
  }>(),
  { enableDraw: false },
)

const emit = defineEmits<{
  ready: []
  error: [message: string]
}>()

const canvasRef = ref<HTMLCanvasElement | null>(null)
const viewportRef = ref<HTMLDivElement | null>(null)
const canvasWidth = ref(0)
const canvasHeight = ref(0)
const pageWidthMm = ref(0)
const basePageSize = ref({ w: 0, h: 0 })
const lastRenderScale = ref(0)
/** 1 = вписать по ширине; 64 = 6400% */
const relativeZoom = ref(1)
const fitBaseScale = ref(1)
const toolsExpanded = ref(false)
const showThumbs = ref(false)
const thumbs = ref<Array<{ page: number; dataUrl: string }>>([])

const panPointer = ref<{ x: number; y: number; sl: number; st: number } | null>(null)
const panTouch = ref<{ x: number; y: number; sl: number; st: number } | null>(null)
const pinchStart = ref<{ dist: number; relZoom: number } | null>(null)

const drawStore = useDrawOverlayStore()
const drawModeActive = computed(() => props.enableDraw && !!drawStore.activeTool)

const pdfUrlRef = computed(() => props.pdfUrl)
const pdf = usePdfDocument(pdfUrlRef)

const zoomLabel = computed(() => `${Math.round(relativeZoom.value * 100)}%`)

const pageLabel = computed(
  () => `${pdf.currentPage.value} / ${Math.max(pdf.totalPages.value, 1)}`,
)

const desiredScale = computed(() => fitBaseScale.value * relativeZoom.value)

const maxRenderScale = computed(() => {
  const { w, h } = basePageSize.value
  if (w <= 0 || h <= 0) return Infinity
  return Math.min(MAX_CANVAS_EDGE / w, MAX_CANVAS_EDGE / h)
})

/** Доп. масштаб поверх canvas, когда упираемся в MAX_CANVAS_EDGE */
const cssExtraScale = computed(() => {
  const cap = maxRenderScale.value
  const rs = Math.min(desiredScale.value, cap)
  return rs > 0 ? desiredScale.value / rs : 1
})

const displayWidth = computed(() => Math.ceil(canvasWidth.value * cssExtraScale.value))
const displayHeight = computed(() => Math.ceil(canvasHeight.value * cssExtraScale.value))

function resolveRenderScale(baseW: number, baseH: number): number {
  const maxByW = MAX_CANVAS_EDGE / Math.max(1, baseW)
  const maxByH = MAX_CANVAS_EDGE / Math.max(1, baseH)
  return Math.min(desiredScale.value, maxByW, maxByH)
}

async function paintPage(force = false) {
  const canvas = canvasRef.value
  const doc = pdf.pdfDoc.value
  if (!canvas || !doc) return
  const page = await doc.getPage(pdf.currentPage.value)
  const baseVp = page.getViewport({ scale: 1 })
  basePageSize.value = { w: baseVp.width, h: baseVp.height }
  pageWidthMm.value = viewportWidthMm(baseVp.width)

  const scale = resolveRenderScale(baseVp.width, baseVp.height)
  if (!force && Math.abs(scale - lastRenderScale.value) < 0.0005) return

  await pdf.renderPageToCanvas(pdf.currentPage.value, canvas, scale)
  lastRenderScale.value = scale
  canvasWidth.value = canvas.width
  canvasHeight.value = canvas.height
}

async function loadThumbnails() {
  if (!pdf.pdfDoc.value || thumbs.value.length > 0) return
  const list: Array<{ page: number; dataUrl: string }> = []
  for (let p = 1; p <= pdf.totalPages.value; p += 1) {
    const dataUrl = await pdf.renderThumbnail(p)
    list.push({ page: p, dataUrl })
  }
  thumbs.value = list
}

watch(showThumbs, (open) => {
  if (open) void loadThumbnails()
})

watch(
  () => props.pdfUrl,
  async (url) => {
    if (!url) return
    thumbs.value = []
    configurePdfWorker(props.workerUrl)
    await pdf.load()
    if (pdf.error.value) {
      emit('error', pdf.error.value)
      return
    }
    emit('ready')
    await applyFitWidth()
    await paintPage(true)
  },
  { immediate: true },
)

watch([() => pdf.currentPage.value, fitBaseScale], () => {
  void paintPage(true)
})

watch(relativeZoom, () => {
  void paintPage()
})

function setPage(page: number) {
  pdf.currentPage.value = Math.min(Math.max(1, page), pdf.totalPages.value || 1)
  showThumbs.value = false
}

function zoomIn() {
  relativeZoom.value = Math.min(relativeZoom.value * 1.25, MAX_RELATIVE_ZOOM)
}

function zoomOut() {
  relativeZoom.value = Math.max(relativeZoom.value / 1.25, MIN_RELATIVE_ZOOM)
}

async function applyFitWidth() {
  const vp = viewportRef.value
  const doc = pdf.pdfDoc.value
  if (!vp || !doc) return
  const page = await doc.getPage(pdf.currentPage.value)
  const base = page.getViewport({ scale: 1 })
  fitBaseScale.value = Math.max(0.01, (vp.clientWidth - 16) / base.width)
  relativeZoom.value = 1
}

function resetZoom() {
  void applyFitWidth()
}

function touchDistance(touches: TouchList): number {
  if (touches.length < 2) return 0
  const dx = touches[0].clientX - touches[1].clientX
  const dy = touches[0].clientY - touches[1].clientY
  return Math.hypot(dx, dy)
}

function scrollPan(dx: number, dy: number, startSl: number, startSt: number) {
  const vp = viewportRef.value
  if (!vp) return
  vp.scrollLeft = startSl - dx
  vp.scrollTop = startSt - dy
}

function onPointerDown(ev: PointerEvent) {
  if (drawModeActive.value) return
  const vp = viewportRef.value
  if (!vp) return
  if (ev.pointerType === 'touch') return
  panPointer.value = { x: ev.clientX, y: ev.clientY, sl: vp.scrollLeft, st: vp.scrollTop }
  vp.setPointerCapture(ev.pointerId)
}

function onPointerMove(ev: PointerEvent) {
  if (drawModeActive.value || !panPointer.value) return
  const start = panPointer.value
  scrollPan(ev.clientX - start.x, ev.clientY - start.y, start.sl, start.st)
}

function onPointerUp(ev: PointerEvent) {
  panPointer.value = null
  viewportRef.value?.releasePointerCapture(ev.pointerId)
}

function onTouchStart(ev: TouchEvent) {
  if (drawModeActive.value) return
  const vp = viewportRef.value
  if (!vp) return
  if (ev.touches.length === 1) {
    panTouch.value = {
      x: ev.touches[0].clientX,
      y: ev.touches[0].clientY,
      sl: vp.scrollLeft,
      st: vp.scrollTop,
    }
  } else if (ev.touches.length === 2) {
    panTouch.value = null
    pinchStart.value = { dist: touchDistance(ev.touches), relZoom: relativeZoom.value }
  }
}

function onTouchMove(ev: TouchEvent) {
  if (drawModeActive.value) return
  if (ev.touches.length === 2 && pinchStart.value) {
    ev.preventDefault()
    const start = pinchStart.value
    const dist = touchDistance(ev.touches)
    if (start.dist <= 0) return
    const next = (start.relZoom * dist) / start.dist
    relativeZoom.value = Math.min(MAX_RELATIVE_ZOOM, Math.max(MIN_RELATIVE_ZOOM, next))
    return
  }
  const start = panTouch.value
  if (ev.touches.length === 1 && start && !pinchStart.value) {
    ev.preventDefault()
    scrollPan(
      ev.touches[0].clientX - start.x,
      ev.touches[0].clientY - start.y,
      start.sl,
      start.st,
    )
  }
}

function onTouchEnd(ev: TouchEvent) {
  if (ev.touches.length === 0) {
    panTouch.value = null
    pinchStart.value = null
  } else if (ev.touches.length === 1) {
    pinchStart.value = null
    const vp = viewportRef.value
    if (vp && !drawModeActive.value) {
      panTouch.value = {
        x: ev.touches[0].clientX,
        y: ev.touches[0].clientY,
        sl: vp.scrollLeft,
        st: vp.scrollTop,
      }
    }
  }
}

async function captureCurrentPage(): Promise<string> {
  const canvas = canvasRef.value
  if (!canvas) return ''
  if (props.enableDraw && drawStore.shapesForPage(pdf.currentPage.value).length > 0) {
    return compositePageWithOverlay(canvas, drawStore.shapes, pdf.currentPage.value, pageWidthMm.value)
  }
  return pdf.capturePageImage(pdf.currentPage.value, 2)
}

defineExpose({
  captureCurrentPage,
  currentPage: pdf.currentPage,
  totalPages: pdf.totalPages,
})

onMounted(() => {
  void applyFitWidth()
})

onUnmounted(() => pdf.destroy())
</script>

<template>
  <div class="nr-pdf-viewer">
    <div
      ref="viewportRef"
      class="nr-pdf-viewer__viewport"
      :class="{ 'nr-pdf-viewer__viewport--draw': drawModeActive }"
      @pointerdown="onPointerDown"
      @pointermove="onPointerMove"
      @pointerup="onPointerUp"
      @pointercancel="onPointerUp"
      @touchstart="onTouchStart"
      @touchmove="onTouchMove"
      @touchend="onTouchEnd"
      @touchcancel="onTouchEnd"
    >
      <div v-if="pdf.loading.value" class="nr-pdf-viewer__status">Загрузка чертежа…</div>
      <div v-else-if="pdf.error.value" class="nr-pdf-viewer__status nr-pdf-viewer__status--error">
        {{ pdf.error.value }}
      </div>
      <div
        v-show="!pdf.loading.value && !pdf.error.value"
        class="nr-pdf-viewer__page-wrap"
        :style="{ width: `${displayWidth}px`, height: `${displayHeight}px` }"
      >
        <div
          class="nr-pdf-viewer__page-inner"
          :style="{
            width: `${canvasWidth}px`,
            height: `${canvasHeight}px`,
            transform: `scale(${cssExtraScale})`,
          }"
        >
          <canvas ref="canvasRef" class="nr-pdf-viewer__canvas" />
          <DrawOverlayLayer
            v-if="enableDraw && canvasWidth > 0"
            :page="pdf.currentPage.value"
            :width="canvasWidth"
            :height="canvasHeight"
            :page-width-mm="pageWidthMm"
          />
        </div>
      </div>
    </div>

    <aside v-if="showThumbs" class="nr-pdf-viewer__thumbs">
      <button
        v-for="t in thumbs"
        :key="t.page"
        type="button"
        class="nr-pdf-viewer__thumb"
        :class="{ 'nr-pdf-viewer__thumb--active': t.page === pdf.currentPage.value }"
        @click="setPage(t.page)"
      >
        <img :src="t.dataUrl" :alt="`Стр. ${t.page}`" />
        <span>{{ t.page }}</span>
      </button>
    </aside>

    <footer class="nr-pdf-viewer__toolbar">
      <div class="nr-pdf-viewer__nav">
        <button type="button" class="nr-btn nr-btn--icon" aria-label="Уменьшить" @click="zoomOut">−</button>
        <button type="button" class="nr-btn nr-btn--zoom" @click="resetZoom">{{ zoomLabel }}</button>
        <button type="button" class="nr-btn nr-btn--icon" aria-label="Увеличить" @click="zoomIn">+</button>
        <span class="nr-pdf-viewer__sep" />
        <button
          type="button"
          class="nr-btn nr-btn--icon"
          :disabled="pdf.currentPage.value <= 1"
          aria-label="Пред. страница"
          @click="setPage(pdf.currentPage.value - 1)"
        >
          ‹
        </button>
        <span class="nr-pdf-viewer__page">{{ pageLabel }}</span>
        <button
          type="button"
          class="nr-btn nr-btn--icon"
          :disabled="pdf.currentPage.value >= pdf.totalPages.value"
          aria-label="След. страница"
          @click="setPage(pdf.currentPage.value + 1)"
        >
          ›
        </button>
        <button type="button" class="nr-btn nr-btn--mini" @click="showThumbs = !showThumbs">☷</button>
        <button
          v-if="enableDraw"
          type="button"
          class="nr-btn nr-btn--mini"
          :class="{ 'nr-btn--active': toolsExpanded }"
          @click="toolsExpanded = !toolsExpanded"
        >
          ✎
        </button>
        <slot name="actions" />
      </div>

      <div v-show="toolsExpanded && enableDraw" class="nr-pdf-viewer__tools-drawer">
        <DrawToolbarMobile :page="pdf.currentPage.value" compact />
      </div>
    </footer>
  </div>
</template>

<style scoped>
.nr-pdf-viewer {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
  background: #e8ecf1;
}

.nr-pdf-viewer__viewport {
  flex: 1;
  overflow: auto;
  touch-action: none;
  -webkit-overflow-scrolling: touch;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 4px;
}

.nr-pdf-viewer__viewport--draw {
  touch-action: none;
}

.nr-pdf-viewer__page-wrap {
  position: relative;
  line-height: 0;
  flex-shrink: 0;
}

.nr-pdf-viewer__page-inner {
  position: relative;
  transform-origin: 0 0;
  line-height: 0;
}

.nr-pdf-viewer__canvas {
  background: #fff;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.25);
  max-width: none;
  display: block;
}

.nr-pdf-viewer__status {
  color: var(--nr-text-muted, #8fa3bc);
  padding: 24px;
}

.nr-pdf-viewer__status--error {
  color: var(--nr-error, #e63946);
}

.nr-pdf-viewer__toolbar {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 0;
  padding: 4px 8px calc(4px + env(safe-area-inset-bottom));
  background: var(--nr-bg-surface, #1a2332);
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.nr-pdf-viewer__nav {
  display: flex;
  flex-wrap: nowrap;
  gap: 4px;
  align-items: center;
  justify-content: center;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.nr-pdf-viewer__sep {
  width: 1px;
  height: 24px;
  background: rgba(255, 255, 255, 0.12);
  margin: 0 2px;
  flex-shrink: 0;
}

.nr-pdf-viewer__page {
  min-width: 2.75rem;
  text-align: center;
  color: var(--nr-text-primary, #eef2f7);
  font-size: 0.75rem;
  flex-shrink: 0;
}

.nr-btn {
  flex-shrink: 0;
  min-height: 36px;
  padding: 0 10px;
  border: none;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.08);
  color: var(--nr-text-primary, #eef2f7);
  font-size: 0.9375rem;
  cursor: pointer;
}

.nr-btn--icon {
  min-width: 36px;
  padding: 0;
  font-size: 1.125rem;
  line-height: 1;
}

.nr-btn--zoom {
  min-width: 3.25rem;
  font-size: 0.6875rem;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.nr-btn--mini {
  min-width: 32px;
  min-height: 32px;
  padding: 0 6px;
  font-size: 0.875rem;
}

.nr-btn--active {
  background: rgba(45, 108, 223, 0.35);
  outline: 1px solid var(--nr-accent, #2d6cdf);
}

.nr-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.nr-pdf-viewer__tools-drawer {
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  margin-top: 4px;
  padding-top: 4px;
  max-height: 38vh;
  overflow-y: auto;
}

.nr-pdf-viewer__thumbs {
  position: fixed;
  inset: 0;
  z-index: 20;
  background: rgba(15, 20, 25, 0.92);
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 12px;
  padding: 16px;
  overflow: auto;
}

.nr-pdf-viewer__thumb {
  border: 2px solid transparent;
  border-radius: 8px;
  background: var(--nr-bg-surface);
  padding: 4px;
  cursor: pointer;
  color: var(--nr-text-primary);
}

.nr-pdf-viewer__thumb--active {
  border-color: var(--nr-accent);
}

.nr-pdf-viewer__thumb img {
  width: 100%;
  display: block;
  border-radius: 4px;
}
</style>
