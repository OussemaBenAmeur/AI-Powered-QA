const { test, expect } = require('@playwright/test');

test('T10 - Déconnexion', async ({ page }) => {
  // Initialisation de la session utilisateur (simule une connexion antérieure)
  await page.context().addInitScript(() => {
    sessionStorage.setItem('geststock-user', 'admin');
  });

  // Navigation vers l'application
  await page.goto('/');

  // Vérification initiale : l'utilisateur est connecté et la section produits est visible
  await expect(page.locator('#user-bar')).not.toHaveClass('hidden');
  await expect(page.locator('#products-section')).not.toHaveClass('hidden');
  await expect(page.locator('#welcome')).toContainText('Bienvenue, admin');

  // Action : Cliquer sur le bouton "Se déconnecter"
  await page.click('#logout-btn');

  // Vérification finale (Oracle) :
  // 1. Le formulaire de connexion est affiché (masque la section produits)
  await expect(page.locator('#login-section')).not.toHaveClass('hidden');
  
  // 2. La section des produits est masquée (vérifie l'attribut hidden="")
  await expect(page.locator('#products-section')).toHaveAttribute('hidden');

  // 3. Le message d'accueil n'est plus visible (ou le bar utilisateur caché)
  await expect(page.locator('#user-bar')).toHaveAttribute('hidden');
});
