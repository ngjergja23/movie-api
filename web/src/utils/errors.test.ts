import { describe, it, expect } from 'vitest'
import { parseValidationErrors } from './errors'

describe('parseValidationErrors', () => {
  it('maps FastAPI 422 detail to field errors', () => {
    const data = {
      detail: [
        { loc: ['body', 'title'], msg: 'field required', type: 'missing' },
        { loc: ['body', 'year'], msg: 'invalid value', type: 'value_error' },
      ],
    }
    expect(parseValidationErrors(data)).toEqual({
      title: 'field required',
      year: 'invalid value',
    })
  })

  it('vraca prazan objekt za response bez detail', () => {
    expect(parseValidationErrors({})).toEqual({})
  })

  it('koristi zadnji element loc niza kao kljuc polja', () => {
    const data = {
      detail: [{ loc: ['body', 'director'], msg: 'too short', type: 'value_error' }],
    }
    expect(parseValidationErrors(data)).toEqual({ director: 'too short' })
  })

  it('vraca prazan objekt kad detail nije niz', () => {
    expect(parseValidationErrors({ detail: undefined })).toEqual({})
  })
})
