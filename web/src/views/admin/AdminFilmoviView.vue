<template>
  <main class="admin-container">
    <div class="header-akcije">
      <h1>Upravljanje filmovima</h1>
      <div class="header-gumbi">
        <Gumb vrsta="sekundarni" @click="exportiraj">Preuzmi CSV</Gumb>
        <RouterLink to="/admin/filmovi/novi">
          <Gumb>Dodaj novi film</Gumb>
        </RouterLink>
      </div>
    </div>

    <div class="filteri">
      <input v-model="pretraga" class="pretraga" placeholder="Pretraži po naslovu ili redatelju..." />
    </div>

    <div v-if="store.ucitava" class="status">
      <p>Učitavam popis filmova...</p>
    </div>

    <div v-else-if="store.greska" class="status error">
      <p>{{ store.greska }}</p>
      <Gumb @click="store.dohvatiSve">Pokušaj ponovo</Gumb>
    </div>

    <div v-else-if="store.movies.length === 0" class="status">
      <p>Nema dodanih filmova u bazi.</p>
    </div>

    <template v-else>
      <div v-if="paginirani.length === 0" class="status">
        <p>Nema filmova koji odgovaraju pretrazi.</p>
      </div>

      <div v-else class="tablica-wrapper">
        <table class="movie-table">
          <thead>
            <tr>
              <th>Naziv</th>
              <th>Redatelj</th>
              <th>Godina</th>
              <th>Akcije</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="movie in paginirani" :key="movie.id">
              <td>{{ movie.title }}</td>
              <td>{{ movie.director }}</td>
              <td>{{ movie.year }}</td>
              <td class="akcije-celija">
                <RouterLink :to="`/admin/filmovi/${movie.id}/uredi`">
                  <Gumb vrsta="sekundarni">Uredi</Gumb>
                </RouterLink>
                <Gumb vrsta="opasnost" @click="pitajBrisanje(movie)">Obriši</Gumb>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="ukupnoStranica > 1" class="paginacija">
        <Gumb vrsta="sekundarni" :onemoguceno="stranica <= 1" @click="stranica--">← Prethodna</Gumb>
        <span class="stranica-info">{{ stranica }} / {{ ukupnoStranica }}</span>
        <Gumb vrsta="sekundarni" :onemoguceno="stranica >= ukupnoStranica" @click="stranica++">Sljedeća →</Gumb>
      </div>
    </template>

    <PotvrdiModal
      :show="prikaziModal"
      title="Brisanje filma"
      :message="`Jeste li sigurni da želite obrisati film &quot;${odabraniFilm?.title}&quot;? Ova radnja se ne može poništiti.`"
      @confirm="potvrdiVisanje"
      @cancel="prikaziModal = false"
    />
  </main>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useMovieStore } from '@/stores/movieStore'
import type { Movie } from '@/types/movie'
import Gumb from '@/components/Gumb.vue'
import PotvrdiModal from '@/components/PotvrdiModal.vue'
import { downloadCSV } from '@/utils/csv'

const store = useMovieStore()

const pretraga = ref('')
const stranica = ref(1)
const PO_STRANICI = 10

// Reset stranice kad se mijenja pretraga
watch(pretraga, () => { stranica.value = 1 })

const filtrirani = computed(() => {
  const q = pretraga.value.toLowerCase()
  if (!q) return store.movies
  return store.movies.filter(
    (m) =>
      m.title.toLowerCase().includes(q) ||
      m.director.toLowerCase().includes(q),
  )
})

const ukupnoStranica = computed(() => Math.ceil(filtrirani.value.length / PO_STRANICI))

const paginirani = computed(() => {
  const pocetak = (stranica.value - 1) * PO_STRANICI
  return filtrirani.value.slice(pocetak, pocetak + PO_STRANICI)
})

// Modal za brisanje
const prikaziModal = ref(false)
const odabraniFilm = ref<Movie | null>(null)

function pitajBrisanje(film: Movie): void {
  odabraniFilm.value = film
  prikaziModal.value = true
}

async function potvrdiVisanje(): Promise<void> {
  if (!odabraniFilm.value) return
  await store.obrisiFilm(odabraniFilm.value.id)
  prikaziModal.value = false
  odabraniFilm.value = null
}

// CSV export
function exportiraj(): void {
  const redovi = filtrirani.value.map((m) => ({
    naslov: m.title,
    redatelj: m.director,
    godina: m.year,
  }))
  downloadCSV(redovi, 'filmovi.csv')
}

onMounted(() => {
  store.dohvatiSve()
})
</script>

<style scoped>
.admin-container {
  padding: 2rem;
}

.header-akcije {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.header-gumbi {
  display: flex;
  gap: 0.75rem;
  align-items: center;
}

.filteri {
  margin-bottom: 1.25rem;
}

.pretraga {
  width: 100%;
  max-width: 360px;
  padding: 0.5rem 0.875rem;
  background: var(--boja-pozadina);
  border: 1px solid var(--boja-rub);
  color: var(--boja-tekst);
  font-size: 0.875rem;
}

.pretraga:focus {
  outline: none;
  border-color: var(--boja-akcent);
}

.status {
  padding: 2rem;
  text-align: center;
  border: 1px solid var(--boja-rub);
  border-radius: 8px;
}

.error {
  color: #d9534f;
}

.tablica-wrapper {
  overflow-x: auto;
}

.movie-table {
  width: 100%;
  border-collapse: collapse;
}

.movie-table th,
.movie-table td {
  padding: 12px;
  border-bottom: 1px solid var(--boja-rub);
  text-align: left;
}

.movie-table th {
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--boja-tekst-mute);
}

.akcije-celija {
  display: flex;
  gap: 0.5rem;
}

.paginacija {
  display: flex;
  align-items: center;
  gap: 1rem;
  justify-content: center;
  margin-top: 1.5rem;
}

.stranica-info {
  font-size: 0.875rem;
  color: var(--boja-tekst-mute);
}
</style>
