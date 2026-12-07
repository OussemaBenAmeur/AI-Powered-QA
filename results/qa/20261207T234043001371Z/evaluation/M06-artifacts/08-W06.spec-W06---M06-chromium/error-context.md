# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 08-W06.spec.spec.js >> W06 - M06
- Location: build/qa/20261207T234043001371Z/benchmark/08-W06.spec.spec.js:3:1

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
  1 | const {test, expect} = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2 | const rows = page => page.locator('#product-list tr');
  3 | test('W06 - M06', async ({page}) => {
  4 | await page.goto('/'); await page.fill('#username','admin');await page.fill('#password','admin123'); await page.click('#login-btn');
> 5 | await page.fill('#product-name','   '); await page.fill('#product-price','10');await page.click('#save-btn'); await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');
    |                                                                                                                                                         ^ Error: expect(locator).toHaveText(expected) failed
  6 | });
  7 | 
```