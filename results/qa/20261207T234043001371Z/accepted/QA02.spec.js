const { test, expect } = require('@playwright/test');

test('QA02 - T10bis - Déconnexion avec rechargement de page (EF-04 + Critères complémentaires)', async ({ page }) => {
  // Étape 1 : Se connecter pour initialiser la session et les données
  await page.goto('/');
  
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification que l'utilisateur est bien connecté après connexion réussie (EF-02)
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  
  // Ajout d'un produit pour garantir la persistance des données dans localStorage lors du reload
  // (sans cela, le test pourrait échouer si le localStorage est vide ou contient des artefacts)
  const row = page.locator('.product-row').filter({ hasText: 'Clavier mécanique' });
  
  await page.fill('#product-name', 'Produit de validation');
  await page.fill('#product-price', '19.99');
  await page.click('#save-btn');

  // Étape 2 : Déconnexion explicite (EF-04) pour nettoyer la session avant le reload
  await page.click('#logout-btn');
  
  // Vérification après déconnexion manuelle
  await expect(page.locator('#login-section')).toBeVisible();
  await expect(page.locator('#products-section')).toBeHidden();

  // Étape 3 : Rechargement de la page pour tester les critères complémentaires (pas d'auto-reconnection)
  await page.reload({ waitUntil: 'networkidle' });

  // Vérifications attendues après rechargement : l'utilisateur reste déconnecté
    
  // Le formulaire de connexion doit être visible car la session a été perdue avec le reload
  await expect(page.locator('#login-section')).toBeVisible();
  
  // La section des produits reste cachée car on n'est plus connecté
  await expect(page.locator('#products-section')).toBeHidden();

  // Le bouton 'Se déconnecter' ne doit pas être présent (il est dans le header qui cache la section produits)
  await expect(page.locator('#logout-btn')).toBeHidden();

  // Le message de bienvenue n'est plus affiché car l'utilisateur n'est plus connecté
  await expect(page.locator('#welcome')).toHaveText('');

  // Les données persistantes (produit ajouté précédemment) doivent rester cachées tant que l'utilisateur n'est pas connecté
  const rows = page.locator('.product-row');
  await expect(rows).toHaveCount(0);
});
