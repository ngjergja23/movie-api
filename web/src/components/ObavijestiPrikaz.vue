<template>
  <div class="obavijesti-omotac">
    <TransitionGroup name="toast">
      <div v-for="o in store.stavke" :key="o.id" class="toast" :class="o.vrsta">
        <span>{{ o.poruka }}</span>
        <button class="zatvori" @click="store.ukloni(o.id)">✕</button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup lang="ts">
import { useObavijestiStore } from '@/stores/obavijesti'

const store = useObavijestiStore()
</script>

<style scoped>
.obavijesti-omotac {
  position: fixed;
  bottom: 1.5rem;
  right: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  z-index: 9999;
}

.toast {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.85rem 1.1rem;
  border-radius: 8px;
  min-width: 260px;
  max-width: 380px;
  font-size: 0.92rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
}

.uspjeh {
  background: #1a3d2b;
  border: 1px solid #2e7d52;
  color: #6fcf97;
}

.greska {
  background: #3d1a1a;
  border: 1px solid #7d2e2e;
  color: #eb5757;
}

.info {
  background: #1a2a3d;
  border: 1px solid #2e4e7d;
  color: #56a0d3;
}

.zatvori {
  background: none;
  border: none;
  color: inherit;
  cursor: pointer;
  font-size: 0.85rem;
  opacity: 0.7;
  padding: 0;
  flex-shrink: 0;
}

.zatvori:hover {
  opacity: 1;
}

.toast-enter-active,
.toast-leave-active {
  transition: all 0.25s ease;
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateX(1rem);
}
</style>
