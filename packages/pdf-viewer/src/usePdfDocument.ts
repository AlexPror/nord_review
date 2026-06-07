import * as pdfjsLib from 'pdfjs-dist'
import { ref, shallowRef, type Ref } from 'vue'
import { logger } from '@nordreview/shared'

export function configurePdfWorker(workerUrl: string) {
  pdfjsLib.GlobalWorkerOptions.workerSrc = workerUrl
}

export function usePdfDocument(pdfUrl: Ref<string>) {
  const loading = ref(false)
  const error = ref<string | null>(null)
  const totalPages = ref(0)
  const currentPage = ref(1)
  const pdfDoc = shallowRef<pdfjsLib.PDFDocumentProxy | null>(null)
  let loadingTask: pdfjsLib.PDFDocumentLoadingTask | null = null

  async function load() {
    const url = pdfUrl.value
    if (!url) {
      pdfDoc.value = null
      totalPages.value = 0
      return
    }
    loading.value = true
    error.value = null
    try {
      if (loadingTask) {
        loadingTask.destroy()
        loadingTask = null
      }
      logger.info('PdfViewer', `Загрузка PDF: ${url}`)
      loadingTask = pdfjsLib.getDocument({ url, withCredentials: false })
      const doc = await loadingTask.promise
      pdfDoc.value = doc
      totalPages.value = doc.numPages
      currentPage.value = 1
      logger.info('PdfViewer', `PDF загружен: ${doc.numPages} стр.`)
    } catch (e) {
      logger.error('PdfViewer', 'Ошибка загрузки PDF', e)
      error.value = e instanceof Error ? e.message : 'Ошибка загрузки PDF'
      pdfDoc.value = null
      totalPages.value = 0
    } finally {
      loading.value = false
    }
  }

  async function renderPageToCanvas(
    pageNum: number,
    canvas: HTMLCanvasElement,
    scale: number,
  ): Promise<{ width: number; height: number }> {
    const doc = pdfDoc.value
    if (!doc) throw new Error('PDF not loaded')
    const page = await doc.getPage(pageNum)
    const viewport = page.getViewport({ scale })
    const ctx = canvas.getContext('2d')
    if (!ctx) throw new Error('Canvas 2D unavailable')
    canvas.width = Math.floor(viewport.width)
    canvas.height = Math.floor(viewport.height)
    await page.render({ canvasContext: ctx, viewport }).promise
    return { width: canvas.width, height: canvas.height }
  }

  async function capturePageImage(pageNum: number, scale = 2): Promise<string> {
    const canvas = document.createElement('canvas')
    await renderPageToCanvas(pageNum, canvas, scale)
    return canvas.toDataURL('image/jpeg', 0.85)
  }

  async function renderThumbnail(pageNum: number, targetWidth = 120): Promise<string> {
    const doc = pdfDoc.value
    if (!doc) return ''
    const page = await doc.getPage(pageNum)
    const base = page.getViewport({ scale: 1 })
    const scale = targetWidth / Math.max(1, base.width)
    const canvas = document.createElement('canvas')
    await renderPageToCanvas(pageNum, canvas, scale)
    return canvas.toDataURL('image/png')
  }

  function destroy() {
    if (loadingTask) {
      loadingTask.destroy()
      loadingTask = null
    }
    pdfDoc.value = null
  }

  return {
    loading,
    error,
    totalPages,
    currentPage,
    pdfDoc,
    load,
    renderPageToCanvas,
    capturePageImage,
    renderThumbnail,
    destroy,
  }
}

export type UsePdfDocumentReturn = ReturnType<typeof usePdfDocument>
