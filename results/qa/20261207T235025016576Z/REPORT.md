# Assistant QA — amélioration de la suite de régression

Modèle : `qwen3.5:4b` · seed 42 · 2026-12-07T23:50:25.016724+00:00

## Résultat mesuré : avant / après assistance

| Indicateur | Suite existante | Suite augmentée |
|---|---:|---:|
| Tests valides sur la version correcte | 10 | 12 |
| Mutations détectées, sur 13 valides | 3 | 5 |
| Score de mutation | 23.1 % | 38.5 % |
| Blocs V8 exécutés (même dénominateur) | 93.2 % | 93.2 % |

**Gain : 2 mutation(s) détectée(s) en plus.**

Candidats proposés : 4 ; retenus : 2.
Les candidats sont retenus après 3 exécutions réussies dans des contextes vierges, au maximum une correction.

## Candidats IA et traçabilité

| Cas | Lacune identifiée par le modèle | Exigences | Décision |
|---|---|---|---|
| QA01 | La suite actuelle teste la modification d'un produit existant. Elle ne vérifie pas ce qui se passe lorsque l'ID modifié correspond à un produit inexistant dans le localStorage (bug potentiel non testé). | EF-07 | Rejeté |
| QA02 | Les tests manuels vérifient la déconnexion via le bouton. Ils ne testent pas explicitement le comportement exigé par les critères complémentaires : après un rechargement de page, l'utilisateur doit rester déconnecté (pas d'auto-reconnection). | EF-04 | Retenu — revue humaine à effectuer |
| QA03 | L'exigence EF-09 stipule que le nom est nettoyé des espaces extérieurs et qu'un nom vide (uniquement espaces) est refusé. Les tests actuels utilisent un champ vide `''`. Il manque le cas spécifique où l'utilisateur tape uniquement des espaces. | EF-09 | Retenu — revue humaine à effectuer |
| QA04 | Les tests actuels ne testent jamais l'interaction avec le bouton 'Annuler'. Ils supposent que la validation échoue ou réussit. Le cas où un utilisateur lance une modification, change les valeurs, puis clique sur Annuler sans enregistrer n'est pas couvert. | EF-13 | Rejeté |

## Évaluation des défauts (jamais transmis au LLM)

| Mutation | Comportement modifié | Validation du témoin | Avant | Après | Tests supplémentaires révélateurs |
|---|---|---|---|---|---|
| M01 | Prix négatif accepté | Valide | Détectée | Détectée | — |
| M02 | Recherche sensible à la casse | Valide | Détectée | Détectée | QA03 |
| M03 | Mauvais mot de passe accepté | Valide | Détectée | Détectée | — |
| M04 | Identifiant non vérifié | Valide | Survivante | Survivante | — |
| M05 | Espaces de l'identifiant non nettoyés | Valide | Survivante | Survivante | — |
| M06 | Nom composé uniquement d’espaces accepté | Valide | Survivante | Détectée | QA03 |
| M07 | Espaces de recherche non nettoyés | Valide | Survivante | Survivante | — |
| M08 | Produits perdus au rechargement | Valide | Survivante | Survivante | — |
| M09 | Déconnexion non persistante | Valide | Survivante | Détectée | QA02 |
| M10 | Annulation enregistre le nom modifié | Valide | Survivante | Survivante | — |
| M11 | Recherche limitée au préfixe | Valide | Survivante | Survivante | — |
| M12 | Plafond de prix injustifié | Valide | Survivante | Survivante | — |
| M13 | Suppression du premier produit à la place du produit choisi | Valide | Survivante | Survivante | — |

## Coût mesuré

- Appels LLM : 0.
- Temps LLM : 0 s ; tokens d'entrée : 0 ; de sortie : 0.
- Durée totale de cette exécution : 64.69 s.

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

Origine : `results/qa/20261207T234043001371Z`. La génération avait utilisé 9 appels, 164.06 s LLM, 52217 tokens d'entrée et 7889 tokens de sortie. Une relecture n'est pas une nouvelle génération.
