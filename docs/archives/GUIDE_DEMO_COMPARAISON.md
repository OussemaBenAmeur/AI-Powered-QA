# Presenter guide – what the project is and how to run the demo

## 1. The project in one minute

**The question:** can an AI running locally on our laptop write good software tests?

**How we answer it:**

1. We built a small web app, **GestStock**: login, add, edit and delete products, and search.
2. We wrote down what the app must do as **12 requirements** (EF-01 to EF-12) and **10 test scenarios** (T01 to T10).
3. We automated those 10 scenarios **in two ways**:
   - **by hand**, as Playwright tests;
   - **by an AI** (Ollama with the `qwen3.5:4b` model), which receives the same requirements and scenarios plus the app's code and writes the Playwright tests itself.
4. We **injected 3 bugs** into copies of the app and checked which test suite catches them.

**The result:**

- The manual tests pass 10/10 on the correct app and catch **3/3 bugs**.
- The AI tests are generated in about 80 seconds, but only 6/10 pass even after one automatic repair, and they catch **1/3 bugs**.

**The conclusion:** AI is good for producing a first draft of tests quickly. A human still has to check what each test verifies (the *oracle*) and what cases it covers.

## 2. Words you will use

| Word (FR) | Meaning |
|---|---|
| **Base de test** | The documents the tests are built from: our requirements and scenarios |
| **Oracle** | The expected result a test checks, e.g. "the message *Produit ajouté* appears" |
| **Faux positif** | A test that fails on the **correct** app. The test is wrong, not the app. |
| **Faux négatif** | A bug exists but the test still passes, so it misses it |
| **Partition d'équivalence** | A group of inputs that should behave the same: valid prices (> 0), invalid prices (≤ 0) |
| **Valeur limite** | The value at the edge of a partition: price = 0 |
| **round0 / round1** | round0 is the AI's first attempt. round1 is after we send the error back once and ask it to fix the test. |
| **Erreur → défaut → défaillance** | Human mistake → bug in the code → visible wrong behavior when it runs |

**Detection rule:** a bug counts as *detected* only if a test **passes on the correct app** and **fails on the buggy app**.

## 3. The project files

| File | Role |
|---|---|
| `app/` | The application under test |
| `requirements.md` | The 12 requirements |
| `scenarios.json` | The 10 scenarios |
| `tests/manual/app.spec.js` | The 10 hand-written tests |
| `ai/generate_tests.py` | The AI pipeline: prompt → Ollama → test file → Playwright → optional repair |
| `tests/generated/` | The 10 AI tests from our measured experiment |
| `bugs/make_buggy.py` | Creates the buggy versions: `build/bug1`, `build/bug2`, `build/bug3` and `app-buggy` (all 3 bugs) |
| `run_experiment.py` | The full measured experiment (3 runs, 7 suites × 5 app versions) |
| `results/RESULTATS.md` and `docs/RAPPORT.md` | Measured results and the report |
| `demo.sh` + `scripts/demo.py` + `scripts/demo_app.js` | The complete demo, test walkthroughs and automatic app tour |

## 4. The demo: one command for the whole presentation

Start it with `./demo.sh`. It prepares the environment and runs every module in order, including the three recommended cases (T08, T06, T02). Press **Enter** to move on. No module choices or second terminal are needed. Ollama starts automatically if necessary; missing npm dependencies, Chromium and the model are downloaded on the first launch. Node, Python and the Ollama program must already be installed.

For a fully automatic run, use `./demo.sh --auto`. To repeat individual modules, use `./demo.sh menu` or a shortcut such as `./demo.sh 5 T02`. Ctrl+C stops the demo and its temporary services. Existing services are left running. Ports are chosen automatically if the defaults are busy; logs are in `build/demo/`.

### Module 1 – The need: requirements and test cases
**On screen:** the 12 requirements in full, with a red mark on the 3 where a bug will be injected. Then the table of the 10 test cases: title, requirements covered, and which bug concerns it.
**Say:** « C'est notre base de test. L'humain et l'IA reçoivent exactement ces exigences et ces 10 cas. Chaque défaut viole une exigence ; le cas qui couvre cette exigence devrait le détecter. »

### Module 2 – The application
**On screen:** Chromium opens and automatically demonstrates rejected and valid login (`admin` / `admin123`), adding, editing, searching, rejecting prices `-5` and `0`, deleting, an empty search and logout. No clicks are needed.
**Say:** « Voici l'objet de test : une application web simple, les données sont dans le navigateur. »

### Module 3 – Manual tests run by Playwright
**On screen:** the code of manual T08 (tries `-5`, then `0`), then a Chromium window where Playwright runs the 10 tests by itself: **10 passed**.
**Say:** « Playwright est un robot qui pilote un vrai navigateur : il clique, tape et vérifie le résultat attendu. Sur l'application correcte, nos 10 tests réussissent. »

### Module 4 – Injecting the 3 bugs
**On screen:** the 3 changed code lines (original in green, bug in red), the list of buggy versions, then the 10 manual tests on the app with all 3 bugs: **T02, T06 and T08 fail**.
**Say:** « Erreur → défaut → défaillance. Chaque échec correspond exactement à un défaut. »

