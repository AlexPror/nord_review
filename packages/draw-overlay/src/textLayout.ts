import { sanitizeDrawText } from './sanitizeText'

/** Word-wrap text into lines that fit maxWidth (px). */
export function wrapTextLines(
  ctx: CanvasRenderingContext2D,
  text: string,
  maxWidth: number,
): string[] {
  const safe = sanitizeDrawText(text)
  if (!safe) return []
  const lines: string[] = []
  for (const paragraph of safe.split('\n')) {
    const words = paragraph.split(/\s+/).filter(Boolean)
    if (words.length === 0) {
      lines.push('')
      continue
    }
    let line = ''
    for (const word of words) {
      const test = line ? `${line} ${word}` : word
      if (ctx.measureText(test).width > maxWidth && line) {
        lines.push(line)
        line = word
      } else {
        line = test
      }
    }
    if (line) lines.push(line)
  }
  return lines.length ? lines : [safe]
}

export function drawWrappedText(
  ctx: CanvasRenderingContext2D,
  text: string,
  x: number,
  y: number,
  boxW: number,
  boxH: number,
): void {
  const fontSize = Math.max(12, Math.min(boxH * 0.55, boxW / 5, 48))
  ctx.font = `bold ${fontSize}px Inter, system-ui, sans-serif`
  ctx.textBaseline = 'top'
  const padding = 4
  const lineHeight = fontSize * 1.25
  const maxW = Math.max(8, boxW - padding * 2)
  const lines = wrapTextLines(ctx, text, maxW)
  let yy = y + padding
  for (const ln of lines) {
    if (yy + lineHeight > y + boxH) break
    ctx.fillText(ln, x + padding, yy, maxW)
    yy += lineHeight
  }
}
