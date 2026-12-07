# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 14-W12.spec.spec.js >> W12 - M12
- Location: build/qa/20261207T234043001371Z/benchmark/14-W12.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toHaveCount(expected) failed

Locator:  locator('#product-list tr').filter({ hasText: 'Écran premium' })
Expected: 1
Received: 0
Timeout:  2000ms

Call log:
  - Expect "toHaveCount" locator('#product-list tr').filter({ hasText: 'Écran premium' }) with timeout 2000ms
  - waiting for locator('#product-list tr').filter({ hasText: 'Écran premium' })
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
          - textbox "Nom" [ref=e13]: Écran premium
          - generic [ref=e14]: Prix (TND)
          - spinbutton "Prix (TND)" [ref=e15]: "200.25"
          - button "Ajouter" [active] [ref=e16] [cursor=pointer]
          - alert [ref=e17]: Le prix doit être un nombre positif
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
  1 | const {test, expect} = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2 | const rows = page => page.locator('#product-list tr');
  3 | test('W12 - M12', async ({page}) => {
  4 | await page.goto('/'); await page.fill('#username','admin');await page.fill('#password','admin123'); await page.click('#login-btn');
> 5 | await page.fill('#product-name','Écran premium'); await page.fill('#product-price','200.25');await page.click('#save-btn'); await expect(rows(page).filter({hasText:'Écran premium'})).toHaveCount(1);
    |                                                                                                                                                                                        ^ Error: expect(locator).toHaveCount(expected) failed
  6 | });
  7 | 
```