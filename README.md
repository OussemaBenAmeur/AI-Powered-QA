# Automatisation intelligente des tests logiciels avec Playwright et Ollama

Projet du module **Test et Validation Logicielle** – ENISo, classe IA3.1
Étudiants : Oussema Ben Ameur, Yacin Ben Kacem — Encadrante : Agnès Ghorbel

## En bref

**Question :** un LLM exécuté **en local** peut-il écrire de bons tests fonctionnels ?

Pour y répondre, on teste une petite application web, **GestStock**, de deux façons :

1. **10 tests Playwright écrits à la main** (`tests/manual/app.spec.js`) ;
2. **10 tests écrits par un LLM local** (Ollama, modèle `qwen3.5:4b`) à partir des **mêmes exigences**
   (`requirements.md`) et des **mêmes scénarios** (`scenarios.json`).

Les deux suites sont exécutées par **Playwright**, un robot qui pilote un vrai navigateur, clique, saisit
et vérifie le résultat attendu. Elles tournent sur l'application correcte, puis sur des versions dans
lesquelles on a injecté **3 défauts** volontairement.

| | Tests manuels | Tests IA (après 1 correction) |
|---|---|---|
| Réussis sur l'application correcte | **10/10** | 6/10 |
| Faux positifs (le test lui-même est faux) | 0 | 4 |
| Défauts détectés | **3/3** | 1/3 |

**Conclusion :** l'IA produit vite un premier jet de tests, mais une revue humaine des oracles et de la
couverture reste indispensable.

## Comment ça marche

```
 requirements.md ─┐
 scenarios.json  ─┼──► Ollama (qwen3.5:4b, local) ──► tests/generated/Txx.spec.js ─┐
 app/ (lecture)  ─┘          ▲                                                    │
                             │ seconde chance : l'erreur est renvoyée au modèle   ▼
                             └──────────────────────────────────────────── Playwright
                                                                                  │
 tests/manual/app.spec.js (écrits à la main) ─────────────────────────────► Playwright
                                                                                  │
              app/ (correcte) · build/bug1 · build/bug2 · build/bug3 · app-buggy ◄┘
                                                                                  ▼
                                                                         ✓ / ✘ → métriques
```

**Règle de détection :** un défaut est *détecté* si un test **réussit** sur l'application correcte et
**échoue** sur la version défectueuse. Un test qui échoue déjà sur l'application correcte est un
**faux positif** : c'est le test qui est faux. Il ne compte jamais comme détection.

## Arborescence

```
app/                     Application sous test (HTML/CSS/JS, localStorage, sans backend)
requirements.md          Exigences fonctionnelles EF-01…EF-12 (base de test commune)
scenarios.json           Les 10 cas de test (titres + exigences couvertes)
tests/manual/            Suite manuelle Playwright (10 tests)
tests/generated/         Tests générés par Ollama (run mesuré, après correction)
ai/generate_tests.py     Pipeline IA : exigences + code → Ollama → tests → exécution → correction
bugs/make_buggy.py       Injection des 3 défauts → app-buggy/ et build/bug1..3/
run_experiment.py        Expérience complète (génération ×N, exécutions, métriques)
demo.sh                  Démonstration guidée par modules (menu)
scripts/demo.py          Modules d'affichage de la démonstration
results/                 Résultats mesurés (RESULTATS.md, results.json, runs/, executions/)
docs/RAPPORT.md          Rapport de résultats et de comparaison
docs/GUIDE_DEMO.md       Guide du présentateur (quoi montrer, quoi dire)
presentation/            Présentation PowerPoint (.pptx) + script de génération
```

## Prérequis

