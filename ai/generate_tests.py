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
Démonstration :
        python3 ai/generate_tests.py --live --only T08 --repair 1
        --live  affiche chaque étape et la réponse du modèle mot par mot ;
        --only  ne génère que les scénarios indiqués, dans tests/demo/ (les résultats
                officiels de tests/generated/ et results/ ne sont pas modifiés).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "tests" / "generated"
RAW_DIR = ROOT / "ai" / "raw"
RESULTS_DIR = ROOT / "results"
LIVE = False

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


# ---------------------------------------------------------------- affichage (--live)
def _c(code, text):
    return f"\033[{code}m{text}\033[0m" if sys.stdout.isatty() else text


def step(text):
    """Titre d'étape, affiché seulement en mode --live."""
    if LIVE:
        print("\n" + _c("1;36", f"▶ {text}"), flush=True)


def info(text):
    if LIVE:
        print(_c("2", f"  {text}"), flush=True)


def show_code(code, title):
    if LIVE:
        print(_c("1;33", f"  ── {title} ──"))
        for i, line in enumerate(code.rstrip().splitlines(), 1):
            print(_c("2", f"  {i:3} │ ") + line)
        print(flush=True)


# ---------------------------------------------------------------- Ollama
def check_environment(host, model):
    """Vérifie les prérequis avant de remplacer les tests d'une génération précédente."""
    node = subprocess.run(["node", "-p", "process.versions.node.split('.')[0]"],
                          capture_output=True, text=True, check=True)
    if int(node.stdout.strip()) < 20:
        raise RuntimeError("Node.js ≥ 20 requis (nvm use 22).")
    if not (ROOT / "node_modules" / "@playwright" / "test").is_dir():
        raise RuntimeError("Dépendances absentes : npm install && npx playwright install chromium")
    with urllib.request.urlopen(f"{host.rstrip('/')}/api/tags", timeout=10) as resp:
        models = json.load(resp).get("models", [])
    name = model if ":" in model.rsplit("/", 1)[-1] else f"{model}:latest"
    if not any(m.get("name") == name or m.get("model") == name for m in models):
        raise RuntimeError(f"Modèle absent : ollama pull {model}")


