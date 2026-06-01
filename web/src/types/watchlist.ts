import type { Movie } from '@/types/movie'

export type WatchlistStatus = 'to_watch' | 'watched'

export interface WatchlistItem {
  id: number
  user_id: number
  movie_id: number
  status: WatchlistStatus
  movie: Movie | null
}

export interface WatchlistCreate {
  movie_id: number
  status?: WatchlistStatus
}

export interface WatchlistUpdate {
  status: WatchlistStatus
}
