const { test, expect } = require('@playwright/test');

test('QA04 - T13 - Annuler une modification en cours (EF-07 + EF-13)', async ({ page }) => {
  // Étape 1 : Connexion initiale
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification d'état après connexion (EF-02)
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');

  // Étape 2 : Lancer la modification du produit 'Clavier mécanique'
  const rowToEdit = page.locator('#product-list tr').filter({ hasText: /Clavier mécanique/ });
  
  await rowToEdit.getByRole('button', { name: /Modifier/i }).click();

  // Vérification que le formulaire est mis à jour (EF-07)
  await expect(page.locator('#product-name')).toHaveValue(/Clavier mécanique/);
  await page.fill('#product-price', '90');
  
  // Étape 3 : Cliquer sur Annuler sans enregistrer
  await page.click('#cancel-btn');

  // Vérification du résultat attendu (EF-13)
  // Le formulaire doit être réinitialisé avec le bouton "Ajouter" et les champs vides
  await expect(page.locator('#product-name')).toHaveValue('');
  await expect(page.locator('#save-btn')).toHaveText(/Ajouter/);

  // La liste des produits ne doit contenir que les initiaux (pas du "Nouveau Clavier")
  const currentRows = page.locator('#product-list tr');
  
  // Vérification spécifique : le produit modifié ("Nouveau Clavier") n'apparaît PAS dans la liste
  await expect(currentRows).not.toHaveText('Nouveau Clavier', { timeout: 5000 });

  // La liste doit afficher les produits initiaux (Clavier, Souris, Écran)
  const expectedInitialProduct = page.locator('#product-list tr').filter({ hasText: /Clavier mécanique/ });
  await expect(expectedInitialProduct).toBeVisible();

  // Vérification du prix initial pour confirmer qu'il n'a pas été sauvegardé (89.90)
  const priceRow = currentRows.first().getByRole('row');
  await expect(priceRow.locator('.product-price')).toHaveText(/89\.90 TND/);

  // Vérification du message de statut : doit être vide ou masqué selon la logique, 
  // mais l'exigence EF-13 ne mentionne pas explicitement un message spécifique après annuler.
  // On vérifie simplement qu'il n'y a pas d'erreur de validation (car le formulaire est valide).
  await expect(page.locator('#form-error')).toHaveText('');
});
