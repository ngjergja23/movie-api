import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

import PrijavaView from '@/views/PrijavaView.vue'
import NepoznatoView from '@/views/NepoznatoView.vue'
import AdminFilmoviView from '@/views/admin/AdminFilmoviView.vue'
import AdminKorisniciView from '@/views/admin/AdminKorisniciView.vue'
import FilmFormaView from '@/views/admin/FilmFormaView.vue'
import KorisnikKatalogView from '@/views/korisnik/KorisnikKatalogView.vue'
import KorisnikWatchlistView from '@/views/korisnik/KorisnikWatchlistView.vue'

// Proširujemo RouteMeta sučelje
// declare module 'vue-router' {
//   interface RouteMeta {
//     layout?: 'gost' | 'aplikacija'
//     javno?: boolean
//     uloga?: 'admin' | 'user'
//   }
// }

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: () => {
        const auth = useAuthStore()
        if (!auth.isAuthenticated) return '/prijava'
        return auth.isAdmin ? '/admin/filmovi' : '/katalog'
      },
    },
    {
      path: '/prijava',
      component: PrijavaView,
      meta: { layout: 'gost', javno: true },
    },
    // ADMIN SEKCIJA (dodaj/uredi filmove)
    {
      path: '/admin',
      meta: { layout: 'aplikacija', uloga: 'admin' },
      children: [
        { path: 'filmovi', component: AdminFilmoviView },
        { path: 'filmovi/novi', component: FilmFormaView },
        { path: 'filmovi/:id/uredi', component: FilmFormaView },
        { path: 'korisnici', component: AdminKorisniciView },
      ],
    },
    // KORISNIČKA SEKCIJA (katalog, recenzije i watchlist)
    {
      path: '/katalog',
      meta: { layout: 'aplikacija', uloga: 'user' },
      children: [
        { path: '', component: KorisnikKatalogView },
        { path: 'watchlist', component: KorisnikWatchlistView },
      ],
    },
    // 404 stranica za nepoznate URL-ove
    {
      path: '/:catchAll(.*)*',
      component: NepoznatoView,
      meta: { layout: 'gost', javno: true },
    },
  ],
})

// Route Guard presretač
router.beforeEach((to) => {
  const auth = useAuthStore()

  if (to.meta.javno) {
    if (auth.isAuthenticated) return auth.isAdmin ? '/admin/filmovi' : '/katalog'
    return true
  }

  if (!auth.isAuthenticated) return '/prijava'
  if (to.meta.uloga === 'admin' && !auth.isAdmin) return '/katalog'
  if (to.meta.uloga === 'user' && auth.isAdmin) return '/admin/filmovi'
  return true
})

export default router
