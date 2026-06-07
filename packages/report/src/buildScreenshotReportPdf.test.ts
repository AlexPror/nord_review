import { describe, expect, it } from 'vitest'
import { buildScreenshotReportPdf } from './buildScreenshotReportPdf'

describe('buildScreenshotReportPdf', () => {
  it('returns a PDF blob for empty basket', async () => {
    const blob = await buildScreenshotReportPdf([], { project: 'Demo' })
    expect(blob.type).toBe('application/pdf')
    expect(blob.size).toBeGreaterThan(100)
  })
})
