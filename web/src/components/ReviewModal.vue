<template>
  <Teleport to="body">
    <div v-if="show" class="modal-overlay" @click="$emit('cancel')" @keydown.esc="$emit('cancel')">
      <div class="modal" @click.stop role="dialog" aria-label="Dodaj review">
        <h3 class="modal-naslov">Dodaj review za "{{ filmNaslov }}"</h3>

        <div class="forma-grupa">
          <label for="ocjena">Ocjena (1-10)</label>
          <input
            id="ocjena"
            v-model.number="ocjena"
            type="number"
            min="1"
            max="10"
            step="1"
            class="forma-input"
            placeholder="Unesite ocjenu"
          />
          <span class="ocjena-ispis" v-if="ocjena">{{ ocjena }}/10</span>
        </div>

        <div class="forma-grupa">
          <label for="komentar">Komentar (opciono)</label>
          <textarea
            id="komentar"
            v-model="komentar"
            class="forma-textarea"
            placeholder="Napišite svoj komentar..."
            rows="4"
          />
        </div>

        <div class="greska" v-if="porukaGreske">{{ porukaGreske }}</div>

        <div class="modal-akcije">
          <Gumb vrsta="sekundarni" @click="$emit('cancel')" :onemoguceno="ucitava">
            Odustani
          </Gumb>
          <Gumb :ucitava="ucitava" @click="podnesi">Dodaj review</Gumb>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import Gumb from '@/components/Gumb.vue'
import { dodajReview } from '@/services/reviews'
import { useObavijestiStore } from '@/stores/obavijesti'

const props = defineProps<{
  show: boolean
  filmId: number
  filmNaslov: string
}>()

const emit = defineEmits<{
  cancel: []
  success: []
}>()

const obavijesti = useObavijestiStore()

const ocjena = ref<number | null>(null)
const komentar = ref('')
const ucitava = ref(false)
const porukaGreske = ref('')

async function podnesi(): Promise<void> {
  porukaGreske.value = ''

  if (ocjena.value === null || ocjena.value < 1 || ocjena.value > 10) {
    porukaGreske.value = 'Molimo unesite valjanu ocjenu od 1 do 10.'
    return
  }

  if (!Number.isInteger(ocjena.value)) {
    porukaGreske.value = 'Ocjena mora biti cijeli broj (npr. 7, ne 7.5).'
    return
  }

  ucitava.value = true
  try {
    await dodajReview({
      movie_id: props.filmId,
      rating: ocjena.value,
      comment: komentar.value || null,
    })
    obavijesti.uspjeh('Review je uspješno dodan.')
    emit('success')
  } catch (e) {
    let poruka = 'Greška pri dodavanju reviewa.'
    if (e instanceof Error) {
      if (e.message.includes('409') || e.message.includes('conflict')) {
        poruka = 'Već ste recenzirali ovaj film.'
      } else if (e.message.includes('403') || e.message.includes('forbidden')) {
        poruka = 'Trebali ste pogledati film prije nego što ga recenzirate.'
      } else if (e.message.includes('400') || e.message.includes('bad_request')) {
        poruka = 'Film nije na vašoj watchlisti.'
      } else {
        poruka = e.message
      }
    }
    porukaGreske.value = poruka
    obavijesti.greska(poruka)
  } finally {
    ucitava.value = false
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: var(--boja-povrsina);
  border: 1px solid var(--boja-rub);
  border-radius: 8px;
  padding: 2rem;
  max-width: 420px;
  width: 90%;
}

.modal-naslov {
  margin: 0 0 1.5rem;
  font-family: var(--font-display);
  font-size: 1.1rem;
}

.forma-grupa {
  margin-bottom: 1.25rem;
}

.forma-grupa label {
  display: block;
  margin-bottom: 0.5rem;
  font-size: 0.85rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--boja-tekst-mute);
}

.forma-input,
.forma-textarea {
  width: 100%;
  padding: 0.625rem 0.75rem;
  background: var(--boja-pozadina);
  border: 1px solid var(--boja-rub);
  color: var(--boja-tekst);
  font-family: inherit;
  font-size: 0.9rem;
  border-radius: 4px;
}

.forma-input:focus,
.forma-textarea:focus {
  outline: none;
  border-color: var(--boja-akcent);
  box-shadow: 0 0 0 2px rgba(var(--boja-akcent-rgb), 0.1);
}

.forma-textarea {
  resize: vertical;
}

.ocjena-ispis {
  display: block;
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: var(--boja-akcent);
  font-weight: 600;
}

.greska {
  margin-bottom: 1rem;
  padding: 0.75rem;
  background: rgba(217, 83, 79, 0.1);
  border: 1px solid #d9534f;
  border-radius: 4px;
  color: #d9534f;
  font-size: 0.85rem;
}

.modal-akcije {
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
}
</style>
