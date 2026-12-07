#!/usr/bin/env python3
"""Construit la présentation (5 diapositives, en français) à partir des résultats mesurés.

Usage : .venv/bin/python presentation/build_presentation.py [--pdf]
Lit results/results.json : les chiffres ne sont jamais saisis à la main.
"""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "presentation" / "archive" / "Comparaison_Initiale.pptx"

NAVY = RGBColor(0x02, 0x33, 0x4F)
BLUE = RGBColor(0x3B, 0x9C, 0xF0)
LIGHT = RGBColor(0xE8, 0xF2, 0xFB)
SKY = RGBColor(0x83, 0xBB, 0xD4)
GREY = RGBColor(0x55, 0x60, 0x6E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xD6, 0x45, 0x45)
GREEN = RGBColor(0x2E, 0x9E, 0x5B)
ORANGE = RGBColor(0xE8, 0x96, 0x2E)
FONT = "Calibri"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--pdf", action="store_true", help="exporter aussi le PDF avec LibreOffice")
args = parser.parse_args()

# ---------- Données mesurées ----------
results = {r["suite"]: r for r in json.loads((ROOT / "results" / "results.json").read_text())}
man = results["manuel"]
r0 = [r for k, r in results.items() if k.endswith("round0")]
r1 = [r for k, r in results.items() if k.endswith("round1")]
N_RUNS = len(r0)
MEASURED_ON = re.search(r"Date des mesures : ([0-9/]+)",
                        (ROOT / "docs/RAPPORT.md").read_text()).group(1)


def rng(values, fmt="{:.0f}"):
    lo, hi = min(values), max(values)
    value = fmt.format(lo) if fmt.format(lo) == fmt.format(hi) else f"{fmt.format(lo)} – {fmt.format(hi)}"
    return value.replace(".", ",")



prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def text(slide, x, y, w, h, content, size=18, bold=False, color=NAVY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=FONT):
    x, y, w, h = map(int, (x, y, w, h))
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    lines = content if isinstance(content, list) else [content]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.size, run.font.bold, run.font.color.rgb, run.font.name = Pt(size), bold, color, font
    return box


def bullets(slide, x, y, w, h, items, size=16, color=GREY, space=8):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space)
        r1_ = p.add_run()
        r1_.text = "▪  "
        r1_.font.color.rgb, r1_.font.size, r1_.font.name = BLUE, Pt(size), FONT
        if isinstance(item, tuple):
            b = p.add_run()
            b.text = item[0]
            b.font.bold, b.font.size, b.font.color.rgb, b.font.name = True, Pt(size), NAVY, FONT
            item = item[1]
        r = p.add_run()
        r.text = item
        r.font.size, r.font.color.rgb, r.font.name = Pt(size), color, FONT
    return box


def rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None):
    x, y, w, h = map(int, (x, y, w, h))
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line:
        s.line.color.rgb = line
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def header(slide, number, title):
    rect(slide, 0, 0, W, Inches(1.05), NAVY)
    rect(slide, 0, Inches(1.05), W, Inches(0.06), BLUE)
    text(slide, Inches(0.55), Inches(0.18), Inches(10.5), Inches(0.75), title, size=30, bold=True,
         color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    rect(slide, Inches(12.25), Inches(0.1), Inches(0.95), Inches(0.85), WHITE,
         MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.15
    slide.shapes.add_picture(str(ROOT / "docs/assets/logo-eniso.png"), Inches(12.35), Inches(0.14),
                             height=Inches(0.77))
    text(slide, Inches(0.55), Inches(7.0), Inches(9), Inches(0.35),
         "ENISo · IA3.1 · Test et Validation Logicielle", size=11, color=GREY)
    text(slide, Inches(12.0), Inches(7.0), Inches(0.8), Inches(0.35), f"{number}/5", size=11,
         color=GREY, align=PP_ALIGN.RIGHT)



# ---------- 1. Sujet ----------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, Inches(4.6), H, LIGHT)
s.shapes.add_picture(str(ROOT / "docs/assets/logo-eniso.png"), Inches(0.9), Inches(1.6), width=Inches(2.8))
rect(s, Inches(4.6), 0, Inches(0.08), H, BLUE)
text(s, Inches(5.2), Inches(0.9), Inches(7.6), Inches(0.4),
     "Projet · Test et Validation Logicielle", size=16, color=BLUE, bold=True)
text(s, Inches(5.2), Inches(1.55), Inches(7.7), Inches(1.6),
     ["Tests logiciels", "assistés par IA"], size=42, bold=True)
text(s, Inches(5.2), Inches(3.1), Inches(7.6), Inches(0.5),
     "Playwright · Ollama", size=23, color=BLUE)
rect(s, Inches(5.2), Inches(3.85), Inches(1.2), Inches(0.05), BLUE)
info = [("Étudiants", "Oussema Ben Ameur · Yacin Ben Kacem"),
        ("Classe", "IA3.1"),
        ("Encadrante", "Mme Agnès Ghorbel")]
for i, (label, value) in enumerate(info):
    y = Inches(4.2 + i * 0.65)
    text(s, Inches(5.2), y, Inches(1.8), Inches(0.45), label, size=16, color=GREY)
    text(s, Inches(7.0), y, Inches(5.8), Inches(0.45), value, size=17, bold=True)
text(s, Inches(5.2), Inches(6.7), Inches(7.6), Inches(0.4),
     "École Nationale d'Ingénieurs de Sousse · 2026–2027", size=13, color=GREY)

# ---------- 2. Question et comparaison ----------
s = prs.slides.add_slide(BLANK)
header(s, 2, "Objectif et protocole")
text(s, Inches(0.65), Inches(1.55), Inches(12), Inches(0.6),
     "Évaluer la fiabilité des tests générés par un LLM local.", size=23)
for x, value, label, color in [
    (0.65, str(man["tests_executable"]), "tests écrits à la main", NAVY),
    (4.85, str(r0[0]["tests_executable"]), "tests générés par IA", BLUE),
    (9.05, "3", "défauts injectés", ORANGE),
]:
    rect(s, Inches(x), Inches(2.65), Inches(3.6), Inches(2.25), LIGHT,
         MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(x), Inches(2.85), Inches(3.6), Inches(1.0), value,
         size=56, bold=True, color=color, align=PP_ALIGN.CENTER)
    text(s, Inches(x + 0.1), Inches(4.05), Inches(3.4), Inches(0.5), label,
         size=21, align=PP_ALIGN.CENTER)
text(s, Inches(0.65), Inches(5.45), Inches(12), Inches(0.55),
     "Même application · mêmes exigences · mêmes scénarios", size=23, bold=True,
     align=PP_ALIGN.CENTER)
text(s, Inches(0.65), Inches(6.15), Inches(12), Inches(0.45),
     "Comparer : réussite, faux positifs et défauts détectés.", size=19, color=GREY,
     align=PP_ALIGN.CENTER)

# ---------- 3. Fonctionnement ----------
s = prs.slides.add_slide(BLANK)
header(s, 3, "Méthode de génération")
steps = [("Exigences", "+ scénario + code", SKY),
         ("Ollama", "qwen3.5:4b · local", NAVY),
         ("Test généré", "JavaScript", BLUE),
         ("Playwright", "exécution Chromium", BLUE),
         ("Résultats", "réussite / échec", GREEN)]
bw, bh, gap, y0 = Inches(2.17), Inches(1.45), Inches(0.35), Inches(2.0)
xs = [Inches(0.55) + i * (bw + gap) for i in range(len(steps))]
for x, (title, detail, color) in zip(xs, steps):
    rect(s, x, y0, bw, bh, color, MSO_SHAPE.ROUNDED_RECTANGLE)
    tc = NAVY if color == SKY else WHITE
    text(s, x, y0 + Inches(0.2), bw, Inches(0.55), title, size=22, bold=True,
         color=tc, align=PP_ALIGN.CENTER)
    text(s, x, y0 + Inches(0.9), bw, Inches(0.35), detail, size=14, color=tc,
         align=PP_ALIGN.CENTER)
for x in xs[:-1]:
    rect(s, x + bw + Inches(0.05), y0 + Inches(0.58), gap - Inches(0.1), Inches(0.28),
         GREY, MSO_SHAPE.RIGHT_ARROW)
right, left, loop_y = xs[3] + bw // 2, xs[1] + bw // 2, Inches(4.05)
for points in [(right, y0 + bh, right, loop_y), (right, loop_y, left, loop_y),
               (left, loop_y, left, y0 + bh)]:
    line = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *map(int, points))
    line.line.color.rgb, line.line.width = ORANGE, Pt(2.5)
text(s, Inches(1.5), Inches(4.25), Inches(10.3), Inches(0.5),
     "Si le test échoue sur l'app correcte : une correction par l'IA.",
     size=21, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)
code_lines = (ROOT / "results/runs/run1/round1/T06.spec.js").read_text().splitlines()
snippet = [line.strip() for line in code_lines if "page.fill('#search', 'SOURIS')" in line
           or "const productRow" in line or "expect(productRow)" in line]
rect(s, Inches(0.65), Inches(5.1), Inches(12.0), Inches(1.55), RGBColor(0x1E, 0x29, 0x3B),
     MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, Inches(0.9), Inches(5.2), Inches(11.5), Inches(0.3),
     "Extrait réel · T06, après connexion", size=13, color=SKY, bold=True)
text(s, Inches(0.9), Inches(5.65), Inches(11.5), Inches(0.85), snippet,
     size=14, color=WHITE, font="Consolas")

# ---------- 4. Résultats essentiels ----------
s = prs.slides.add_slide(BLANK)
header(s, 4, "Résultats expérimentaux")
rows = [("", "Manuel", "IA initiale", "IA corrigée"),
        ("Réussite sur l'app correcte", f"{man['passed_on_correct_app']}/10",
         f"{rng([r['passed_on_correct_app'] for r in r0])}/10",
         f"{rng([r['passed_on_correct_app'] for r in r1])}/10"),
        ("Faux positifs", str(len(man["false_positives"])),
         rng([len(r["false_positives"]) for r in r0]), rng([len(r["false_positives"]) for r in r1])),
        ("Défauts détectés", f"{man['bugs_detected']}/3",
         f"{rng([r['bugs_detected'] for r in r0])}/3", f"{rng([r['bugs_detected'] for r in r1])}/3"),
        ("Création des tests", "non mesuré", rng([r["generation_s"] for r in r0]) + " s",
         rng([r["generation_s"] for r in r1]) + " s")]
table = s.shapes.add_table(len(rows), 4, Inches(0.65), Inches(1.5), Inches(12), Inches(3.25)).table
for column, width in zip(table.columns, (4.8, 2.4, 2.4, 2.4)):
    column.width = Inches(width)
for ri, row in enumerate(rows):
    for ci, value in enumerate(row):
        cell = table.cell(ri, ci)
        cell.text = value
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = cell.margin_right = Inches(0.15)
        p = cell.text_frame.paragraphs[0]
        p.font.size, p.font.name = Pt(20), FONT
        p.font.bold = ri == 0 or ci == 0
        p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
        p.font.color.rgb = WHITE if ri == 0 else NAVY
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if ri == 0 else (LIGHT if ri % 2 else WHITE)
text(s, Inches(0.65), Inches(4.85), Inches(12), Inches(0.3),
     f"{N_RUNS} générations archivées · {MEASURED_ON} · Source : results/results.json",
     size=13, color=GREY)
text(s, Inches(0.65), Inches(5.23), Inches(12), Inches(0.32),
     "Détection : réussite sur la version correcte + échec sur la version défectueuse.",
     size=14, color=GREY)
rect(s, Inches(0.65), Inches(5.65), Inches(12), Inches(1), NAVY,
     MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, Inches(0.95), Inches(5.72), Inches(11.4), Inches(0.85),
     ["La correction améliore la réussite,", "mais ne détecte pas plus de défauts."],
     size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# ---------- 5. Conclusion ----------
s = prs.slides.add_slide(BLANK)
header(s, 5, "Conclusion et limites")
text(s, Inches(0.65), Inches(1.65), Inches(12), Inches(0.9),
     "L'IA rédige ; le testeur vérifie.", size=34, bold=True)
rect(s, Inches(6.55), Inches(3.1), Inches(0.03), Inches(2.25), SKY)
text(s, Inches(0.65), Inches(3.1), Inches(5.6), Inches(0.6),
     "Pourquoi l'IA manque des défauts", size=21, bold=True)
bullets(s, Inches(0.65), Inches(3.95), Inches(5.6), Inches(1.5), [
    "T08 : teste 0, oublie −5",
    "T02 : échoue déjà sur l'app correcte"], size=22, space=18)
text(s, Inches(7.0), Inches(3.1), Inches(5.6), Inches(0.6),
     "Pour améliorer les tests", size=21, bold=True)
bullets(s, Inches(7.0), Inches(3.95), Inches(5.6), Inches(1.5), [
    "Vérifier les résultats attendus",
    "Couvrir les cas limites"], size=22, space=18)
text(s, Inches(0.65), Inches(6.15), Inches(12), Inches(0.5),
     "Limites : un modèle, une petite application, trois défauts.", size=17, color=GREY)

# Les détails utiles à l'oral restent dans les notes, pas sur les diapositives.
notes = [
    "Question du projet : un LLM local peut-il écrire des tests fonctionnels fiables ? "
    "GestStock est une petite application HTML/CSS/JS de gestion de produits, avec localStorage.",
    "Même base de test : 12 exigences et 10 scénarios. Les deux suites sont exécutées par "
    "Playwright. Le modèle reçoit aussi le code HTML/JS en lecture seule : les entrées ne sont "
    "pas strictement identiques. La suite manuelle a été rédigée avec l'aide d'un assistant de "
    "codage ; aucun temps de rédaction humaine ni gain comparatif n'est mesuré. Niveau système, "
    "type fonctionnel. Les oracles viennent des exigences. Cours : chap2.pdf, p. 32 et 40.",
    "Un appel Ollama par scénario. IA initiale = round0. IA corrigée = round1 : l'erreur Playwright "
    "est renvoyée au modèle une seule fois. L'IA corrige le test, jamais l'application. L'extrait "
    "réel vient de results/runs/run1/round1/T06.spec.js ; la connexion est omise. Les tests manuels "
    "sont exécutés par le même moteur. Une génération en direct peut produire un résultat différent.",
    "Protocole : les deux suites sont exécutées sur la version correcte, trois versions "
    "comportant chacune un défaut et une version réunissant les trois défauts. Défauts : prix "
    "négatifs acceptés, recherche sensible à la casse et connexion avec un mauvais mot de passe. "
    "Un défaut est détecté uniquement si le même test réussit sur la version correcte et échoue "
    "sur la version défectueuse. Un échec sur la version correcte est un faux positif. "
    f"Mesures archivées du {MEASURED_ON}, {N_RUNS} générations, source results/results.json. "
    "Les temps de la colonne IA corrigée cumulent génération et correction ; le prompt et la "
    "revue humaine ne sont pas chronométrés. Dans les archives, tous les tests sont exécutables "
    "(10/10), mais cela ne garantit pas des oracles valides. Durée d'exécution sur l'app correcte : "
    f"manuel {man['execution_ms_correct_app']/1000:.1f} s ; IA initiale "
    f"{rng([r['execution_ms_correct_app']/1000 for r in r0], '{:.1f}')} s ; IA corrigée "
    f"{rng([r['execution_ms_correct_app']/1000 for r in r1], '{:.1f}')} s. "
    "Ces mesures décrivent les archives, pas une garantie sur les générations suivantes.",
    "T08 : le test humain essaie −5 et 0 ; le test IA corrigé ne vérifie que 0 et manque le défaut "
    "des prix négatifs. T02 IA utilise toBeVisible sur un ElementHandle au lieu d'un Locator : "
    "il échoue déjà sur l'app correcte. T06 détecte le défaut de recherche dans les deux suites. "
    "Cours fourni : Chapitre1 sw.pdf, faux positifs/négatifs p. 41, présence de défauts et absence "
    "de preuve de correction p. 46–47, partitions d'équivalence p. 171–173, valeurs limites "
    "p. 188–190. Perspectives : prompts avec exemples, modèle plus grand et corrections "
    "supplémentaires, à évaluer. Un test qui passe peut encore manquer un défaut."
]
for slide, note in zip(prs.slides, notes):
    slide.notes_slide.notes_text_frame.text = note


prs.save(OUT)
print(f"Présentation enregistrée : {OUT}")
if args.pdf:
    with tempfile.TemporaryDirectory(prefix="agnes-impress-") as profile:
        subprocess.run(["libreoffice", f"-env:UserInstallation={Path(profile).as_uri()}",
                        "--headless", "--convert-to", "pdf", "--outdir", str(OUT.parent), str(OUT)],
                       check=True, timeout=60)
    if not OUT.with_suffix(".pdf").is_file():
        raise RuntimeError("L'export PDF n'a pas été créé.")
    print(f"PDF enregistré : {OUT.with_suffix('.pdf')}")
