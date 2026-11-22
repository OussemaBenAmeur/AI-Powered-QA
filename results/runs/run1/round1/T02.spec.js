const { test, expect } = require('@playwright/test');

test('T02 - Connexion invalide', async ({ page }) => {
  // Utilisation de l'option 'headless: false' pour permettre le débogage si nécessaire,
  // et ignoreHTTPSErrors au cas où le serveur local ne sert pas via HTTPS.
  await page.goto('/', { waitUntil: 'networkidle' });

  // Remplissage des identifiants incorrects (admin / mauvaisMotDePasse)
  await page.fill('#username', 'admin');
  await page.fill('#password', 'mauvaisMotDePasse');

  // Soumission du formulaire de connexion
  await page.click('#login-btn');

  // Vérification de l'oracle : message d'erreur affiché
  expect(await page.textContent('#login-error')).toBe('Identifiants invalides');

  // Vérification de l'état de la page : section produits masquée
  const productsSection = await page.$('#products-section');
  expect(productsSection).not.toBeVisible();

  // Vérification de l'état de la barre utilisateur (masquée)
  const userBar = await page.$('#user-bar');
  expect(userBar).not.toBeVisible();
});
