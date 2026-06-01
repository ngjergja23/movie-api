import { test, expect } from '@playwright/test'

// Credentials from seed.py
const ADMIN = { email: 'admin@filmoteka.com', password: 'admin123' }
const USER = { email: 'pero@primjer.com', password: 'user123' }

test.beforeEach(async ({ page }) => {
  // Očisti localStorage prije svakog testa da nema ostataka sesije
  await page.goto('/prijava')
  await page.evaluate(() => localStorage.clear())
  await page.reload()
})

test('neprijavljen korisnik se preusmjerava na /prijava', async ({ page }) => {
  await page.goto('/')
  await expect(page).toHaveURL('/prijava')
})

test('prijava admina preusmjerava na /admin/filmovi', async ({ page }) => {
  await page.fill('[data-testid="username"]', ADMIN.email)
  await page.fill('[data-testid="password"]', ADMIN.password)
  await page.click('[data-testid="submit"]')

  await expect(page).toHaveURL('/admin/filmovi')
  await expect(page.getByRole('heading', { name: 'Upravljanje filmovima' })).toBeVisible()
})

test('prijava korisnika preusmjerava na /katalog', async ({ page }) => {
  await page.fill('[data-testid="username"]', USER.email)
  await page.fill('[data-testid="password"]', USER.password)
  await page.click('[data-testid="submit"]')

  await expect(page).toHaveURL('/katalog')
  await expect(page.getByRole('heading', { name: 'Katalog filmova' })).toBeVisible()
})

test('pogresna lozinka prikazuje poruku greske', async ({ page }) => {
  await page.fill('[data-testid="username"]', ADMIN.email)
  await page.fill('[data-testid="password"]', 'krivolozinka')
  await page.click('[data-testid="submit"]')

  await expect(page.getByText('Pogrešan username ili lozinka')).toBeVisible()
  await expect(page).toHaveURL('/prijava')
})

test('vec prijavljen korisnik se preusmjerava s /prijava', async ({ page }) => {
  // Prijava
  await page.fill('[data-testid="username"]', USER.email)
  await page.fill('[data-testid="password"]', USER.password)
  await page.click('[data-testid="submit"]')
  await expect(page).toHaveURL('/katalog')

  // Pokušaj otvoriti /prijava direktno
  await page.goto('/prijava')
  await expect(page).toHaveURL('/katalog')
})
