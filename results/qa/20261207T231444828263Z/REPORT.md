# Assistant QA — amélioration de la suite de régression

Modèle : `qwen3.5:4b` · seed 42 · 2026-12-07T23:14:44.828400+00:00

## Résultat mesuré : avant / après assistance

| Indicateur | Suite existante | Suite augmentée |
|---|---:|---:|
| Tests valides sur la version correcte | 10 | 10 |
| Mutations détectées, sur 13 valides | 3 | 3 |
| Score de mutation | 23.1 % | 23.1 % |
| Blocs V8 exécutés (même dénominateur) | 92.9 % | 92.9 % |

**Gain : 0 mutation(s) détectée(s) en plus.**

Candidats proposés : 4 ; retenus : 0.
Les candidats sont retenus après 3 réussites consécutives sur la référence, au maximum une correction.

## Candidats IA et traçabilité

| Cas | Lacune identifiée par le modèle | Exigences | Décision |
|---|---|---|---|
| QA01 | La suite ne vérifie pas que les données persistent après un rechargement de page et que la session utilisateur est maintenue (ou perdue selon le contexte), ni que l'état du formulaire est respecté après rechargement. | EF-04, EF-06 | Rejeté |
| QA02 | La suite teste la modification réussie mais ne vérifie pas le comportement spécifique du bouton 'Annuler' qui doit réinitialiser le formulaire sans supprimer les données du produit. | EF-07, EF-13 | Rejeté |
| QA03 | Bien que l'exigence mentionne l'ignorance de la casse, la suite ne teste pas explicitement la combinaison d'espaces et de majuscules/minuscules simultanées, ni le nettoyage des espaces extérieurs de la requête. | EF-11 | Rejeté |
| QA04 | L'exigence précise que 'un nom constitué uniquement d'espaces est refusé'. La suite ne teste pas ce cas de bord spécifique où le champ contient uniquement des espaces. | EF-09 | Rejeté |

## Évaluation des défauts (jamais transmis au LLM)

| Mutation | Comportement modifié | Validation du témoin | Avant | Après | Tests supplémentaires révélateurs |
|---|---|---|---|---|---|
| M01 | Prix négatif accepté | Valide | Détectée | Détectée | — |
| M02 | Recherche sensible à la casse | Valide | Détectée | Détectée | — |
| M03 | Mauvais mot de passe accepté | Valide | Détectée | Détectée | — |
| M04 | Identifiant non vérifié | Valide | Survivante | Survivante | — |
| M05 | Espaces de l'identifiant non nettoyés | Valide | Survivante | Survivante | — |
| M06 | Nom composé uniquement d’espaces accepté | Valide | Survivante | Survivante | — |
| M07 | Espaces de recherche non nettoyés | Valide | Survivante | Survivante | — |
| M08 | Produits perdus au rechargement | Valide | Survivante | Survivante | — |
| M09 | Déconnexion non persistante | Valide | Survivante | Survivante | — |
| M10 | Annulation enregistre le nom modifié | Valide | Survivante | Survivante | — |
| M11 | Recherche limitée au préfixe | Valide | Survivante | Survivante | — |
| M12 | Plafond de prix injustifié | Valide | Survivante | Survivante | — |
| M13 | Suppression du premier produit à la place du produit choisi | Valide | Survivante | Survivante | — |

## Coût mesuré

- Appels LLM : 9.
- Temps LLM : 90.4 s ; tokens d'entrée : 48936 ; de sortie : 4326.
- Durée totale de cette exécution : 173.57 s.

## Limites et interprétation

- Comparaison avant/après de la même suite ; aucune conclusion sur une supériorité humaine ou IA.
- La suite initiale reste intégralement conservée. Aucun test défaillant sur la référence ne sert de détecteur.
- Les scénarios, prompts et corrections sont figés avant de construire ou tester les mutations.
- Chaque mutation est vérifiée par un test témoin indépendant : il passe sur la référence et échoue sur cette mutation.
- Ces défauts sont synthétiques et conçus pour cette petite application ; ils ne représentent pas tous les défauts réels.
- La couverture mesure les blocs observés par V8, pas une preuve de couverture sémantique ; elle peut être affectée par les rechargements.
- Trois réussites et les filtres automatiques ne prouvent pas la qualité des oracles. Les tests retenus demandent une revue humaine.
- Les résultats dépendent du modèle, du seed, du contexte et des critères. Aucun résultat favorable n’est imposé.
- Les fichiers de requête permettent de vérifier que le catalogue de mutations et les tests témoins ne figurent pas dans les entrées du LLM.
