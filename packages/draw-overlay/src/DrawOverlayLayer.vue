<script setup lang="ts">
import { computed, nextTick, onUnmounted, ref } from 'vue'
import type { DrawShape } from '@nordreview/shared'
import { arrowHeadPoints, arrowLineEnd } from './arrowGeometry'
import { ARROW_STROKE_MM, DEFAULT_STROKE_MM } from './constants'
import { useDrawOverlayStore } from './useDrawOverlayStore'
import { clampNorm } from './drawTypes'
import { strokeWidthNorm } from './strokeWidth'

const props = defineProps<{
  page: number
  width: number
  height: number
  pageWidthMm: number
}>()

const store = useDrawOverlayStore()

const draft = ref<{ x1: number; y1: number; x2: number; y2: number } | null>(null)
const brushPoints = ref<Array<{ x: number; y: number }>>([])
const isDrawing = ref(false)

const selectedId = ref<string | null>(null)
const draggingText = ref<{
  id: string
  ox: number
  oy: number
  startX1: number
  startY1: number
  startX2: number
  startY2: number
} | null>(null)

const editing = ref<{
  mode: 'new' | 'edit'
  box: { x1: number; y1: number; x2: number; y2: number }
  shapeId?: string
} | null>(null)
const textInput = ref('')

const DRAFT_SHAPE_ID = '__draft__'

/** Live text box while dragging — avoids store updates on every pointermove. */
const textDragPreview = ref<{
  id: string
  x1: number
  y1: number
  x2: number
  y2: number
} | null>(null)

const pageShapes = computed(() => store.shapesForPage(props.page))
const pageTextShapes = computed(() => pageShapes.value.filter((s) => s.type === 'text'))

const draftShape = computed((): DrawShape | null => {
  if (store.activeTool === 'brush' && brushPoints.value.length >= 1) {
    const pts = brushPoints.value
    const xs = pts.map((p) => p.x)
    const ys = pts.map((p) => p.y)
    return {
      id: DRAFT_SHAPE_ID,
      type: 'brush',
      page: props.page,
      x1: Math.min(...xs),
      y1: Math.min(...ys),
      x2: Math.max(...xs),
      y2: Math.max(...ys),
      color: store.activeColor,
      strokeMm: DEFAULT_STROKE_MM,
      points: pts.length === 1 ? [pts[0], { x: pts[0].x + 0.0001, y: pts[0].y }] : pts,
    }
  }
  if (!draft.value || !store.activeTool || store.activeTool === 'text') return null
  const tool = store.activeTool
  return {
    id: DRAFT_SHAPE_ID,
    type: tool,
    page: props.page,
    x1: draft.value.x1,
    y1: draft.value.y1,
    x2: draft.value.x2,
    y2: draft.value.y2,
    color: store.activeColor,
    strokeMm: tool === 'arrow' ? ARROW_STROKE_MM : DEFAULT_STROKE_MM,
  }
})

const displayShapes = computed(() => {
  const list = [...pageShapes.value]
  if (draftShape.value) list.push(draftShape.value)
  return list
})

const editorStyle = computed(() => {
  if (!editing.value || props.width <= 0) return null
  const b = editing.value.box
  const left = Math.min(b.x1, b.x2) * props.width
  const top = Math.min(b.y1, b.y2) * props.height
  const w = Math.max(80, Math.abs(b.x2 - b.x1) * props.width)
  const h = Math.max(44, Math.abs(b.y2 - b.y1) * props.height)
  return { left: `${left}px`, top: `${top}px`, width: `${w}px`, minHeight: `${h}px` }
})

const svgRef = ref<SVGSVGElement | null>(null)
const textAreaRef = ref<HTMLTextAreaElement | null>(null)
const windowListening = ref(false)

function normFromEvent(ev: PointerEvent): { x: number; y: number } | null {
  return normFromPointer(ev)
}

function onWindowPointerMove(ev: PointerEvent) {
  if (!draggingText.value && !(isDrawing.value && store.activeTool === 'brush')) return
  ev.preventDefault()
  onPointerMove(ev)
}

