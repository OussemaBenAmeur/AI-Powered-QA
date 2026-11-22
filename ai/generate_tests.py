#!/usr/bin/env python3
"""Génération de tests Playwright par un LLM local (Ollama).

Pipeline volontairement simple (bibliothèque standard Python uniquement) :
  1. lit les exigences (requirements.md), les scénarios (scenarios.json)
     et le code source de l'application (app/index.html, app/app.js) ;
  2. envoie, pour chaque scénario, une requête à Ollama ;
  3. extrait le code JavaScript de la réponse et l'enregistre dans tests/generated/ ;
  4. vérifie que chaque fichier est exécutable (`playwright test --list`) ;
  5. exécute les tests générés sur l'application correcte ;
  6. (optionnel, --repair 1) renvoie au modèle le message d'erreur des tests en échec
     et lui demande une version corrigée (une seule itération) ;
  7. enregistre les résultats dans results/.

Le modèle ne reçoit le code de l'application qu'en lecture : le script n'écrit
jamais dans app/.

Usage : python3 ai/generate_tests.py [--model qwen3.5:4b] [--repair 1] [--no-run]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "tests" / "generated"
RAW_DIR = ROOT / "ai" / "raw"
RESULTS_DIR = ROOT / "results"

SYSTEM_PROMPT = """Tu es un ingénieur en test logiciel expert de Playwright.
Tu écris des tests fonctionnels de bout en bout (boîte noire) en JavaScript,
à partir des exigences fonctionnelles et du code HTML/JS fourni."""

PROMPT_TEMPLATE = """## Exigences fonctionnelles
{requirements}

## Code source de l'application (lecture seule)
### index.html
```html
{html}
```
### app.js
```javascript
{js}
```

## Cas de test à automatiser
Identifiant : {id}
Titre : {title}
Exigences couvertes : {reqs}
Description : {description}

## Consignes
- Écris UN fichier de test Playwright en JavaScript (CommonJS) qui automatise ce cas de test.
- Commence par : const {{ test, expect }} = require('@playwright/test');
- Le fichier contient exactement un appel test('{id} - {title}', async ({{ page }}) => {{ ... }});
- L'application est servie par baseURL : utilise page.goto('/').
- Chaque test démarre avec un navigateur vierge : connecte-toi d'abord si nécessaire.
- Utilise les sélecteurs id présents dans le HTML et les assertions expect de Playwright.
- Vérifie le résultat attendu (oracle) décrit dans les exigences.
- Ne modifie pas l'application. Pas d'explications : réponds uniquement avec un bloc ```javascript.
"""


REPAIR_TEMPLATE = """Le test que tu as écrit échoue lorsqu'il est exécuté sur la version
de référence de l'application (supposée correcte).

### Ton test
```javascript
{code}
```

### Erreur Playwright
```
{error}
```

Corrige le TEST (pas l'application) pour qu'il vérifie correctement les exigences.
Ne supprime pas les vérifications du résultat attendu. Réponds uniquement avec un bloc ```javascript.
"""


def ollama_chat(host, model, prompt, history=None):
    payload = {
        "model": model,
        "stream": False,
        "think": False,
        "options": {"temperature": 0.2, "seed": 42, "num_ctx": 16384},
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}]
        + (history or [])
        + [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        f"{host}/api/chat",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.loads(resp.read())
    print(f"   (tokens prompt={data.get('prompt_eval_count')} réponse={data.get('eval_count')} "
          f"fin={data.get('done_reason')})")
    return data["message"]["content"]


def extract_code(text):
    blocks = re.findall(r"```(?:javascript|js)?\s*\n(.*?)```", text, re.S)
    if blocks:
        code = max(blocks, key=len)
    else:  # bloc non fermé : on retire seulement la ligne d'ouverture ```javascript
        code = re.sub(r"^\s*```(?:javascript|js)?\s*\n", "", text)
        code = re.sub(r"\n```\s*$", "", code)
    return code.strip() + "\n"


def is_executable(path):
    """Un fichier est « exécutable » si Playwright arrive à le charger et y trouve ≥ 1 test."""
    proc = subprocess.run(
        ["npx", "playwright", "test", "--list", str(path.relative_to(ROOT))],
        cwd=ROOT, capture_output=True, text=True,
    )
    ok = proc.returncode == 0 and re.search(r"Total: [1-9]\d* tests?", proc.stdout) is not None
    return ok, (proc.stdout + proc.stderr)[-1500:]


def run_playwright(json_path):
    """Exécute tests/generated sur l'application correcte et renvoie {id: (statut, erreur)}."""
    subprocess.run(
        ["npx", "playwright", "test", "tests/generated", "--reporter=json"],
        cwd=ROOT, capture_output=True, text=True,
        env={**os.environ, "PLAYWRIGHT_JSON_OUTPUT_NAME": str(json_path), "APP_DIR": "app"},
    )
    data = json.loads(Path(json_path).read_text())
    outcome = {}

    def walk(suite):
        for spec in suite.get("specs", []):
            for t in spec["tests"]:
                r = t["results"][0]
                err = re.sub(r"\x1b\[[0-9;]*m", "", (r.get("error") or {}).get("message", ""))
                outcome[spec["title"].split(" ")[0]] = (r["status"], err[:1500])
        for child in suite.get("suites", []):
            walk(child)

    for suite in data.get("suites", []):
        walk(suite)
    return outcome


