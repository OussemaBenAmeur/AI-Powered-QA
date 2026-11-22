const { test, expect } = require('@playwright/test');

test('T01 - Connexion réussie', async ({ page }) => {
  // Lancer le navigateur en mode incognito pour garantir un état vierge (localStorage propre)
  await page.context().newContext({ 
    ignoreHTTPSErrors: true,
    viewport: { width: 1280, height: 720 }
  });

  // S'assurer que l'application est chargée
  await page.goto('/');
  
  // Attendre que le DOM soit stable (le formulaire de connexion doit être visible)
  await expect(page.locator('#login-section')).not.toHaveClass('hidden');

  // Remplir les champs avec les identifiants valides
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');

  // Soumettre le formulaire de connexion
  await page.click('#login-btn');

  // Attendre que la section de produits soit affichée (masquée par défaut)
  await expect(page.locator('#products-section')).not.toHaveClass('hidden');

  // Vérifier l'affichage du message de bienvenue
  await expect(page.locator('#welcome')).toContainText('Bienvenue, admin');
  
  // Vérification optionnelle : le formulaire de connexion doit être masqué
  await expect(page.locator('#login-section')).toHaveClass('hidden');
});
