# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 01-QA02.spec.spec.js >> QA02 - T10bis - Déconnexion avec rechargement de page (EF-04 + Critères complémentaires)
- Location: build/qa/20261207T234043001371Z/benchmark/01-QA02.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator:  locator('#login-section')
Expected: visible
Received: hidden
Timeout:  2000ms

Call log:
  - Expect "toBeVisible" locator('#login-section') with timeout 2000ms
  - waiting for locator('#login-section')
    21 × locator resolved to <section hidden="" class="card" id="login-section">…</section>
       - unexpected value "hidden"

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
      - row "Produit de validation 19.99 TND Modifier Supprimer":
        - cell "Produit de validation"
        - cell "19.99 TND"
        - cell "Modifier Supprimer":
          - button "Modifier"
          - button "Supprimer"
```

# Test source

```ts
  1  | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2  | 
  3  | test('QA02 - T10bis - Déconnexion avec rechargement de page (EF-04 + Critères complémentaires)', async ({ page }) => {
  4  |   // Étape 1 : Se connecter pour initialiser la session et les données
  5  |   await page.goto('/');
  6  |   
  7  |   await page.fill('#username', 'admin');
  8  |   await page.fill('#password', 'admin123');
  9  |   await page.click('#login-btn');
  10 | 
  11 |   // Vérification que l'utilisateur est bien connecté après connexion réussie (EF-02)
  12 |   await expect(page.locator('#products-section')).toBeVisible();
  13 |   await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  14 |   
  15 |   // Ajout d'un produit pour garantir la persistance des données dans localStorage lors du reload
  16 |   // (sans cela, le test pourrait échouer si le localStorage est vide ou contient des artefacts)
  17 |   const row = page.locator('.product-row').filter({ hasText: 'Clavier mécanique' });
  18 |   
  19 |   await page.fill('#product-name', 'Produit de validation');
  20 |   await page.fill('#product-price', '19.99');
  21 |   await page.click('#save-btn');
  22 | 
  23 |   // Étape 2 : Déconnexion explicite (EF-04) pour nettoyer la session avant le reload
  24 |   await page.click('#logout-btn');
  25 |   
  26 |   // Vérification après déconnexion manuelle
  27 |   await expect(page.locator('#login-section')).toBeVisible();
  28 |   await expect(page.locator('#products-section')).toBeHidden();
  29 | 
  30 |   // Étape 3 : Rechargement de la page pour tester les critères complémentaires (pas d'auto-reconnection)
  31 |   await page.reload({ waitUntil: 'networkidle' });
  32 | 
  33 |   // Vérifications attendues après rechargement : l'utilisateur reste déconnecté
  34 |     
  35 |   // Le formulaire de connexion doit être visible car la session a été perdue avec le reload
> 36 |   await expect(page.locator('#login-section')).toBeVisible();
     |                                                ^ Error: expect(locator).toBeVisible() failed
  37 |   
  38 |   // La section des produits reste cachée car on n'est plus connecté
  39 |   await expect(page.locator('#products-section')).toBeHidden();
  40 | 
  41 |   // Le bouton 'Se déconnecter' ne doit pas être présent (il est dans le header qui cache la section produits)
  42 |   await expect(page.locator('#logout-btn')).toBeHidden();
  43 | 
  44 |   // Le message de bienvenue n'est plus affiché car l'utilisateur n'est plus connecté
  45 |   await expect(page.locator('#welcome')).toHaveText('');
  46 | 
  47 |   // Les données persistantes (produit ajouté précédemment) doivent rester cachées tant que l'utilisateur n'est pas connecté
  48 |   const rows = page.locator('.product-row');
  49 |   await expect(rows).toHaveCount(0);
  50 | });
  51 | 
```