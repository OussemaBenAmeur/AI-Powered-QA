const { test, expect } = require('@playwright/test');

test('QA02 - T10bis - Déconnexion avec rechargement de page (EF-04 + Critères complémentaires)', async ({ page }) => {
  // Étape 1 : Se connecter avec admin / admin123
  await page.goto('/');
  
  // Vérification initiale avant connexion pour être sûr qu'on part d'un état propre ou vide
  await expect(page.locator('#login-section')).toBeVisible();

  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification après connexion réussie (EF-02, EF-04)
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  
  // On peut ajouter un produit pour avoir des données réelles au cas où le localStorage est vide ou ne contient que les produits initiaux
  // (ceci garantit que la déconnexion remet bien en état de connexion)
  await page.fill('#product-name', 'Produit test QA02');
  await page.fill('#product-price', '9.99');
  await page.click('#save-btn');
  
  const row = page.locator('.product-row').filter({ hasText: 'Produit test QA02' });
  expect(await row.count()).toBe(1);

  // Étape 2 : Recharger la page (Test des critères complémentaires)
  await page.reload();

  // Vérifications attendues après rechargement de page :
  
  // EF-04 + Critère complémentaire : L'utilisateur ne se reconnecte pas automatiquement.
  // Le formulaire de connexion doit être visible.
  await expect(page.locator('#login-section')).toBeVisible();
  
  // Le bouton 'Se déconnecter' n'est plus présent dans la section produits (car celle-ci est cachée).
  // On vérifie que le header ne contient pas d'éléments liés à l'utilisateur connecté ou au logout.
  await expect(page.locator('#logout-btn')).toBeHidden();
  
  // La section des produits reste cachée car on n'est plus connecté.
  await expect(page.locator('#products-section')).toBeHidden();

  // Vérification supplémentaire pour confirmer que la session a bien été perdue (pas d'auto-reconnection) :
  // Le message de bienvenue ne doit pas être affiché, ni les produits chargés.
  await expect(page.locator('#welcome')).toHaveText('');
  
  // Même si le localStorage contient des données persistantes, elles doivent rester cachées tant que l'utilisateur n'est pas connecté.
  const rows = page.locator('.product-row');
  await expect(rows).toHaveCount(0);

  // Vérification du message de statut (qui reste présent même s'il est vide selon les remarques) :
  // On vérifie qu'il existe mais que son contenu est vide ou conforme à l'état non connecté.
  const messages = page.locator('#message');
  await expect(messages).toBeVisible(); 
});
