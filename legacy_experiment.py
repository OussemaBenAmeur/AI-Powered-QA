#!/usr/bin/env python3
"""Expérience complète : tests manuels vs tests générés par Ollama.

Étapes :
  1. construit les versions défectueuses (bugs/make_buggy.py) ;
  2. génère N fois les tests IA (ai/generate_tests.py --repair 1) et archive chaque run :
       results/runs/runK/round0  -> génération brute (zero-shot)
       results/runs/runK/round1  -> après une itération de correction automatique
  3. exécute chaque suite sur : app (correcte), bug1, bug2, bug3, app-buggy (3 défauts) ;
  4. calcule les métriques et écrit results/results.json et results/RESULTATS.md.

Règle de détection (pour séparer défauts réels et erreurs du code de test) :
  un défaut est détecté par une suite si au moins un test PASSE sur l'application
  correcte et ÉCHOUE sur la version contenant ce défaut. Un test qui échoue déjà sur
  l'application correcte est un faux positif (erreur du test) et n'est jamais compté
  comme détection.

Usage : python3 run_experiment.py [--runs 3] [--skip-generation]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RUNS = RESULTS / "runs"
VARIANTS = {"app": "app", "bug1": "build/bug1", "bug2": "build/bug2",
            "bug3": "build/bug3", "app-buggy": "app-buggy"}
BUG_IDS = ["bug1", "bug2", "bug3"]

sys.path.insert(0, str(ROOT / "bugs"))
from make_buggy import BUGS, main as make_buggy  # noqa: E402


def run_suite(test_dir, app_dir, json_out):
    """Exécute une suite Playwright ; renvoie ({id_test: statut}, durée_ms)."""
    env = {**os.environ, "TEST_DIR": str(test_dir), "APP_DIR": app_dir,
           "PLAYWRIGHT_JSON_OUTPUT_NAME": str(json_out)}
    subprocess.run(["npx", "playwright", "test", "--reporter=json"], cwd=ROOT, env=env,
                   capture_output=True, text=True)
    data = json.loads(Path(json_out).read_text())
    if data.get("errors"):
        raise RuntimeError("Erreur d'exécution Playwright : " + "; ".join(
            err.get("message", str(err)) for err in data["errors"]))
    status = {}

    def walk(suite):
        for spec in suite.get("specs", []):
            for t in spec["tests"]:
                result = t["results"][0]
                error = (result.get("error") or {}).get("message", "")
                if "browserType.launch:" in error:
                    raise RuntimeError(f"Chromium n'a pas pu démarrer : {error}")
                status[spec["title"].split(" ")[0]] = result["status"]
        for child in suite.get("suites", []):
            walk(child)

    for s in data.get("suites", []):
        walk(s)
    if not status:
        raise RuntimeError("Playwright n'a exécuté aucun test ; vérifier le serveur et Chromium.")
    return status, round(data["stats"]["duration"])


def evaluate(name, test_dir, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    res = {"suite": name, "executions": {}}
    for variant, app_dir in VARIANTS.items():
        status, ms = run_suite(test_dir, app_dir, out_dir / f"{variant}.json")
        res["executions"][variant] = {"status": status, "duration_ms": ms}
    ok = {t for t, s in res["executions"]["app"]["status"].items() if s == "passed"}
    res["tests_executable"] = len(res["executions"]["app"]["status"])
    res["passed_on_correct_app"] = len(ok)
    res["false_positives"] = sorted(set(res["executions"]["app"]["status"]) - ok)
    res["execution_ms_correct_app"] = res["executions"]["app"]["duration_ms"]
    res["detections"] = {}
    for bug in BUG_IDS + ["app-buggy"]:
        st = res["executions"][bug]["status"]
        res["detections"][bug] = sorted(t for t in ok if st.get(t) in {"failed", "timedOut"})
    res["bugs_detected"] = sum(1 for b in BUG_IDS if res["detections"][b])
    return res


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--model", default="qwen3.5:4b")
    parser.add_argument("--skip-generation", action="store_true",
                        help="réutiliser les tests déjà archivés dans results/runs/")
    args = parser.parse_args()

    make_buggy()
    RESULTS.mkdir(exist_ok=True)

    if not args.skip_generation:
        from ai.generate_tests import check_environment
        check_environment("http://localhost:11434", args.model)
        if RUNS.exists():
            shutil.rmtree(RUNS)
        for k in range(1, args.runs + 1):
            print(f"\n=== Génération IA, run {k}/{args.runs} ===", flush=True)
            subprocess.run([sys.executable, "ai/generate_tests.py", "--repair", "1",
                            "--model", args.model], cwd=ROOT, check=True)
            run_dir = RUNS / f"run{k}"
            shutil.copytree(RESULTS / "generated_round0", run_dir / "round0")
            shutil.copytree(ROOT / "tests" / "generated", run_dir / "round1")
            shutil.copytree(ROOT / "ai" / "raw", run_dir / "raw")
            shutil.copy(RESULTS / "generation.json", run_dir / "generation.json")

    suites = [("manuel", ROOT / "tests" / "manual", None)]
    for run_dir in sorted(RUNS.glob("run*")):
        gen = json.loads((run_dir / "generation.json").read_text())
        suites.append((f"ia-{run_dir.name}-round0", run_dir / "round0", gen["round0"]))
        suites.append((f"ia-{run_dir.name}-round1", run_dir / "round1", gen["round1"]))

    results = []
    for name, test_dir, gen in suites:
        print(f"Exécution de la suite {name}…", flush=True)
        res = evaluate(name, test_dir, RESULTS / "executions" / name)
        if gen:
            res["tests_generated"] = gen["generated"]
            res["generation_s"] = gen["generation_s"]
        results.append(res)

    (RESULTS / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    write_markdown(results)
    print((RESULTS / "RESULTATS.md").read_text())


def write_markdown(results):
    bug_names = {b[0]: f"{b[1]} ({b[2]})" for b in BUGS}
    lines = ["# Résultats bruts de l'expérience", "",
             "Généré automatiquement par `run_experiment.py`. Toutes les valeurs sont mesurées.", "",
             "| Suite | Tests générés | Tests exécutables | Réussis sur app correcte | "
             "Faux positifs | Défauts détectés (/3) | Temps de génération (s) | "
             "Durée d'exécution app correcte (s) |",
             "|---|---|---|---|---|---|---|---|"]
    for r in results:
        lines.append(
            f"| {r['suite']} | {r.get('tests_generated', '—')} | {r['tests_executable']} | "
            f"{r['passed_on_correct_app']}/10 | {len(r['false_positives'])} | "
            f"{r['bugs_detected']} | {r.get('generation_s', '—')} | "
            f"{r['execution_ms_correct_app'] / 1000:.1f} |")
    lines += ["", "## Détail des détections (tests qui passent sur l'app correcte et échouent "
              "sur la version défectueuse)", "",
              "| Suite | " + " | ".join(bug_names[b] for b in BUG_IDS) + " | app-buggy (3 défauts) |",
              "|---|" + "---|" * (len(BUG_IDS) + 1)]
    for r in results:
        cells = [", ".join(r["detections"][b]) or "non détecté" for b in BUG_IDS + ["app-buggy"]]
        lines.append(f"| {r['suite']} | " + " | ".join(cells) + " |")
    lines += ["", "## Faux positifs (tests en échec sur l'application correcte = erreurs du code de test)", ""]
    for r in results:
        lines.append(f"- **{r['suite']}** : {', '.join(r['false_positives']) or 'aucun'}")
    (RESULTS / "RESULTATS.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
