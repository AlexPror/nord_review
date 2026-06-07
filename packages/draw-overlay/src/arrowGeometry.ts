/** GOST 2.304-81: filled isosceles arrowhead, flank angle α = 15°, length l = 3 mm. */

export const GOST_ARROW_LENGTH_MM = 3
export const GOST_ARROW_FLANK_ANGLE_RAD = (15 * Math.PI) / 180

function arrowLengthNorm(pageWidthMm: number): number {
  if (pageWidthMm <= 0) return 0.003
  return GOST_ARROW_LENGTH_MM / pageWidthMm
}

export function arrowLineEnd(
  x1: number,
  y1: number,
  x2: number,
  y2: number,
  pageWidthMm: number,
): { x1: number; y1: number; x2: number; y2: number } {
  const angle = Math.atan2(y2 - y1, x2 - x1)
  const inset = arrowLengthNorm(pageWidthMm)
  return {
    x1,
    y1,
    x2: x2 - inset * Math.cos(angle),
    y2: y2 - inset * Math.sin(angle),
  }
}

/** SVG polygon points for GOST arrowhead at tip (x2, y2). */
export function arrowHeadPoints(
  x1: number,
  y1: number,
  x2: number,
  y2: number,
  pageWidthMm: number,
): string {
  const angle = Math.atan2(y2 - y1, x2 - x1)
  const headLen = arrowLengthNorm(pageWidthMm)
  const halfW = headLen * Math.tan(GOST_ARROW_FLANK_ANGLE_RAD)
  const bx = x2 - headLen * Math.cos(angle)
  const by = y2 - headLen * Math.sin(angle)
  const lx = bx + halfW * Math.sin(angle)
  const ly = by - halfW * Math.cos(angle)
  const rx = bx - halfW * Math.sin(angle)
  const ry = by + halfW * Math.cos(angle)
  return `${x2},${y2} ${lx},${ly} ${rx},${ry}`
}

/** Draw filled GOST arrowhead on canvas (tip at x, y). */
export function drawGostArrowHead(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  angle: number,
  headLenPx: number,
): void {
  const halfW = headLenPx * Math.tan(GOST_ARROW_FLANK_ANGLE_RAD)
  const bx = x - headLenPx * Math.cos(angle)
  const by = y - headLenPx * Math.sin(angle)
  const lx = bx + halfW * Math.sin(angle)
  const ly = by - halfW * Math.cos(angle)
  const rx = bx - halfW * Math.sin(angle)
  const ry = by + halfW * Math.cos(angle)
  ctx.beginPath()
  ctx.moveTo(x, y)
  ctx.lineTo(lx, ly)
  ctx.lineTo(rx, ry)
  ctx.closePath()
  ctx.fill()
}
