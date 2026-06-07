import { describe, expect, it } from 'vitest'
import { strokeWidthNorm, strokeWidthPx, viewportWidthMm } from './strokeWidth'

describe('strokeWidth', () => {
  it('converts PDF viewport points to mm', () => {
    expect(viewportWidthMm(72)).toBeCloseTo(25.4, 2)
  })

  it('maps 2mm on A4 width to normalized stroke', () => {
    const pageWidthMm = viewportWidthMm(595)
    expect(strokeWidthNorm(2, pageWidthMm)).toBeCloseTo(2 / pageWidthMm, 5)
  })

  it('maps 1mm to pixels at current zoom', () => {
    const pageWidthMm = 210
    const canvasWidth = 840
    expect(strokeWidthPx(1, pageWidthMm, canvasWidth)).toBe(4)
  })
})
