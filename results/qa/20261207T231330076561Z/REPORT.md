# Assistant QA — amélioration de la suite de régression

Modèle : `qwen3.5:4b` · seed 42 · 2026-12-07T23:13:30.076674+00:00

## Résultat mesuré : avant / après assistance

| Indicateur | Suite existante | Suite augmentée |
|---|---:|---:|
| Tests valides sur la version correcte | 10 | 13 |
| Mutations détectées, sur 13 valides | 3 | 5 |
| Score de mutation | 23.1 % | 38.5 % |
| Blocs V8 exécutés (même dénominateur) | 93.2 % | 93.2 % |

**Gain : 2 mutation(s) détectée(s) en plus.**

Candidats proposés : 4 ; retenus : 3.
Les candidats sont retenus après 3 réussites consécutives sur la référence, au maximum une correction.

## Candidats IA et traçabilité

| Cas | Lacune identifiée par le modèle | Exigences | Décision |
|---|---|---|---|
| QA01 | La suite ne vérifie pas le nettoyage des espaces extérieurs sur l'identifiant. L'exigence EF-01 précise que l'identifiant doit être exactement 'admin' après suppression des espaces. | EF-01, EF-03 | Rejeté |
| QA02 | L'exigence EF-09 stipule que le nom nettoyé des espaces extérieurs doit être refusé s'il est constitué uniquement d'espaces. La suite ne teste pas ce cas spécifique. | EF-09 | Retenu — revue humaine à effectuer |
| QA03 | L'exigence EF-10 exige que le prix soit strictement positif. La suite teste les prix vides et négatifs lors de l'ajout, mais pas lors de la modification. | EF-10 | Retenu — revue humaine à effectuer |
| QA04 | L'exigence EF-11 précise que la recherche ignore la casse et les espaces extérieurs. La suite teste la minuscule, mais pas la casse mixte ou les espaces dans la requête. | EF-11 | Retenu — revue humaine à effectuer |

## Évaluation des défauts (jamais transmis au LLM)

| Mutation | Comportement modifié | Validation du témoin | Avant | Après | Tests supplémentaires révélateurs |
|---|---|---|---|---|---|
| M01 | Prix négatif accepté | Valide | Détectée | Détectée | QA03 |
| M02 | Recherche sensible à la casse | Valide | Détectée | Détectée | QA04 |
| M03 | Mauvais mot de passe accepté | Valide | Détectée | Détectée | — |
| M04 | Identifiant non vérifié | Valide | Survivante | Survivante | — |
| M05 | Espaces de l'identifiant non nettoyés | Valide | Survivante | Survivante | — |
| M06 | Nom composé uniquement d’espaces accepté | Valide | Survivante | Détectée | QA02 |
| M07 | Espaces de recherche non nettoyés | Valide | Survivante | Détectée | QA04 |
| M08 | Produits perdus au rechargement | Valide | Survivante | Survivante | — |
| M09 | Déconnexion non persistante | Valide | Survivante | Survivante | — |
| M10 | Annulation enregistre le nom modifié | Valide | Survivante | Survivante | — |
| M11 | Recherche limitée au préfixe | Valide | Survivante | Survivante | — |
| M12 | Plafond de prix injustifié | Valide | Survivante | Survivante | — |
| M13 | Suppression du premier produit à la place du produit choisi | Valide | Survivante | Survivante | — |

## Coût mesuré

- Appels LLM : 0.
- Temps LLM : 0 s ; tokens d'entrée : 0 ; de sortie : 0.
- Durée totale de cette exécution : 63.54 s.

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

## Génération archivée utilisée pour la relecture

Origine : `results/qa/20261207T230734051915Z`. La génération avait utilisé 8 appels, 80.17 s LLM, 42192 tokens d'entrée et 4158 tokens de sortie. Une relecture n'est pas une nouvelle génération.
