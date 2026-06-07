import { DEFAULT_STROKE_MM, PDF_POINT_TO_MM } from './constants'

export function viewportWidthMm(viewportWidthPt: number): number {
  return viewportWidthPt * PDF_POINT_TO_MM
}

/** Stroke width in SVG viewBox units (0..1), relative to page width. */
export function strokeWidthNorm(strokeMm = DEFAULT_STROKE_MM, pageWidthMm: number): number {
  if (pageWidthMm <= 0) return 0.001
  return strokeMm / pageWidthMm
}

/** Stroke width in canvas pixels for the current zoom. */
export function strokeWidthPx(strokeMm: number, pageWidthMm: number, canvasWidthPx: number): number {
  if (pageWidthMm <= 0 || canvasWidthPx <= 0) return 1
  return Math.max(1, (strokeMm * canvasWidthPx) / pageWidthMm)
}
