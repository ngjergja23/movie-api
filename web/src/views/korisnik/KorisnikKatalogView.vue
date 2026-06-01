<template>
  <main class="katalog-container">
    <div class="zaglavlje">
      <h1>Katalog filmova</h1>
      <RouterLink to="/katalog/watchlist">
        <Gumb vrsta="sekundarni">Moja watchlista</Gumb>
      </RouterLink>
    </div>

    <div v-if="stanje === 'ucitavanje'" class="status">
      <p>Učitavam filmove...</p>
    </div>

    <div v-else-if="stanje === 'greska'" class="status greska">
      <p>{{ porukaGreske }}</p>
      <Gumb @click="ucitaj">Pokušaj ponovo</Gumb>
    </div>

    <div v-else-if="stanje === 'prazno'" class="status">
      <p>Nema dostupnih filmova u katalogu.</p>
    </div>

    <div v-else class="filmovi-mreza">
      <div v-for="film in filmovi" :key="film.id" class="film-kartica">
        <div class="film-info">
          <h3>{{ film.title }}</h3>
          <p class="redatelj">{{ film.director }}</p>
          <p class="godina">{{ film.year }}</p>
        </div>
        <Gumb :ucitava="dodavanjePending.has(film.id)" @click="dodajNaListu(film)">
          + Watchlista
        </Gumb>
      </div>
    </div>
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import Gumb from '@/components/Gumb.vue'
import { dohvatiFilmove } from '@/services/movies'
import { dodajNaWatchlistu } from '@/services/watchlist'
import { useObavijestiStore } from '@/stores/obavijesti'
import type { Movie } from '@/types/movie'

type Stanje = 'ucitavanje' | 'greska' | 'prazno' | 'spremno'

const obavijesti = useObavijestiStore()

const filmovi = ref<Movie[]>([])
const stanje = ref<Stanje>('ucitavanje')
const porukaGreske = ref('')
const dodavanjePending = ref<Set<number>>(new Set())

async function ucitaj(): Promise<void> {
  stanje.value = 'ucitavanje'
  try {
    const podaci = await dohvatiFilmove()
    filmovi.value = podaci
    stanje.value = podaci.length === 0 ? 'prazno' : 'spremno'
  } catch (e) {
    stanje.value = 'greska'
    porukaGreske.value = e instanceof Error ? e.message : 'Greška pri dohvaćanju filmova.'
  }
}

async function dodajNaListu(film: Movie): Promise<void> {
  dodavanjePending.value.add(film.id)
  try {
    await dodajNaWatchlistu({ movie_id: film.id })
    obavijesti.uspjeh(`"${film.title}" dodano na watchlistu.`)
  } catch {
    obavijesti.greska('Greška pri dodavanju na watchlistu.')
  } finally {
    dodavanjePending.value.delete(film.id)
  }
}

onMounted(ucitaj)
</script>

<style scoped>
.katalog-container {
  padding: 2rem;
}

.zaglavlje {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.status {
  padding: 2rem;
  text-align: center;
  border: 1px solid #333;
  border-radius: 8px;
}

.status.greska {
  color: #eb5757;
  border-color: #7d2e2e;
}

.filmovi-mreza {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 1.25rem;
}

.film-kartica {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 1rem;
  padding: 1.25rem;
  border: 1px solid var(--boja-rub, #333);
  border-radius: 8px;
  background: var(--boja-povrsina, #1e1e1e);
}

.film-info h3 {
  margin: 0 0 0.25rem;
  font-size: 1rem;
}

.redatelj,
.godina {
  margin: 0;
  font-size: 0.85rem;
  color: var(--boja-tekst-mute, #888);
}
</style>
