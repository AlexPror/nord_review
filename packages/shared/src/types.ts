export interface NavMeta {
  label: string
  project: string
  facade?: string
  module: string
  profileSlot?: string
  documentVersion: number
  documentDate?: string
  pdfSizeMb?: number
  openUrl: string
  supportPhone?: string
}

export interface ApiErrorBody {
  error: {
    code: string
    message: string
    requestId: string
  }
}

export interface ScreenshotItem {
  id: string
  documentKey: string
  pageNumber: number
  dataUrl: string
  caption?: string
  createdAt: string
  projectCode?: string
}

export type DrawShapeType = 'arrow' | 'line' | 'rect' | 'text' | 'brush'

export interface DrawPoint {
  x: number
  y: number
}

export interface DrawShape {
  id: string
  type: DrawShapeType
  page: number
  x1: number
  y1: number
  x2: number
  y2: number
  text?: string
  color: string
  /** Line width in millimeters on the printed page. */
  strokeMm: number
  /** Normalized polyline for brush strokes. */
  points?: DrawPoint[]
}