function onWindowPointerUp(ev: PointerEvent) {
  if (draggingText.value || (isDrawing.value && store.activeTool === 'brush')) {
    onPointerUp(ev)
    return
  }
  resetTransientDrawState()
}

function resetTransientDrawState() {
  detachWindowListeners()
  isDrawing.value = false
  draft.value = null
  brushPoints.value = []
  if (draggingText.value) {
    draggingText.value = null
    textDragPreview.value = null
  }
}

function attachWindowListeners() {
  if (windowListening.value) return
  windowListening.value = true
  window.addEventListener('pointermove', onWindowPointerMove, { passive: false })
  window.addEventListener('pointerup', onWindowPointerUp)
  window.addEventListener('pointercancel', onWindowPointerUp)
}

function detachWindowListeners() {
  if (!windowListening.value) return
  windowListening.value = false
  window.removeEventListener('pointermove', onWindowPointerMove)
  window.removeEventListener('pointerup', onWindowPointerUp)
  window.removeEventListener('pointercancel', onWindowPointerUp)
}

onUnmounted(resetTransientDrawState)

function textBBox(s: DrawShape) {
  const preview = textDragPreview.value
  if (preview?.id === s.id) {
    return {
      x1: Math.min(preview.x1, preview.x2),
      y1: Math.min(preview.y1, preview.y2),
      x2: Math.max(preview.x1, preview.x2),
      y2: Math.max(preview.y1, preview.y2),
    }
  }
  return {
    x1: Math.min(s.x1, s.x2),
    y1: Math.min(s.y1, s.y2),
    x2: Math.max(s.x1, s.x2),
    y2: Math.max(s.y1, s.y2),
  }
}

function openEditor(
  mode: 'new' | 'edit',
  box: { x1: number; y1: number; x2: number; y2: number },
  shape?: DrawShape,
) {
  if (store.activeTool === 'text') {
    store.setTool('text')
  }
  editing.value = { mode, box, shapeId: shape?.id }
  textInput.value = shape?.text ?? ''
  void nextTick(() => textAreaRef.value?.focus())
}

function normFromPointer(ev: PointerEvent | MouseEvent): { x: number; y: number } | null {
  const el = svgRef.value
  if (!el || props.width <= 0 || props.height <= 0) return null
  const r = el.getBoundingClientRect()
  if (r.width <= 0 || r.height <= 0) return null
  return {
    x: clampNorm((ev.clientX - r.left) / r.width),
    y: clampNorm((ev.clientY - r.top) / r.height),
  }
}

function startTextDrag(ev: PointerEvent, shape: DrawShape) {
  if (store.activeTool || editing.value) return
  const pos = normFromPointer(ev)
  if (!pos) return
  ev.preventDefault()
  ev.stopPropagation()
  selectedId.value = shape.id
  store.beginTransform()
  draggingText.value = {
    id: shape.id,
    ox: pos.x,
    oy: pos.y,
    startX1: shape.x1,
    startY1: shape.y1,
    startX2: shape.x2,
    startY2: shape.y2,
  }
  svgRef.value?.setPointerCapture(ev.pointerId)
  attachWindowListeners()
}

function onTextDoubleClick(ev: MouseEvent, shape: DrawShape) {
  if (store.activeTool) return
  ev.preventDefault()
  ev.stopPropagation()
  selectedId.value = shape.id
  openEditor('edit', { x1: shape.x1, y1: shape.y1, x2: shape.x2, y2: shape.y2 }, shape)
}

