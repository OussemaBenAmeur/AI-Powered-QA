# Rapport – Automatisation intelligente des tests logiciels avec Playwright et Ollama

**ENISo – IA3.1 – Module Test et Validation Logicielle**
Étudiants : Oussema Ben Ameur, Yacin Ben Kacem — Encadrante : Agnès Ghorbel
Date des mesures : 22/11/2026

## 1. Objectif

Évaluer si un grand modèle de langage (LLM) exécuté **localement** avec Ollama peut produire des **cas de
test** fonctionnels exécutables et utiles, et les comparer à une suite écrite manuellement avec Playwright.

## 2. Objet de test et base de test

- **Objet de test** : « GestStock », application web HTML/CSS/JS (authentification simulée, CRUD de
  produits, recherche, validation de formulaire, données en `localStorage`).
- **Base de test** : 12 exigences fonctionnelles EF-01…EF-12 (`requirements.md`) et 10 cas de test
  communs (`scenarios.json`). Les deux approches reçoivent exactement les mêmes exigences et les mêmes
  10 scénarios.
- **Niveau de test** : test **système** de bout en bout. **Type de test** : test **fonctionnel**,
  technique **boîte noire** (les oracles viennent des exigences).

## 3. Les deux approches

| | Approche manuelle | Approche IA |
|---|---|---|
| Rédaction | 10 tests Playwright écrits à la main (`tests/manual/`) | `ai/generate_tests.py` : 1 requête Ollama par cas de test |
| Entrée | Exigences | Exigences + scénario + `index.html` + `app.js` (lecture seule) |
| Modèle | — | `qwen3.5:4b`, température 0.2, seed 42, contexte 16k, mode « thinking » désactivé |
| Matériel | Linux, GPU NVIDIA RTX 4050 Laptop (6 Go) | idem |

Le pipeline IA a deux étapes mesurées séparément :

- **round0 (zero-shot)** : génération brute ;
- **round1 (correction)** : chaque test qui échoue sur l'application **correcte** est renvoyé une fois au
  modèle avec le message d'erreur Playwright, en lui demandant de corriger le **test** (jamais
  l'application).

Les techniques de conception utilisées dans la suite manuelle viennent du cours : **partitions
d'équivalence** (identifiants valides/invalides, prix valide/invalide), **analyse des valeurs limites**
(prix = 0), et le format **Étant donné / Lorsque / Alors** (BDD) pour structurer les scénarios.

## 4. Défauts injectés (expérience de détection)

Chaque défaut correspond à une **erreur** humaine plausible qui introduit un **défaut** dans le code. Ce
défaut provoque une **défaillance** observable lors de l'exécution.

| Id | Défaut injecté | Exigence violée | Modification |
|---|---|---|---|
| bug1 | Prix négatifs acceptés | EF-10 | `price <= 0` → `price === 0` |
| bug2 | Recherche sensible à la casse | EF-11 | suppression de `toLowerCase()` |
| bug3 | Connexion avec un mauvais mot de passe | EF-03 | mot de passe non vérifié |

Les suites sont exécutées sur 5 versions : l'application correcte, `bug1`, `bug2`, `bug3` (un défaut
chacune, pour savoir quel défaut est détecté) et `app-buggy` (les 3 défauts ensemble).

**Règle d'analyse (oracle de l'expérience).** Un défaut est **détecté** si au moins un test **réussit**
sur l'application correcte et **échoue** sur la version défectueuse. Un test qui échoue déjà sur
l'application correcte est un **faux positif** (une erreur du code de test, pas un défaut de
l'application) et il n'est jamais compté comme détection. Cette règle distingue clairement les échecs
dus aux défauts des échecs dus au code IA incorrect.

## 5. Résultats mesurés

La génération IA a été lancée **3 fois** (`python3 run_experiment.py --runs 3`). Avec seed et
température fixes, les 3 runs ont produit **exactement les mêmes fichiers de test** (vérifié avec
`diff -r`). Les chiffres sont donc identiques d'un run à l'autre. Lors des essais préliminaires, avec la
fenêtre de contexte par défaut d'Ollama, les résultats variaient (1 à 3 tests réussis en round0). Les
réponses de correction étaient aussi tronquées. Cela a été corrigé en fixant `num_ctx = 16384`.

### Tableau comparatif

| Métrique | Playwright manuel | Ollama + Playwright (round0) | Ollama + Playwright (round1) |
|---|---|---|---|
| Temps de création des tests | **non mesuré** (voir §6) | 80 – 83 s (génération) | 136 – 141 s (génération + correction) |
| Tests générés | — | 10/10 | 10/10 |
| Tests exécutables (chargés par Playwright) | 10/10 | 10/10 | 10/10 |
| Tests réussis sur l'application correcte | **10/10** | 3/10 | 6/10 |
| Faux positifs | 0 | 7 | 4 |
| Défauts détectés | **3/3** | 1/3 | 1/3 |
| Temps d'exécution (app correcte) | 2,2 s | 15,9 – 16,0 s | 4,4 – 4,6 s |

