<template>
  <main class="watchlist-container">
    <div class="zaglavlje">
      <h1>Moja watchlista</h1>
      <RouterLink to="/katalog">
        <Gumb vrsta="sekundarni">← Katalog</Gumb>
      </RouterLink>
    </div>

    <div v-if="stanje === 'ucitavanje'" class="status">
      <p>Učitavam watchlistu...</p>
    </div>

    <div v-else-if="stanje === 'greska'" class="status greska">
      <p>{{ porukaGreske }}</p>
      <Gumb @click="ucitaj">Pokušaj ponovo</Gumb>
    </div>

    <div v-else-if="stanje === 'prazno'" class="status">
      <p>Tvoja watchlista je prazna.</p>
      <RouterLink to="/katalog">
        <Gumb>Pregledaj katalog</Gumb>
      </RouterLink>
    </div>

    <div v-else>
      <table class="watchlist-tablica">
        <thead>
          <tr>
            <th>Naziv</th>
            <th>Redatelj</th>
            <th>Godina</th>
            <th>Status</th>
            <th>Akcija</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="stavka in stavke" :key="stavka.id">
            <td>{{ stavka.movie?.title ?? '—' }}</td>
            <td>{{ stavka.movie?.director ?? '—' }}</td>
            <td>{{ stavka.movie?.year ?? '—' }}</td>
            <td>
              <span :class="['status-badge', stavka.status]">
                {{ stavka.status === 'watched' ? 'Pogledano' : 'Za gledanje' }}
              </span>
            </td>
            <td>
              <div class="akcije-grupa">
                <Gumb
                  vrsta="sekundarni"
                  velicina="mali"
                  :ucitava="azuriranjePending.has(stavka.movie_id)"
                  @click="promijeniStatus(stavka)"
                >
                  {{ stavka.status === 'watched' ? 'Za gledanje' : 'Pogledano' }}
                </Gumb>
                <Gumb
                  v-if="stavka.status === 'watched'"
                  velicina="mali"
                  @click="otvoriReviewModal(stavka)"
                >
                  + Review
                </Gumb>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <ReviewModal
      :show="prikaziReviewModal"
      :film-id="odabraniFilmId"
      :film-naslov="odabraniFilmNaslov"
      @cancel="prikaziReviewModal = false"
      @success="zatoriReviewModalNaUspjeh"
    />
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import Gumb from '@/components/Gumb.vue'
import ReviewModal from '@/components/ReviewModal.vue'
import { dohvatiWatchlistu, azurirajStatus } from '@/services/watchlist'
import { useObavijestiStore } from '@/stores/obavijesti'
import type { WatchlistItem } from '@/types/watchlist'

type Stanje = 'ucitavanje' | 'greska' | 'prazno' | 'spremno'

const obavijesti = useObavijestiStore()

const stavke = ref<WatchlistItem[]>([])
const stanje = ref<Stanje>('ucitavanje')
const porukaGreske = ref('')
const azuriranjePending = ref<Set<number>>(new Set())
const prikaziReviewModal = ref(false)
const odabraniFilmId = ref(0)
const odabraniFilmNaslov = ref('')

async function ucitaj(): Promise<void> {
  stanje.value = 'ucitavanje'
  try {
    const podaci = await dohvatiWatchlistu()
    stavke.value = podaci
    stanje.value = podaci.length === 0 ? 'prazno' : 'spremno'
  } catch (e) {
    stanje.value = 'greska'
    porukaGreske.value = e instanceof Error ? e.message : 'Greška pri dohvaćanju watchliste.'
  }
}

async function promijeniStatus(stavka: WatchlistItem): Promise<void> {
  const noviStatus = stavka.status === 'to_watch' ? 'watched' : 'to_watch'
  azuriranjePending.value.add(stavka.movie_id)
  try {
    const azurirana = await azurirajStatus(stavka.movie_id, { status: noviStatus })
    const index = stavke.value.findIndex((s) => s.movie_id === stavka.movie_id)
    if (index !== -1) stavke.value[index] = azurirana
    obavijesti.uspjeh('Status ažuriran.')
  } catch {
    obavijesti.greska('Greška pri ažuriranju statusa.')
  } finally {
    azuriranjePending.value.delete(stavka.movie_id)
  }
}

function otvoriReviewModal(stavka: WatchlistItem): void {
  odabraniFilmId.value = stavka.movie_id
  odabraniFilmNaslov.value = stavka.movie?.title ?? 'Nepoznat film'
  prikaziReviewModal.value = true
}

function zatoriReviewModalNaUspjeh(): void {
  prikaziReviewModal.value = false
  ucitaj()
}

onMounted(ucitaj)
</script>

<style scoped>
.watchlist-container {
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
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.status.greska {
  color: #eb5757;
  border-color: #7d2e2e;
}

.watchlist-tablica {
  width: 100%;
  border-collapse: collapse;
}

.watchlist-tablica th,
.watchlist-tablica td {
  padding: 12px;
  border-bottom: 1px solid #333;
  text-align: left;
}

.status-badge {
  display: inline-block;
  padding: 0.2rem 0.6rem;
  border-radius: 4px;
  font-size: 0.8rem;
}

.status-badge.watched {
  background: #1a3d2b;
  color: #6fcf97;
  border: 1px solid #2e7d52;
}

.status-badge.to_watch {
  background: #1a2a3d;
  color: #56a0d3;
  border: 1px solid #2e4e7d;
}

.akcije-grupa {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}
</style>
