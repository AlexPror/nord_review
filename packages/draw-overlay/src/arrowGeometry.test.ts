import { describe, expect, it } from 'vitest'

import {

  arrowHeadPoints,

  arrowLineEnd,

  GOST_ARROW_FLANK_ANGLE_RAD,

  GOST_ARROW_LENGTH_MM,

} from './arrowGeometry'



const PAGE_W = 420



describe('arrowGeometry GOST 2.304-81', () => {

  it('arrowHeadPoints returns filled triangle at tip', () => {

    const pts = arrowHeadPoints(0, 0, 1, 0, PAGE_W)

    expect(pts).toContain('1,0')

    expect(pts.split(' ').length).toBe(3)

  })



  it('arrowLineEnd stops at arrowhead base', () => {

    const line = arrowLineEnd(0, 0, 1, 0, PAGE_W)

    const headNorm = GOST_ARROW_LENGTH_MM / PAGE_W

    expect(line.x2).toBeCloseTo(1 - headNorm, 5)

    expect(line.y2).toBe(0)

  })



  it('arrowhead flank angle is 15°', () => {

    const pts = arrowHeadPoints(0, 0, 1, 0, PAGE_W)

    const [[tx, ty], [lx, ly], [rx, ry]] = pts.split(' ').map((p) => p.split(',').map(Number))

    const headLen = GOST_ARROW_LENGTH_MM / PAGE_W

    const halfW = headLen * Math.tan(GOST_ARROW_FLANK_ANGLE_RAD)

    expect(ty).toBeCloseTo(0, 5)

    expect(Math.abs(ly)).toBeCloseTo(halfW, 5)

    expect(Math.abs(ry)).toBeCloseTo(halfW, 5)

    expect(ly).toBeCloseTo(-ry, 5)

    expect(lx).toBeCloseTo(tx - headLen, 5)

  })

})