function onPointerDown(ev: PointerEvent) {
  if (editing.value) return
  if (props.width <= 0 || !store.activeTool) return
  const pos = normFromEvent(ev)
  if (!pos) return

  const tool = store.activeTool

  ev.preventDefault()
  ev.stopPropagation()
  const svg = svgRef.value ?? (ev.currentTarget as SVGSVGElement)
  svg.setPointerCapture(ev.pointerId)

  if (tool === 'text') {
    isDrawing.value = true
    draft.value = { x1: pos.x, y1: pos.y, x2: pos.x, y2: pos.y }
    return
  }

  if (tool === 'brush') {
    isDrawing.value = true
    brushPoints.value = [{ x: pos.x, y: pos.y }]
    attachWindowListeners()
    return
  }

  isDrawing.value = true
  draft.value = { x1: pos.x, y1: pos.y, x2: pos.x, y2: pos.y }
}

function onPointerMove(ev: PointerEvent) {
  const pos = normFromEvent(ev)
  if (!pos) return

  if (draggingText.value) {
    ev.preventDefault()
    const d = draggingText.value
    const dx = pos.x - d.ox
    const dy = pos.y - d.oy
    textDragPreview.value = {
      id: d.id,
      x1: clampNorm(d.startX1 + dx),
      y1: clampNorm(d.startY1 + dy),
      x2: clampNorm(d.startX2 + dx),
      y2: clampNorm(d.startY2 + dy),
    }
    return
  }

  if (!isDrawing.value) return
  ev.preventDefault()

  if (store.activeTool === 'brush') {
    const last = brushPoints.value[brushPoints.value.length - 1]
    if (!last || Math.hypot(pos.x - last.x, pos.y - last.y) > 0.002) {
      brushPoints.value.push({ x: pos.x, y: pos.y })
    }
    return
  }

  if (draft.value) {
    draft.value = { ...draft.value, x2: pos.x, y2: pos.y }
  }
}

function onPointerUp(ev: PointerEvent) {
  const svg = svgRef.value
  if (svg?.hasPointerCapture?.(ev.pointerId)) {
    svg.releasePointerCapture(ev.pointerId)
  }

  if (draggingText.value) {
    const d = draggingText.value
    const preview = textDragPreview.value
    if (preview?.id === d.id) {
      store.updateShape(
        d.id,
        { x1: preview.x1, y1: preview.y1, x2: preview.x2, y2: preview.y2 },
        false,
      )
    }
    draggingText.value = null
    textDragPreview.value = null
    detachWindowListeners()
    return
  }

  if (!isDrawing.value) return

  const tool = store.activeTool

  if (tool === 'brush') {
    detachWindowListeners()
    const pos = normFromEvent(ev)
    if (pos) {
      const last = brushPoints.value[brushPoints.value.length - 1]
      if (!last || Math.hypot(pos.x - last.x, pos.y - last.y) > 0.001) {
        brushPoints.value.push({ x: pos.x, y: pos.y })
      }
    }
    if (brushPoints.value.length >= 2) {
      const pts = brushPoints.value
      const xs = pts.map((p) => p.x)
      const ys = pts.map((p) => p.y)
      store.addShape(
        store.createShape(
          'brush',
          props.page,
          Math.min(...xs),
          Math.min(...ys),
          Math.max(...xs),
          Math.max(...ys),
          undefined,
          pts,
        ),
      )
    }
  } else if (tool === 'text' && draft.value) {
    const d = draft.value
    let x1 = Math.min(d.x1, d.x2)
    let y1 = Math.min(d.y1, d.y2)
    let x2 = Math.max(d.x1, d.x2)
    let y2 = Math.max(d.y1, d.y2)
    let w = x2 - x1
    let h = y2 - y1
    const cx = (x1 + x2) / 2
    const cy = (y1 + y2) / 2
    if (w < 0.04 || h < 0.025) {
      w = Math.max(w, 0.22)
      h = Math.max(h, 0.06)
      x1 = clampNorm(cx - w / 2)
      x2 = clampNorm(cx + w / 2)
      y1 = clampNorm(cy - h / 2)
      y2 = clampNorm(cy + h / 2)
    }
    openEditor('new', { x1, y1, x2, y2 })
  } else if (draft.value && tool) {
    const d = draft.value
    if (Math.abs(d.x2 - d.x1) > 0.008 || Math.abs(d.y2 - d.y1) > 0.008) {
      store.addShape(store.createShape(tool, props.page, d.x1, d.y1, d.x2, d.y2))
    }
  }

  draft.value = null
  brushPoints.value = []
  isDrawing.value = false
}

