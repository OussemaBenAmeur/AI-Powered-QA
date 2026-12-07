# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 00-QA02.attempt0.spec.js >> QA02 - T10bis - Déconnexion avec rechargement de page (EF-04 + Critères complémentaires)
- Location: build/qa/20261207T233000935983Z/QA02-attempt0/00-QA02.attempt0.spec.js:3:1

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
      - row "Produit test QA02 9.99 TND Modifier Supprimer":
        - cell "Produit test QA02"
        - cell "9.99 TND"
        - cell "Modifier Supprimer":
          - button "Modifier"
          - button "Supprimer"
```

# Test source

```ts
  1  | const { test, expect } = require("/home/gnar/Desktop/myAcademicProjects/agnes/qa/coverage_fixture.cjs");
  2  | 
  3  | test('QA02 - T10bis - Déconnexion avec rechargement de page (EF-04 + Critères complémentaires)', async ({ page }) => {
  4  |   // Étape 1 : Se connecter avec admin / admin123
  5  |   await page.goto('/');
  6  |   
  7  |   // Vérification initiale avant connexion pour être sûr qu'on part d'un état propre ou vide
  8  |   await expect(page.locator('#login-section')).toBeVisible();
  9  | 
  10 |   await page.fill('#username', 'admin');
  11 |   await page.fill('#password', 'admin123');
  12 |   await page.click('#login-btn');
  13 | 
  14 |   // Vérification après connexion réussie (EF-02, EF-04)
  15 |   await expect(page.locator('#products-section')).toBeVisible();
  16 |   await expect(page.locator('#welcome')).toHaveText('Bienvenue, admin');
  17 |   
  18 |   // On peut ajouter un produit pour avoir des données réelles au cas où le localStorage est vide ou ne contient que les produits initiaux
  19 |   // (ceci garantit que la déconnexion remet bien en état de connexion)
  20 |   await page.fill('#product-name', 'Produit test QA02');
  21 |   await page.fill('#product-price', '9.99');
  22 |   await page.click('#save-btn');
  23 |   
  24 |   const row = page.locator('.product-row').filter({ hasText: 'Produit test QA02' });
  25 |   expect(await row.count()).toBe(1);
  26 | 
  27 |   // Étape 2 : Recharger la page (Test des critères complémentaires)
  28 |   await page.reload();
  29 | 
  30 |   // Vérifications attendues après rechargement de page :
  31 |   
  32 |   // EF-04 + Critère complémentaire : L'utilisateur ne se reconnecte pas automatiquement.
  33 |   // Le formulaire de connexion doit être visible.
> 34 |   await expect(page.locator('#login-section')).toBeVisible();
     |                                                ^ Error: expect(locator).toBeVisible() failed
  35 |   
  36 |   // Le bouton 'Se déconnecter' n'est plus présent dans la section produits (car celle-ci est cachée).
  37 |   // On vérifie que le header ne contient pas d'éléments liés à l'utilisateur connecté ou au logout.
  38 |   await expect(page.locator('#logout-btn')).toBeHidden();
  39 |   
  40 |   // La section des produits reste cachée car on n'est plus connecté.
  41 |   await expect(page.locator('#products-section')).toBeHidden();
  42 | 
  43 |   // Vérification supplémentaire pour confirmer que la session a bien été perdue (pas d'auto-reconnection) :
  44 |   // Le message de bienvenue ne doit pas être affiché, ni les produits chargés.
  45 |   await expect(page.locator('#welcome')).toHaveText('');
  46 |   
  47 |   // Même si le localStorage contient des données persistantes, elles doivent rester cachées tant que l'utilisateur n'est pas connecté.
  48 |   const rows = page.locator('.product-row');
  49 |   await expect(rows).toHaveCount(0);
  50 | 
  51 |   // Vérification du message de statut (qui reste présent même s'il est vide selon les remarques) :
  52 |   // On vérifie qu'il existe mais que son contenu est vide ou conforme à l'état non connecté.
  53 |   const messages = page.locator('#message');
  54 |   await expect(messages).toBeVisible(); 
  55 | });
  56 | 
```