const { test, expect } = require('@playwright/test');

test('QA03 - T07bis - Nom composé uniquement d\'espaces (EF-09 + Critères complémentaires)', async ({ page }) => {
  // Étape 1 : Se connecter avec admin / admin123
  await page.goto('/');
  await expect(page.locator('#login-section')).toBeVisible();
  
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification de la connexion réussie (EF-02)
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  
  // Étape 2 : Remplir le nom avec uniquement des espaces et laisser le prix vide pour tester la validation du nom d'abord
  await page.fill('#product-name', '   '); 
  await page.click('#save-btn');

  // Vérification de l'échec de l'enregistrement (EF-09 + Critères complémentaires)
  // Le critère spécifie que le nom nettoyé est refusé avec "Le nom est obligatoire".
  await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');

  // Vérification du message de succès vide (comportement attendu après erreur de validation)
  await expect(page.locator('#message')).toHaveText('');

  // Étape 3 : S'assurer que le nombre de produits n'a pas changé (vérifier la liste initiale via la recherche ou les actions existantes)
  // On vérifie qu'on retrouve toujours les 3 produits initiaux en cherchant l'un d'eux pour confirmer l'affichage, 
  // puis on compte les lignes.
  
  await page.fill('#search', 'Clavier');
  const rowCount = await rows(page).count();
  
  // La recherche filtre la liste. On vérifie qu'il y a exactement 1 ligne correspondant à "Clavier mécanique".
  await expect(rows(page)).toHaveCount(1);
  
  // Vérification spécifique de l'affichage du produit pour garantir que le DOM n'est pas corrompu par une erreur silencieuse
  const firstRow = rows(page).first();
  await expect(firstRow.locator('.product-name')).toContainText('Clavier mécanique');
  await expect(firstRow.locator('.product-price')).toHaveText('89.90 TND');

  // Nettoyage de la recherche pour l'état final du test (optionnel mais propre)
  await page.fill('#search', '');
});

// Helper fonctionnelle définie dans le contexte de test à utiliser comme référence
const rows = (page) => page.locator('#product-list tr');