def save_test(sc, answer, entry):
    path = OUT_DIR / f"{sc['id']}.spec.js"
    path.write_text(extract_code(answer))
    ok, log = is_executable(path)
    entry.update(generated=True, executable=ok, file=str(path.relative_to(ROOT)))
    if not ok:
        entry["list_log"] = log
        # On renomme le fichier pour qu'il ne bloque pas l'exécution des autres tests.
        path.rename(path.with_suffix(".invalid.txt"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen3.5:4b")
    parser.add_argument("--host", default="http://localhost:11434")
    parser.add_argument("--repair", type=int, default=0, choices=[0, 1],
                        help="1 = une itération de correction à partir des erreurs Playwright")
    parser.add_argument("--no-run", action="store_true", help="ne pas exécuter les tests générés")
    args = parser.parse_args()

    requirements = (ROOT / "requirements.md").read_text()
    html = (ROOT / "app" / "index.html").read_text()
    js = (ROOT / "app" / "app.js").read_text()
    scenarios = json.loads((ROOT / "scenarios.json").read_text())

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    if RAW_DIR.exists():
        shutil.rmtree(RAW_DIR)
    OUT_DIR.mkdir(parents=True)
    RAW_DIR.mkdir(parents=True)
    RESULTS_DIR.mkdir(exist_ok=True)

    report = {"model": args.model, "repair_rounds": args.repair, "scenarios": []}
    prompts = {}

    # ---- Round 0 : génération initiale (zero-shot) ----
    for sc in scenarios:
        prompt = PROMPT_TEMPLATE.format(
            requirements=requirements, html=html, js=js, id=sc["id"], title=sc["title"],
            reqs=", ".join(sc["requirements"]), description=sc["description"],
        )
        prompts[sc["id"]] = prompt
        t0 = time.perf_counter()
        try:
            answer, error = ollama_chat(args.host, args.model, prompt), None
        except Exception as exc:  # Ollama indisponible, délai dépassé, ...
            answer, error = "", str(exc)
        duration = time.perf_counter() - t0
        (RAW_DIR / f"{sc['id']}.round0.txt").write_text(answer)

        entry = {"id": sc["id"], "title": sc["title"], "generation_s": round(duration, 2)}
        if error:
            entry.update(generated=False, executable=False, error=error)
        else:
            save_test(sc, answer, entry)
        print(f"{sc['id']} généré en {duration:.1f}s – exécutable : {entry['executable']}")
        report["scenarios"].append(entry)

    def summarize(label, outcome):
        passed = sum(1 for st, _ in outcome.values() if st == "passed")
        report[label] = {
            "generated": sum(e["generated"] for e in report["scenarios"]),
            "executable": sum(e["executable"] for e in report["scenarios"]),
            "passed_on_correct_app": passed,
            "generation_s": round(sum(e["generation_s"] + e.get("repair_s", 0)
                                      for e in report["scenarios"]), 2),
            "status": {k: v[0] for k, v in sorted(outcome.items())},
        }
        print(f"[{label}] générés={report[label]['generated']}/10 "
              f"exécutables={report[label]['executable']}/10 "
              f"réussis sur l'app correcte={passed}/10 "
              f"temps de génération={report[label]['generation_s']} s")

    if args.no_run:
        (RESULTS_DIR / "generation.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
        return

    outcome = run_playwright(RESULTS_DIR / "ai_round0_app.json")
    summarize("round0", outcome)
    shutil.copytree(OUT_DIR, RESULTS_DIR / "generated_round0", dirs_exist_ok=True)

    # ---- Round 1 : correction guidée par les erreurs d'exécution ----
    if args.repair:
        for sc, entry in zip(scenarios, report["scenarios"]):
            status, err = outcome.get(sc["id"], ("missing", ""))
            if status == "passed" or not entry["generated"]:
                continue
            path = OUT_DIR / f"{sc['id']}.spec.js"
            bad = path if path.exists() else path.with_suffix(".invalid.txt")
            code = bad.read_text()
            error_text = err or entry.get("list_log", "fichier non exécutable")
            history = [{"role": "user", "content": prompts[sc["id"]]},
                       {"role": "assistant", "content": f"```javascript\n{code}```"}]
            t0 = time.perf_counter()
            answer = ollama_chat(args.host, args.model,
                                 REPAIR_TEMPLATE.format(code=code, error=error_text), history)
            entry["repair_s"] = round(time.perf_counter() - t0, 2)
            entry["repaired"] = True
            (RAW_DIR / f"{sc['id']}.round1.txt").write_text(answer)
            bad.unlink()
            save_test(sc, answer, entry)
            print(f"{sc['id']} corrigé en {entry['repair_s']:.1f}s – exécutable : {entry['executable']}")
        outcome = run_playwright(RESULTS_DIR / "ai_round1_app.json")
        summarize("round1", outcome)

    (RESULTS_DIR / "generation.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"Rapport : {RESULTS_DIR / 'generation.json'}")


if __name__ == "__main__":
    main()
