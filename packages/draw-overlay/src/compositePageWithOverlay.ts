import type { DrawShape } from '@nordreview/shared'
import { renderShapesOnCanvas } from './renderShapes'

/** Rasterize PDF canvas + overlay shapes for current page (screenshot). */
export function compositePageWithOverlay(
  pdfCanvas: HTMLCanvasElement,
  shapes: DrawShape[],
  page: number,
  pageWidthMm: number,
  quality = 0.85,
): string {
  const pageShapes = shapes.filter((s) => s.page === page)
  const off = document.createElement('canvas')
  off.width = pdfCanvas.width
  off.height = pdfCanvas.height
  const ctx = off.getContext('2d')
  if (!ctx) return ''
  ctx.drawImage(pdfCanvas, 0, 0)
  renderShapesOnCanvas(ctx, pageShapes, off.width, off.height, pageWidthMm)
  return off.toDataURL('image/jpeg', quality)
}
