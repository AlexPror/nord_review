import { MAX_TEXT_LENGTH } from './constants'

/** Strip control chars and limit length (Vue escapes on render). */
export function sanitizeDrawText(raw: string): string {
  return raw.replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g, '').trim().slice(0, MAX_TEXT_LENGTH)
}
