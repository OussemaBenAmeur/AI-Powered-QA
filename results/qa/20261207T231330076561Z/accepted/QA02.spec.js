const { test, expect } = require('@playwright/test');

test('QA02 - T12 - Ajout d\'un produit avec nom vide et espaces (EF-09)', async ({ page }) => {
  // Étape 1 : Se connecter avec 'admin' et 'admin123'
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Étape 2 : Remplir le champ Nom avec '   ' (trois espaces) et le champ Prix avec '10'
  await page.fill('#product-name', '   ');
  await page.fill('#product-price', '10');

  // Étape 3 : Clic sur le bouton 'Ajouter'
  await page.click('#save-btn');

  // Étape 4 : Vérifier l'affichage du message d'erreur
  await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');
  
  // Étape 5 : Vérifier que le produit n'a pas été ajouté à la liste (3 produits initiaux)
  await expect(page.locator('#product-list tr')).toHaveCount(3);
});
