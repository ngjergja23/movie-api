<template>
  <main class="admin-container">
    <div class="header-akcije">
      <h1>Upravljanje korisnicima</h1>
    </div>

    <div class="filteri">
      <input v-model="pretraga" class="pretraga" placeholder="Pretraži po emailu..." />
    </div>

    <div v-if="ucitava" class="status">
      <p>Učitavam popis korisnika...</p>
    </div>

    <div v-else-if="greska" class="status error">
      <p>{{ greska }}</p>
      <Gumb @click="ucitaj">Pokušaj ponovo</Gumb>
    </div>

    <div v-else-if="korisnici.length === 0" class="status">
      <p>Nema korisnika u bazi.</p>
    </div>

    <template v-else>
      <div v-if="paginirani.length === 0" class="status">
        <p>Nema korisnika koji odgovaraju pretrazi.</p>
      </div>

      <div v-else class="tablica-wrapper">
        <table class="korisnici-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Email</th>
              <th>Uloga</th>
              <th>Status</th>
              <th>Akcije</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="k in paginirani" :key="k.id">
              <td>{{ k.id }}</td>
              <td>{{ k.email }}</td>
              <td>
                <span :class="['badge', k.role === 'admin' ? 'badge-admin' : 'badge-user']">
                  {{ k.role }}
                </span>
              </td>
              <td>
                <span :class="['badge', k.is_active ? 'badge-aktivan' : 'badge-neaktivan']">
                  {{ k.is_active ? 'Aktivan' : 'Neaktivan' }}
                </span>
              </td>
              <td class="akcije-celija">
                <Gumb
                  vrsta="sekundarni"
                  velicina="mali"
                  :ucitava="toggleId === k.id"
                  @click="toggleAktivan(k)"
                >
                  {{ k.is_active ? 'Deaktiviraj' : 'Aktiviraj' }}
                </Gumb>
                <Gumb vrsta="opasnost" velicina="mali" @click="pitajBrisanje(k)">Obriši</Gumb>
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
      title="Brisanje korisnika"
      :message="`Jeste li sigurni da želite obrisati korisnika &quot;${odabraniKorisnik?.email}&quot;? Ova radnja se ne može poništiti.`"
      @confirm="potvrdiObrisanje"
      @cancel="prikaziModal = false"
    />
  </main>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useObavijestiStore } from '@/stores/obavijesti'
import { useAuthStore } from '@/stores/auth'
import type { KorisnikPodaci } from '@/types/korisnik'
import { dohvatiKorisnike, azurirajKorisnika, obrisiKorisnika } from '@/services/korisnici'
import Gumb from '@/components/Gumb.vue'
import PotvrdiModal from '@/components/PotvrdiModal.vue'

const obavijesti = useObavijestiStore()
const auth = useAuthStore()

const korisnici = ref<KorisnikPodaci[]>([])
const ucitava = ref(false)
const greska = ref<string | null>(null)
const toggleId = ref<number | null>(null)

const pretraga = ref('')
const stranica = ref(1)
const PO_STRANICI = 10

watch(pretraga, () => { stranica.value = 1 })

const filtrirani = computed(() => {
  const q = pretraga.value.toLowerCase()
  if (!q) return korisnici.value
  return korisnici.value.filter((k) => k.email.toLowerCase().includes(q))
})

const ukupnoStranica = computed(() => Math.ceil(filtrirani.value.length / PO_STRANICI))

const paginirani = computed(() => {
  const pocetak = (stranica.value - 1) * PO_STRANICI
  return filtrirani.value.slice(pocetak, pocetak + PO_STRANICI)
})

async function ucitaj(): Promise<void> {
  ucitava.value = true
  greska.value = null
  try {
    korisnici.value = await dohvatiKorisnike()
  } catch {
    greska.value = 'Greška pri dohvaćanju korisnika.'
  } finally {
    ucitava.value = false
  }
}

async function toggleAktivan(k: KorisnikPodaci): Promise<void> {
  if (k.id === auth.user?.id) {
    obavijesti.greska('Ne možete mijenjati vlastiti račun.')
    return
  }
  toggleId.value = k.id
  try {
    const azuriran = await azurirajKorisnika(k.id, { is_active: !k.is_active })
    const idx = korisnici.value.findIndex((x) => x.id === k.id)
    if (idx !== -1) korisnici.value[idx] = azuriran
    obavijesti.uspjeh(`Korisnik ${azuriran.email} je ${azuriran.is_active ? 'aktiviran' : 'deaktiviran'}.`)
  } catch {
    obavijesti.greska('Greška pri ažuriranju korisnika.')
  } finally {
    toggleId.value = null
  }
}

const prikaziModal = ref(false)
const odabraniKorisnik = ref<KorisnikPodaci | null>(null)

function pitajBrisanje(k: KorisnikPodaci): void {
  odabraniKorisnik.value = k
  prikaziModal.value = true
}

async function potvrdiObrisanje(): Promise<void> {
  if (!odabraniKorisnik.value) return
  try {
    await obrisiKorisnika(odabraniKorisnik.value.id)
    korisnici.value = korisnici.value.filter((k) => k.id !== odabraniKorisnik.value!.id)
    obavijesti.uspjeh(`Korisnik ${odabraniKorisnik.value.email} je obrisan.`)
  } catch {
    obavijesti.greska('Greška pri brisanju korisnika.')
  } finally {
    prikaziModal.value = false
    odabraniKorisnik.value = null
  }
}

onMounted(ucitaj)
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

.korisnici-table {
  width: 100%;
  border-collapse: collapse;
}

.korisnici-table th,
.korisnici-table td {
  padding: 12px;
  border-bottom: 1px solid var(--boja-rub);
  text-align: left;
}

.korisnici-table th {
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--boja-tekst-mute);
}

.badge {
  display: inline-block;
  padding: 0.2rem 0.55rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.badge-admin { background: #3a3a6e; color: #a0a0ff; }
.badge-user  { background: #1e3a2e; color: #4caf80; }
.badge-aktivan   { background: #1e3a2e; color: #4caf80; }
.badge-neaktivan { background: #3a1e1e; color: #d9534f; }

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
