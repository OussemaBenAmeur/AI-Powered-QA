# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 02-QA03.spec.spec.js >> QA03 - T13 - Modification d'un produit avec prix négatif (EF-10)
- Location: build/qa/20261207T231330076561Z/benchmark/02-QA03.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toHaveText(expected) failed

Locator:  locator('#form-error')
Expected: "Le prix doit être un nombre positif"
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
  19 |   await expect(page.locator('#product-price')).toHaveValue('89.9');
  20 |   await expect(page.locator('#save-btn')).toHaveText('Enregistrer');
  21 |   
  22 |   // Je remplis le prix avec une valeur négative
  23 |   await page.fill('#product-price', '-10');
  24 |   
  25 |   // Je clique sur Enregistrer
  26 |   await page.click('#save-btn');
  27 |   
  28 |   // Alors le message d'erreur est affiché
> 29 |   await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');
     |                                             ^ Error: expect(locator).toHaveText(expected) failed
  30 |   
  31 |   // Et le produit ne doit pas être modifié dans la liste
  32 |   await expect(page.locator('#product-list tr').filter({ hasText: 'Clavier mécanique' })).toHaveCount(1);
  33 |   await expect(page.locator('#product-list tr').filter({ hasText: 'Clavier mécanique' }).locator('.product-price')).toHaveText('89.90 TND');
  34 | });
  35 | 
```