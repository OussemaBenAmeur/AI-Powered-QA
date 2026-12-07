# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 00-QA02.attempt1.spec.js >> QA02 - Annulation d'une modification (EF-07, EF-13)
- Location: build/qa/20261207T231444828263Z/QA02-attempt1/00-QA02.attempt1.spec.js:3:1

# Error details

```
TimeoutError: locator.click: Timeout 4000ms exceeded.
Call log:
  - waiting for locator('#product-list tr').filter({ hasText: 'Souris Test' }).locator('.edit-btn').getByRole('button', { name: 'Annuler' })

```

# Page snapshot

```yaml
- generic [ref=e1]:
  - banner [ref=e2]:
    - heading "GestStock" [level=1] [ref=e3]
    - generic [ref=e4]:
      - generic [ref=e5]: Bienvenue, admin
      - button "Se déconnecter" [ref=e6] [cursor=pointer]
  - main [ref=e7]:
    - generic [ref=e8]:
      - generic [ref=e9]:
        - heading "Nouveau produit" [level=2] [ref=e10]
        - generic [ref=e11]:
          - generic [ref=e12]: Nom
          - textbox "Nom" [ref=e13]
          - generic [ref=e14]: Prix (TND)
          - spinbutton "Prix (TND)" [ref=e15]
          - button "Ajouter" [active] [ref=e16] [cursor=pointer]
          - alert [ref=e17]
        - status [ref=e18]: Produit modifié
      - generic [ref=e19]:
        - heading "Produits" [level=2] [ref=e20]
        - searchbox "Rechercher" [ref=e21]
        - table [ref=e22]:
          - rowgroup [ref=e23]:
            - row [ref=e24]:
              - columnheader "Nom" [ref=e25]
              - columnheader "Prix" [ref=e26]
              - columnheader "Actions" [ref=e27]
          - rowgroup [ref=e28]:
            - row [ref=e29]:
              - cell "Clavier mécanique" [ref=e30]
              - cell "89.90 TND" [ref=e31]
              - cell [ref=e32]:
                - button "Modifier" [ref=e33] [cursor=pointer]
                - button "Supprimer" [ref=e34] [cursor=pointer]
            - row [ref=e35]:
              - cell "Souris Test" [ref=e36]
              - cell "24.50 TND" [ref=e37]
              - cell [ref=e38]:
                - button "Modifier" [ref=e39] [cursor=pointer]
                - button "Supprimer" [ref=e40] [cursor=pointer]
            - row [ref=e41]:
              - cell "Écran 24 pouces" [ref=e42]
              - cell "159.00 TND" [ref=e43]
              - cell [ref=e44]:
                - button "Modifier" [ref=e45] [cursor=pointer]
                - button "Supprimer" [ref=e46] [cursor=pointer]
```

# Test source

```ts
  1  | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2  | 
  3  | test('QA02 - Annulation d\'une modification (EF-07, EF-13)', async ({ page }) => {
  4  |   // Étape 1 : Se connecter
  5  |   await page.goto('/');
  6  |   await page.fill('#username', 'admin');
  7  |   await page.fill('#password', 'admin123');
  8  |   await page.click('#login-btn');
  9  |   await expect(page.locator('#products-section')).toBeVisible();
  10 |   await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  11 | 
  12 |   // Étape 2 : Modifier le produit 'Souris sans fil' (changer le nom en 'Souris Test')
  13 |   await page.locator('#product-list tr').filter({ hasText: 'Souris sans fil' }).getByRole('button', { name: 'Modifier' }).click();
  14 |   await expect(page.locator('#product-name')).toHaveValue('Souris sans fil');
  15 |   await expect(page.locator('#save-btn')).toHaveText('Enregistrer');
  16 |   await page.fill('#product-name', 'Souris Test');
  17 |   await page.click('#save-btn');
  18 |   await expect(page.locator('#message')).toHaveText('Produit modifié');
  19 |   const row = page.locator('#product-list tr').filter({ hasText: 'Souris Test' });
  20 |   await expect(row.locator('.product-name')).toHaveText('Souris Test');
  21 | 
  22 |   // Étape 3 : Cliquer sur le bouton 'Annuler'
  23 |   // Correction : Utilisation de la classe CSS 'edit-btn' trouvée dans le HTML de référence pour cibler le bouton Annuler
> 24 |   await row.locator('.edit-btn').getByRole('button', { name: 'Annuler' }).click();
     |                                                                           ^ TimeoutError: locator.click: Timeout 4000ms exceeded.
  25 | 
  26 |   // Étape 4 : Vérifier que le formulaire est réinitialisé (bouton 'Ajouter', champs vides)
  27 |   await expect(page.locator('#product-name')).toHaveValue('');
  28 |   await expect(page.locator('#product-price')).toHaveValue('');
  29 |   await expect(page.locator('#form-title')).toHaveText('Nouveau produit');
  30 |   await expect(page.locator('#save-btn')).toHaveText('Ajouter');
  31 |   await expect(page.locator('#cancel-btn')).toBeHidden();
  32 |   await expect(page.locator('#form-error')).toHaveText('');
  33 | 
  34 |   // Étape 5 : Vérifier que le produit 'Souris Test' reste présent dans la liste avec le nom modifié
  35 |   await expect(row).toBeVisible();
  36 |   await expect(row.locator('.product-name')).toHaveText('Souris Test');
  37 |   await expect(page.locator('#message')).toHaveText('');
  38 | });
  39 | 
```