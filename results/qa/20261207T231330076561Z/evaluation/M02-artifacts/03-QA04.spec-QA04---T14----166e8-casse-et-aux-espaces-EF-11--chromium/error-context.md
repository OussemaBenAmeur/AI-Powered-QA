# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 03-QA04.spec.spec.js >> QA04 - T14 - Recherche insensible à la casse et aux espaces (EF-11)
- Location: build/qa/20261207T231330076561Z/benchmark/03-QA04.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toHaveCount(expected) failed

Locator:  locator('#product-list tr')
Expected: 1
Received: 0
Timeout:  2000ms

Call log:
  - Expect "toHaveCount" locator('#product-list tr') with timeout 2000ms
  - waiting for locator('#product-list tr')
    21 × locator resolved to 0 elements
       - unexpected value "0"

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
          - button "Ajouter" [ref=e16] [cursor=pointer]
          - alert [ref=e17]
        - status [ref=e18]
      - generic [ref=e19]:
        - heading "Produits" [level=2] [ref=e20]
        - searchbox "Rechercher" [active] [ref=e21]: SOURIS SANS FIL
        - table [ref=e22]:
          - rowgroup [ref=e23]:
            - row [ref=e24]:
              - columnheader "Nom" [ref=e25]
              - columnheader "Prix" [ref=e26]
              - columnheader "Actions" [ref=e27]
          - rowgroup
        - paragraph [ref=e28]: Aucun produit trouvé
```

# Test source

```ts
  1  | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2  | 
  3  | test('QA04 - T14 - Recherche insensible à la casse et aux espaces (EF-11)', async ({ page }) => {
  4  |   // Étape 1 : Se connecter avec 'admin' et 'admin123'
  5  |   await page.goto('/');
  6  |   await page.fill('#username', 'admin');
  7  |   await page.fill('#password', 'admin123');
  8  |   await page.click('#login-btn');
  9  | 
  10 |   // Vérification implicite de la connexion réussie (section produits visible)
  11 |   await expect(page.locator('#products-section')).toBeVisible();
  12 | 
  13 |   // Étape 2 : Remplir le champ de recherche avec 'SOURIS SANS FIL' (majuscules)
  14 |   await page.fill('#search', 'SOURIS SANS FIL');
  15 | 
  16 |   // Vérification : Le nombre de produits affichés doit être 1
  17 |   const rows = page.locator('#product-list tr');
> 18 |   await expect(rows).toHaveCount(1);
     |                      ^ Error: expect(locator).toHaveCount(expected) failed
  19 |   // Vérification : Le nom du produit affiché correspond bien
  20 |   await expect(rows.first().locator('.product-name')).toHaveText('Souris sans fil');
  21 |   // Vérification : Le message "Aucun produit trouvé" doit être masqué
  22 |   await expect(page.locator('#empty-message')).toBeHidden();
  23 | 
  24 |   // Étape 3 : Remplir le champ de recherche avec '  souris  ' (espaces et minuscules)
  25 |   await page.fill('#search', '  souris  ');
  26 | 
  27 |   // Vérification : Le nombre de produits affichés doit être 1
  28 |   await expect(rows).toHaveCount(1);
  29 |   // Vérification : Le nom du produit affiché correspond bien
  30 |   await expect(rows.first().locator('.product-name')).toHaveText('Souris sans fil');
  31 |   // Vérification : Le message "Aucun produit trouvé" doit être masqué
  32 |   await expect(page.locator('#empty-message')).toBeHidden();
  33 | });
  34 | 
```