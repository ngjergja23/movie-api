<template>
  <Teleport to="body">
    <div v-if="show" class="modal-overlay" @click="$emit('cancel')" @keydown.esc="$emit('cancel')">
      <div class="modal" @click.stop role="dialog" :aria-label="title">
        <h3 class="modal-naslov">{{ title }}</h3>
        <p class="modal-poruka">{{ message }}</p>
        <div class="modal-akcije">
          <Gumb vrsta="sekundarni" @click="$emit('cancel')">Odustani</Gumb>
          <Gumb vrsta="opasnost" @click="$emit('confirm')">Potvrdi</Gumb>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import Gumb from '@/components/Gumb.vue'

defineProps<{
  show: boolean
  title: string
  message: string
}>()

defineEmits<{ confirm: []; cancel: [] }>()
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
  margin: 0 0 0.75rem;
  font-family: var(--font-display);
  font-size: 1.1rem;
}

.modal-poruka {
  margin: 0 0 1.5rem;
  color: var(--boja-tekst-mute);
  font-size: 0.9rem;
  line-height: 1.5;
}

.modal-akcije {
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
}
</style>
