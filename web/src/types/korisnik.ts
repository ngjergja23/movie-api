export interface KorisnikPodaci {
  id: number
  email: string
  role: 'admin' | 'user'
  is_active: boolean
}
