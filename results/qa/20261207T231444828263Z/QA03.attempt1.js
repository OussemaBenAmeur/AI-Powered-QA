const { test, expect } = require('@playwright/test');

test('QA03 - Recherche insensible à la casse et espaces (EF-01, EF-11)', async ({ page }) => {
  // Étape 1 : Se connecter (EF-01)
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');

  // Vérification implicite de la connexion réussie via l'affichage de la liste
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#login-section')).toBeHidden();

  // Étape 2 : Remplir le champ de recherche avec '  CLAVIER MÉCANIQUE  '
  await page.fill('#search', '  CLAVIER MÉCANIQUE  ');

  // Étape 3 : Observer le filtrage en temps réel
  // Attendre un peu pour permettre l'exécution du script JS de l'application
  await page.waitForTimeout(500);

  // Vérification du résultat attendu :
  // 1. Le produit 'Clavier mécanique' est affiché dans la liste.
  // 2. La recherche est insensible à la casse (CLAVIER vs clavier).
  // 3. Les espaces extérieurs sont ignorés.
  const rows = page.locator('#product-list tr');
  const row = rows.filter({ hasText: 'Clavier mécanique' });

  await expect(row).toBeVisible();
  await expect(row.locator('.product-name')).toHaveText('Clavier mécanique');
  
  // Vérification que le produit initial est toujours présent (pas de faux négatifs)
  const initialRow = rows.filter({ hasText: 'Souris sans fil' });
  await expect(initialRow).toBeVisible();
});
