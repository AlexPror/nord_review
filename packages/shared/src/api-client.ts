import type { ApiErrorBody, NavMeta } from './types'
import { logger } from './logger'

function isLocalhostUrl(url: string): boolean {
  return /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?\/?$/i.test(url.trim())
}

/** Same-origin /api (Vite proxy) when opened from phone; direct URL on PC. */
const baseUrl = (): string => {
  const env = (import.meta as ImportMeta & { env?: { VITE_API_BASE_URL?: string } }).env
    ?.VITE_API_BASE_URL?.trim()
  if (!env) return ''
  if (typeof window !== 'undefined') {
    const pageHost = window.location.hostname
    const pageIsLocal =
      pageHost === 'localhost' || pageHost === '127.0.0.1' || pageHost === '[::1]'
    if (isLocalhostUrl(env) && !pageIsLocal) {
      logger.debug(
        'ApiClient',
        `Phone/LAN: use /api proxy (not ${env} on device)`,
      )
      return ''
    }
  }
  return env.replace(/\/$/, '')
}

export class NordReviewApiError extends Error {
  code: string
  requestId: string

  constructor(code: string, message: string, requestId: string) {
    super(message)
    this.name = 'NordReviewApiError'
    this.code = code
    this.requestId = requestId
  }
}

async function parseError(res: Response): Promise<NordReviewApiError> {
  let body: ApiErrorBody | null = null
  try {
    body = (await res.json()) as ApiErrorBody
  } catch {
    /* ignore */
  }
  const code = body?.error?.code ?? 'HTTP_ERROR'
  const message =
    body?.error?.message ?? `Ошибка сервера (${res.status}). Попробуйте позже.`
  const requestId =
    body?.error?.requestId ?? res.headers.get('X-Request-Id') ?? 'req_unknown'
  return new NordReviewApiError(code, message, requestId)
}

async function apiFetch(path: string, init?: RequestInit): Promise<Response> {
  const url = `${baseUrl()}${path}`
  const method = init?.method ?? 'GET'
  const t0 = performance.now()
  logger.debug('ApiClient', `${method} ${path}`)
  try {
    const res = await fetch(url, init)
    const ms = (performance.now() - t0).toFixed(0)
    const rid = res.headers.get('X-Request-Id') ?? '—'
    if (res.ok) {
      logger.info('ApiClient', `${method} ${path} → ${res.status} (${ms} ms, ${rid})`)
    } else {
      logger.warn('ApiClient', `${method} ${path} → ${res.status} (${ms} ms, ${rid})`)
    }
    return res
  } catch (e) {
    const ms = (performance.now() - t0).toFixed(0)
    logger.error('ApiClient', `${method} ${path} failed (${ms} ms)`, e)
    throw e
  }
}

export async function fetchNav(token: string): Promise<NavMeta> {
  logger.info('ApiClient', `fetchNav token=${token}`)
  const res = await apiFetch(`/api/nav/${encodeURIComponent(token)}`)
  if (!res.ok) throw await parseError(res)
  const data = (await res.json()) as NavMeta
  logger.debug('ApiClient', `fetchNav ok: ${data.label} / ${data.module}`)
  return data
}

export function pdfUrlForToken(token: string): string {
  const url = `${baseUrl()}/api/doc/${encodeURIComponent(token)}/pdf`
  logger.debug('ApiClient', `pdfUrlForToken: ${url}`)
  return url
}

export async function checkHealth(): Promise<{ status: string }> {
  const res = await apiFetch('/api/health')
  if (!res.ok) throw await parseError(res)
  return res.json() as Promise<{ status: string }>
}
