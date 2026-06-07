export const MAX_SHAPES_PER_PAGE = 200
export const MAX_TEXT_LENGTH = 500
export const UNDO_MAX = 20

/** PDF points (1/72 inch) → millimeters. */
export const PDF_POINT_TO_MM = 25.4 / 72

/** Fixed markup line width on the printed page (mm). */
export const DEFAULT_STROKE_MM = 1

/** Arrow shaft width — half of the default line (GOST thin leader). */
export const ARROW_STROKE_MM = DEFAULT_STROKE_MM / 2

export const DRAW_COLORS = [
  { id: 'red', value: '#e63946', label: 'Красный' },
  { id: 'yellow', value: '#f4d03f', label: 'Жёлтый' },
  { id: 'white', value: '#ffffff', label: 'Белый' },
] as const

export type DrawTool = 'arrow' | 'line' | 'rect' | 'text' | 'brush' | null
