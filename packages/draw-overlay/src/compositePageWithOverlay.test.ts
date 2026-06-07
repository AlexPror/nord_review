import { describe, expect, it } from 'vitest'
import type { DrawShape } from '@nordreview/shared'
import { renderShapeOnCanvas, renderShapesOnCanvas } from './renderShapes'

function createMockCtx() {
  const calls: string[] = []
  const ctx = {
    calls,
    save: () => calls.push('save'),
    restore: () => calls.push('restore'),
    beginPath: () => calls.push('beginPath'),
    moveTo: () => calls.push('moveTo'),
    lineTo: () => calls.push('lineTo'),
    stroke: () => calls.push('stroke'),
    fill: () => calls.push('fill'),
    closePath: () => calls.push('closePath'),
    strokeRect: () => calls.push('strokeRect'),
    fillText: () => calls.push('fillText'),
    set strokeStyle(_: string) {
      calls.push('strokeStyle')
    },
    set fillStyle(_: string) {
      calls.push('fillStyle')
    },
    set lineWidth(_: number) {
      calls.push('lineWidth')
    },
    set lineCap(_: string) {
      calls.push('lineCap')
    },
    set lineJoin(_: string) {
      calls.push('lineJoin')
    },
    set font(_: string) {
      calls.push('font')
    },
    set textBaseline(_: string) {
      calls.push('textBaseline')
    },
  }
  return ctx as unknown as CanvasRenderingContext2D & { calls: string[] }
}

describe('renderShapesOnCanvas', () => {
  it('draws line shape', () => {
    const ctx = createMockCtx()
    const shape: DrawShape = {
      id: '1',
      type: 'line',
      page: 1,
      x1: 0.1,
      y1: 0.2,
      x2: 0.9,
      y2: 0.8,
      color: '#e63946',
      strokeMm: 2,
    }
    renderShapeOnCanvas(ctx, shape, 200, 100, 210)
    expect(ctx.calls).toContain('stroke')
  })

  it('draws all shapes in batch', () => {
    const ctx = createMockCtx()
    const shapes: DrawShape[] = [
      {
        id: '1',
        type: 'arrow',
        page: 1,
        x1: 0,
        y1: 0,
        x2: 1,
        y2: 1,
        color: '#fff',
        strokeMm: 2,
      },
      {
        id: '2',
        type: 'rect',
        page: 1,
        x1: 0.2,
        y1: 0.2,
        x2: 0.5,
        y2: 0.5,
        color: '#fff',
        strokeMm: 2,
      },
    ]
    renderShapesOnCanvas(ctx, shapes, 100, 100, 210)
    expect(ctx.calls.filter((c) => c === 'stroke').length).toBeGreaterThan(0)
    expect(ctx.calls).toContain('strokeRect')
  })
})

describe('compositePageWithOverlay', () => {
  it('filters shapes by page number', async () => {
    const { compositePageWithOverlay } = await import('./compositePageWithOverlay')
    const originalCreate = document.createElement.bind(document)
    const fakeCanvas = {
      width: 0,
      height: 0,
      getContext: () => ({
        drawImage: () => {},
      }),
      toDataURL: () => 'data:image/jpeg;base64,abc',
    }
    document.createElement = ((tag: string) => {
      if (tag === 'canvas') return fakeCanvas as unknown as HTMLCanvasElement
      return originalCreate(tag)
    }) as typeof document.createElement

    const pdf = { width: 100, height: 100 } as HTMLCanvasElement
    const result = compositePageWithOverlay(
      pdf,
      [
        {
          id: '1',
          type: 'line',
          page: 2,
          x1: 0,
          y1: 0,
          x2: 1,
          y2: 1,
          color: '#000',
        strokeMm: 2,
      },
    ],
      1,
      210,
    )
    expect(result).toBe('data:image/jpeg;base64,abc')
    document.createElement = originalCreate
  })
})
