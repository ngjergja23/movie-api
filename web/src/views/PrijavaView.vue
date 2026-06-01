<template>
  <div class="login-page">
    <h1>Prijava</h1>
    <form @submit.prevent="handleLogin">
      <FormaPolje oznaka="Username" v-model="username" data-testid="username" />
      <FormaPolje oznaka="Lozinka" v-model="password" vrsta="password" data-testid="password" />

      <p v-if="error" class="error-msg">{{ error }}</p>

      <Gumb tip="submit" data-testid="submit">Prijavi se</Gumb>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import FormaPolje from '@/components/FormaPolje.vue'
import Gumb from '@/components/Gumb.vue'

const auth = useAuthStore()
const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')

async function handleLogin(): Promise<void> {
  try {
    error.value = ''
    await auth.login(username.value, password.value)
    router.replace('/')
  } catch {
    error.value = 'Pogrešan username ili lozinka'
  }
}
</script>

<style scoped>
.login-page {
  max-width: 400px;
  margin: 4rem auto;
  padding: 2rem;
  background: var(--boja-povrsina);
  border: 1px solid var(--boja-rub);
  border-radius: 8px;
}

.error-msg {
  color: var(--boja-akcent);
  font-size: 0.85rem;
  margin-top: 0.5rem;
}
</style>
