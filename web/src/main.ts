import './styles/globalno.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import { useAuthStore } from '@/stores/auth'
import { useObavijestiStore } from '@/stores/obavijesti'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)

// Boot: obnovi auth stanje PRIJE routera — guard treba točno stanje
if (localStorage.getItem('access_token')) {
  try {
    await useAuthStore(pinia).dohvatiMene()
  } catch {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }
}

app.use(router)

// Globalni handler za neuhvaćene greške — prikazuje toast
app.config.errorHandler = (err) => {
  const poruka = err instanceof Error ? err.message : 'Neočekivana greška.'
  useObavijestiStore(pinia).greska(poruka)
}

app.mount('#app')
