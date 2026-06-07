import type { DrawShape } from '@nordreview/shared'
import { arrowLineEnd, drawGostArrowHead, GOST_ARROW_LENGTH_MM } from './arrowGeometry'
import { DEFAULT_STROKE_MM } from './constants'
import { sanitizeDrawText } from './sanitizeText'
import { strokeWidthPx } from './strokeWidth'
import { drawWrappedText } from './textLayout'

function toPx(x: number, y: number, w: number, h: number) {
  return { x: x * w, y: y * h }
}

export function renderShapeOnCanvas(
  ctx: CanvasRenderingContext2D,
  shape: DrawShape,
  width: number,
  height: number,
  pageWidthMm: number,
): void {
  const lw = strokeWidthPx(shape.strokeMm ?? DEFAULT_STROKE_MM, pageWidthMm, width)
  const a = toPx(shape.x1, shape.y1, width, height)
  const b = toPx(shape.x2, shape.y2, width, height)
  ctx.save()
  ctx.strokeStyle = shape.color
  ctx.fillStyle = shape.color

  if (shape.type === 'brush' && shape.points && shape.points.length >= 2) {
    ctx.lineWidth = lw
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'
    ctx.beginPath()
    const first = toPx(shape.points[0].x, shape.points[0].y, width, height)
    ctx.moveTo(first.x, first.y)
    for (let i = 1; i < shape.points.length; i += 1) {
      const p = toPx(shape.points[i].x, shape.points[i].y, width, height)
      ctx.lineTo(p.x, p.y)
    }
    ctx.stroke()
  } else if (shape.type === 'line') {
    ctx.lineWidth = lw
    ctx.lineCap = 'round'
    ctx.beginPath()
    ctx.moveTo(a.x, a.y)
    ctx.lineTo(b.x, b.y)
    ctx.stroke()
  } else if (shape.type === 'arrow') {
    const line = arrowLineEnd(shape.x1, shape.y1, shape.x2, shape.y2, pageWidthMm)
    const la = toPx(line.x1, line.y1, width, height)
    const lb = toPx(line.x2, line.y2, width, height)
    const tip = toPx(shape.x2, shape.y2, width, height)
    ctx.lineWidth = lw
    ctx.lineCap = 'butt'
    ctx.beginPath()
    ctx.moveTo(la.x, la.y)
    ctx.lineTo(lb.x, lb.y)
    ctx.stroke()
    const angle = Math.atan2(tip.y - lb.y, tip.x - lb.x)
    const headLenPx = strokeWidthPx(GOST_ARROW_LENGTH_MM, pageWidthMm, width)
    drawGostArrowHead(ctx, tip.x, tip.y, angle, headLenPx)
  } else if (shape.type === 'rect') {
    ctx.lineWidth = lw
    ctx.lineCap = 'butt'
    const x = Math.min(a.x, b.x)
    const y = Math.min(a.y, b.y)
    const rw = Math.abs(b.x - a.x)
    const rh = Math.abs(b.y - a.y)
    ctx.strokeRect(x, y, rw, rh)
  } else if (shape.type === 'text' && shape.text) {
    const x = Math.min(a.x, b.x)
    const y = Math.min(a.y, b.y)
    const boxW = Math.max(24, Math.abs(b.x - a.x))
    const boxH = Math.max(20, Math.abs(b.y - a.y))
    drawWrappedText(ctx, sanitizeDrawText(shape.text), x, y, boxW, boxH)
  }
  ctx.restore()
}

export function renderShapesOnCanvas(
  ctx: CanvasRenderingContext2D,
  shapes: DrawShape[],
  width: number,
  height: number,
  pageWidthMm: number,
): void {
  for (const shape of shapes) {
    renderShapeOnCanvas(ctx, shape, width, height, pageWidthMm)
  }
}
