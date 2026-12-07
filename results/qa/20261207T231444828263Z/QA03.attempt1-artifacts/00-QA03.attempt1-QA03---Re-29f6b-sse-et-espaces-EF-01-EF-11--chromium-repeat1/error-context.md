# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 00-QA03.attempt1.spec.js >> QA03 - Recherche insensible à la casse et espaces (EF-01, EF-11)
- Location: build/qa/20261207T231444828263Z/QA03-attempt1/00-QA03.attempt1.spec.js:3:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: locator('#product-list tr').filter({ hasText: 'Souris sans fil' })
Expected: visible
Timeout: 2000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" locator('#product-list tr').filter({ hasText: 'Souris sans fil' }) with timeout 2000ms
  - waiting for locator('#product-list tr').filter({ hasText: 'Souris sans fil' })

```

```yaml
- banner:
  - heading "GestStock" [level=1]
  - text: Bienvenue, admin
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
  - searchbox "Rechercher": CLAVIER MÉCANIQUE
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
```

# Test source

```ts
  1  | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2  | 
  3  | test('QA03 - Recherche insensible à la casse et espaces (EF-01, EF-11)', async ({ page }) => {
  4  |   // Étape 1 : Se connecter (EF-01)
  5  |   await page.goto('/');
  6  |   await page.fill('#username', 'admin');
  7  |   await page.fill('#password', 'admin123');
  8  |   await page.click('#login-btn');
  9  | 
  10 |   // Vérification implicite de la connexion réussie via l'affichage de la liste
  11 |   await expect(page.locator('#products-section')).toBeVisible();
  12 |   await expect(page.locator('#login-section')).toBeHidden();
  13 | 
  14 |   // Étape 2 : Remplir le champ de recherche avec '  CLAVIER MÉCANIQUE  '
  15 |   await page.fill('#search', '  CLAVIER MÉCANIQUE  ');
  16 | 
  17 |   // Étape 3 : Observer le filtrage en temps réel
  18 |   // Attendre un peu pour permettre l'exécution du script JS de l'application
  19 |   await page.waitForTimeout(500);
  20 | 
  21 |   // Vérification du résultat attendu :
  22 |   // 1. Le produit 'Clavier mécanique' est affiché dans la liste.
  23 |   // 2. La recherche est insensible à la casse (CLAVIER vs clavier).
  24 |   // 3. Les espaces extérieurs sont ignorés.
  25 |   const rows = page.locator('#product-list tr');
  26 |   const row = rows.filter({ hasText: 'Clavier mécanique' });
  27 | 
  28 |   await expect(row).toBeVisible();
  29 |   await expect(row.locator('.product-name')).toHaveText('Clavier mécanique');
  30 |   
  31 |   // Vérification que le produit initial est toujours présent (pas de faux négatifs)
  32 |   const initialRow = rows.filter({ hasText: 'Souris sans fil' });
> 33 |   await expect(initialRow).toBeVisible();
     |                            ^ Error: expect(locator).toBeVisible() failed
  34 | });
  35 | 
```