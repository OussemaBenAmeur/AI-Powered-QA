# Assistant QA — enrichir une suite de régression avec une IA locale

**ENISo · IA3.1 · Test et Validation Logicielle**
Oussema Ben Ameur · Yacin Ben Kacem — Encadrante : Agnès Ghorbel

**Documents :** [Présentation PDF](presentation/Presentation_Tests_IA_Playwright_Ollama.pdf) ·
[PowerPoint](presentation/Presentation_Tests_IA_Playwright_Ollama.pptx) ·
[Rapport](docs/RAPPORT.md) · [Guide court](docs/DEMO_QUICK_GUIDE.pdf)

## Le problème traité

Une suite de tests peut réussir tout en laissant des comportements sans vérification. Ce projet aide
un ingénieur QA à **identifier ces lacunes, proposer des tests supplémentaires et mesurer leur apport**.

L'application support est GestStock : connexion, gestion de produits, recherche et validation des prix.
L'assistant conserve les **10 tests existants**, observe leur couverture réelle dans Chromium, demande
à Ollama des scénarios complémentaires et génère des tests Playwright. Un candidat doit réussir
**3 fois** sur la version correcte ; une correction à partir des erreurs est autorisée. Les propositions
qui ne passent pas ce filtre sont rejetées et restent dans le rapport.

La question est : **combien de défauts supplémentaires la suite augmentée révèle-t-elle ?**
Il ne s'agit pas d'un classement entre humains et IA.

## Une commande pour tout montrer

```bash
./demo.sh
```

Le lanceur prépare l'environnement, démarre Ollama si nécessaire, montre GestStock dans un navigateur,
puis exécute l'audit, la génération, la validation et l'évaluation. **Entrée** pour avancer ; **Ctrl+C**
pour arrêter les services temporaires qu'il a démarrés.

```bash
./demo.sh --auto                         # parcours complet sans pauses
./demo.sh --replay                       # rejouer les derniers tests IA archivés, sans LLM
FAST=1 ./demo.sh --auto --replay          # répétition rapide, sans fenêtres ni génération
./demo.sh --model autre-modele:tag        # même workflow avec un autre modèle Ollama
./demo.sh --candidates 4 --seed 7         # changer le budget de propositions et le seed
```

Les dépendances npm, Chromium et le modèle demandé sont téléchargés s'ils manquent. Les ports occupés
sont évités ; les journaux de préparation sont dans `build/demo/`. Le lanceur doit être exécuté dans
un terminal disposant d'un accès réseau pour les téléchargements du premier lancement.

## Prérequis

- Node.js ≥ 20 et npm.
- Python ≥ 3.10 ; uniquement sa bibliothèque standard pour le pipeline.
- Ollama installé, avec un modèle compatible avec l'API chat. Le modèle par défaut est `qwen3.5:4b`.
- Chromium et ses dépendances système. Le lancement s'effectue sans fenêtre si `FAST=1` ou sans affichage graphique.

Installation manuelle si nécessaire :

```bash
npm ci
npx playwright install chromium
ollama pull qwen3.5:4b
ollama serve
```

## Les six étapes du workflow

1. **Audit** : exécuter les 10 tests existants sur l'application correcte et recueillir les blocs
   JavaScript exécutés via la couverture V8 de Chromium.
2. **Plan QA** : donner au modèle les exigences, le contrat complémentaire, l'HTML/JS de référence,
   la suite existante et les blocs non exécutés. Il propose des lacunes et des oracles traçables.
3. **Génération et validation** : produire un test par scénario, vérifier ses résultats sur 3 exécutions
   avec un contexte navigateur vierge, puis autoriser au maximum une correction du test.
4. **Suite augmentée** : ajouter uniquement les candidats retenus, sans retirer ni modifier les tests
   existants ; rejouer le tout et mesurer la couverture.
5. **Évaluation indépendante de la génération** : une fois les tests figés, construire 13 versions
   comportant chacune un défaut. Le modèle ne reçoit ni ce catalogue, ni les tests témoins, ni les
   résultats sur ces défauts pour ajuster ses propositions.
6. **Bilan avant/après** : mesurer les défauts supplémentaires détectés, le score de mutation,
   la couverture, les tests retenus/rejetés, le nombre d'appels, les tokens et les temps réels.

Les mutations couvrent l'authentification, la normalisation des espaces, la validation, la recherche,
la persistance, l'annulation et la suppression du bon produit. Chaque défaut dispose d'un **test témoin** :
il doit réussir sur la version correcte et échouer sur la version modifiée pour entrer dans le dénominateur.
Un test défaillant sur la référence n'est jamais utilisé comme détecteur.

