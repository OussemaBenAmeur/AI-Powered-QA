const { test, expect } = require('@playwright/test');

test('QA03 - T13 - Modification d\'un produit avec prix négatif (EF-10)', async ({ page }) => {
  // Lorsque je me connecte avec des identifiants valides
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');
  
  // Alors la section des produits est affichée
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#login-section')).toBeHidden();
  
  // Lorsque je modifie un produit avec un prix négatif
  await page.locator('#product-list tr').filter({ hasText: 'Clavier mécanique' }).getByRole('button', { name: 'Modifier' }).click();
  
  // Le formulaire est rempli et le bouton devient Enregistrer
  await expect(page.locator('#product-name')).toHaveValue('Clavier mécanique');
  await expect(page.locator('#product-price')).toHaveValue('89.9');
  await expect(page.locator('#save-btn')).toHaveText('Enregistrer');
  
  // Je remplis le prix avec une valeur négative
  await page.fill('#product-price', '-10');
  
  // Je clique sur Enregistrer
  await page.click('#save-btn');
  
  // Alors le message d'erreur est affiché
  await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');
  
  // Et le produit ne doit pas être modifié dans la liste
  await expect(page.locator('#product-list tr').filter({ hasText: 'Clavier mécanique' })).toHaveCount(1);
  await expect(page.locator('#product-list tr').filter({ hasText: 'Clavier mécanique' }).locator('.product-price')).toHaveText('89.90 TND');
});
