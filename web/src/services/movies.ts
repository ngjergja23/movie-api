import { api } from '@/services/api'
import type { Movie, MovieCreate } from '@/types/movie'

export async function dohvatiFilmove(): Promise<Movie[]> {
  const { data } = await api.get<Movie[]>('/movies/')
  return data
}

export async function kreirajFilm(tijelo: MovieCreate): Promise<Movie> {
  const { data } = await api.post<Movie>('/movies/', tijelo)
  return data
}

export async function azurirajFilm(id: number, tijelo: Partial<Movie>): Promise<Movie> {
  const { data } = await api.patch<Movie>(`/movies/${id}`, tijelo)
  return data
}

export async function obrisiFilm(id: number): Promise<void> {
  await api.delete(`/movies/${id}`)
}
