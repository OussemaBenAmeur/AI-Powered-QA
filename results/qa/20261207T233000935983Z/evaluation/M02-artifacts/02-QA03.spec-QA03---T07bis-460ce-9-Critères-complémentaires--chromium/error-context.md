# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 02-QA03.spec.spec.js >> QA03 - T07bis - Nom composé uniquement d'espaces (EF-09 + Critères complémentaires)
- Location: build/qa/20261207T233000935983Z/benchmark/02-QA03.spec.spec.js:3:1

# Error details

```
Error: expect(locator).toHaveCount(expected) failed

Locator:  locator('#product-list tr')
Expected: 1
Received: 0
Timeout:  2000ms

Call log:
  - Expect "toHaveCount" locator('#product-list tr') with timeout 2000ms
  - waiting for locator('#product-list tr')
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
          - textbox "Nom" [ref=e13]
          - generic [ref=e14]: Prix (TND)
          - spinbutton "Prix (TND)" [ref=e15]
          - button "Ajouter" [ref=e16] [cursor=pointer]
          - alert [ref=e17]: Le nom est obligatoire
        - status [ref=e18]
      - generic [ref=e19]:
        - heading "Produits" [level=2] [ref=e20]
        - searchbox "Rechercher" [active] [ref=e21]: Clavier
        - table [ref=e22]:
          - rowgroup [ref=e23]:
            - row [ref=e24]:
              - columnheader "Nom" [ref=e25]
              - columnheader "Prix" [ref=e26]
              - columnheader "Actions" [ref=e27]
          - rowgroup
        - paragraph [ref=e28]: Aucun produit trouvé
```

# Test source

```ts
  1  | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2  | 
  3  | test('QA03 - T07bis - Nom composé uniquement d\'espaces (EF-09 + Critères complémentaires)', async ({ page }) => {
  4  |   // Étape 1 : Se connecter avec admin / admin123
  5  |   await page.goto('/');
  6  |   await expect(page.locator('#login-section')).toBeVisible();
  7  |   
  8  |   await page.fill('#username', 'admin');
  9  |   await page.fill('#password', 'admin123');
  10 |   await page.click('#login-btn');
  11 | 
  12 |   // Vérification de la connexion réussie (EF-02)
  13 |   await expect(page.locator('#products-section')).toBeVisible();
  14 |   await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  15 |   
  16 |   // Étape 2 : Remplir le nom avec uniquement des espaces et laisser le prix vide pour tester la validation du nom d'abord
  17 |   await page.fill('#product-name', '   '); 
  18 |   await page.click('#save-btn');
  19 | 
  20 |   // Vérification de l'échec de l'enregistrement (EF-09 + Critères complémentaires)
  21 |   // Le critère spécifie que le nom nettoyé est refusé avec "Le nom est obligatoire".
  22 |   await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');
  23 | 
  24 |   // Vérification du message de succès vide (comportement attendu après erreur de validation)
  25 |   await expect(page.locator('#message')).toHaveText('');
  26 | 
  27 |   // Étape 3 : S'assurer que le nombre de produits n'a pas changé (vérifier la liste initiale via la recherche ou les actions existantes)
  28 |   // On vérifie qu'on retrouve toujours les 3 produits initiaux en cherchant l'un d'eux pour confirmer l'affichage, 
  29 |   // puis on compte les lignes.
  30 |   
  31 |   await page.fill('#search', 'Clavier');
  32 |   const rowCount = await rows(page).count();
  33 |   
  34 |   // La recherche filtre la liste. On vérifie qu'il y a exactement 1 ligne correspondant à "Clavier mécanique".
> 35 |   await expect(rows(page)).toHaveCount(1);
     |                            ^ Error: expect(locator).toHaveCount(expected) failed
  36 |   
  37 |   // Vérification spécifique de l'affichage du produit pour garantir que le DOM n'est pas corrompu par une erreur silencieuse
  38 |   const firstRow = rows(page).first();
  39 |   await expect(firstRow.locator('.product-name')).toContainText('Clavier mécanique');
  40 |   await expect(firstRow.locator('.product-price')).toHaveText('89.90 TND');
  41 | 
  42 |   // Nettoyage de la recherche pour l'état final du test (optionnel mais propre)
  43 |   await page.fill('#search', '');
  44 | });
  45 | 
  46 | // Helper fonctionnelle définie dans le contexte de test à utiliser comme référence
  47 | const rows = (page) => page.locator('#product-list tr');
  48 | 
```