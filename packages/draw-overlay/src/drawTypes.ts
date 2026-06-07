import type { DrawShape } from '@nordreview/shared'

/** Clamp normalized coordinate to [0, 1]. */
export function clampNorm(v: number): number {
  return Math.min(1, Math.max(0, v))
}

/** Bbox of a two-point shape in normalized coords. */
export function shapeBbox(shape: Pick<DrawShape, 'x1' | 'y1' | 'x2' | 'y2'>) {
  return {
    left: Math.min(shape.x1, shape.x2),
    top: Math.min(shape.y1, shape.y2),
    width: Math.abs(shape.x2 - shape.x1),
    height: Math.abs(shape.y2 - shape.y1),
  }
}

export function newShapeId(): string {
  return `sh_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 8)}`
}