function commitText() {
  if (!editing.value) return
  const text = textInput.value.trim()
  if (!text) {
    editing.value = null
    return
  }
  const b = editing.value.box
  if (editing.value.mode === 'new') {
    store.addShape(store.createShape('text', props.page, b.x1, b.y1, b.x2, b.y2, text))
  } else if (editing.value.shapeId) {
    store.updateShape(editing.value.shapeId, { text })
  }
  editing.value = null
  textInput.value = ''
}

function cancelText() {
  editing.value = null
  textInput.value = ''
}

function rectAttrs(s: DrawShape | { x1: number; y1: number; x2: number; y2: number }) {
  const x = Math.min(s.x1, s.x2)
  const y = Math.min(s.y1, s.y2)
  return { x, y, width: Math.abs(s.x2 - s.x1), height: Math.abs(s.y2 - s.y1) }
}

function strokeW(s: DrawShape): number {
  return strokeWidthNorm(s.strokeMm ?? DEFAULT_STROKE_MM, props.pageWidthMm)
}

function arrowLine(s: DrawShape) {
  return arrowLineEnd(s.x1, s.y1, s.x2, s.y2, props.pageWidthMm)
}

function brushPolyline(s: DrawShape): string {
  if (!s.points?.length) return ''
  return s.points.map((p) => `${p.x},${p.y}`).join(' ')
}

function textDisplayStyle(s: DrawShape) {
  const b = textBBox(s)
  const w = Math.max(40, (b.x2 - b.x1) * props.width)
  const h = Math.max(24, (b.y2 - b.y1) * props.height)
  const fontSize = Math.max(10, Math.min(h * 0.45, w / 6, 36))
  return {
    left: `${b.x1 * props.width}px`,
    top: `${b.y1 * props.height}px`,
    width: `${w}px`,
    height: `${h}px`,
    fontSize: `${fontSize}px`,
    lineHeight: 1.25,
    color: s.color,
  }
}

function textBoxStyle(s: DrawShape) {
  const b = textBBox(s)
  return { x: b.x1, y: b.y1, width: b.x2 - b.x1, height: b.y2 - b.y1 }
}
</script>

