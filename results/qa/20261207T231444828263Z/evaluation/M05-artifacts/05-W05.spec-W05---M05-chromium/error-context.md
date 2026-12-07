# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 05-W05.spec.spec.js >> W05 - M05
- Location: build/qa/20261207T231444828263Z/benchmark/05-W05.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator:  locator('#products-section')
Expected: visible
Received: hidden
Timeout:  2000ms

Call log:
  - Expect "toBeVisible" locator('#products-section') with timeout 2000ms
  - waiting for locator('#products-section')
    21 × locator resolved to <section hidden="" id="products-section">…</section>
       - unexpected value "hidden"

```

```yaml
- banner:
  - heading "GestStock" [level=1]
- main:
  - heading "Connexion" [level=2]
  - text: Nom d'utilisateur
  - textbox "Nom d'utilisateur": admin
  - text: Mot de passe
  - textbox "Mot de passe": admin123
  - button "Se connecter"
  - alert: Identifiants invalides
```

# Test source

```ts
  1 | const {test, expect} = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2 | const rows = page => page.locator('#product-list tr');
  3 | test('W05 - M05', async ({page}) => {
  4 | await page.goto('/'); await page.fill('#username','admin');await page.fill('#password','admin123'); await page.click('#login-btn');
> 5 | await page.click('#logout-btn'); await page.fill('#username','  admin  ');await page.fill('#password','admin123'); await page.click('#login-btn');await expect(page.locator('#products-section')).toBeVisible();
    |                                                                                                                                                                                                   ^ Error: expect(locator).toBeVisible() failed
  6 | });
  7 | 
```