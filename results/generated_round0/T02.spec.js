const { test, expect } = require('@playwright/test');

test('T02 - Connexion invalide', async ({ page }) => {
  // Lancer le navigateur en mode incognito pour garantir un état vierge (localStorage propre)
  await page.context().newContext({ 
    viewport: { width: 1280, height: 720 },
    ignoreHTTPSErrors: true 
  });

  const context = await page.context();
  const browser = await context.browser();
  
  // S'assurer que le navigateur est en mode incognito pour éviter les conflits de session persistante
  await browser.newPage().then(async (newPage) => {
    await newPage.goto('/');
    
    // Remplissage des identifiants incorrects
    await newPage.fill('#username', 'admin');
    await newPage.fill('#password', 'mauvaisMotDePasse');
    
    // Soumission du formulaire
    await newPage.click('#login-btn');
    
    // Vérification de l'oracle : message d'erreur affiché
    expect(await newPage.textContent('#login-error')).toBe('Identifiants invalides');
    
    // Vérification de l'état de la page : section produits masquée
    const productsSection = await newPage.$('#products-section');
    expect(productsSection).not.toBeVisible();
    
    // Vérification de l'état de la barre utilisateur (masquée)
    const userBar = await newPage.$('#user-bar');
    expect(userBar).not.toBeVisible();
  });

  // Fermeture du navigateur pour nettoyer les ressources
  await browser.close();
});