| Outil | Version | Vérifier |
|---|---|---|
| Node.js | **≥ 20** (Playwright 1.65 l'exige ; Node 22 recommandé) | `node -v` |
| Python | ≥ 3.10 (bibliothèque standard uniquement) | `python3 --version` |
| Ollama | avec le modèle `qwen3.5:4b` (≈ 3,3 Go) | `ollama list` |

Avec **nvm** :

```bash
nvm install 22 && nvm alias default 22
```

## Installation

```bash
git clone https://github.com/OussemaBenAmeur/AI-Powered-QA.git
cd AI-Powered-QA
npm install                       # installe @playwright/test
npx playwright install chromium   # navigateur piloté par les tests
ollama pull qwen3.5:4b            # modèle local
ollama serve                      # si le service Ollama n'est pas déjà lancé
```

## Démarrage rapide : la démonstration

```bash
./demo.sh
```

Le script vérifie l'environnement (Node, Ollama, modèle, ports libres), puis affiche un menu.
On tape le numéro d'un module, puis **Entrée** pour avancer dans le module. À la fin, on revient au menu.

| Module | Ce qu'on voit |
|---|---|
| **1** Le besoin | Les 12 exigences en entier, les 3 exigences visées par un défaut, puis les 10 cas de test avec le défaut que chacun doit révéler |
| **2** L'application | GestStock s'ouvre dans le navigateur pour une manipulation à la main (`admin` / `admin123`) |
| **3** Tests manuels | Le code d'un test, puis Playwright exécute les 10 tests dans un Chromium visible et ralenti |
| **4** Défauts | Les 3 lignes de code modifiées (original / défaut), puis les tests manuels sur la version défectueuse : T02, T06 et T08 échouent, un par défaut |
| **5** Un cas de A à Z | Pour un cas choisi : exigence → scénario → test humain → test IA (1er essai, **seconde chance**, ce que l'IA a changé) → exécution sur l'application correcte puis cassée → verdict |
| **6** L'IA en direct | L'IA écrit un test **mot par mot**. Playwright l'exécute. S'il échoue, l'erreur est renvoyée au modèle (**seconde chance**) et le test corrigé est réexécuté |
| **7** Matrice | 20 tests × 5 versions, exécutés réellement (≈ 1 min) : grille ✓/✘ avec la lecture de chaque ligne |
| **8** Résultats | Tableau des résultats mesurés et conclusion |

**Ordre conseillé (≈ 15 min) :** 1 → 2 → 3 → 4 → 5 (**T08**, puis **T06**, puis **T02**) → 6 → 7 → 8.

| Cas (module 5) | Ce qu'il montre |
|---|---|
| **T08** | Le test humain essaie −5 **et** 0 : il détecte bug1. Le test IA n'essaie que 0 : il réussit même avec le défaut, qui n'est donc **pas détecté** |
| **T06** | Les deux tests détectent bug2 (recherche sensible à la casse) |
| **T02** | Le test humain détecte bug3. Le test IA échoue déjà sur l'application correcte : **faux positif** |

**Lire les résultats.**

- Sur l'application **correcte**, un bon test **réussit ✓**.
- Sur une version **défectueuse**, un bon test **échoue ✘** : c'est son échec qui signale le défaut.
  Le script affiche *BON* ou *MAUVAIS* à côté de chaque résultat.

**Options :**

```bash
./demo.sh                 # menu interactif, navigateur visible
./demo.sh 5 T08           # lancer directement un module (ici le cas T08)
./demo.sh 6 T03           # l'IA écrit le cas T03 en direct
./demo.sh tout            # enchaîner tous les modules
FAST=1 ./demo.sh          # sans fenêtre de navigateur (répétition rapide)
SLOWMO=300 ./demo.sh      # navigateur visible, actions plus rapides (ms par action, 600 par défaut)
```

La démonstration lance ses tests sur le port **8091** et l'application du module 2 sur le port **8080**.
Les tests générés en direct (module 6) sont écrits dans `tests/demo/` : les résultats officiels ne sont
jamais modifiés. Chaque génération peut produire un test légèrement différent. Les chiffres de référence
sont ceux de l'expérience mesurée (`results/`).

## Utilisation détaillée

### Lancer l'application à la main

```bash
npm run serve        # http://localhost:8080 – compte admin / admin123 – Ctrl+C pour arrêter
```

### Exécuter les tests

```bash
npx playwright test tests/manual                     # tests manuels, application correcte
npx playwright test tests/generated                  # tests IA, application correcte
HEADED=1 npx playwright test tests/manual            # avec un navigateur visible et ralenti
npx playwright test tests/manual -g T08              # un seul cas
```

### Générer les tests avec l'IA

```bash
python3 ai/generate_tests.py                         # génération des 10 tests (zero-shot)
python3 ai/generate_tests.py --repair 1              # + seconde chance pour les tests en échec
python3 ai/generate_tests.py --live --only T03 --repair 1   # un cas, affichage en direct, dans tests/demo/
```

| Option | Effet |
|---|---|
| `--repair 1` | Les tests qui échouent sur l'application correcte sont renvoyés au modèle avec l'erreur Playwright (une itération) |
| `--live` | Affiche chaque étape du pipeline et la réponse du modèle au fil de l'écriture |
| `--only T03,T08` | Ne génère que ces cas, dans `tests/demo/` (sans toucher `tests/generated/` ni `results/`) |
| `--no-run` | Génère sans exécuter |
| `--model` | Autre modèle Ollama (défaut : `qwen3.5:4b`) |

### Tester sur les versions défectueuses

```bash
python3 bugs/make_buggy.py                                   # crée app-buggy/ et build/bug1..3/
APP_DIR=app-buggy  npx playwright test tests/manual           # les 3 défauts ensemble
APP_DIR=build/bug1 npx playwright test tests/manual -g T08    # un seul défaut, un seul cas
```

### Reproduire l'expérience complète

```bash
python3 run_experiment.py --runs 3          # ≈ 10 min avec GPU → results/RESULTATS.md
python3 run_experiment.py --skip-generation # recalcule les métriques sans régénérer
```

### Variables d'environnement

| Variable | Rôle | Défaut |
|---|---|---|
| `APP_DIR` | Version de l'application testée (`app`, `app-buggy`, `build/bug1`…) | `app` |
| `PORT` | Port du serveur lancé par Playwright | `8080` |
| `TEST_DIR` | Dossier de tests (utilisé par `run_experiment.py`) | `tests` |
| `HEADED` | `1` = navigateur visible, un test à la fois | désactivé |
| `SLOWMO` | Délai entre deux actions en mode visible (ms) | `600` |
| `FAST` | `1` = démonstration sans navigateur visible | désactivé |

## Les 3 défauts injectés

| Id | Défaut | Exigence violée | Cas de test qui doit le révéler |
|---|---|---|---|
| bug1 | Les prix négatifs sont acceptés (`price <= 0` → `price === 0`) | EF-10 | T08 |
| bug2 | La recherche devient sensible à la casse (`toLowerCase()` retiré) | EF-11 | T06 |
| bug3 | Connexion acceptée avec n'importe quel mot de passe non vide | EF-03 | T02 |

Le code exact de chaque défaut se trouve dans `bugs/make_buggy.py`. Chaque ligne modifiée est marquée
`// DÉFAUT INJECTÉ` dans `app-buggy/app.js`.

## Résultats

| Métrique | Manuel | IA round0 (1er essai) | IA round1 (seconde chance) |
|---|---|---|---|
| Tests exécutables | 10/10 | 10/10 | 10/10 |
| Réussis sur l'application correcte | **10/10** | 3/10 | 6/10 |
| Faux positifs | 0 | 7 | 4 |
| Défauts détectés | **3/3** | 1/3 | 1/3 |
| Temps de génération | — | ≈ 80 s | ≈ 140 s |
| Durée d'exécution (application correcte) | 2,2 s | 16,0 s | 4,4 s |

Analyse complète : `docs/RAPPORT.md`. Valeurs brutes : `results/RESULTATS.md` et `results/results.json`.

## Dépannage

| Symptôme | Cause | Solution |
|---|---|---|
| `Playwright requires Node.js 20 or higher` | Node trop ancien | `nvm use 22` (et `nvm alias default 22`) |
| `playwright test` reste bloqué sans rien afficher | Le port 8080 est déjà pris (un `npm run serve` encore ouvert) | Arrêter le serveur avec **Ctrl+C**, ou lancer avec `PORT=8090 npx playwright test …` |
| Une commande « suspendue » reste en mémoire | **Ctrl+Z** suspend un programme au lieu de l'arrêter | Utiliser **Ctrl+C**. Pour un programme déjà suspendu : `kill %1` dans le même terminal |
| `Ollama ne répond pas` | Service non démarré | `ollama serve` dans un autre terminal |
| La génération IA semble figée | Le premier appel charge le modèle en mémoire (≈ 30 s) | Patienter, ou utiliser `--live` pour voir la réponse s'écrire |
| Les fichiers `tests/generated/*.spec.js` ont disparu | Une génération a échoué (Node < 20, Ollama arrêté…) | `git restore tests/generated ai/raw results` |
