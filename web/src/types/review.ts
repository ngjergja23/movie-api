export interface Review {
  id: number
  user_id: number
  movie_id: number
  rating: number
  comment: string | null
}

export interface ReviewCreate {
  movie_id: number
  rating: number
  comment?: string | null
}
