#!/usr/bin/env python3
"""Modules d'affichage de la démonstration (appelés par demo.sh).

  python3 scripts/demo.py base                 exigences + cas de test + défaut ciblé
  python3 scripts/demo.py cas T08 [--visible]  un cas de test de A à Z (manuel vs IA, app vs défaut)
  python3 scripts/demo.py matrice              tous les tests × toutes les versions de l'application
  python3 scripts/demo.py defauts [--visible]  vérifier les 3 échecs attendus sur app-buggy
  python3 scripts/demo.py resultats            résultats mesurés de l'expérience (3 runs)
"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bugs"))
from make_buggy import BUGS, main as make_buggy  # noqa: E402

PORT = os.environ.get("TEST_PORT", "8091")
AI_RUN = ROOT / "results" / "runs" / "run1"  # run mesuré : round0 = 1er essai, round1 = après correction
TTY = sys.stdout.isatty()


def c(code, text):
    return f"\033[{code}m{text}\033[0m" if TTY else str(text)


def header(text):
    print("\n" + c("1;36", "─" * 70) + "\n" + c("1;36", f"  {text}") + "\n" + c("1;36", "─" * 70))


def sub(text):
    print("\n" + c("1;33", f"▸ {text}"))


def dim(text):
    print(c("2", f"  {text}"))


def pause():
    if sys.stdin.isatty() and os.environ.get("DEMO_AUTO") != "1":
        input(c("1", "\n  ⏎ Entrée pour continuer…"))


# ---------------------------------------------------------------- données du projet
def requirements():
    """{'EF-01': 'texte…'} lu dans requirements.md."""
    text = (ROOT / "requirements.md").read_text()
    reqs = {}
    for m in re.finditer(r"^- \*\*(EF-\d+)\*\* – (.*?)(?=^- \*\*|^#|\Z)", text, re.S | re.M):
        reqs[m.group(1)] = " ".join(m.group(2).split()).replace("`", "").replace("**", "")
    return reqs


def scenarios():
    return json.loads((ROOT / "scenarios.json").read_text())


# exigence → (id du défaut, description) ; ex. EF-10 → bug1
BUG_BY_REQ = {b[2]: (b[0], b[1]) for b in BUGS}
VERSIONS = [("app", "app", "application correcte"),
            ("bug1", "build/bug1", BUGS[0][1]),
            ("bug2", "build/bug2", BUGS[1][1]),
            ("bug3", "build/bug3", BUGS[2][1]),
            ("app-buggy", "app-buggy", "les 3 défauts ensemble")]


# Cas de test conçu pour révéler chaque défaut (T07 couvre aussi EF-10, mais seulement
# avec des champs vides : il ne passe pas par le chemin du prix négatif de bug1).
TARGET_CASE = {"T08": "EF-10", "T06": "EF-11", "T02": "EF-03"}


def target_bug(sc):
    req = TARGET_CASE.get(sc["id"])
    return (req, *BUG_BY_REQ[req]) if req else None


def manual_code(tid):
    """Bloc test('Txx …') extrait de tests/manual/app.spec.js."""
    lines = (ROOT / "tests" / "manual" / "app.spec.js").read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if re.match(rf"""test\(['"]{tid} """, l))
    end = next(i for i in range(start, len(lines)) if lines[i].startswith("});"))
    return "\n".join(lines[start:end + 1])


def show_code(code, color="0"):
    for i, line in enumerate(code.rstrip().splitlines(), 1):
        print(c("2", f"  {i:3} │ ") + c(color, line))


def show_diff(before, after):
    diff = difflib.unified_diff(before.splitlines(), after.splitlines(), lineterm="", n=1)
    for line in list(diff)[2:]:
        if line.startswith("@@"):
            print(c("2", "  ···"))
        elif line.startswith("-"):
            print(c("31", f"  - {line[1:][:110]}"))
        elif line.startswith("+"):
            print(c("32", f"  + {line[1:][:110]}"))
        else:
            print(c("2", f"    {line[1:][:110]}"))


def show_errors(err):
    for line in err:
        print(c("2", f"            {line[:100]}"))


def ensure_builds():
    if not all((ROOT / d).exists() for _, d, _ in VERSIONS[1:]):
        make_buggy()


# ---------------------------------------------------------------- exécution Playwright
def run(target, app_dir, grep=None, visible=False):
    """Lance Playwright ; renvoie {Txx: (statut, message court)}."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        out = f.name
    path = ROOT / target
    env = {**os.environ, "PORT": PORT, "APP_DIR": app_dir, "PLAYWRIGHT_JSON_OUTPUT_NAME": out,
           "HEADED": "1" if visible else "",
           "SLOWMO": os.environ.get("SLOWMO", "600") if visible else "0",
           "TEST_DIR": str(path if path.is_dir() else path.parent)}
    timeout = "60000" if visible else "20000"
    cmd = ["npx", "playwright", "test", target, "--reporter=json", f"--timeout={timeout}"] \
        + (["-g", grep] if grep else [])
    subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    try:
        data = json.loads(Path(out).read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError("Playwright n'a pas produit de rapport JSON valide.") from exc
    finally:
        Path(out).unlink(missing_ok=True)
    if data.get("errors"):
        raise RuntimeError("Erreur d'exécution Playwright : " + "; ".join(
            err.get("message", str(err)) for err in data["errors"]))
    res = {}

    def walk(suite):
        for spec in suite.get("specs", []):
            r = spec["tests"][0]["results"][0]
            msg = re.sub(r"\x1b\[[0-9;]*m", "", (r.get("error") or {}).get("message", ""))
            if "browserType.launch:" in msg:
                raise RuntimeError(f"Chromium n'a pas pu démarrer : {msg}")
            res[spec["title"].split(" ")[0]] = (r["status"], short_error(msg))
        for child in suite.get("suites", []):
            walk(child)

    for s in data.get("suites", []):
        walk(s)
    if not res:
        raise RuntimeError("Playwright n'a exécuté aucun test ; vérifier le serveur et Chromium.")
    return res


def short_error(msg):
    keep = [l.strip() for l in msg.splitlines()
            if re.match(r"\s*(Error:|Expected|Received|Locator)", l)]
    if not keep and msg.strip():
        keep = [msg.strip().splitlines()[0]]
    return keep[:4]


def mark(status):
    return c("1;32", "✓ réussi") if status == "passed" else c("1;31", "✘ échoué")


# ---------------------------------------------------------------- modules
def module_defects(visible=False):
    ensure_builds()
    header("Les tests manuels révèlent les 3 défauts de app-buggy")
    outcome = run("tests/manual", "app-buggy", visible=visible)
    expected = {"T02", "T06", "T08"}
    actual = {tid for tid, (status, _) in outcome.items() if status in {"failed", "timedOut"}}
    for sc in scenarios():
        status, _ = outcome.get(sc["id"], ("absent", []))
        meaning = "défaut révélé : échec attendu" if sc["id"] in expected else "réussite attendue"
        print(f"  {sc['id']}  {mark(status)}  {meaning}")
    if (set(outcome) != {sc["id"] for sc in scenarios()} or actual != expected
            or any(status not in {"passed", "failed", "timedOut"} for status, _ in outcome.values())):
        raise RuntimeError(f"Résultats inattendus : échecs {sorted(actual)}, attendus {sorted(expected)}.")
    print("\n  7 réussites et 3 échecs attendus : T02 → bug3, T06 → bug2, T08 → bug1.")
    dim("Ces échecs confirment la détection des défauts ; ils n'arrêtent pas la démonstration.")


def module_base():
    reqs = requirements()
    header("Base de test : 12 exigences fonctionnelles (requirements.md)")
    for rid, text in reqs.items():
        bug = BUG_BY_REQ.get(rid)
        tag = c("1;31", f"  ← {bug[0]} injecté ici") if bug else ""
        lines = textwrap.wrap(text, 88)
        print(f"  {c('1', rid)}  {lines[0]}{tag}")
        for more in lines[1:]:
            print(f"         {more}")
    pause()
    header("10 cas de test (scenarios.json) – identiques pour l'humain et l'IA")
    print(c("1", f"  {'Cas':<5}{'Titre':<38}{'Exigences':<16}Défaut qui le concerne"))
    for sc in scenarios():
        tb = target_bug(sc)
        bug = c("31", f"{tb[1]} – {tb[2]}") if tb else c("2", "—")
        print(f"  {sc['id']:<5}{sc['title']:<38}{', '.join(sc['requirements']):<16}{bug}")
    dim("Chaque défaut injecté viole une exigence : le cas de test qui couvre cette exigence")
    dim("devrait échouer sur la version défectueuse. C'est ce qu'on vérifie ensuite.")


def module_case(tid, visible=False):
    tid = tid.upper()
    sc = next((s for s in scenarios() if s["id"] == tid), None)
    if not sc:
        sys.exit(f"Cas inconnu : {tid} (T01…T10)")
    reqs = requirements()
    tb = target_bug(sc)
    ensure_builds()

    header(f"Cas de test {tid} – {sc['title']}")
    sub("1. Le besoin : exigence(s) couverte(s)")
    for r in sc["requirements"]:
        print(f"  {c('1', r)}  {reqs[r]}")
    sub("2. Le cas de test (scénario commun à l'humain et à l'IA)")
    print(f"  {sc['description']}")
    if tb:
        print("  " + c("31", f"Défaut ciblé : {tb[1]} – {tb[2]} (viole {tb[0]})"))
    else:
        dim("Aucun défaut n'est ciblé par ce cas de test : un bon test doit réussir partout.")
    pause()

    sub("3. Le test écrit À LA MAIN (tests/manual/app.spec.js)")
    dim("login() = ouvrir la page, saisir admin / admin123, cliquer sur « Se connecter »")
    show_code(manual_code(tid), "36")
    pause()

    # ---- L'IA : premier essai (round0) puis seconde chance (round1), run mesuré n°1
    first = AI_RUN / "round0" / f"{tid}.spec.js"
    final = ROOT / "tests" / "generated" / f"{tid}.spec.js"
    sub("4. Le test écrit PAR L'IA – premier essai (round0)")
    show_code(first.read_text(), "35")
    dim("On exécute ce premier essai sur l'application CORRECTE :")
    st0, err0 = run(str(first.relative_to(ROOT)), "app", visible=visible).get(tid, ("non exécuté", []))
    if st0 == "passed":
        print(f"  {'IA':<8}{c('1', '✓ réussi')}  " + c("32", "→ réussi du premier coup : pas besoin de seconde chance"))
        ai_note = "premier essai, réussi sans correction"
    else:
        print(f"  {'IA':<8}{c('1', '✘ échoué')}  " + c("31", "→ l'application est correcte, donc c'est le TEST qui est faux"))
        show_errors(err0)
        pause()
        sub("4 bis. Seconde chance (round1) : l'erreur est renvoyée à l'IA")
        dim("Message envoyé au modèle : « Ton test échoue sur l'application correcte, voici l'erreur")
        dim("Playwright. Corrige le TEST (pas l'application). »")
        sub("Ce que l'IA a changé (rouge = supprimé, vert = ajouté)")
        show_diff(first.read_text(), final.read_text())
        pause()
        sub(f"Test final de l'IA après correction (tests/generated/{tid}.spec.js)")
        show_code(final.read_text(), "35")
        ai_note = "après la seconde chance (round1)"
    pause()

    versions = [VERSIONS[0]]
    if tb:
        versions.append(next(v for v in VERSIONS if v[0] == tb[1]))
    results = {}
    for vid, vdir, vlabel in versions:
        if vid == "app":
            sub("5. Exécution sur l'application CORRECTE (app/)")
            dim("Ici rien n'est cassé : un bon test doit RÉUSSIR ✓.")
        else:
            sub(f"6. Exécution sur l'application CASSÉE « {vid} » : {vlabel}")
            dim("Ici l'application contient le défaut : un bon test doit ÉCHOUER ✘,")
            dim("car c'est son échec qui signale le défaut.")
        for suite, target, grep in (("manuel", "tests/manual", f"{tid} - "),
                                    ("IA", f"tests/generated/{tid}.spec.js", None)):
            st, err = run(target, vdir, grep, visible).get(tid, ("non exécuté", []))
            results[(suite, vid)] = st
            passed = st == "passed"
            symbol = c("1", "✓ réussi" if passed else "✘ échoué")
            if vid == "app":
                meaning = (c("32", "→ BON : l'application fonctionne et le test le confirme") if passed
                           else c("31", "→ MAUVAIS : l'application est correcte, c'est le test qui est faux"))
            elif results[(suite, "app")] != "passed":
                meaning = c("31", "→ ne compte pas : ce test échouait déjà sur l'application correcte")
            else:
                meaning = (c("31", "→ MAUVAIS : le défaut passe inaperçu") if passed
                           else c("32", "→ BON : le test a repéré le défaut"))
            print(f"  {suite:<8}{symbol}  {meaning}")
            show_errors(err)
        pause()

    sub("7. Verdict")
    dim(f"Test IA évalué : {ai_note}.")
    for suite in ("manuel", "IA"):
        ok = results[(suite, "app")] == "passed"
        if not ok:
            verdict = c("1;31", "FAUX POSITIF : échoue sur l'application correcte → le test est faux")
        elif not tb:
            verdict = c("1;32", "test valide (aucun défaut ciblé par ce cas)")
        elif results[(suite, tb[1])] != "passed":
            verdict = c("1;32", f"défaut {tb[1]} DÉTECTÉ (✓ sur l'application correcte, ✘ sur {tb[1]})")
        else:
            verdict = c("1;33", f"défaut {tb[1]} NON détecté (✓ même avec le défaut)")
        print(f"  {suite:<8}{verdict}")


def module_matrix():
    ensure_builds()
    header("Matrice : chaque test × chaque version de l'application")
    dim("✓ = le test réussit · ✘ = le test échoue · exécution réelle, maintenant")
    grid = {}
    for suite, target in (("manuel", "tests/manual"), ("IA", "tests/generated")):
        for vid, vdir, _ in VERSIONS:
            print(c("2", f"  exécution {suite} sur {vid}…"), end="\r", flush=True)
            grid[(suite, vid)] = run(target, vdir)
    print(" " * 50, end="\r")
    names = {sc["id"]: sc for sc in scenarios()}
    for suite in ("manuel", "IA"):
        sub(f"Suite {suite}")
        print(c("1", f"  {'Cas':<5}{'Titre':<36}") + "".join(c("1", f"{v[0]:^11}") for v in VERSIONS)
              + c("1", "  Lecture"))
        for tid, sc in names.items():
            row, sts = "", {}
            for vid, _, _ in VERSIONS:
                st = grid[(suite, vid)].get(tid, ("—", []))[0]
                sts[vid] = st
                row += c("32", f"{'✓':^11}") if st == "passed" else c("31", f"{'✘':^11}")
            tb = target_bug(sc)
            if sts["app"] != "passed":
                note = c("31", "faux positif")
            elif tb and sts[tb[1]] != "passed":
                note = c("32", f"détecte {tb[1]}")
            elif tb:
                note = c("33", f"{tb[1]} non révélé")
            else:
                note = c("2", "ok")
            print(f"  {tid:<5}{sc['title'][:34]:<36}{row}  {note}")
    dim("Colonne app : tout ✘ est une erreur du test. Colonne bugN : un ✘ est une détection,")
    dim("à condition que le même test réussisse sur app.")


def module_results():
    rows = {r["suite"]: r for r in json.load(open(ROOT / "results" / "results.json"))}
    header("Résultats mesurés (python3 run_experiment.py --runs 3)")
    cols = [("Manuel", rows["manuel"]), ("IA round0", rows["ia-run1-round0"]),
            ("IA round1", rows["ia-run1-round1"])]
    lines = [
        ("Tests exécutables", lambda r: f"{r['tests_executable']}/10"),
        ("Réussis sur l'app correcte", lambda r: f"{r['passed_on_correct_app']}/10"),
        ("Faux positifs", lambda r: str(len(r["false_positives"]))),
        ("Défauts détectés", lambda r: f"{r['bugs_detected']}/3"),
        ("Temps de génération (s)", lambda r: str(r.get("generation_s", "—"))),
        ("Durée d'exécution (s)", lambda r: f"{r['execution_ms_correct_app'] / 1000:.1f}"),
    ]
    print(c("1", f"\n  {'Métrique':<30}" + "".join(f"{n:>14}" for n, _ in cols)))
    print("  " + "─" * 72)
    for label, f in lines:
        print(f"  {label:<30}" + "".join(f"{f(r):>14}" for _, r in cols))
    sub("Détections par défaut")
    for b in BUGS:
        m = ", ".join(rows["manuel"]["detections"][b[0]]) or "non détecté"
        a = ", ".join(rows["ia-run1-round1"]["detections"][b[0]]) or "non détecté"
        print(f"  {b[0]} ({b[2]}) {b[1]:<52} manuel → {c('32', m):<14}  IA → "
              + (c("31", a) if a == "non détecté" else c("32", a)))
    sub("Conclusion")
    print("  L'IA produit vite un squelette de tests exécutable, mais les oracles et la couverture")
    print("  (partitions d'équivalence, valeurs limites) exigent toujours une revue humaine.")


def main():
    args = sys.argv[1:]
    visible = "--visible" in args
    args = [a for a in args if a != "--visible"]
    if not args:
        sys.exit(__doc__)
    cmd = args[0]
    if cmd == "base":
        module_base()
    elif cmd == "defauts":
        module_defects(visible)
    elif cmd == "cas":
        module_case(args[1] if len(args) > 1 else "T08", visible)
    elif cmd == "matrice":
        module_matrix()
    elif cmd == "resultats":
        module_results()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
