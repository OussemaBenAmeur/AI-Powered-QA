const { test, expect } = require('@playwright/test');

test('T05 - Suppression d\'un produit', async ({ page }) => {
  // Étape 1 : Connexion
  await page.goto('/');
  
  // Remplissage du formulaire de connexion
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification que l'utilisateur est connecté (barre utilisateur visible)
  await expect(page.locator('#user-bar')).not.toHaveClass('hidden');
  await expect(page.locator('#welcome')).toContainText('Bienvenue, admin');

  // Étape 2 : Sélection d'un produit à supprimer
  // On attend que la liste des produits soit chargée (Clavier mécanique, Souris sans fil, Écran 24 pouces)
  await page.waitForSelector('#product-list tr');
  
  // On sélectionne le premier produit de la liste pour le supprimer
  const firstProductRow = await page.locator('#product-list tr').first();
  await firstProductRow.click();

  // Étape 3 : Clic sur le bouton "Supprimer"
  // Le bouton Supprimer est dans la colonne Actions du premier élément.
  // On cible spécifiquement le bouton correspondant au produit sélectionné pour éviter les ambiguïtés.
  const deleteButton = await page.locator('.delete-btn').filter({ has: firstProductRow });
  await expect(deleteButton).toBeVisible();
  await deleteButton.click();

  // Étape 4 : Vérification des résultats (Oracle)
  
  // EF-08 : Le produit disparaît de la liste
  await expect(page.locator('#product-list tr')).toHaveCount(2); // Il reste 2 produits au lieu de 3
  
  // EF-08 : Le message "Produit supprimé" est affiché
  await expect(page.locator('#message')).toContainText('Produit supprimé');
});
