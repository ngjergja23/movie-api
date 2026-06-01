import { describe, it, expect } from 'vitest'
import { neprazno, validnaDuljina, validnaGodina } from './validacija'

describe('neprazno', () => {
  it('vraca null za nepraznu vrijednost', () => {
    expect(neprazno('Avatar')).toBeNull()
  })

  it('vraca poruku za prazan string', () => {
    expect(neprazno('')).toBe('Polje je obavezno.')
  })

  it('vraca poruku za string od samih razmaka', () => {
    expect(neprazno('   ')).toBe('Polje je obavezno.')
  })
})

describe('validnaDuljina', () => {
  it('vraca null za vrijednost unutar ogranicenja', () => {
    expect(validnaDuljina('Interstellar', 1, 255)).toBeNull()
  })

  it('vraca poruku za prekratak string', () => {
    expect(validnaDuljina('AB', 3, 10)).toBe('Minimalna duljina je 3 znakova.')
  })

  it('vraca poruku za predugacak string', () => {
    expect(validnaDuljina('Predugacak naslov', 1, 5)).toBe('Maksimalna duljina je 5 znakova.')
  })
})

describe('validnaGodina', () => {
  it('vraca null za valjanu godinu', () => {
    expect(validnaGodina(2000)).toBeNull()
  })

  it('vraca null za tekucu godinu', () => {
    expect(validnaGodina(new Date().getFullYear())).toBeNull()
  })

  it('vraca poruku za praznu vrijednost', () => {
    expect(validnaGodina('')).toBe('Godina je obavezna.')
  })

  it('odbija godinu prije 1888', () => {
    expect(validnaGodina(1887)).not.toBeNull()
  })

  it('odbija godinu daleko u buducnosti', () => {
    expect(validnaGodina(new Date().getFullYear() + 6)).not.toBeNull()
  })
})
