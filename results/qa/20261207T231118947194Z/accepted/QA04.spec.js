const { test, expect } = require('@playwright/test');

test('QA04 - T14 - Recherche insensible à la casse et aux espaces (EF-11)', async ({ page }) => {
  // Étape 1 : Se connecter avec 'admin' et 'admin123'
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification implicite de la connexion réussie (section produits visible)
  await expect(page.locator('#products-section')).toBeVisible();

  // Étape 2 : Remplir le champ de recherche avec 'SOURIS SANS FIL' (majuscules)
  await page.fill('#search', 'SOURIS SANS FIL');

  // Vérification : Le nombre de produits affichés doit être 1
  const rows = page.locator('#product-list tr');
  await expect(rows).toHaveCount(1);
  // Vérification : Le nom du produit affiché correspond bien
  await expect(rows.first().locator('.product-name')).toHaveText('Souris sans fil');
  // Vérification : Le message "Aucun produit trouvé" doit être masqué
  await expect(page.locator('#empty-message')).toBeHidden();

  // Étape 3 : Remplir le champ de recherche avec '  souris  ' (espaces et minuscules)
  await page.fill('#search', '  souris  ');

  // Vérification : Le nombre de produits affichés doit être 1
  await expect(rows).toHaveCount(1);
  // Vérification : Le nom du produit affiché correspond bien
  await expect(rows.first().locator('.product-name')).toHaveText('Souris sans fil');
  // Vérification : Le message "Aucun produit trouvé" doit être masqué
  await expect(page.locator('#empty-message')).toBeHidden();
});
