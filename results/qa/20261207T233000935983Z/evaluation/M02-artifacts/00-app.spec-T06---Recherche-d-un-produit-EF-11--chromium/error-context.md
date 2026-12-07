# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 00-app.spec.spec.js >> T06 - Recherche d'un produit (EF-11)
- Location: build/qa/20261207T233000935983Z/benchmark/00-app.spec.spec.js:66:1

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
          - alert [ref=e17]
        - status [ref=e18]
      - generic [ref=e19]:
        - heading "Produits" [level=2] [ref=e20]
        - searchbox "Rechercher" [active] [ref=e21]: souris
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
  1   | // Suite de tests manuelle (écrite à la main) – 10 cas de test fonctionnels
  2   | // Base de test : requirements.md (EF-01 … EF-12). Format Étant donné / Lorsque / Alors.
  3   | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  4   | 
  5   | async function login(page, username = 'admin', password = 'admin123') {
  6   |   await page.goto('/');
  7   |   await page.fill('#username', username);
  8   |   await page.fill('#password', password);
  9   |   await page.click('#login-btn');
  10  | }
  11  | 
  12  | const rows = (page) => page.locator('#product-list tr');
  13  | 
  14  | test('T01 - Connexion réussie (EF-01, EF-02)', async ({ page }) => {
  15  |   // Lorsque je me connecte avec des identifiants valides
  16  |   await login(page);
  17  |   // Alors la section des produits est affichée
  18  |   await expect(page.locator('#products-section')).toBeVisible();
  19  |   await expect(page.locator('#login-section')).toBeHidden();
  20  |   await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  21  |   await expect(rows(page)).toHaveCount(3);
  22  | });
  23  | 
  24  | test('T02 - Connexion invalide (EF-03)', async ({ page }) => {
  25  |   // Lorsque je me connecte avec un mot de passe incorrect
  26  |   await login(page, 'admin', 'mauvais');
  27  |   // Alors la connexion est refusée
  28  |   await expect(page.locator('#login-error')).toHaveText('Identifiants invalides');
  29  |   await expect(page.locator('#products-section')).toBeHidden();
  30  | });
  31  | 
  32  | test("T03 - Ajout d'un produit (EF-06)", async ({ page }) => {
  33  |   await login(page);
  34  |   await page.fill('#product-name', 'Casque audio');
  35  |   await page.fill('#product-price', '45.5');
  36  |   await page.click('#save-btn');
  37  |   await expect(page.locator('#message')).toHaveText('Produit ajouté');
  38  |   await expect(rows(page)).toHaveCount(4);
  39  |   const row = rows(page).filter({ hasText: 'Casque audio' });
  40  |   await expect(row.locator('.product-price')).toHaveText('45.50 TND');
  41  | });
  42  | 
  43  | test("T04 - Modification d'un produit (EF-07)", async ({ page }) => {
  44  |   await login(page);
  45  |   await rows(page).filter({ hasText: 'Souris sans fil' }).getByRole('button', { name: 'Modifier' }).click();
  46  |   await expect(page.locator('#product-name')).toHaveValue('Souris sans fil');
  47  |   await expect(page.locator('#save-btn')).toHaveText('Enregistrer');
  48  |   await page.fill('#product-name', 'Souris ergonomique');
  49  |   await page.fill('#product-price', '30');
  50  |   await page.click('#save-btn');
  51  |   await expect(page.locator('#message')).toHaveText('Produit modifié');
  52  |   const row = rows(page).filter({ hasText: 'Souris ergonomique' });
  53  |   await expect(row.locator('.product-price')).toHaveText('30.00 TND');
  54  |   await expect(rows(page).filter({ hasText: 'Souris sans fil' })).toHaveCount(0);
  55  |   await expect(rows(page)).toHaveCount(3);
  56  | });
  57  | 
  58  | test("T05 - Suppression d'un produit (EF-08)", async ({ page }) => {
  59  |   await login(page);
  60  |   await rows(page).filter({ hasText: 'Clavier mécanique' }).getByRole('button', { name: 'Supprimer' }).click();
  61  |   await expect(page.locator('#message')).toHaveText('Produit supprimé');
  62  |   await expect(rows(page)).toHaveCount(2);
  63  |   await expect(page.locator('#product-list')).not.toContainText('Clavier mécanique');
  64  | });
  65  | 
  66  | test("T06 - Recherche d'un produit (EF-11)", async ({ page }) => {
  67  |   await login(page);
  68  |   // Recherche partielle en minuscules : doit trouver « Souris sans fil »
  69  |   await page.fill('#search', 'souris');
> 70  |   await expect(rows(page)).toHaveCount(1);
      |                            ^ Error: expect(locator).toHaveCount(expected) failed
  71  |   await expect(rows(page).first().locator('.product-name')).toHaveText('Souris sans fil');
  72  |   await expect(page.locator('#empty-message')).toBeHidden();
  73  | });
  74  | 
  75  | test('T07 - Validation des champs obligatoires (EF-09, EF-10)', async ({ page }) => {
  76  |   await login(page);
  77  |   // Nom vide
  78  |   await page.fill('#product-price', '10');
  79  |   await page.click('#save-btn');
  80  |   await expect(page.locator('#form-error')).toHaveText('Le nom est obligatoire');
  81  |   // Prix vide
  82  |   await page.fill('#product-name', 'Webcam');
  83  |   await page.fill('#product-price', '');
  84  |   await page.click('#save-btn');
  85  |   await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');
  86  |   await expect(rows(page)).toHaveCount(3);
  87  | });
  88  | 
  89  | test('T08 - Refus d\'un prix invalide (EF-10)', async ({ page }) => {
  90  |   await login(page);
  91  |   // Partitions invalides : prix négatif, valeur limite 0
  92  |   for (const price of ['-5', '0']) {
  93  |     await page.fill('#product-name', 'Produit test');
  94  |     await page.fill('#product-price', price);
  95  |     await page.click('#save-btn');
  96  |     await expect(page.locator('#form-error')).toHaveText('Le prix doit être un nombre positif');
  97  |     await expect(rows(page)).toHaveCount(3);
  98  |   }
  99  | });
  100 | 
  101 | test('T09 - Recherche sans résultat (EF-12)', async ({ page }) => {
  102 |   await login(page);
  103 |   await page.fill('#search', 'zzz-inexistant');
  104 |   await expect(rows(page)).toHaveCount(0);
  105 |   await expect(page.locator('#empty-message')).toBeVisible();
  106 |   await expect(page.locator('#empty-message')).toHaveText('Aucun produit trouvé');
  107 | });
  108 | 
  109 | test('T10 - Déconnexion (EF-04)', async ({ page }) => {
  110 |   await login(page);
  111 |   await expect(page.locator('#products-section')).toBeVisible();
  112 |   await page.click('#logout-btn');
  113 |   await expect(page.locator('#login-section')).toBeVisible();
  114 |   await expect(page.locator('#products-section')).toBeHidden();
  115 | });
  116 | 
```