def ollama_chat(host, model, prompt, history=None):
    payload = {
        "model": model,
        "stream": LIVE,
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
        if LIVE:  # réponse en flux : chaque morceau est affiché dès qu'il arrive
            print(_c("1;35", "  ── réponse du modèle (en direct) ──"), flush=True)
            parts, data = [], {}
            for line in resp:
                if not line.strip():
                    continue
                data = json.loads(line)
                if data.get("error"):
                    raise RuntimeError(data["error"])
                chunk = data.get("message", {}).get("content", "")
                parts.append(chunk)
                print(_c("35", chunk), end="", flush=True)
            print()
            if not data.get("done"):
                raise RuntimeError("Réponse Ollama interrompue avant la fin de la génération.")
            content = "".join(parts)
        else:
            data = json.loads(resp.read())
            if data.get("error"):
                raise RuntimeError(data["error"])
            content = data["message"]["content"]
    if not content.strip():
        raise RuntimeError("Ollama a renvoyé une réponse vide.")
    print(f"   (tokens prompt={data.get('prompt_eval_count')} réponse={data.get('eval_count')} "
          f"fin={data.get('done_reason')})")
    return content


def extract_code(text):
    blocks = re.findall(r"```(?:javascript|js)?\s*\n(.*?)```", text, re.S)
    if blocks:
        code = max(blocks, key=len)
    else:  # bloc non fermé : on retire seulement la ligne d'ouverture ```javascript
        code = re.sub(r"^\s*```(?:javascript|js)?\s*\n", "", text)
        code = re.sub(r"\n```\s*$", "", code)
    return code.strip() + "\n"


# ---------------------------------------------------------------- Playwright
def is_executable(path):
    """Un fichier est « exécutable » si Playwright arrive à le charger et y trouve ≥ 1 test."""
    proc = subprocess.run(
        ["npx", "playwright", "test", "--list", str(path.relative_to(ROOT))],
        cwd=ROOT, capture_output=True, text=True,
    )
    ok = proc.returncode == 0 and re.search(r"Total: [1-9]\d* tests?", proc.stdout) is not None
    return ok, (proc.stdout + proc.stderr)[-1500:]


def run_playwright(json_path):
    """Exécute OUT_DIR sur l'application correcte et renvoie {id: (statut, erreur)}."""
    if not any(OUT_DIR.glob("*.spec.js")):
        return {}  # les fichiers non exécutables seront proposés à la correction
    env = {**os.environ, "PLAYWRIGHT_JSON_OUTPUT_NAME": str(json_path), "APP_DIR": "app"}
    cmd = ["npx", "playwright", "test", str(OUT_DIR.relative_to(ROOT))]
    if LIVE:  # sortie visible dans le terminal + rapport JSON pour les métriques
        subprocess.run(cmd + ["--reporter=list,json"], cwd=ROOT, env=env)
    else:
        subprocess.run(cmd + ["--reporter=json"], cwd=ROOT, env=env,
                       capture_output=True, text=True)
    data = json.loads(Path(json_path).read_text())
    if data.get("errors"):
        raise RuntimeError("Erreur d'exécution Playwright : " + "; ".join(
            err.get("message", str(err)) for err in data["errors"]))
    outcome = {}

    def walk(suite):
        for spec in suite.get("specs", []):
            for t in spec["tests"]:
                r = t["results"][0]
                err = re.sub(r"\x1b\[[0-9;]*m", "", (r.get("error") or {}).get("message", ""))
                if "browserType.launch:" in err:
                    raise RuntimeError(f"Chromium n'a pas pu démarrer : {err}")
                outcome[spec["title"].split(" ")[0]] = (r["status"], err[:1500])
        for child in suite.get("suites", []):
            walk(child)

    for suite in data.get("suites", []):
        walk(suite)
    if not outcome:
        raise RuntimeError("Playwright n'a exécuté aucun test ; vérifier le serveur et Chromium.")
    return outcome


def save_test(sc, answer, entry):
    path = OUT_DIR / f"{sc['id']}.spec.js"
    code = extract_code(answer)
    path.write_text(code)
    info(f"code JavaScript extrait de la réponse → {path.relative_to(ROOT)}")
    ok, log = is_executable(path)
    info(f"vérification « playwright test --list » : "
         f"{'fichier exécutable' if ok else 'NON exécutable'}")
    entry.update(generated=True, executable=ok, file=str(path.relative_to(ROOT)))
    if not ok:
        entry["list_log"] = log
        info(log.strip()[-400:])
        # On renomme le fichier pour qu'il ne bloque pas l'exécution des autres tests.
        path.rename(path.with_suffix(".invalid.txt"))


def main():
    global LIVE, OUT_DIR, RAW_DIR, RESULTS_DIR
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen3.5:4b")
    parser.add_argument("--host", default="http://localhost:11434")
    parser.add_argument("--repair", type=int, default=0, choices=[0, 1],
                        help="1 = une itération de correction à partir des erreurs Playwright")
    parser.add_argument("--no-run", action="store_true", help="ne pas exécuter les tests générés")
    parser.add_argument("--live", action="store_true",
                        help="démonstration : affiche les étapes et la réponse du modèle en direct")
    parser.add_argument("--only", default="",
                        help="scénarios à générer, ex. T08 ou T02,T08 (écrit dans tests/demo/)")
    args = parser.parse_args()
    LIVE = args.live
    only = [s.strip().upper() for s in args.only.split(",") if s.strip()]
    demo = bool(only)
    if demo:  # ne touche pas aux résultats officiels de l'expérience
        OUT_DIR = ROOT / "tests" / "demo"
        RAW_DIR = OUT_DIR / "raw"
        RESULTS_DIR = OUT_DIR

    step("Étape 1 – Lecture de la base de test (entrées du modèle)")
    requirements = (ROOT / "requirements.md").read_text()
    html = (ROOT / "app" / "index.html").read_text()
    js = (ROOT / "app" / "app.js").read_text()
    scenarios = json.loads((ROOT / "scenarios.json").read_text())
    n_req = len(re.findall(r"\*\*EF-\d+\*\*", requirements))
    info(f"requirements.md : {n_req} exigences fonctionnelles")
    info(f"app/index.html : {len(html.splitlines())} lignes, app/app.js : {len(js.splitlines())} lignes "
         "(lecture seule)")
    if demo:
        unknown = set(only) - {s["id"] for s in scenarios}
        if unknown:
            parser.error(f"scénario(s) inconnu(s) : {', '.join(sorted(unknown))}")
        scenarios = [s for s in scenarios if s["id"] in only]
    info(f"scenarios.json : {len(scenarios)} cas de test à générer "
         f"({', '.join(s['id'] for s in scenarios)})")
    info(f"modèle : {args.model} (température 0.2, seed 42) – sortie : {OUT_DIR.relative_to(ROOT)}/")

    try:
        check_environment(args.host, args.model)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Environnement indisponible : {exc}\nLes tests existants sont conservés.\n")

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
        step(f"Étape 2 – Génération du test {sc['id']} « {sc['title']} » (round0, zero-shot)")
        info(f"exigences couvertes : {', '.join(sc['requirements'])}")
        info(f"description : {sc['description']}")
        prompt = PROMPT_TEMPLATE.format(
            requirements=requirements, html=html, js=js, id=sc["id"], title=sc["title"],
            reqs=", ".join(sc["requirements"]), description=sc["description"],
        )
        prompts[sc["id"]] = prompt
        info(f"prompt envoyé à Ollama : {len(prompt)} caractères "
             "(exigences + HTML + JS + scénario + consignes)")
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
            print(f"{sc['id']} : erreur Ollama : {error}", file=sys.stderr)
        else:
            save_test(sc, answer, entry)
        print(f"{sc['id']} généré en {duration:.1f}s – exécutable : {entry['executable']}")
        report["scenarios"].append(entry)

    def summarize(label, outcome):
        passed = sum(1 for st, _ in outcome.values() if st == "passed")
        total = len(report["scenarios"])
        report[label] = {
            "generated": sum(e["generated"] for e in report["scenarios"]),
            "executable": sum(e["executable"] for e in report["scenarios"]),
            "passed_on_correct_app": passed,
            "generation_s": round(sum(e["generation_s"] + e.get("repair_s", 0)
                                      for e in report["scenarios"]), 2),
            "status": {k: v[0] for k, v in sorted(outcome.items())},
        }
        print(f"[{label}] générés={report[label]['generated']}/{total} "
              f"exécutables={report[label]['executable']}/{total} "
              f"réussis sur l'app correcte={passed}/{total} "
              f"temps de génération={report[label]['generation_s']} s")

    report_path = RESULTS_DIR / ("demo_generation.json" if demo else "generation.json")
    if args.no_run:
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
        if any(not entry["generated"] for entry in report["scenarios"]):
            sys.exit(1)
        return

    step("Étape 3 – Exécution des tests générés sur l'application CORRECTE (round0)")
    info("un test qui échoue ici est une erreur du test (faux positif), pas un défaut de l'application")
    outcome = run_playwright(RESULTS_DIR / ("demo_round0_app.json" if demo else "ai_round0_app.json"))
    summarize("round0", outcome)
    if not demo:
        shutil.copytree(OUT_DIR, RESULTS_DIR / "generated_round0", dirs_exist_ok=True)

    # ---- Round 1 : correction guidée par les erreurs d'exécution ----
    if args.repair:
        for sc, entry in zip(scenarios, report["scenarios"]):
            status, err = outcome.get(sc["id"], ("missing", ""))
            if status == "passed" or not entry["generated"]:
                if status == "passed":
                    step(f"Étape 4 – {sc['id']} réussit déjà : pas de correction nécessaire")
                continue
            path = OUT_DIR / f"{sc['id']}.spec.js"
            bad = path if path.exists() else path.with_suffix(".invalid.txt")
            code = bad.read_text()
            error_text = err or entry.get("list_log", "fichier non exécutable")
            step(f"Étape 4 – SECONDE CHANCE pour {sc['id']} (round1) : "
                 "l'erreur Playwright est renvoyée au modèle")
            if LIVE:
                print(_c("1;31", "  ── erreur renvoyée au modèle ──"))
                for line in error_text.strip().splitlines()[:15]:
                    print(_c("31", f"  {line}"))
                print(flush=True)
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
        step("Étape 5 – Exécution du test corrigé sur l'application CORRECTE (round1)")
        outcome = run_playwright(RESULTS_DIR / ("demo_round1_app.json" if demo else "ai_round1_app.json"))
        summarize("round1", outcome)

    if LIVE:
        for sc in scenarios:
            r0 = report["round0"]["status"].get(sc["id"], "non exécutable")
            r1 = report.get("round1", {}).get("status", {}).get(sc["id"], r0)
            mark = {"passed": "✓ réussi"}.get
            step(f"Bilan {sc['id']} : 1er essai {mark(r0, '✘ échoué')}"
                 + (f" → après la seconde chance {mark(r1, '✘ échoué')}" if r0 != "passed" and args.repair else ""))
        for p in sorted(OUT_DIR.glob("*.spec.js")):
            show_code(p.read_text(), f"test final {p.relative_to(ROOT)}")

    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"Rapport : {report_path}")
    if any(not entry["generated"] for entry in report["scenarios"]):
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
