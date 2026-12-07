const { test, expect } = require('@playwright/test');

test('QA02 - Annulation d\'une modification (EF-07, EF-13)', async ({ page }) => {
  // Étape 1 : Se connecter
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');

  // Étape 2 : Modifier le produit 'Souris sans fil' (changer le nom en 'Souris Test')
  await page.locator('#product-list tr').filter({ hasText: 'Souris sans fil' }).getByRole('button', { name: 'Modifier' }).click();
  await expect(page.locator('#product-name')).toHaveValue('Souris sans fil');
  await expect(page.locator('#save-btn')).toHaveText('Enregistrer');
  await page.fill('#product-name', 'Souris Test');
  await page.click('#save-btn');
  await expect(page.locator('#message')).toHaveText('Produit modifié');
  const row = page.locator('#product-list tr').filter({ hasText: 'Souris Test' });
  await expect(row.locator('.product-name')).toHaveText('Souris Test');

  // Étape 3 : Cliquer sur le bouton 'Annuler'
  // Correction : Utilisation de la classe CSS 'edit-btn' trouvée dans le HTML de référence pour cibler le bouton Annuler
  await row.locator('.edit-btn').getByRole('button', { name: 'Annuler' }).click();

  // Étape 4 : Vérifier que le formulaire est réinitialisé (bouton 'Ajouter', champs vides)
  await expect(page.locator('#product-name')).toHaveValue('');
  await expect(page.locator('#product-price')).toHaveValue('');
  await expect(page.locator('#form-title')).toHaveText('Nouveau produit');
  await expect(page.locator('#save-btn')).toHaveText('Ajouter');
  await expect(page.locator('#cancel-btn')).toBeHidden();
  await expect(page.locator('#form-error')).toHaveText('');

  // Étape 5 : Vérifier que le produit 'Souris Test' reste présent dans la liste avec le nom modifié
  await expect(row).toBeVisible();
  await expect(row.locator('.product-name')).toHaveText('Souris Test');
  await expect(page.locator('#message')).toHaveText('');
});
