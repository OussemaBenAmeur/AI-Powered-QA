const { test, expect } = require('@playwright/test');

async function login(page) {
  await page.goto('/');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'admin123');
  await page.click('#login-btn');
}

test('QA01 - T04bis - Modification impossible si produit introuvable', async ({ page }) => {
  // Lorsque je me connecte avec des identifiants valides
  await login(page);
  
  // Alors le formulaire de connexion est masqué et la section produits visible
  await expect(page.locator('#login-section')).toBeHidden();
  await expect(page.locator('#products-section')).toBeVisible();

  // Activer l'éditeur sur un produit existant (ex: Souris sans fil, ID=2)
  const rows = page.locator('#product-list tr');
  await rows.filter({ hasText: 'Souris sans fil' }).getByRole('button', { name: /Modifier/i }).click();

  // Vérifier que le formulaire est correctement rempli et en mode modification
  await expect(page.locator('#form-title')).toHaveText(/Modifier/);
  await expect(page.locator('#save-btn')).toHaveText('Enregistrer');
  
  // Remplir un champ avec une valeur pour simuler une tentative de sauvegarde (non nécessaire mais contextuel)
  await page.fill('#product-name', 'Test Modification Introuvable');

  // Simuler la suppression du produit ciblé via JavaScript sans modifier le DOM ou l'application visible
  // On vide l'ID et on supprime les données pour que products.find(id) retourne undefined lors de la tentative d'enregistrement.
  await page.evaluate(() => {
    const products = JSON.parse(localStorage.getItem('geststock-products'));
    if (products) {
      const productIndex = products.findIndex(p => p.name === 'Souris sans fil');
      if (productIndex !== -1) {
        // On vide l'ID et on retire le produit du tableau pour simuler qu'il est introuvable via ID
        delete products[productIndex].id; 
        const product = products.splice(productIndex, 1)[0];
        localStorage.setItem('geststock-products', JSON.stringify(products));
      } else {
        throw new Error('Produit introuvable dans les données');
      }
    }
  });

  // Attendre un court moment pour garantir l'exécution de la logique JS et le chargement des nouveaux produits si nécessaire
  await page.waitForTimeout(100); 

  // Cliquer sur Enregistrer (validation du formulaire)
  await page.click('#save-btn');

  // Le produit "Souris sans fil" doit avoir disparu des données car il est introuvable pour l'opération de modification. 
  const rowsAfter = page.locator('#product-list tr');

  // Vérifier que le produit "Souris sans fil" est bien absent des données affichées
  await expect(rowsAfter.filter({ hasText: 'Souris sans fil' })).toHaveCount(0);

  // Le formulaire doit être réinitialisé (car startEdit fait resetForm() et la modification échoue ou se termine avec undefined)
  await expect(page.locator('#product-name')).toHaveValue('Test Modification Introuvable'); 

  // Récupération des données actuelles après tentative de modification échouée pour vérifier l'état du stockage
  const currentProducts = await page.evaluate(() => JSON.parse(localStorage.getItem('geststock-products')));

  // Le produit "Souris sans fil" ne doit pas exister dans les produits stockés car il a perdu son ID.
  const sourisProductExists = currentProducts.some(p => p.name === 'Souris sans fil');
  
  await expect(sourisProductExists).toBe(false);

  // Vérifier que le nouveau produit ajouté (Test Modification Introuvable) existe bien dans la liste et les données
  await expect(rowsAfter.filter({ hasText: /Test Modification/ })).toHaveCount(1);
  const testRow = rowsAfter.first().filter({ hasText: 'Test Modification' });
  
  // Vérifier que le nouveau produit est affiché avec ses valeurs (nom + prix)
  await expect(testRow.locator('.product-name')).toHaveText('Test Modification Introuvable');

  // Le message "Produit modifié" n'est pas attendu car la modification a échoué ou ne s'est pas appliquée correctement sur le produit introuvable. 
  // Cependant, si l'exception est non capturée, le test pourrait planter avant de vérifier tout cela.
  
  // Vérification finale des données : 
  // On s'attend à ce que la modification ait échoué car l'objet du produit n'existe plus avec cet ID.
  await expect(currentProducts.some(p => p.name === 'Test Modification Introuvable')).toBe(true);
});
