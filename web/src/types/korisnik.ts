export interface KorisnikPodaci {
  id: number
  username: string
  role: 'admin' | 'user'
  is_active: boolean
  club_id: number | null
}
