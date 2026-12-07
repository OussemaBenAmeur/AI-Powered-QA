# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 00-QA04.attempt1.spec.js >> QA04 - Validation du nom vide après nettoyage (EF-09)
- Location: build/qa/20261207T231444828263Z/QA04-attempt1/00-QA04.attempt1.spec.js:3:1

# Error details

```
Error: expect(locator).toBeHidden() failed

Locator:  locator('#message')
Expected: hidden
Received: visible
Timeout:  2000ms

Call log:
  - Expect "toBeHidden" locator('#message') with timeout 2000ms
  - waiting for locator('#message')
    21 × locator resolved to <p id="message" role="status" class="success"></p>
       - unexpected value "visible"

```

```yaml
- status
```

# Test source

```ts
  1  | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2  | 
  3  | test('QA04 - Validation du nom vide après nettoyage (EF-09)', async ({ page }) => {
  4  |   // Étape 1 : Se connecter
  5  |   await page.goto('/');
  6  |   await page.fill('#username', 'admin');
  7  |   await page.fill('#password', 'admin123');
  8  |   await page.click('#login-btn');
  9  |   await expect(page.locator('#products-section')).toBeVisible();
  10 | 
  11 |   // Étape 2 : Remplir le champ 'Nom' avec uniquement des espaces
  12 |   await page.fill('#product-name', '   ');
  13 | 
  14 |   // Étape 3 : Remplir le champ 'Prix' avec une valeur valide
  15 |   await page.fill('#product-price', '10');
  16 | 
  17 |   // Étape 4 : Cliquer sur 'Ajouter'
  18 |   await page.click('#save-btn');
  19 | 
  20 |   // Vérification du résultat attendu
  21 |   // Le produit n'est pas enregistré et le message d'erreur est affiché
  22 |   await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');
  23 |   // Le message de succès doit rester caché car l'opération n'a pas réussi
> 24 |   await expect(page.locator('#message')).toBeHidden();
     |                                          ^ Error: expect(locator).toBeHidden() failed
  25 | });
  26 | 
```