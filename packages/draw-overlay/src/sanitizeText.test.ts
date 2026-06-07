import { describe, expect, it } from 'vitest'
import { sanitizeDrawText } from './sanitizeText'

describe('sanitizeDrawText', () => {
  it('strips control characters', () => {
    expect(sanitizeDrawText('hello\x00world')).toBe('helloworld')
  })

  it('truncates long text', () => {
    expect(sanitizeDrawText('a'.repeat(600)).length).toBe(500)
  })
})
