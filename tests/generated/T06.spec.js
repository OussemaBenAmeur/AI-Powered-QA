const { test, expect } = require('@playwright/test');

test('T06 - Recherche d\'un produit', async ({ page }) => {
  // Étape 1 : Connexion
  await page.goto('/');
  
  // Remplissage du formulaire de connexion
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  
  // Soumission du formulaire de connexion
  await page.click('#login-btn');
  
  // Vérification que l'utilisateur est connecté (barre utilisateur visible)
  await expect(page.locator('#user-bar')).not.toHaveClass('hidden');
  await expect(page.locator('#welcome')).toContainText('Bienvenue, admin');

  // Étape 2 : Recherche d'un produit
  // On cherche "souris" dans la liste des produits
  await page.fill('#search', 'souris');
  
  // Vérification que le filtre fonctionne et est insensible à la casse (ex: "SOURIS")
  await page.fill('#search', 'SOURIS');
  
  // Étape 3 : Assertions Oracle
  // Le message d'erreur de formulaire ne doit pas être affiché
  await expect(page.locator('#form-error')).toHaveText('');
  
  // La liste des produits doit contenir la ligne correspondante
  const productRow = await page.locator('.product-row').first();
  await expect(productRow).toContainText('Souris sans fil');
  
  // Le message "Aucun produit trouvé" ne doit pas être affiché car un produit existe
  await expect(page.locator('#empty-message')).toBeHidden();
});
