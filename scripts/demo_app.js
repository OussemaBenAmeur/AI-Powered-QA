// Visite réelle de GestStock, utilisée par ./demo.sh (module 2).
const { chromium, expect } = require('@playwright/test');

(async () => {
  const visible = process.env.HEADED === '1';
  const browser = await chromium.launch({
    headless: !visible,
    slowMo: visible ? Number(process.env.SLOWMO || 600) : 0,
  });
  const stop = (code) => browser.close().finally(() => process.exit(code));
  process.once('SIGINT', () => stop(130));
  process.once('SIGTERM', () => stop(143));
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const rows = page.locator('#product-list tr');
    const show = async (message) => {
      console.log(`  ✓ ${message}`);
      if (visible) await page.waitForTimeout(900);
    };
    await page.goto(process.argv[2]);
    await page.fill('#username', 'admin');
    await page.fill('#password', 'mauvais');
    await page.click('#login-btn');
    await expect(page.locator('#login-error')).toHaveText('Identifiants invalides');
    await show('Un mauvais mot de passe est refusé.');

    await page.fill('#password', 'admin123');
    await page.click('#login-btn');
    await expect(page.locator('#products-section')).toBeVisible();
    await expect(rows).toHaveCount(3);
    await show('Connexion admin / admin123 : trois produits initiaux.');

    await page.fill('#product-name', 'Casque audio');
    await page.fill('#product-price', '45.5');
    await page.click('#save-btn');
    await expect(page.locator('#message')).toHaveText('Produit ajouté');
    await expect(rows).toHaveCount(4);
    await show('Ajout de Casque audio à 45,50 TND.');

    await rows.filter({ hasText: 'Casque audio' }).getByRole('button', { name: 'Modifier' }).click();
    await page.fill('#product-name', 'Casque Bluetooth');
    await page.fill('#product-price', '55');
    await page.click('#save-btn');
    const edited = rows.filter({ hasText: 'Casque Bluetooth' });
    await expect(edited.locator('.product-price')).toHaveText('55.00 TND');
    await show('Modification du nom et du prix.');

    await page.fill('#search', 'souris');
    await expect(rows).toHaveCount(1);
    await expect(rows).toContainText('Souris sans fil');
    await show('Recherche « souris » : la casse est ignorée.');
    await page.fill('#search', '');

    await page.fill('#product-name', 'Webcam');
    for (const price of ['-5', '0']) {
      await page.fill('#product-price', price);
      await page.click('#save-btn');
      await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');
      await expect(rows).toHaveCount(4);
      await show(`Prix ${price} refusé : aucun produit ajouté.`);
    }
    await page.fill('#product-name', '');
    await page.fill('#product-price', '');
    await edited.getByRole('button', { name: 'Supprimer' }).click();
    await expect(rows).toHaveCount(3);
    await expect(page.locator('#message')).toHaveText('Produit supprimé');
    await show('Suppression du produit ajouté.');

    await page.fill('#search', 'introuvable');
    await expect(page.locator('#empty-message')).toBeVisible();
    await show('Une recherche sans correspondance affiche « Aucun produit trouvé ».');
    await page.click('#logout-btn');
    await expect(page.locator('#login-section')).toBeVisible();
    await show('Déconnexion : retour au formulaire de connexion.');
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(`Visite de l'application interrompue : ${error.message}`);
  process.exitCode = 1;
});
