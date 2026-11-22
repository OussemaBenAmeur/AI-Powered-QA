# Exigences fonctionnelles – Application « GestStock »

Ces exigences constituent la **base de test** commune aux deux approches
(tests manuels Playwright et tests générés par Ollama).

L'application est servie à la racine `/` (fichier `index.html`).
Les données sont stockées dans le `localStorage` du navigateur.

## Authentification

- **EF-01** – L'utilisateur se connecte avec un nom d'utilisateur et un mot de passe.
  Compte valide : utilisateur `admin`, mot de passe `admin123`.
- **EF-02** – Si les identifiants sont valides, le formulaire de connexion est masqué,
  la section des produits est affichée et le message `Bienvenue, admin` apparaît.
- **EF-03** – Si le nom d'utilisateur ou le mot de passe est incorrect, la connexion est refusée,
  la section des produits reste masquée et le message `Identifiants invalides` est affiché.
- **EF-04** – Le bouton `Se déconnecter` ramène l'utilisateur au formulaire de connexion
  et masque la section des produits.

## Gestion des produits

- **EF-05** – Après connexion, la liste affiche les produits initiaux :
  `Clavier mécanique` (89.90), `Souris sans fil` (24.50), `Écran 24 pouces` (159.00).
  Chaque prix est affiché avec deux décimales suivies de ` TND` (ex. `89.90 TND`).
- **EF-06** – Le formulaire permet d'ajouter un produit (nom + prix) avec le bouton `Ajouter`.
  Le produit apparaît alors dans la liste et le message `Produit ajouté` est affiché.
- **EF-07** – Le bouton `Modifier` d'un produit remplit le formulaire avec ses valeurs ;
  le bouton du formulaire devient `Enregistrer`. Après validation, la liste affiche les
  nouvelles valeurs et le message `Produit modifié` est affiché.
- **EF-08** – Le bouton `Supprimer` d'un produit le retire de la liste et affiche le message
  `Produit supprimé`.

## Validation du formulaire

- **EF-09** – Le nom est obligatoire. S'il est vide, le produit n'est pas enregistré et le
  message `Le nom est obligatoire` est affiché.
- **EF-10** – Le prix est obligatoire et doit être un nombre strictement positif.
  Sinon (vide, zéro, négatif), le produit n'est pas enregistré et le message
  `Le prix doit être un nombre positif` est affiché.

## Recherche

- **EF-11** – Le champ de recherche filtre la liste en temps réel : seuls les produits dont le
  nom **contient** le texte saisi sont affichés. La recherche **ne tient pas compte de la casse**
  (majuscules/minuscules).
- **EF-12** – Si aucun produit ne correspond, la liste est vide et le message
  `Aucun produit trouvé` est affiché.
