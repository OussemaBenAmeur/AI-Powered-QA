# Résultats bruts de l'expérience

Généré automatiquement par `run_experiment.py`. Toutes les valeurs sont mesurées.

| Suite | Tests générés | Tests exécutables | Réussis sur app correcte | Faux positifs | Défauts détectés (/3) | Temps de génération (s) | Durée d'exécution app correcte (s) |
|---|---|---|---|---|---|---|---|
| manuel | — | 10 | 10/10 | 0 | 3 | — | 2.2 |
| ia-run1-round0 | 10 | 10 | 3/10 | 7 | 1 | 79.92 | 16.0 |
| ia-run1-round1 | 10 | 10 | 6/10 | 4 | 1 | 136.37 | 4.4 |
| ia-run2-round0 | 10 | 10 | 3/10 | 7 | 1 | 83.46 | 15.9 |
| ia-run2-round1 | 10 | 10 | 6/10 | 4 | 1 | 141.27 | 4.4 |
| ia-run3-round0 | 10 | 10 | 3/10 | 7 | 1 | 80.55 | 15.9 |
| ia-run3-round1 | 10 | 10 | 6/10 | 4 | 1 | 138.87 | 4.6 |

## Détail des détections (tests qui passent sur l'app correcte et échouent sur la version défectueuse)

| Suite | Prix négatifs acceptés (EF-10) | Filtrage de recherche incorrect (sensible à la casse) (EF-11) | Connexion acceptée avec un mauvais mot de passe (EF-03) | app-buggy (3 défauts) |
|---|---|---|---|---|
| manuel | T08 | T06 | T02 | T02, T06, T08 |
| ia-run1-round0 | non détecté | T06 | non détecté | T06 |
| ia-run1-round1 | non détecté | T06 | non détecté | T06 |
| ia-run2-round0 | non détecté | T06 | non détecté | T06 |
| ia-run2-round1 | non détecté | T06 | non détecté | T06 |
| ia-run3-round0 | non détecté | T06 | non détecté | T06 |
| ia-run3-round1 | non détecté | T06 | non détecté | T06 |

## Faux positifs (tests en échec sur l'application correcte = erreurs du code de test)

- **manuel** : aucun
- **ia-run1-round0** : T01, T02, T05, T07, T08, T09, T10
- **ia-run1-round1** : T01, T02, T05, T07
- **ia-run2-round0** : T01, T02, T05, T07, T08, T09, T10
- **ia-run2-round1** : T01, T02, T05, T07
- **ia-run3-round0** : T01, T02, T05, T07, T08, T09, T10
- **ia-run3-round1** : T01, T02, T05, T07
