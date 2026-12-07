# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 01-QA02.spec.spec.js >> QA02 - T12 - Ajout d'un produit avec nom vide et espaces (EF-09)
- Location: build/qa/20261207T231330076561Z/benchmark/01-QA02.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toHaveText(expected) failed

Locator:  locator('#form-error')
Expected: "Le nom est obligatoire"
Received: ""
Timeout:  2000ms

Call log:
  - Expect "toHaveText" locator('#form-error') with timeout 2000ms
  - waiting for locator('#form-error')
    21 × locator resolved to <p role="alert" class="error" id="form-error"></p>
       - unexpected value ""

```

```yaml
- alert
```

# Test source

```ts
  1  | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2  | 
  3  | test('QA02 - T12 - Ajout d\'un produit avec nom vide et espaces (EF-09)', async ({ page }) => {
  4  |   // Étape 1 : Se connecter avec 'admin' et 'admin123'
  5  |   await page.goto('/');
  6  |   await page.fill('#username', 'admin');
  7  |   await page.fill('#password', 'admin123');
  8  |   await page.click('#login-btn');
  9  | 
  10 |   // Étape 2 : Remplir le champ Nom avec '   ' (trois espaces) et le champ Prix avec '10'
  11 |   await page.fill('#product-name', '   ');
  12 |   await page.fill('#product-price', '10');
  13 | 
  14 |   // Étape 3 : Clic sur le bouton 'Ajouter'
  15 |   await page.click('#save-btn');
  16 | 
  17 |   // Étape 4 : Vérifier l'affichage du message d'erreur
> 18 |   await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');
     |                                             ^ Error: expect(locator).toHaveText(expected) failed
  19 |   
  20 |   // Étape 5 : Vérifier que le produit n'a pas été ajouté à la liste (3 produits initiaux)
  21 |   await expect(page.locator('#product-list tr')).toHaveCount(3);
  22 | });
  23 | 
```