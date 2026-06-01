import { api } from '@/services/api'
import type { WatchlistItem, WatchlistCreate, WatchlistUpdate } from '@/types/watchlist'

export async function dohvatiWatchlistu(): Promise<WatchlistItem[]> {
  const { data } = await api.get<WatchlistItem[]>('/watchlist/')
  return data
}

export async function dodajNaWatchlistu(tijelo: WatchlistCreate): Promise<WatchlistItem> {
  const { data } = await api.post<WatchlistItem>('/watchlist/', tijelo)
  return data
}

export async function azurirajStatus(movieId: number, tijelo: WatchlistUpdate): Promise<WatchlistItem> {
  const { data } = await api.patch<WatchlistItem>(`/watchlist/${movieId}`, tijelo)
  return data
}
