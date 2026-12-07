# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 03-W03.spec.spec.js >> W03 - M03
- Location: build/qa/20261207T231444828263Z/benchmark/03-W03.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toBeHidden() failed

Locator:  locator('#products-section')
Expected: hidden
Received: visible
Timeout:  2000ms

Call log:
  - Expect "toBeHidden" locator('#products-section') with timeout 2000ms
  - waiting for locator('#products-section')
    21 × locator resolved to <section id="products-section">…</section>
       - unexpected value "visible"

```

```yaml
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
  - rowgroup
  - rowgroup
```

# Test source

```ts
  1 | const {test, expect} = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2 | const rows = page => page.locator('#product-list tr');
  3 | test('W03 - M03', async ({page}) => {
  4 | await page.goto('/'); await page.fill('#username','admin');await page.fill('#password','admin123'); await page.click('#login-btn');
> 5 | await page.click('#logout-btn'); await page.fill('#username','admin');await page.fill('#password','faux'); await page.click('#login-btn');await expect(page.locator('#products-section')).toBeHidden();
    |                                                                                                                                                                                           ^ Error: expect(locator).toBeHidden() failed
  6 | });
  7 | 
```