<template>
  <div
    class="nr-draw-layer-wrap"
    :class="{ 'nr-draw-layer-wrap--tool-active': !!store.activeTool && !editing }"
  >
    <svg
      ref="svgRef"
      class="nr-draw-layer"
      :width="width"
      :height="height"
      viewBox="0 0 1 1"
      preserveAspectRatio="none"
      @pointerdown="onPointerDown"
      @pointermove="onPointerMove"
      @pointerup="onPointerUp"
      @pointercancel="onPointerUp"
    >
      <rect v-if="store.activeTool && !editing" x="0" y="0" width="1" height="1" fill="transparent" pointer-events="all" />
      <g v-for="s in displayShapes" :key="s.id">
        <polyline
          v-if="s.type === 'brush' && s.points"
          :points="brushPolyline(s)"
          fill="none"
          :stroke="s.color"
          :stroke-width="strokeW(s)"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
        <line
          v-else-if="s.type === 'line'"
          :x1="s.x1"
          :y1="s.y1"
          :x2="s.x2"
          :y2="s.y2"
          :stroke="s.color"
          :stroke-width="strokeW(s)"
          stroke-linecap="round"
        />
        <g v-else-if="s.type === 'arrow'">
          <line
            :x1="arrowLine(s).x1"
            :y1="arrowLine(s).y1"
            :x2="arrowLine(s).x2"
            :y2="arrowLine(s).y2"
            :stroke="s.color"
            :stroke-width="strokeW(s)"
            stroke-linecap="butt"
          />
          <polygon
            :points="arrowHeadPoints(s.x1, s.y1, s.x2, s.y2, pageWidthMm)"
            :fill="s.color"
          />
        </g>
        <rect
          v-else-if="s.type === 'rect'"
          v-bind="rectAttrs(s)"
          fill="none"
          :stroke="s.color"
          :stroke-width="strokeW(s)"
        />
        <rect
          v-else-if="s.type === 'text'"
          v-bind="textBoxStyle(s)"
          :fill="selectedId === s.id ? 'rgba(45,108,223,0.12)' : 'rgba(45,108,223,0.06)'"
          :stroke="selectedId === s.id ? '#2d6cdf' : 'rgba(45,108,223,0.4)'"
          stroke-width="0.012"
          stroke-dasharray="0.02 0.02"
          pointer-events="none"
        />
      </g>

      <rect
        v-if="draft && store.activeTool === 'text'"
        v-bind="rectAttrs(draft)"
        fill="rgba(45,108,223,0.1)"
        stroke="#2d6cdf"
        stroke-width="0.012"
        stroke-dasharray="0.02 0.02"
      />
    </svg>

    <div
      v-for="s in pageTextShapes"
      v-show="s.text && s.id !== editing?.shapeId"
      :key="`text-${s.id}`"
      class="nr-draw-text-display"
      :class="{ 'nr-draw-text-display--selected': selectedId === s.id }"
      :style="textDisplayStyle(s)"
      @pointerdown.stop="startTextDrag($event, s)"
      @dblclick.stop="onTextDoubleClick($event, s)"
    >
      {{ s.text }}
    </div>

    <div
      v-if="editing && editorStyle"
      class="nr-draw-text-editor"
      :style="editorStyle"
      @pointerdown.stop
      @touchstart.stop
    >
      <textarea
        ref="textAreaRef"
        v-model="textInput"
        class="nr-draw-text-editor__area"
        maxlength="500"
        rows="4"
        placeholder="Надпись…"
        @keydown.enter.exact.prevent="commitText"
      />
      <div class="nr-draw-text-editor__actions">
        <button type="button" @click="commitText">OK</button>
        <button type="button" class="muted" @click="cancelText">✕</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.nr-draw-layer-wrap {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 2;
}

.nr-draw-layer-wrap--tool-active {
  pointer-events: auto;
  cursor: crosshair;
}

.nr-draw-layer {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  touch-action: none;
  pointer-events: none;
}

.nr-draw-text-display {
  position: absolute;
  box-sizing: border-box;
  padding: 2px 4px;
  overflow: hidden;
  pointer-events: auto;
  cursor: move;
  touch-action: none;
  font-family: Inter, system-ui, sans-serif;
  font-weight: 700;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  word-break: break-word;
}

.nr-draw-text-display--selected {
  outline: 1px dashed rgba(45, 108, 223, 0.7);
  outline-offset: 1px;
}

.nr-draw-text-editor {
  position: absolute;
  z-index: 25;
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 4px;
  border-radius: 6px;
  background: var(--nr-bg-surface, #1a2332);
  border: 2px solid var(--nr-accent, #2d6cdf);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
  box-sizing: border-box;
  pointer-events: auto;
  touch-action: manipulation;
}

.nr-draw-text-editor__area {
  flex: 1;
  width: 100%;
  min-height: 40px;
  padding: 6px 8px;
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 6px;
  background: var(--nr-bg-app, #0f1419);
  color: var(--nr-text-primary, #eef2f7);
  font-family: inherit;
  font-size: 14px;
  font-weight: 600;
  resize: none;
}

.nr-draw-text-editor__actions {
  display: flex;
  gap: 4px;
}

.nr-draw-text-editor__actions button {
  flex: 1;
  min-height: 36px;
  border: none;
  border-radius: 6px;
  background: var(--nr-accent, #2d6cdf);
  color: #fff;
  font-weight: 600;
  cursor: pointer;
}

.nr-draw-text-editor__actions button.muted {
  flex: 0 0 36px;
  background: rgba(255, 255, 255, 0.12);
}
</style>