## Exécuter et reproduire une expérience

```bash
python3 run_experiment.py --model qwen3.5:4b --candidates 4 --seed 42
python3 run_experiment.py --replay latest
python3 run_experiment.py --replay results/qa/IDENTIFIANT
python3 -m qa.assist --host http://127.0.0.1:11434 --live
```

Chaque exécution crée un **nouveau** dossier `results/qa/IDENTIFIANT/` :

- `REPORT.md` : bilan lisible et limites.
- `run.json` : résultats mesurés et paramètres.
- `plan.json`, `candidates.json` : lacunes, exigences, décisions et erreurs de validation.
- `llm/` : requêtes exactes, réponses et consommation mesurée.
- `accepted/` : tests IA retenus, en JavaScript standard.
- `freeze.json` : empreintes des entrées et des tests, enregistrées avant l'évaluation des défauts.
- `baseline.json`, `enhanced.json`, `evaluation/` : preuves Playwright détaillées.
- `coverage-before/`, `coverage-after/` : données V8 de la référence.

La relecture n'appelle pas le modèle : elle valide à nouveau les tests archivés puis refait les mesures.
Elle refuse des entrées de référence modifiées. Son coût d'exécution est distinct du coût de génération
archivé. Répéter plusieurs seeds ou modèles produit des dossiers séparés ; aucune réussite n'est imposée.
Les empreintes des tests retenus sont également vérifiées avant leur relecture.

`python3 -m qa.summary --write-report` actualise l'historique et le rapport de synthèse ; le lanceur
le fait automatiquement après une exécution complète.

## Limites à présenter honnêtement

- Les défauts sont synthétiques et conçus pour une petite application ; ils ne représentent pas tous
  les défauts possibles. Le fait de les masquer au modèle ne rend pas le benchmark universel.
- La couverture des blocs V8 est un indicateur technique secondaire, pas une preuve de qualité des
  assertions. Les pourcentages avant/après utilisent le même ensemble de blocs observés.
- Trois réussites ne prouvent ni l'absence de flakiness, ni la justesse des résultats attendus.
  **Les tests retenus restent à relire par un humain.**
- Les résultats dépendent du modèle, du seed, des exigences et du budget. Un essai peut n'apporter aucun gain.
- Le projet évalue l'augmentation d'une suite existante ; il ne mesure pas une supériorité sur un testeur.

## Vérifications et présentation

```bash
python3 -m unittest qa.test_core -v
npx playwright test tests/manual
.venv/bin/python presentation/build_presentation.py --pdf
```

La présentation française reste courte : **5 diapositives**, sans diapositive de démonstration.
Le script de construction lit les résultats QA mesurés ; il faut terminer une expérience avant de la reconstruire.
Les concepts du cours sont reliés à l'expérience dans les notes du présentateur : oracle, partitions,
valeurs limites, faux positifs et tests de régression.

Pour préparer la génération du diaporama sur une nouvelle machine :

```bash
python3 -m venv .venv
.venv/bin/pip install -r presentation/requirements.txt
```

L'export PDF nécessite également LibreOffice. `--run results/qa/IDENTIFIANT` permet de figer
la présentation sur une expérience précise. Le guide PDF court se reconstruit avec
`node qa/build_quick_guide.cjs`.

## Fichiers principaux

| Fichier | Rôle |
|---|---|
| `app/` | Application support, inchangée par l'IA |
| `requirements.md`, `qa/contract.md` | Base de test et critères explicites du workflow QA |
| `tests/manual/app.spec.js` | Suite existante conservée intégralement |
| `qa/assist.py` | Audit, plan QA, génération, validation et évaluation |
| `qa/llm.py` | Client Ollama et journal des requêtes/consommations |
| `qa/runner.py`, `qa/coverage_fixture.cjs` | Exécution isolée et couverture Chromium |
| `qa/mutations.py` | Catalogue d'évaluation et tests témoins, non transmis au modèle |
| `demo.sh` | Lancement complet en une commande |
| `results/qa/` | Expériences QA et preuves reproductibles |
| `presentation/` | PowerPoint et PDF destinés à la présentation orale |

## Archives de la première version

Les mesures de l'ancienne comparaison « tests manuels / tests générés » restent dans
`results/results.json`, `results/RESULTATS.md`, `results/runs/` et `tests/generated/`.
Elles ne sont **pas** les résultats du workflow QA actuel.

```bash
./demo.sh --legacy menu
python3 legacy_experiment.py --skip-generation
```

Le générateur historique `ai/generate_tests.py` et les trois anciens défauts de `bugs/make_buggy.py`
sont conservés pour reproduire ces archives. Ils ne constituent plus l'expérience principale.
