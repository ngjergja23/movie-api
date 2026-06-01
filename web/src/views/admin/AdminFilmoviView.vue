<template>
  <main class="admin-container">
    <div class="header-akcije">
      <h1>Upravljanje filmovima</h1>
      <RouterLink to="/admin/filmovi/novi">
        <Gumb>Dodaj novi film</Gumb>
      </RouterLink>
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

    <div v-else>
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
          <tr v-for="movie in store.movies" :key="movie.id">
            <td>{{ movie.title }}</td>
            <td>{{ movie.director }}</td>
            <td>{{ movie.year }}</td>
            <td class="akcije-celija">
              <RouterLink :to="`/admin/filmovi/${movie.id}/uredi`">
                <Gumb vrsta="sekundarni">Uredi</Gumb>
              </RouterLink>
              <Gumb @click="obrisi(movie.id)" vrsta="opasnost">Obriši</Gumb>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </main>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useMovieStore } from '@/stores/movieStore'
import Gumb from '@/components/Gumb.vue'

const store = useMovieStore()

onMounted(() => {
  store.dohvatiSve()
})

async function obrisi(id: number) {
  await store.obrisiFilm(id)
}
</script>

<style scoped>
.admin-container {
  padding: 2rem;
}
.header-akcije {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}
.status {
  padding: 2rem;
  text-align: center;
  border: 1px solid #ccc;
  border-radius: 8px;
}
.error {
  color: #d9534f;
}
.movie-table {
  width: 100%;
  border-collapse: collapse;
}
.movie-table th,
.movie-table td {
  padding: 12px;
  border-bottom: 1px solid #333;
  text-align: left;
}
.akcije-celija {
  display: flex;
  gap: 0.5rem;
}
</style>
