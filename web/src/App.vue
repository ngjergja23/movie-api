<template>
  <div v-if="layout === 'gost'" class="layout-gost">
    <RouterView />
  </div>

  <div v-else class="layout-aplikacija">
    <RouterView />
  </div>

  <ObavijestiPrikaz />
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, RouterView } from 'vue-router'
import ObavijestiPrikaz from '@/components/ObavijestiPrikaz.vue'

const route = useRoute()

const layout = computed(() => route.meta.layout ?? 'gost')
</script>

<style>
body {
  margin: 0;
  font-family: sans-serif;
  background-color: #121212;
  color: #ffffff;
}

.layout-gost {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
}

.layout-aplikacija {
  min-height: 100vh;
  padding: 20px;
}
</style>