### Module 5 – One test case from A to Z (the core of the demo)
You choose a case. Each case shows, in order:
1. **The need:** the full text of the requirement it covers.
2. **The scenario:** the shared description, and the bug this case is designed to catch, if any.
3. **The human's test code.**
4. **The AI's first attempt (round0):** its code is shown and run live on the correct app.
   - If it passes: "réussi du premier coup".
   - If it fails: the error is shown, then the **second chance (round1)**: the error goes back to the AI, the screen shows **what the AI changed** (red = removed, green = added), then the final test.
5. **Run on the CORRECT app.** Nothing is broken, so a good test must **pass ✓**. Each result says *BON* or *MAUVAIS*.
6. **Run on the BROKEN app** (only for T02, T06, T08). The bug is there, so a good test must **fail ✘**. Its failure is how it reports the bug, so here a red ✘ is a **good** result and the screen says *BON : le test a repéré le défaut*.
7. **Verdict for each:** *défaut DÉTECTÉ*, *NON détecté*, *FAUX POSITIF*, or *test valide*.

**Recommended cases (they tell the whole story):**

| Case | What happens | What it shows |
|---|---|---|
| **T08** | Human: ✓ on app, ✘ on bug1. AI: ✓ on app, ✓ on bug1 | The AI only tested price `0`, never `-5`, so it **misses the bug** |
| **T06** | Both ✓ on app, both ✘ on bug2 | **Both detect** the case-sensitive search bug |
| **T02** | Human detects bug3. AI already fails on the correct app | **AI false positive**: its test is wrong (an assertion used incorrectly) |

Type `tous` to go through all 10 cases one by one.

### Module 6 – The AI writes a test live
You choose a case (T03 by default, because its first attempt fails, so the second chance appears). On screen:
1. the inputs sent to the AI;
2. **its answer appearing word by word**;
3. the code saved, then Playwright running it on the correct app;
4. **SECONDE CHANCE**: the error in red goes back to the AI and you see its corrected answer live;
5. Playwright runs the corrected test;
6. a summary line: *1er essai ✘ → après la seconde chance ✓ or ✘*.

The AI writes a slightly different test each time, so the final result can vary.
**Say:** « Le modèle tourne en local. Il écrit le test ; s'il échoue, on lui renvoie l'erreur : c'est sa seconde chance. Chaque génération peut donner un résultat différent : nos chiffres viennent de 3 runs mesurés. »

### Module 7 – The matrix: every test × every app version
About 1 minute: Playwright actually runs 20 tests on 5 versions (correct, bug1, bug2, bug3, all 3 bugs). Then two grids of ✓ and ✘ appear, one for the human's tests and one for the AI's, with a reading for each line: *détecte bugN*, *faux positif*, *bugN non révélé* or *ok*.
**How to read it:**
- a ✘ in the **app** column means the test is wrong (false positive);
- a ✘ in a **bug** column, on a line that is ✓ in the app column, means the bug was caught.

**Say:** « Humain : 3 défauts détectés, aucun faux positif. IA : 1 défaut détecté, 4 faux positifs. »

### Module 8 – Measured results and conclusion
**On screen:** the table from the measured experiment and the detections for each bug.

| | Manual | AI round0 | AI round1 |
|---|---|---|---|
| Tests Playwright can load | 10/10 | 10/10 | 10/10 |
| Pass on the correct app | 10/10 | 3/10 | 6/10 |
| False positives | 0 | 7 | 4 |
| Bugs detected | **3/3** | 1/3 | 1/3 |

**Say:** « L'IA produit vite un squelette exécutable, mais la qualité des oracles et la couverture (partitions, valeurs limites) demandent toujours une revue humaine. »

### Suggested order (about 15 min)
1 → 2 → 3 → 4 → 5 with **T08**, then **T06**, then **T02** → 6 → 7 → 8

## 5. Likely questions

- **Why does the AI miss bug3?** Its T02 test is wrong even on the correct app: it calls an assertion on the wrong kind of object. A test that already fails can't detect anything.
- **Why does the repair round not improve detection?** The repaired tests pass, but they don't check more cases. A passing test isn't necessarily a good test.
- **Why a small model?** It runs on a laptop GPU with 6 GB of memory. A bigger model, examples in the prompt, or several repair rounds are the next steps.
- **Why no measured time for writing the manual tests?** They were written with a coding assistant, so there is no honest human time. This is stated as a limitation.
- **Link with the course:** error → defect → failure; testing shows the presence of defects, not their absence; equivalence partitions and boundary values; the manual suite reused on every version is a regression suite.

## 6. Checklist before presenting

1. Open a **new** terminal and go to your project checkout (for example, `cd AI-Powered-QA` from its parent directory).
2. Practice once with `FAST=1 ./demo.sh --auto` (the complete demo, without browser windows or pauses).
3. The launcher checks Ollama and starts it if necessary. Allow time for the first model download if it is missing.
4. Stop commands with **Ctrl+C**, never Ctrl+Z.
5. For the real demo, run `./demo.sh`.
