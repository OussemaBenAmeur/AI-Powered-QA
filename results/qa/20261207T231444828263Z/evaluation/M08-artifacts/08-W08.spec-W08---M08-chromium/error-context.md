# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 08-W08.spec.spec.js >> W08 - M08
- Location: build/qa/20261207T231444828263Z/benchmark/08-W08.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toHaveCount(expected) failed

Locator:  locator('#product-list tr').filter({ hasText: 'Webcam' })
Expected: 1
Received: 0
Timeout:  2000ms

Call log:
  - Expect "toHaveCount" locator('#product-list tr').filter({ hasText: 'Webcam' }) with timeout 2000ms
  - waiting for locator('#product-list tr').filter({ hasText: 'Webcam' })
    21 × locator resolved to 0 elements
       - unexpected value "0"

```

# Page snapshot

```yaml
- generic [active] [ref=f1e1]:
  - banner [ref=f1e2]:
    - heading "GestStock" [level=1] [ref=f1e3]
    - generic [ref=f1e4]:
      - generic [ref=f1e5]: Bienvenue, admin
      - button "Se déconnecter" [ref=f1e6] [cursor=pointer]
  - main [ref=f1e7]:
    - generic [ref=f1e8]:
      - generic [ref=f1e9]:
        - heading "Nouveau produit" [level=2] [ref=f1e10]
        - generic [ref=f1e11]:
          - generic [ref=f1e12]: Nom
          - textbox "Nom" [ref=f1e13]
          - generic [ref=f1e14]: Prix (TND)
          - spinbutton "Prix (TND)" [ref=f1e15]
          - button "Ajouter" [ref=f1e16] [cursor=pointer]
          - alert [ref=f1e17]
        - status [ref=f1e18]
      - generic [ref=f1e19]:
        - heading "Produits" [level=2] [ref=f1e20]
        - searchbox "Rechercher" [ref=f1e21]
        - table [ref=f1e22]:
          - rowgroup [ref=f1e23]:
            - row [ref=f1e24]:
              - columnheader "Nom" [ref=f1e25]
              - columnheader "Prix" [ref=f1e26]
              - columnheader "Actions" [ref=f1e27]
          - rowgroup [ref=f1e28]:
            - row [ref=f1e29]:
              - cell "Clavier mécanique" [ref=f1e30]
              - cell "89.90 TND" [ref=f1e31]
              - cell [ref=f1e32]:
                - button "Modifier" [ref=f1e33] [cursor=pointer]
                - button "Supprimer" [ref=f1e34] [cursor=pointer]
            - row [ref=f1e35]:
              - cell "Souris sans fil" [ref=f1e36]
              - cell "24.50 TND" [ref=f1e37]
              - cell [ref=f1e38]:
                - button "Modifier" [ref=f1e39] [cursor=pointer]
                - button "Supprimer" [ref=f1e40] [cursor=pointer]
            - row [ref=f1e41]:
              - cell "Écran 24 pouces" [ref=f1e42]
              - cell "159.00 TND" [ref=f1e43]
              - cell [ref=f1e44]:
                - button "Modifier" [ref=f1e45] [cursor=pointer]
                - button "Supprimer" [ref=f1e46] [cursor=pointer]
```

# Test source

```ts
  1 | const {test, expect} = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2 | const rows = page => page.locator('#product-list tr');
  3 | test('W08 - M08', async ({page}) => {
  4 | await page.goto('/'); await page.fill('#username','admin');await page.fill('#password','admin123'); await page.click('#login-btn');
> 5 | await page.fill('#product-name','Webcam'); await page.fill('#product-price','40');await page.click('#save-btn'); await page.reload();await expect(rows(page).filter({hasText:'Webcam'})).toHaveCount(1);
    |                                                                                                                                                                                          ^ Error: expect(locator).toHaveCount(expected) failed
  6 | });
  7 | 
```