import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { DrawPoint, DrawShape } from '@nordreview/shared'
import {
  ARROW_STROKE_MM,
  DEFAULT_STROKE_MM,
  DRAW_COLORS,
  MAX_SHAPES_PER_PAGE,
  type DrawTool,
  UNDO_MAX,
} from './constants'
import { clampNorm, newShapeId } from './drawTypes'
import { sanitizeDrawText } from './sanitizeText'

export const useDrawOverlayStore = defineStore('drawOverlay', () => {
  const shapes = ref<DrawShape[]>([])
  const activeTool = ref<DrawTool>(null)
  const activeColor = ref<string>(DRAW_COLORS[0].value)
  const undoStack = ref<string[]>([])

  const hasMarkup = computed(() => shapes.value.length > 0)

  function shapesForPage(page: number): DrawShape[] {
    return shapes.value.filter((s) => s.page === page)
  }

  function pushUndo(): void {
    undoStack.value.push(JSON.stringify(shapes.value))
    if (undoStack.value.length > UNDO_MAX) {
      undoStack.value = undoStack.value.slice(-UNDO_MAX)
    }
  }

  function undo(): boolean {
    if (undoStack.value.length === 0) return false
    const prev = undoStack.value.pop()!
    shapes.value = JSON.parse(prev) as DrawShape[]
    return true
  }

  function canAddToPage(page: number): boolean {
    return shapesForPage(page).length < MAX_SHAPES_PER_PAGE
  }

  function addShape(shape: DrawShape): boolean {
    if (!canAddToPage(shape.page)) return false
    pushUndo()
    shapes.value = [...shapes.value, shape]
    return true
  }

  function updateShape(id: string, patch: Partial<DrawShape>, recordUndo = true): void {
    const idx = shapes.value.findIndex((s) => s.id === id)
    if (idx < 0) return
    if (recordUndo) pushUndo()
    const next = { ...shapes.value[idx], ...patch }
    if (patch.text !== undefined) {
      next.text = sanitizeDrawText(patch.text)
    }
    shapes.value = shapes.value.map((s) => (s.id === id ? next : s))
  }

  function beginTransform(): void {
    pushUndo()
  }

  function createShape(
    type: DrawShape['type'],
    page: number,
    x1: number,
    y1: number,
    x2: number,
    y2: number,
    text?: string,
    points?: DrawPoint[],
  ): DrawShape {
    return {
      id: newShapeId(),
      type,
      page,
      x1: clampNorm(x1),
      y1: clampNorm(y1),
      x2: clampNorm(x2),
      y2: clampNorm(y2),
      text: text ? sanitizeDrawText(text) : undefined,
      color: activeColor.value,
      strokeMm: type === 'arrow' ? ARROW_STROKE_MM : DEFAULT_STROKE_MM,
      points: points?.map((p) => ({ x: clampNorm(p.x), y: clampNorm(p.y) })),
    }
  }

  function clearPage(page: number): void {
    if (shapesForPage(page).length === 0) return
    pushUndo()
    shapes.value = shapes.value.filter((s) => s.page !== page)
  }

  function clearAll(): void {
    if (shapes.value.length === 0) return
    pushUndo()
    shapes.value = []
  }

  function setTool(tool: DrawTool): void {
    activeTool.value = activeTool.value === tool ? null : tool
  }

  function reset(): void {
    shapes.value = []
    undoStack.value = []
    activeTool.value = null
  }

  return {
    shapes,
    activeTool,
    activeColor,
    hasMarkup,
    shapesForPage,
    addShape,
    updateShape,
    beginTransform,
    createShape,
    undo,
    clearPage,
    clearAll,
    setTool,
    reset,
    canAddToPage,
  }
})
