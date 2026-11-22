const { test, expect } = require('@playwright/test');

test('T04 - Modification d\'un produit', async ({ page }) => {
  // Étape 1 : Connexion
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification de la connexion réussie (EF-02)
  expect(await page.isHidden('#login-section')).toBe(true);
  expect(await page.isVisible('#products-section')).toBe(true);
  expect(await page.textContent('#welcome')).toContain('admin');

  // Étape 2 : Sélectionner un produit à modifier (ex: Clavier mécanique, ID=1)
  await page.waitForSelector('.product-row[data-id="1"]');
  await page.click('.edit-btn');

  // Vérification de l'état du formulaire en mode édition (EF-07)
  expect(await page.textContent('#form-title')).toBe('Modifier le produit');
  expect(await page.textContent('#save-btn')).toBe('Enregistrer');
  expect(await page.isHidden('#cancel-btn')).toBe(false);

  // Étape 3 : Modifier les valeurs (Nom et Prix)
  await page.fill('#product-name', 'Clavier mécanique révisé');
  await page.fill('#product-price', '95.00');

  // Étape 4 : Enregistrer la modification
  await page.click('#save-btn');

  // Vérification du message de succès (EF-07)
  expect(await page.textContent('#message')).toBe('Produit modifié');

  // Étape 5 : Vérifier que les nouvelles valeurs sont affichées dans la liste
  const row = await page.locator('.product-row[data-id="1"]');
  const newName = await row.locator('.product-name').textContent();
  const newPrice = await row.locator('.product-price').textContent();

  expect(newName).toBe('Clavier mécanique révisé');
  expect(newPrice).toContain('95.00 TND');
});
