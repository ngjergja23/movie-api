// reusabilne funkcije za validaciju

export function neprazno(vrijednost: string): string | null {
  return vrijednost.trim() ? null : 'Polje je obavezno.'
}

export function validnaDuljina(vrijednost: string, min: number, max: number): string | null {
  const len = vrijednost.trim().length
  if (len < min) return `Minimalna duljina je ${min} znakova.`
  if (len > max) return `Maksimalna duljina je ${max} znakova.`
  return null
}

export function validnaGodina(vrijednost: number | ''): string | null {
  if (vrijednost === '') return 'Godina je obavezna.'
  const max = new Date().getFullYear() + 5
  if (vrijednost < 1888 || vrijednost > max) return `Godina mora biti između 1888 i ${max}.`
  return null
}
