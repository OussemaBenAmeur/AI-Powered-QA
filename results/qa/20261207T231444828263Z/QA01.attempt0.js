const { test, expect } = require('@playwright/test');

test('QA01 - Gestion de la session persistante après rechargement (EF-04, EF-06)', async ({ page }) => {
  // Lorsque je me connecte avec des identifiants valides
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');
  
  // Alors la section des produits est affichée et le message de bienvenue apparaît
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#login-section')).toBeHidden();
  await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');

  // Lorsque j'ajoute un produit
  await page.fill('#product-name', 'Test Session');
  await page.fill('#product-price', '99.99');
  await page.click('#save-btn');
  
  // Alors le message de succès apparaît
  await expect(page.locator('#message')).toHaveText('Produit ajouté');
  
  // Et le produit apparaît dans la liste
  await expect(page.locator('#product-list')).toContainText('Test Session');
  await expect(page.locator('.product-price')).toContainText('99.99 TND');

  // Lorsque je recharge la page
  await page.reload();

  // Alors le produit 'Test Session' est toujours présent dans la liste (persistance localStorage)
  await expect(page.locator('#product-list')).toContainText('Test Session');
  
  // Et le message de succès ne s'affiche pas (car le produit existe déjà)
  await expect(page.locator('#message')).not.toHaveText('Produit ajouté');
  
  // Et le formulaire de produit est vide (pas de données préremplies)
  await expect(page.locator('#product-name')).toHaveValue('');
  await expect(page.locator('#product-price')).toHaveValue('');
  
  // Et le titre du formulaire indique "Nouveau produit"
  await expect(page.locator('#form-title')).toHaveText('Nouveau produit');
});
