// Suite de tests manuelle (écrite à la main) – 10 cas de test fonctionnels
// Base de test : requirements.md (EF-01 … EF-12). Format Étant donné / Lorsque / Alors.
const { test, expect } = require('@playwright/test');

async function login(page, username = 'admin', password = 'admin123') {
  await page.goto('/');
  await page.fill('#username', username);
  await page.fill('#password', password);
  await page.click('#login-btn');
}

const rows = (page) => page.locator('#product-list tr');

test('T01 - Connexion réussie (EF-01, EF-02)', async ({ page }) => {
  // Lorsque je me connecte avec des identifiants valides
  await login(page);
  // Alors la section des produits est affichée
  await expect(page.locator('#products-section')).toBeVisible();
  await expect(page.locator('#login-section')).toBeHidden();
  await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  await expect(rows(page)).toHaveCount(3);
});

test('T02 - Connexion invalide (EF-03)', async ({ page }) => {
  // Lorsque je me connecte avec un mot de passe incorrect
  await login(page, 'admin', 'mauvais');
  // Alors la connexion est refusée
  await expect(page.locator('#login-error')).toHaveText('Identifiants invalides');
  await expect(page.locator('#products-section')).toBeHidden();
});

test("T03 - Ajout d'un produit (EF-06)", async ({ page }) => {
  await login(page);
  await page.fill('#product-name', 'Casque audio');
  await page.fill('#product-price', '45.5');
  await page.click('#save-btn');
  await expect(page.locator('#message')).toHaveText('Produit ajouté');
  await expect(rows(page)).toHaveCount(4);
  const row = rows(page).filter({ hasText: 'Casque audio' });
  await expect(row.locator('.product-price')).toHaveText('45.50 TND');
});

test("T04 - Modification d'un produit (EF-07)", async ({ page }) => {
  await login(page);
  await rows(page).filter({ hasText: 'Souris sans fil' }).getByRole('button', { name: 'Modifier' }).click();
  await expect(page.locator('#product-name')).toHaveValue('Souris sans fil');
  await expect(page.locator('#save-btn')).toHaveText('Enregistrer');
  await page.fill('#product-name', 'Souris ergonomique');
  await page.fill('#product-price', '30');
  await page.click('#save-btn');
  await expect(page.locator('#message')).toHaveText('Produit modifié');
  const row = rows(page).filter({ hasText: 'Souris ergonomique' });
  await expect(row.locator('.product-price')).toHaveText('30.00 TND');
  await expect(rows(page).filter({ hasText: 'Souris sans fil' })).toHaveCount(0);
  await expect(rows(page)).toHaveCount(3);
});

test("T05 - Suppression d'un produit (EF-08)", async ({ page }) => {
  await login(page);
  await rows(page).filter({ hasText: 'Clavier mécanique' }).getByRole('button', { name: 'Supprimer' }).click();
  await expect(page.locator('#message')).toHaveText('Produit supprimé');
  await expect(rows(page)).toHaveCount(2);
  await expect(page.locator('#product-list')).not.toContainText('Clavier mécanique');
});

test("T06 - Recherche d'un produit (EF-11)", async ({ page }) => {
  await login(page);
  // Recherche partielle en minuscules : doit trouver « Souris sans fil »
  await page.fill('#search', 'souris');
  await expect(rows(page)).toHaveCount(1);
  await expect(rows(page).first().locator('.product-name')).toHaveText('Souris sans fil');
  await expect(page.locator('#empty-message')).toBeHidden();
});

test('T07 - Validation des champs obligatoires (EF-09, EF-10)', async ({ page }) => {
  await login(page);
  // Nom vide
  await page.fill('#product-price', '10');
  await page.click('#save-btn');
  await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');
  // Prix vide
  await page.fill('#product-name', 'Webcam');
  await page.fill('#product-price', '');
  await page.click('#save-btn');
  await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');
  await expect(rows(page)).toHaveCount(3);
});

test('T08 - Refus d\'un prix invalide (EF-10)', async ({ page }) => {
  await login(page);
  // Partitions invalides : prix négatif, valeur limite 0
  for (const price of ['-5', '0']) {
    await page.fill('#product-name', 'Produit test');
    await page.fill('#product-price', price);
    await page.click('#save-btn');
    await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');
    await expect(rows(page)).toHaveCount(3);
  }
});

test('T09 - Recherche sans résultat (EF-12)', async ({ page }) => {
  await login(page);
  await page.fill('#search', 'zzz-inexistant');
  await expect(rows(page)).toHaveCount(0);
  await expect(page.locator('#empty-message')).toBeVisible();
  await expect(page.locator('#empty-message')).toHaveText('Aucun produit trouvé');
});

test('T10 - Déconnexion (EF-04)', async ({ page }) => {
  await login(page);
  await expect(page.locator('#products-section')).toBeVisible();
  await page.click('#logout-btn');
  await expect(page.locator('#login-section')).toBeVisible();
  await expect(page.locator('#products-section')).toBeHidden();
});
