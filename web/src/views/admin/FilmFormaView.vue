<template>
  <div class="pogled">
    <h1>{{ jeUredi ? 'Uredi film' : 'Novi film' }}</h1>

    <form class="forma" novalidate @submit.prevent="spremi">
      <FormaPolje oznaka="Naziv filma" v-model="title" :greska="greske.title" :obavezno="true" />
      <FormaPolje oznaka="Redatelj" v-model="director" :greska="greske.director" :obavezno="true" />
      <GodinePolje
        oznaka="Godina izdanja"
        v-model="year"
        :greska="greske.year"
        :obavezno="true"
      />

      <p v-if="globalnaGreska" class="globalna-greska">{{ globalnaGreska }}</p>

      <div class="akcije">
        <RouterLink to="/admin/filmovi">
          <Gumb vrsta="sekundarni">Odustani</Gumb>
        </RouterLink>
        <Gumb tip="submit" :ucitava="ucitava" :onemoguceno="imaGresaka">Spremi</Gumb>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, nextTick, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useMovieStore } from '@/stores/movieStore'
import FormaPolje from '@/components/FormaPolje.vue'
import GodinePolje from '@/components/GodinePolje.vue'
import Gumb from '@/components/Gumb.vue'
import { ApiGreska } from '@/services/api'
import { parseValidationErrors } from '@/utils/errors'
import { neprazno, validnaDuljina, validnaGodina } from '@/utils/validacija'

const route = useRoute()
const router = useRouter()
const store = useMovieStore()

const id = computed(() => {
  const p = route.params['id']
  return p ? Number(p) : null
})
const jeUredi = computed(() => id.value !== null)

const title = ref('')
const director = ref('')
const year = ref<number | ''>('')
const ucitava = ref(false)

const greske = ref({ title: '', director: '', year: '' })
const globalnaGreska = ref('')

// Briše grešku polja čim korisnik počne tipkati
watch(title, () => { greske.value.title = '' })
watch(director, () => { greske.value.director = '' })
watch(year, () => { greske.value.year = '' })

// Onemogući submit dok postoje prikazane greške
const imaGresaka = computed(() => Object.values(greske.value).some(Boolean))

onMounted(async () => {
  if (!jeUredi.value || !id.value) return

  const film = store.movies.find((m) => m.id === id.value)
  if (film) {
    title.value = film.title
    director.value = film.director
    year.value = film.year
  } else {
    await router.push('/admin/filmovi')
  }
})

function validiraj(): boolean {
  greske.value.title = neprazno(title.value) ?? validnaDuljina(title.value, 1, 255) ?? ''
  greske.value.director = neprazno(director.value) ?? validnaDuljina(director.value, 1, 255) ?? ''
  greske.value.year = validnaGodina(year.value) ?? ''

  return !Object.values(greske.value).some(Boolean)
}

async function spremi(): Promise<void> {
  if (!validiraj()) {
    // Fokus na prvo polje s greškom
    await nextTick()
    const prviInputSGreskom = document.querySelector('.input--greska') as HTMLElement
    prviInputSGreskom?.focus()
    return
  }

  ucitava.value = true
  globalnaGreska.value = ''

  try {
    const tijelo = {
      title: title.value.trim(),
      director: director.value.trim(),
      year: Number(year.value),
    }

    if (jeUredi.value && id.value) {
      await store.azurirajFilm(id.value, tijelo)
    } else {
      await store.kreirajFilm(tijelo)
    }

    await router.push('/admin/filmovi')
  } catch (e) {
    if (e instanceof ApiGreska) {
      if (e.status === 422) {
        const poljaGreske = parseValidationErrors(e as never)
        if (poljaGreske['title']) greske.value.title = poljaGreske['title']
        if (poljaGreske['director']) greske.value.director = poljaGreske['director']
        if (poljaGreske['year']) greske.value.year = poljaGreske['year']
      } else if (e.status === 409) {
        globalnaGreska.value = 'Film s tim naslovom i godinom već postoji.'
      } else {
        globalnaGreska.value = e.message
      }
    }
  } finally {
    ucitava.value = false
  }
}
</script>

<style scoped>
.pogled {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  max-width: 520px;
  margin: 0 auto;
  padding: 2rem;
}

.forma {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  padding: 2rem;
  background: var(--boja-povrsina, #1e1e1e);
  border: 1px solid var(--boja-rub, #333);
  border-radius: 8px;
}

.globalna-greska {
  color: #eb5757;
  font-size: 0.85rem;
  margin: 0;
}

.akcije {
  display: flex;
  gap: 1rem;
  margin-top: 0.5rem;
  justify-content: flex-end;
}
</style>
