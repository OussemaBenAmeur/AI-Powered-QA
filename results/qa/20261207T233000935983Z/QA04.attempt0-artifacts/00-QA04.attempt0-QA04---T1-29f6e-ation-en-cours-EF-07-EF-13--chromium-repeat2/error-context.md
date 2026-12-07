# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 00-QA04.attempt0.spec.js >> QA04 - T13 - Annuler une modification en cours (EF-07 + EF-13)
- Location: build/qa/20261207T233000935983Z/QA04-attempt0/00-QA04.attempt0.spec.js:3:1

# Error details

```
Error: expect(locator).not.toHaveText(expected) failed

Locator: locator('#product-list tr')
Expected: not "Nouveau Clavier"
Error: strict mode violation: locator('#product-list tr') resolved to 3 elements:
    1) <tr data-id="1" class="product-row">…</tr> aka getByRole('row', { name: 'Clavier mécanique 89.90 TND' })
    2) <tr data-id="2" class="product-row">…</tr> aka getByRole('row', { name: 'Souris sans fil 24.50 TND' })
    3) <tr data-id="3" class="product-row">…</tr> aka getByRole('row', { name: 'Écran 24 pouces 159.00 TND' })

Call log:
  - Expect "not toHaveText" locator('#product-list tr') with timeout 5000ms
  - waiting for locator('#product-list tr')

```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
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
          - button "Ajouter" [ref=e16] [cursor=pointer]
          - alert [ref=e17]
        - status [ref=e18]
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
              - cell "Souris sans fil" [ref=e36]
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
  3  | test('QA04 - T13 - Annuler une modification en cours (EF-07 + EF-13)', async ({ page }) => {
  4  |   // Étape 1 : Connexion initiale
  5  |   await page.goto('/');
  6  |   await page.fill('#username', 'admin');
  7  |   await page.fill('#password', 'admin123');
  8  |   await page.click('#login-btn');
  9  | 
  10 |   // Vérification d'état après connexion (EF-02)
  11 |   await expect(page.locator('#products-section')).toBeVisible();
  12 |   await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  13 | 
  14 |   // Étape 2 : Lancer la modification du produit 'Clavier mécanique'
  15 |   const rowToEdit = page.locator('#product-list tr').filter({ hasText: /Clavier mécanique/ });
  16 |   
  17 |   await rowToEdit.getByRole('button', { name: /Modifier/i }).click();
  18 | 
  19 |   // Vérification que le formulaire est mis à jour (EF-07)
  20 |   await expect(page.locator('#product-name')).toHaveValue(/Clavier mécanique/);
  21 |   await page.fill('#product-price', '90');
  22 |   
  23 |   // Étape 3 : Cliquer sur Annuler sans enregistrer
  24 |   await page.click('#cancel-btn');
  25 | 
  26 |   // Vérification du résultat attendu (EF-13)
  27 |   // Le formulaire doit être réinitialisé avec le bouton "Ajouter" et les champs vides
  28 |   await expect(page.locator('#product-name')).toHaveValue('');
  29 |   await expect(page.locator('#save-btn')).toHaveText(/Ajouter/);
  30 | 
  31 |   // La liste des produits ne doit contenir que les initiaux (pas du "Nouveau Clavier")
  32 |   const currentRows = page.locator('#product-list tr');
  33 |   
  34 |   // Vérification spécifique : le produit modifié ("Nouveau Clavier") n'apparaît PAS dans la liste
> 35 |   await expect(currentRows).not.toHaveText('Nouveau Clavier', { timeout: 5000 });
     |                                 ^ Error: expect(locator).not.toHaveText(expected) failed
  36 | 
  37 |   // La liste doit afficher les produits initiaux (Clavier, Souris, Écran)
  38 |   const expectedInitialProduct = page.locator('#product-list tr').filter({ hasText: /Clavier mécanique/ });
  39 |   await expect(expectedInitialProduct).toBeVisible();
  40 | 
  41 |   // Vérification du prix initial pour confirmer qu'il n'a pas été sauvegardé (89.90)
  42 |   const priceRow = currentRows.first().getByRole('row');
  43 |   await expect(priceRow.locator('.product-price')).toHaveText(/89\.90 TND/);
  44 | 
  45 |   // Vérification du message de statut : doit être vide ou masqué selon la logique, 
  46 |   // mais l'exigence EF-13 ne mentionne pas explicitement un message spécifique après annuler.
  47 |   // On vérifie simplement qu'il n'y a pas d'erreur de validation (car le formulaire est valide).
  48 |   await expect(page.locator('#form-error')).toHaveText('');
  49 | });
  50 | 
```