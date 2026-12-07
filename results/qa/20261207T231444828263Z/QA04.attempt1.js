const { test, expect } = require('@playwright/test');

test('QA04 - Validation du nom vide après nettoyage (EF-09)', async ({ page }) => {
  // Étape 1 : Se connecter
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');
  await expect(page.locator('#products-section')).toBeVisible();

  // Étape 2 : Remplir le champ 'Nom' avec uniquement des espaces
  await page.fill('#product-name', '   ');

  // Étape 3 : Remplir le champ 'Prix' avec une valeur valide
  await page.fill('#product-price', '10');

  // Étape 4 : Cliquer sur 'Ajouter'
  await page.click('#save-btn');

  // Vérification du résultat attendu
  // Le produit n'est pas enregistré et le message d'erreur est affiché
  await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');
  // Le message de succès doit rester caché car l'opération n'a pas réussi
  await expect(page.locator('#message')).toBeHidden();
});
