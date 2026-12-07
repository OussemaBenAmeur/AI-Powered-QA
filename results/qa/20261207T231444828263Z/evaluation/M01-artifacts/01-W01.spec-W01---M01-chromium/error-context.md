# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 01-W01.spec.spec.js >> W01 - M01
- Location: build/qa/20261207T231444828263Z/benchmark/01-W01.spec.spec.js:3:1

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
  1 | const {test, expect} = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2 | const rows = page => page.locator('#product-list tr');
  3 | test('W01 - M01', async ({page}) => {
  4 | await page.goto('/'); await page.fill('#username','admin');await page.fill('#password','admin123'); await page.click('#login-btn');
> 5 | await page.fill('#product-name','Webcam'); await page.fill('#product-price','-5');await page.click('#save-btn'); await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');
    |                                                                                                                                                            ^ Error: expect(locator).toHaveText(expected) failed
  6 | });
  7 | 
```