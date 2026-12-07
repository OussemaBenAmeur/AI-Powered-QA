# Contrat complémentaire de GestStock

Ces critères explicitent des comportements déjà implémentés dans `app/`. Ils complètent
`requirements.md` pour l'amélioration de la suite ; aucune fonctionnalité n'est ajoutée.

- **EF-01 / EF-03** : l'identifiant doit être exactement `admin` après suppression des espaces
  extérieurs. Un identifiant incorrect est refusé même avec le mot de passe `admin123`.
- **EF-09** : le nom d'un produit est nettoyé des espaces extérieurs ; un nom constitué uniquement
  d'espaces est refusé avec `Le nom est obligatoire`.
- **EF-10** : tout prix numérique strictement positif est valide ; aucun plafond de prix n'est prévu.
- **EF-11** : la recherche porte sur une sous-chaîne, ignore la casse et les espaces extérieurs
  de la requête. Elle ne se limite pas au début du nom.
- **EF-06 / EF-07 / EF-08** : les ajouts, modifications et suppressions restent enregistrés après
  un rechargement de la page dans le même navigateur.
- **EF-04** : après déconnexion, un rechargement ne reconnecte pas l'utilisateur.
- **EF-13** : pendant une modification, `Annuler` abandonne les changements, réinitialise le
  formulaire et conserve les valeurs du produit dans la liste.
