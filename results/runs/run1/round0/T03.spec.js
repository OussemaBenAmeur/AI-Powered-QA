const { test, expect } = require('@playwright/test');

test('T03 - Ajout d\'un produit', async ({ page }) => {
  // Étape 1 : Connexion
  await page.goto('/');
  
  // Remplissage du formulaire de connexion
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification que l'utilisateur est connecté et la section produits est visible
  await expect(page.locator('#products-section')).not.toHaveClass('hidden');
  await expect(page.locator('#welcome')).toContainText('Bienvenue, admin');

  // Étape 2 : Ajout d'un produit valide
  await page.fill('#product-name', 'Câble USB-C');
  await page.fill('#product-price', '15.00');
  await page.click('#save-btn');

  // Étape 3 : Vérification du résultat (Oracle)
  // Le message de succès doit être affiché
  await expect(page.locator('#message')).toContainText('Produit ajouté');

  // La liste des produits doit contenir le nouveau produit
  const productRow = page.locator('.product-row').filter({ hasText: 'Câble USB-C' });
  await expect(productRow).toBeVisible();

  // Le prix doit être affiché correctement avec deux décimales et l'unité TND
  const priceCell = await productRow.locator('.product-price').evaluate((el) => el.textContent);
  expect(priceCell).toContain('15.00');
  expect(priceCell).toContain('TND');
});
