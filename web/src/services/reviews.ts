import { api } from '@/services/api'
import type { Review, ReviewCreate } from '@/types/review'

export async function dodajReview(tijelo: ReviewCreate): Promise<Review> {
  const { data } = await api.post<Review>('/reviews/', tijelo)
  return data
}
