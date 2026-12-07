# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 00-QA03.attempt0.spec.js >> QA03 - T13 - Modification d'un produit avec prix négatif (EF-10)
- Location: build/qa/20261207T230734051915Z/QA03-attempt0/00-QA03.attempt0.spec.js:3:1

# Error details

```
Error: expect(locator).toHaveValue(expected) failed

Locator: locator('#product-price')
Error: expected value must be a string or regular expression
Expected has type:  number
Expected has value: 89.9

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
        - heading "Modifier le produit" [level=2] [ref=e10]
        - generic [ref=e11]:
          - generic [ref=e12]: Nom
          - textbox "Nom" [ref=e13]: Clavier mécanique
          - generic [ref=e14]: Prix (TND)
          - spinbutton "Prix (TND)" [ref=e15]: "89.9"
          - button "Enregistrer" [ref=e16] [cursor=pointer]
          - button "Annuler" [ref=e17] [cursor=pointer]
          - alert [ref=e18]
        - status [ref=e19]
      - generic [ref=e20]:
        - heading "Produits" [level=2] [ref=e21]
        - searchbox "Rechercher" [ref=e22]
        - table [ref=e23]:
          - rowgroup [ref=e24]:
            - row [ref=e25]:
              - columnheader "Nom" [ref=e26]
              - columnheader "Prix" [ref=e27]
              - columnheader "Actions" [ref=e28]
          - rowgroup [ref=e29]:
            - row [ref=e30]:
              - cell "Clavier mécanique" [ref=e31]
              - cell "89.90 TND" [ref=e32]
              - cell [ref=e33]:
                - button "Modifier" [active] [ref=e34] [cursor=pointer]
                - button "Supprimer" [ref=e35] [cursor=pointer]
            - row [ref=e36]:
              - cell "Souris sans fil" [ref=e37]
              - cell "24.50 TND" [ref=e38]
              - cell [ref=e39]:
                - button "Modifier" [ref=e40] [cursor=pointer]
                - button "Supprimer" [ref=e41] [cursor=pointer]
            - row [ref=e42]:
              - cell "Écran 24 pouces" [ref=e43]
              - cell "159.00 TND" [ref=e44]
              - cell [ref=e45]:
                - button "Modifier" [ref=e46] [cursor=pointer]
                - button "Supprimer" [ref=e47] [cursor=pointer]
```

# Test source

```ts
  1  | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2  | 
  3  | test('QA03 - T13 - Modification d\'un produit avec prix négatif (EF-10)', async ({ page }) => {
  4  |   // Lorsque je me connecte avec des identifiants valides
  5  |   await page.goto('/');
  6  |   await page.fill('#username', 'admin');
  7  |   await page.fill('#password', 'admin123');
  8  |   await page.click('#login-btn');
  9  |   
  10 |   // Alors la section des produits est affichée
  11 |   await expect(page.locator('#products-section')).toBeVisible();
  12 |   await expect(page.locator('#login-section')).toBeHidden();
  13 |   
  14 |   // Lorsque je modifie un produit avec un prix négatif
  15 |   await page.locator('#product-list tr').filter({ hasText: 'Clavier mécanique' }).getByRole('button', { name: 'Modifier' }).click();
  16 |   
  17 |   // Le formulaire est rempli et le bouton devient Enregistrer
  18 |   await expect(page.locator('#product-name')).toHaveValue('Clavier mécanique');
> 19 |   await expect(page.locator('#product-price')).toHaveValue(89.9);
     |                                                ^ Error: expect(locator).toHaveValue(expected) failed
  20 |   await expect(page.locator('#save-btn')).toHaveText('Enregistrer');
  21 |   
  22 |   // Je remplis le prix avec une valeur négative
  23 |   await page.fill('#product-price', '-10');
  24 |   
  25 |   // Je clique sur Enregistrer
  26 |   await page.click('#save-btn');
  27 |   
  28 |   // Alors le message d'erreur est affiché
  29 |   await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');
  30 |   
  31 |   // Et le produit ne doit pas être modifié dans la liste
  32 |   await expect(page.locator('#product-list tr').filter({ hasText: 'Clavier mécanique' })).toHaveCount(1);
  33 |   await expect(page.locator('#product-list tr').filter({ hasText: 'Clavier mécanique' }).locator('.product-price')).toHaveText('89.90 TND');
  34 | });
  35 | 
```