interface FastApi422Detail {
  loc: string[]
  msg: string
  type: string
}

// parsira 422 ValidationError response iz apia u format koji je lakše koristiti u formama (field: errorMessage)
export function parseValidationErrors(
  data: { detail?: FastApi422Detail[] },
): Record<string, string> {
  const errors: Record<string, string> = {}
  if (Array.isArray(data?.detail)) {
    for (const err of data.detail) {
      const field = err.loc[err.loc.length - 1] ?? ''
      errors[field] = err.msg
    }
  }
  return errors
}
