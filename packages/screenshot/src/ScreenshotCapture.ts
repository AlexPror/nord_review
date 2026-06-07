import type { ScreenshotItem } from '@nordreview/shared'

export function newScreenshotId(): string {
  return `ss_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 8)}`
}

export function createScreenshotItem(
  dataUrl: string,
  documentKey: string,
  pageNumber: number,
  projectCode?: string,
): ScreenshotItem {
  return {
    id: newScreenshotId(),
    documentKey,
    pageNumber,
    dataUrl,
    createdAt: new Date().toISOString(),
    projectCode,
  }
}
