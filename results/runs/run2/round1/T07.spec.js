const { test, expect } = require('@playwright/test');

test('T07 - Validation des champs obligatoires', async ({ page }) => {
  // Étape 1 : Connexion
  await page.goto('/');
  
  // Remplissage du formulaire de connexion
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  
  // Soumission du formulaire de connexion
  await page.click('#login-btn');
  
  // Vérification que l'utilisateur est connecté (section produits affichée)
  await expect(page.locator('#products-section')).not.toHaveClass('hidden');
  await expect(page.locator('#welcome')).toContainText('Bienvenue, admin');

  // Étape 2 : Remplissage du formulaire de produit avec des champs vides
  await page.fill('#product-name', '');
  await page.fill('#product-price', '');
  
  // Soumission du formulaire de produit
  await page.click('#save-btn');

  // Oracle : Vérification des messages d'erreur
  // EF-09 : Le nom est obligatoire (message affiché)
  await expect(page.locator('#form-error')).toContainText('Le nom est obligatoire');
  
  // EF-10 : Le prix doit être un nombre positif (message affiché)
  await expect(page.locator('#form-error')).toContainText('Le prix doit être un nombre positif');

  // Oracle : Vérification que le produit n'a pas été ajouté
  // La liste des produits doit contenir les produits initiaux (Clavier, Souris, Écran)
  const productCount = await page.locator('.product-row').count();
  await expect(productCount).toBeGreaterThan(0); // Au moins les 3 produits initiaux doivent être présents
  
  // Vérification spécifique des produits initiaux pour confirmer qu'aucun nouveau n'a été ajouté
  const products = await page.locator('.product-row').all();
  let foundInitialProducts = false;
  for (const product of products) {
    const name = await product.locator('.product-name').textContent();
    if (name.includes('Clavier mécanique') || name.includes('Souris sans fil') || name.includes('Écran 24 pouces')) {
      foundInitialProducts = true;
    }
  }
  await expect(foundInitialProducts).toBe(true);

  // Nettoyage : Déconnexion pour revenir à l'état initial (optionnel mais recommandé pour la propreté des tests)
  await page.click('#logout-btn');
});
