import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as moviesService from '@/services/movies'
import type { Movie, MovieCreate } from '@/types/movie.ts'
import { useObavijestiStore } from '@/stores/obavijesti'

export const useMovieStore = defineStore('movieStore', () => {
  // 1. State - podatak u bazi
  const movies = ref<Movie[]>([]) // pocetno prazan niz

  const ucitava = ref<boolean>(false)
  const greska = ref<string | null>(null)

  // 2. Actions - metode koje mijenjaju stanje

  async function dohvatiSve(): Promise<void> {
    ucitava.value = true
    greska.value = null
    try {
      const data = await moviesService.dohvatiFilmove()
      movies.value = data
    } catch (e) {
      greska.value = 'Greška pri dohvaćanju filmova.'
      console.error(e) //
    } finally {
      ucitava.value = false
    }
  }

  async function kreirajFilm(noviFilm: MovieCreate): Promise<void> {
    const obavijesti = useObavijestiStore()

    try {
      const kreiraniFilm = await moviesService.kreirajFilm(noviFilm)
      movies.value.push(kreiraniFilm)
      obavijesti.uspjeh(`Film "${kreiraniFilm.title}" je uspješno dodan.`)
    } catch (e) {
      obavijesti.greska('Greška pri kreiranju filma.')
      console.error(e)
      throw e
    }
  }

  async function azurirajFilm(id: number, izmijenjeniPodaci: Partial<Movie>): Promise<void> {
    const obavijesti = useObavijestiStore()
    try {
      const azuriraniFilm = await moviesService.azurirajFilm(id, izmijenjeniPodaci)
      const index = movies.value.findIndex((film) => film.id === id)
      // Ako smo ga našli, zamjenjujemo ga novim podacima s backenda
      if (index !== -1) {
        movies.value[index] = azuriraniFilm
      }
      obavijesti.uspjeh(`Film "${azuriraniFilm.title}" je uspješno ažuriran.`)

    } catch (e) {
      obavijesti.greska('Greška pri ažuriranju filma.')
      console.error(e)
      throw e // Bacamo gresku dalje kako bi View (FilmoviFormaView) znao da je doslo do problema
    }
  }

  async function obrisiFilm(id: number): Promise<void> {
    // Filtriramo niz i ostavljamo samo filmove ciji ID nije onaj koji brisemo
    const obavijesti = useObavijestiStore()
    try {
      await moviesService.obrisiFilm(id)
      movies.value = movies.value.filter((film) => film.id !== id)
      obavijesti.uspjeh('Film je uspješno obrisan.')
    } catch (e) {
      obavijesti.greska('Greška pri brisanju filma.')
      console.error(e)
    }
  }

  // sve varijable i funkcije koje zelimo koristiti u komponentama
  return {
    movies,
    ucitava,
    greska,
    dohvatiSve,
    kreirajFilm,
    obrisiFilm,
    azurirajFilm,
  }
})
