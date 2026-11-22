# Automatisation intelligente des tests logiciels avec Playwright et Ollama

Projet du module **Test et Validation Logicielle** – ENISo, classe IA3.1
Étudiants : Oussema Ben Ameur, Yacin Ben Kacem — Encadrante : Agnès Ghorbel

Le projet compare deux façons d'écrire des **tests fonctionnels de bout en bout (boîte noire)** pour
une petite application web :

1. **10 tests Playwright écrits à la main** (`tests/manual/app.spec.js`) ;
2. **10 tests générés par un LLM local** (Ollama, modèle `qwen3.5:4b`) à partir des **mêmes exigences**
   (`requirements.md`) et des **mêmes scénarios** (`scenarios.json`).

Les deux suites sont ensuite exécutées sur l'application correcte et sur des versions dans lesquelles on a
injecté **3 défauts** volontairement.

## Arborescence

```
app/                   Application sous test (HTML/CSS/JS, localStorage, sans backend)
requirements.md        Exigences fonctionnelles EF-01…EF-12 (base de test commune)
scenarios.json         Les 10 cas de test (titres + exigences couvertes)
tests/manual/          Suite manuelle Playwright (10 tests)
tests/generated/       Derniers tests générés par Ollama
ai/generate_tests.py   Pipeline IA : exigences + code → Ollama → tests → exécution
ai/raw/                Réponses brutes du modèle (dernière génération)
bugs/make_buggy.py     Injection des 3 défauts → app-buggy/ et build/bug1..3/
run_experiment.py      Expérience complète (génération ×N, exécutions, métriques)
results/               Résultats mesurés (RESULTATS.md, results.json, runs/, executions/)
docs/RAPPORT.md        Rapport de résultats et de comparaison (français)
docs/screenshots/      Captures réelles de l'application
presentation/          Présentation PowerPoint (.pptx) + script de génération
```

## Prérequis

- Node.js ≥ 18 et npm
- Python ≥ 3.10 (bibliothèque standard uniquement pour le pipeline IA)
- [Ollama](https://ollama.com) avec un modèle local, par ex. `qwen3.5:4b`

## Installation

```bash
npm install                       # installe @playwright/test
npx playwright install chromium   # navigateur utilisé par les tests
ollama pull qwen3.5:4b            # modèle local (≈ 3,3 Go)
ollama serve                      # si le service Ollama n'est pas déjà lancé
```

## Utilisation

```bash
# 1. Lancer l'application à la main (http://localhost:8080, compte admin / admin123)
npm run serve

# 2. Tests manuels sur l'application correcte
npx playwright test tests/manual

# 3. Générer les tests avec Ollama, les vérifier et les exécuter
python3 ai/generate_tests.py                 # génération brute (zero-shot)
python3 ai/generate_tests.py --repair 1      # + 1 itération de correction automatique
npx playwright test tests/generated

# 4. Construire les versions défectueuses et tester dessus
python3 bugs/make_buggy.py
APP_DIR=app-buggy npx playwright test tests/manual
APP_DIR=app-buggy npx playwright test tests/generated

# 5. Expérience complète (≈ 10 min avec GPU) → results/RESULTATS.md
python3 run_experiment.py --runs 3
#    recalculer les métriques sans régénérer les tests :
python3 run_experiment.py --skip-generation

# 6. Captures d'écran et présentation
node scripts/screenshots.js
python3 -m venv .venv && .venv/bin/pip install python-pptx
.venv/bin/python presentation/build_presentation.py
```

`APP_DIR` choisit la version de l'application servie par Playwright (`app`, `app-buggy`, `build/bug1`…),
`TEST_DIR` le dossier de tests (utilisé par `run_experiment.py`).

## Les 3 défauts injectés

| Id | Défaut | Exigence violée |
|---|---|---|
| bug1 | Les prix négatifs sont acceptés | EF-10 |
| bug2 | La recherche devient sensible à la casse | EF-11 |
| bug3 | Connexion acceptée avec n'importe quel mot de passe non vide | EF-03 |

Le code exact de chaque défaut se trouve dans `bugs/make_buggy.py`. Chaque ligne modifiée est marquée
`// DÉFAUT INJECTÉ` dans `app-buggy/app.js`.

## Résultats

Voir `docs/RAPPORT.md` (analyse) et `results/RESULTATS.md` (valeurs brutes générées automatiquement).
