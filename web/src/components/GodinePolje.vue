<template>
  <div class="polje">
    <label :for="oznaka">
      {{ oznaka }}<span v-if="obavezno" class="obavezno">*</span>
    </label>
    <select
      :id="oznaka"
      :value="modelValue"
      :class="{ 'input--greska': greska }"
      @change="$emit('update:modelValue', Number(($event.target as HTMLSelectElement).value))"
    >
      <option value="" disabled>-- Odaberi godinu --</option>
      <option v-for="g in godine" :key="g" :value="g">{{ g }}</option>
    </select>
    <span v-if="greska" class="greska-tekst">{{ greska }}</span>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  oznaka: string
  modelValue: number | ''
  greska?: string
  obavezno?: boolean
}>()

defineEmits<{ 'update:modelValue': [value: number] }>()

const trenutnaGodina = new Date().getFullYear()
const maxGodina = Math.min(trenutnaGodina + 5, 2100)
const godine = Array.from({ length: maxGodina - 1887 }, (_, i) => maxGodina - i)
</script>

<style scoped>
.polje {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

label {
  margin-top: 0.85rem;
  font-size: 0.7rem;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--boja-tekst-mute);
}

.obavezno {
  color: var(--boja-akcent);
  margin-left: 0.2rem;
}

select {
  margin-bottom: 0.85rem;
  background: var(--boja-pozadina);
  border: 1px solid var(--boja-rub);
  color: var(--boja-tekst);
  padding: 0.625rem 0.875rem;
  transition: border-color var(--tranzicija);
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath fill='%23999' d='M6 8L0 0h12z'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 0.875rem center;
  padding-right: 2.5rem;
}

select:focus {
  outline: none;
  border-color: var(--boja-akcent);
}

select.input--greska {
  border-color: var(--boja-akcent);
}

.greska-tekst {
  font-size: 0.75rem;
  color: var(--boja-akcent);
}
</style>
