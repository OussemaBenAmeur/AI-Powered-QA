const { test, expect } = require('@playwright/test');

test('T08 - Refus d\'un prix invalide', async ({ page }) => {
  // Étape 1 : Connexion avec les identifiants valides
  await page.goto('/');
  
  // Remplissage du formulaire de connexion
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  
  // Soumission du formulaire de connexion
  await page.click('#login-btn');
  
  // Vérification que l'utilisateur est connecté (section produits affichée)
  await expect(page.locator('#products-section')).not.toBeHidden();
  await expect(page.locator('#welcome')).toContainText('Bienvenue, admin');

  // Étape 2 : Accès au formulaire de produit
  // Le formulaire n'est pas activé par défaut dans l'HTML statique. 
  // L'utilisateur doit cliquer sur le titre "Nouveau produit" pour activer le formulaire (comportement implicite ou explicitement géré par JS si nécessaire, mais ici on simule l'action utilisateur).
  await page.click('#form-title');

  // Étape 3 : Saisie d'un nom valide
  await page.fill('#product-name', 'Test Produit');

  // Étape 4 : Saisie d'un prix invalide (zéro)
  await page.fill('#product-price', '0');

  // Étape 5 : Soumission du formulaire de produit
  await page.click('#save-btn');

  // Étape 6 : Vérification du message d'erreur
  await expect(page.locator('#form-error')).toContainText('Le prix doit être un nombre positif');

  // Étape 7 : Vérification que le produit n'a pas été ajouté (liste vide ou non mise à jour)
  // On vérifie qu'il n'y a pas de message de succès
  await expect(page.locator('#message')).not.toContainText('Produit ajouté');
  
  // Vérification supplémentaire : la liste des produits ne contient pas le nouveau produit
  await expect(page.locator('#product-list').locator('.product-row')).toHaveCount(3); // Les 3 produits initiaux
});
