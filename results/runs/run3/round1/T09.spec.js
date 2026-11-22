const { test, expect } = require('@playwright/test');

test('T09 - Recherche sans résultat', async ({ page }) => {
  // Étape 1 : Se connecter avec les identifiants valides (EF-01, EF-02)
  await page.goto('/');
  
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification : La section de connexion doit être masquée et la section produits affichée (EF-02)
  expect(await page.isHidden('#login-section')).toBe(true);
  expect(await page.isHidden('#products-section')).toBe(false);

  // Étape 2 : Rechercher un texte qui ne correspond à aucun produit (EF-11, EF-12)
  await page.fill('#search', 'NonExistant');
  
  // Vérification du résultat attendu : la liste est vide et le message "Aucun produit trouvé" est affiché (EF-12)
  expect(await page.isHidden('#product-list')).toBe(true);
  expect(await page.isVisible('#empty-message')).toBe(true);
  await expect(page.locator('#empty-message')).toContainText('Aucun produit trouvé');
});
