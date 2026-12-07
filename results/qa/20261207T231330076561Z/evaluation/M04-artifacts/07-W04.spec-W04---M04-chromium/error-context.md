# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 07-W04.spec.spec.js >> W04 - M04
- Location: build/qa/20261207T231330076561Z/benchmark/07-W04.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toHaveText(expected) failed

Locator:  locator('#login-error')
Expected: "Identifiants invalides"
Received: ""
Timeout:  2000ms

Call log:
  - Expect "toHaveText" locator('#login-error') with timeout 2000ms
  - waiting for locator('#login-error')
    21 × locator resolved to <p role="alert" class="error" id="login-error"></p>
       - unexpected value ""

```

```yaml
- banner:
  - heading "GestStock" [level=1]
  - text: Bienvenue, intrus
  - button "Se déconnecter"
- main:
  - heading "Nouveau produit" [level=2]
  - text: Nom
  - textbox "Nom"
  - text: Prix (TND)
  - spinbutton "Prix (TND)"
  - button "Ajouter"
  - alert
  - status
  - heading "Produits" [level=2]
  - searchbox "Rechercher"
  - table:
    - rowgroup:
      - row "Nom Prix Actions":
        - columnheader "Nom"
        - columnheader "Prix"
        - columnheader "Actions"
    - rowgroup:
      - row "Clavier mécanique 89.90 TND Modifier Supprimer":
        - cell "Clavier mécanique"
        - cell "89.90 TND"
        - cell "Modifier Supprimer":
          - button "Modifier"
          - button "Supprimer"
      - row "Souris sans fil 24.50 TND Modifier Supprimer":
        - cell "Souris sans fil"
        - cell "24.50 TND"
        - cell "Modifier Supprimer":
          - button "Modifier"
          - button "Supprimer"
      - row "Écran 24 pouces 159.00 TND Modifier Supprimer":
        - cell "Écran 24 pouces"
        - cell "159.00 TND"
        - cell "Modifier Supprimer":
          - button "Modifier"
          - button "Supprimer"
```

# Test source

```ts
  1 | const {test, expect} = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2 | const rows = page => page.locator('#product-list tr');
  3 | test('W04 - M04', async ({page}) => {
  4 | await page.goto('/'); await page.fill('#username','admin');await page.fill('#password','admin123'); await page.click('#login-btn');
> 5 | await page.click('#logout-btn'); await page.fill('#username','intrus');await page.fill('#password','admin123'); await page.click('#login-btn');await expect(page.locator('#login-error')).toHaveText('Identifiants invalides');
    |                                                                                                                                                                                           ^ Error: expect(locator).toHaveText(expected) failed
  6 | });
  7 | 
```