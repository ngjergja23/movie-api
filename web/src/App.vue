<template>
  <div v-if="layout === 'gost'" class="layout-gost">
    <RouterView />
  </div>

  <div v-else class="layout-aplikacija">
    <nav class="navigacija">
      <RouterLink class="nav-brand" to="/">Filmoteka</RouterLink>

      <div class="nav-linkovi">
        <template v-if="auth.isAdmin">
          <RouterLink to="/admin/filmovi">Filmovi</RouterLink>
          <RouterLink to="/admin/korisnici">Korisnici</RouterLink>
        </template>
        <template v-else>
          <RouterLink to="/katalog">Katalog</RouterLink>
          <RouterLink to="/katalog/watchlist">Watchlista</RouterLink>
        </template>
      </div>

      <div class="nav-korisnik">
        <span class="nav-email">{{ auth.user?.email }}</span>
        <Gumb vrsta="sekundarni" @click="odjavi">Odjava</Gumb>
      </div>
    </nav>

    <main class="sadrzaj">
      <RouterView />
    </main>
  </div>

  <ObavijestiPrikaz />
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter, RouterView } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import ObavijestiPrikaz from '@/components/ObavijestiPrikaz.vue'
import Gumb from '@/components/Gumb.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const layout = computed(() => route.meta.layout ?? 'gost')

function odjavi(): void {
  auth.logout()
  router.push('/prijava')
}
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
  display: flex;
  flex-direction: column;
}
</style>

<style scoped>
.navigacija {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 0 2rem;
  height: 56px;
  background: var(--boja-povrsina, #1e1e1e);
  border-bottom: 1px solid var(--boja-rub, #333);
}

.nav-brand {
  font-family: var(--font-display, sans-serif);
  font-weight: 700;
  font-size: 1.1rem;
  text-decoration: none;
  color: var(--boja-tekst, #fff);
  letter-spacing: 0.05em;
  margin-right: 0.5rem;
}

.nav-linkovi {
  display: flex;
  gap: 1.25rem;
  flex: 1;
}

.nav-linkovi a {
  text-decoration: none;
  font-size: 0.85rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--boja-tekst-mute, #888);
  transition: color 0.15s;
}

.nav-linkovi a:hover,
.nav-linkovi a.router-link-active {
  color: var(--boja-tekst, #fff);
}

.nav-korisnik {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-left: auto;
}

.nav-email {
  font-size: 0.8rem;
  color: var(--boja-tekst-mute, #888);
}

.sadrzaj {
  flex: 1;
}
</style>
