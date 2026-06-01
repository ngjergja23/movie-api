import { api } from '@/services/api'
import type { KorisnikPodaci } from '@/types/korisnik'

export interface KorisnikCreate {
  email: string
  password: string
  role: 'admin' | 'user'
}

export interface KorisnikUpdate {
  role?: 'admin' | 'user'
  is_active?: boolean
}

export async function dohvatiKorisnike(): Promise<KorisnikPodaci[]> {
  const { data } = await api.get<KorisnikPodaci[]>('/users/')
  return data
}

export async function kreirajKorisnika(body: KorisnikCreate): Promise<KorisnikPodaci> {
  const { data } = await api.post<KorisnikPodaci>('/users/', body)
  return data
}

export async function azurirajKorisnika(id: number, body: KorisnikUpdate): Promise<KorisnikPodaci> {
  const { data } = await api.patch<KorisnikPodaci>(`/users/${id}`, body)
  return data
}

export async function obrisiKorisnika(id: number): Promise<void> {
  await api.delete(`/users/${id}`)
}
