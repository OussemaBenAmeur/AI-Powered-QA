const { test, expect } = require('@playwright/test');

test('QA01 - T11 - Connexion avec identifiant contenant des espaces (EF-01, EF-03)', async ({ page }) => {
  // Étape 1 : Connexion réussie avec identifiant contenant un espace en fin
  await page.goto('/');
  await page.fill('#username', 'admin ');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');
  
  // Vérification : Connexion acceptée et message d'accueil correct
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#login-section')).toBeHidden();
  await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');

  // Étape 2 : Connexion réussie avec identifiant contenant un espace en début
  await page.goto('/');
  await page.fill('#username', ' admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');
  
  // Vérification : Connexion acceptée et message d'accueil correct
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#login-section')).toBeHidden();
  await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');

  // Étape 3 : Connexion refusée avec identifiant contenant un espace et mot de passe incorrect
  await page.goto('/');
  await page.fill('#username', 'admin ');
  await page.fill('#password', 'mauvais');
  await page.click('#login-btn');
  
  // Vérification : Connexion refusée et message d'erreur correct
  await expect(page.locator('#login-error')).toHaveText('Identifiants invalides');
  await expect(page.locator('#products-section')).toBeHidden();
});
