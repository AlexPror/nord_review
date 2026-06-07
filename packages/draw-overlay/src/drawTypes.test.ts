import { describe, expect, it } from 'vitest'
import { clampNorm, shapeBbox } from './drawTypes'

describe('draw-overlay coords', () => {
  it('clampNorm keeps values in 0..1', () => {
    expect(clampNorm(-0.2)).toBe(0)
    expect(clampNorm(1.5)).toBe(1)
    expect(clampNorm(0.5)).toBe(0.5)
  })

  it('shapeBbox computes normalized bbox', () => {
    const box = shapeBbox({ x1: 0.8, y1: 0.2, x2: 0.1, y2: 0.9 })
    expect(box.width).toBeCloseTo(0.7)
    expect(box.height).toBeCloseTo(0.7)
  })
})
