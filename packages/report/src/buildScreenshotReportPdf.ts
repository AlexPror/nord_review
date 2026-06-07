import { jsPDF } from 'jspdf'
import type { ScreenshotItem } from '@nordreview/shared'

export interface ReportMeta {
  project?: string
  module?: string
  label?: string
  author?: string
}

function loadImage(dataUrl: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image()
    img.onload = () => resolve(img)
    img.onerror = reject
    img.src = dataUrl
  })
}

/** Build a single-page (or multi-image) PDF report from screenshots. */
export async function buildScreenshotReportPdf(
  items: ScreenshotItem[],
  meta: ReportMeta = {},
): Promise<Blob> {
  const doc = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' })
  const margin = 15
  const pageW = doc.internal.pageSize.getWidth()
  const pageH = doc.internal.pageSize.getHeight()
  const maxImgH = 180
  let y = margin

  doc.setFontSize(16)
  doc.text('NordReview — otchet', margin, y)
  y += 10

  doc.setFontSize(10)
  const lines = [
    meta.project ? `Obekt: ${meta.project}` : '',
    meta.module ? `Modul: ${meta.module}` : '',
    meta.label ? `Chertezh: ${meta.label}` : '',
    `Data: ${new Date().toISOString().slice(0, 10)}`,
    meta.author ? `Avtor: ${meta.author}` : '',
  ].filter(Boolean)

  for (const line of lines) {
    doc.text(line, margin, y)
    y += 6
  }
  y += 4

  for (const item of items) {
    const img = await loadImage(item.dataUrl)
    const imgW = pageW - margin * 2
    const scale = Math.min(imgW / img.width, maxImgH / img.height)
    const w = img.width * scale
    const h = img.height * scale

    if (y + h + 20 > pageH - margin) {
      doc.addPage()
      y = margin
    }

    const title = item.caption ?? `Str. ${item.pageNumber}`
    doc.setFontSize(10)
    doc.text(title, margin, y)
    y += 6
    doc.addImage(item.dataUrl, 'JPEG', margin, y, w, h)
    y += h + 12
  }

  if (items.length === 0) {
    doc.text('Net skrinshotov', margin, y)
  }

  doc.setFontSize(8)
  doc.text('NordFox · NordReview', margin, pageH - 10)

  return doc.output('blob')
}

export async function downloadReportPdf(blob: Blob, filename: string): Promise<void> {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

export async function shareReportPdf(blob: Blob, filename: string): Promise<boolean> {
  const file = new File([blob], filename, { type: 'application/pdf' })
  if (navigator.canShare?.({ files: [file] })) {
    await navigator.share({
      title: 'NordReview — отчёт',
      text: 'PDF-отчёт NordReview',
      files: [file],
    })
    return true
  }
  return false
}