Les valeurs brutes se trouvent dans `results/RESULTATS.md` et `results/results.json`. Les tests de
chaque run sont archivés dans `results/runs/`.

### Détail des détections

| Défaut | Suite manuelle | Suite IA (round0 et round1) |
|---|---|---|
| bug1 – prix négatif | Détecté par T08 | **Non détecté** |
| bug2 – casse de la recherche | Détecté par T06 | Détecté par T06 |
| bug3 – mauvais mot de passe | Détecté par T02 | **Non détecté** |

## 6. Analyse

**Défauts non détectés par l'IA : on sait pourquoi.**

- **bug1** : le test IA T08 (corrigé) ne vérifie que la **valeur limite 0**. Il ne couvre pas la
  partition « prix négatif ». Le test réussit sur l'application correcte, mais il ne peut pas révéler
  le défaut. On a un **faux négatif** par manque de couverture, alors que la description du scénario
  mentionnait « négatif ou zéro ».
- **bug3** : le test IA T02 échoue déjà sur l'application correcte (`toBeVisible` appelé sur un
  `ElementHandle` au lieu d'un `Locator`), même après correction. C'est un **faux positif**, donc il ne
  peut pas servir d'oracle pour détecter le défaut.

**Erreurs typiques du code généré** (faux positifs observés dans `results/executions/`) :

- API inexistantes (`page.context().newContext()`) ;
- confusion entre l'attribut HTML `hidden` et une classe CSS (`toHaveClass('hidden')`) ;
- oracles incorrects : par exemple, vérifier que le formulaire de connexion est encore visible après une
  connexion réussie ;
- sélecteurs mal construits (`.delete-btn` filtré par une ligne du tableau).

**Effet de la correction automatique.** Une seule itération guidée par les erreurs d'exécution fait passer
le taux de réussite de 3/10 à 6/10. Elle réduit aussi la durée d'exécution, car il y a moins d'attentes
jusqu'au délai maximal. Elle n'améliore pas la détection : les tests corrigés « passent », mais ils ne sont
pas plus forts. Un test qui passe n'est pas forcément un bon test.

**Durée d'exécution.** La suite IA round0 est plus lente (≈ 16 s) parce que ses tests en échec attendent
le délai maximal des assertions. La suite manuelle s'exécute en 2,2 s sur l'application correcte et en
5 à 12 s sur les versions défectueuses, pour la même raison.

**Temps de création.** Le temps de génération IA est mesuré par le script. Il n'inclut pas le temps
d'écriture du prompt ni l'analyse humaine des échecs, qui sont nécessaires (voir les faux positifs
ci-dessus). La suite manuelle a été rédigée avec l'aide d'un assistant de codage. Le temps de rédaction
d'un humain n'a donc **pas été mesuré** et reste **à mesurer**, par exemple en chronométrant
l'écriture des 10 tests par un étudiant.

## 7. Lien avec le cours

- **Erreur → défaut → défaillance** : les 3 défauts injectés illustrent cette chaîne. Un défaut n'est
  observé que si un test exécute le chemin concerné avec les bonnes données.
- **Faux positifs / faux négatifs** : 7 puis 4 faux positifs pour l'IA, et 2 défauts non détectés
  (faux négatifs) dus à un oracle ou à une couverture insuffisants.
- **Principe 1 – Les tests montrent la présence de défauts, pas leur absence** : la suite IA corrigée
  réussit 6 tests sur l'application défectueuse `bug1` sans rien signaler.
- **Partitions d'équivalence et valeurs limites** : c'est exactement la différence entre T08 manuel
  (−5 **et** 0) et T08 IA (0 seulement).
- **Oracle** : le principal point faible du code généré est la prédiction du résultat attendu.
- **Test de confirmation et test de régression** : la suite manuelle, rejouée automatiquement sur chaque
  version, sert de suite de régression.
- **Niveaux et types de tests** : tests système, fonctionnels, boîte noire, dérivés des spécifications.

## 8. Conclusion

Avec un petit modèle local (4 milliards de paramètres), l'IA produit très vite des tests **syntaxiquement
exécutables** (10/10). En revanche, la moitié environ sont **faux** sur l'application correcte, et la suite
IA ne détecte qu'**1 défaut sur 3**, contre 3/3 pour la suite manuelle. L'IA est utile pour produire un
**premier squelette** de tests, mais une **revue humaine** des oracles et de la couverture (partitions,
valeurs limites) reste indispensable.

**Pistes d'amélioration** : modèle plus grand, exemples de tests dans le prompt (few-shot), plusieurs
itérations de correction, génération de scénarios BDD validés par un humain avant leur traduction en code,
et analyse de mutation pour mesurer la force des oracles.

## 9. Limites de l'expérience

Un seul modèle et un seul jeu de paramètres ont été testés. L'application est petite, il y a seulement
3 défauts et 10 cas de test. Le temps de création manuelle n'a pas été mesuré. Les résultats ne se
généralisent donc pas à d'autres modèles ou d'autres applications.
