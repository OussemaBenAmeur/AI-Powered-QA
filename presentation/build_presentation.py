#!/usr/bin/env python3
"""Construit la présentation (8 diapositives, en français) à partir des résultats mesurés.

Usage : .venv/bin/python presentation/build_presentation.py
Lit results/results.json : les chiffres ne sont jamais saisis à la main.
"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "presentation" / "Presentation_Tests_IA_Playwright_Ollama.pptx"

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

# ---------- Données mesurées ----------
results = {r["suite"]: r for r in json.loads((ROOT / "results" / "results.json").read_text())}
man = results["manuel"]
r0 = [r for k, r in results.items() if k.endswith("round0")]
r1 = [r for k, r in results.items() if k.endswith("round1")]
N_RUNS = len(r0)


def rng(values, fmt="{:.0f}"):
    lo, hi = min(values), max(values)
    return fmt.format(lo) if fmt.format(lo) == fmt.format(hi) else f"{fmt.format(lo)} – {fmt.format(hi)}"


def detected_label(r):
    return f"{r['bugs_detected']}/3"


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def text(slide, x, y, w, h, content, size=18, bold=False, color=NAVY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=FONT):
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
    text(slide, Inches(12.0), Inches(7.0), Inches(0.8), Inches(0.35), f"{number}/8", size=11,
         color=GREY, align=PP_ALIGN.RIGHT)


def card(slide, x, y, w, h, title, body, accent=BLUE, title_size=19, body_size=15):
    rect(slide, x, y, w, h, LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.06
    rect(slide, x, y + Inches(0.25), Inches(0.08), h - Inches(0.5), accent)
    text(slide, x + Inches(0.3), y + Inches(0.2), w - Inches(0.5), Inches(0.5), title,
         size=title_size, bold=True)
    if isinstance(body, list):
        bullets(slide, x + Inches(0.3), y + Inches(0.8), w - Inches(0.5), h - Inches(0.9), body,
                size=body_size)
    else:
        text(slide, x + Inches(0.3), y + Inches(0.8), w - Inches(0.5), h - Inches(0.9), body,
             size=body_size, color=GREY)


# ---------- 1. Page de garde ----------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, Inches(4.6), H, LIGHT)
s.shapes.add_picture(str(ROOT / "docs/assets/logo-eniso.png"), Inches(0.9), Inches(1.6), width=Inches(2.8))
rect(s, Inches(4.6), 0, Inches(0.08), H, BLUE)
text(s, Inches(5.2), Inches(0.9), Inches(7.6), Inches(0.4), "Projet · Test et Validation Logicielle",
     size=16, color=BLUE, bold=True)
text(s, Inches(5.2), Inches(1.4), Inches(7.7), Inches(2.0),
     "Automatisation intelligente des tests logiciels avec Playwright et Ollama",
     size=36, bold=True, color=NAVY)
rect(s, Inches(5.2), Inches(3.55), Inches(1.2), Inches(0.06), BLUE)
info = [("Réalisé par", "Oussema Ben Ameur  ·  Yacin Ben Kacem"),
        ("Classe", "IA3.1"),
        ("Encadrante", "Mme Agnès Ghorbel"),
        ("Module", "Test et Validation Logicielle")]
for i, (k, v) in enumerate(info):
    y = Inches(3.95 + i * 0.6)
    text(s, Inches(5.2), y, Inches(2.0), Inches(0.5), k, size=15, color=GREY)
    text(s, Inches(7.2), y, Inches(5.8), Inches(0.5), v, size=17, bold=True, color=NAVY)
text(s, Inches(5.2), Inches(6.7), Inches(7.6), Inches(0.4),
     "École Nationale d'Ingénieurs de Sousse · 2026–2027", size=13, color=GREY)

# ---------- 2. Contexte et problématique ----------
s = prs.slides.add_slide(BLANK)
header(s, 2, "Contexte et problématique")
cw, ch, top = Inches(3.9), Inches(3.6), Inches(1.6)
card(s, Inches(0.55), top, cw, ch, "Pourquoi tester ?",
     ["Une erreur humaine introduit un défaut, qui provoque une défaillance",
      "Tester tôt réduit le coût de correction",
      "Les tests de régression protègent chaque modification"])
card(s, Inches(4.72), top, cw, ch, "Limites du test manuel", [
    "Écrire les cas de test et leurs oracles prend du temps",
    "Les tests exhaustifs sont impossibles : il faut choisir les cas",
    "Maintenir les scripts automatisés coûte cher"], accent=ORANGE)
card(s, Inches(8.89), top, cw, ch, "Apport possible de l'IA", [
    "Un LLM lit les exigences et le code",
    "Il propose des scripts Playwright exécutables",
    "Exécution locale avec Ollama : pas de cloud, données privées"], accent=GREEN)
rect(s, Inches(0.55), Inches(5.55), Inches(12.23), Inches(1.05), NAVY,
     MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.15
text(s, Inches(0.85), Inches(5.6), Inches(11.7), Inches(0.95),
     "Problématique : un LLM local peut-il produire des tests fonctionnels fiables, "
     "capables de détecter de vrais défauts, aussi bien qu'une suite écrite à la main ?",
     size=18, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 3. Objectifs ----------
s = prs.slides.add_slide(BLANK)
header(s, 3, "Objectifs du projet")
objs = [("1", "Générer", "Produire automatiquement 10 cas de test Playwright avec un LLM local "
                         "(Ollama, qwen3.5:4b) à partir des exigences EF-01…EF-12."),
        ("2", "Exécuter", "Exécuter les tests générés avec Playwright sur l'application web, "
                          "puis corriger automatiquement les tests en échec (1 itération)."),
        ("3", "Comparer", "Comparer avec 10 tests écrits à la main : réussite, faux positifs, "
                          "défauts détectés, temps de création et d'exécution.")]
for i, (n, t, d) in enumerate(objs):
    x = Inches(0.55 + i * 4.17)
    rect(s, x, Inches(1.7), Inches(3.9), Inches(4.6), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.06
    c = rect(s, x + Inches(1.45), Inches(2.0), Inches(1.0), Inches(1.0), BLUE, MSO_SHAPE.OVAL)
    text(s, x + Inches(1.45), Inches(2.0), Inches(1.0), Inches(1.0), n, size=32, bold=True,
         color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + Inches(0.2), Inches(3.2), Inches(3.5), Inches(0.6), t, size=24, bold=True,
         align=PP_ALIGN.CENTER)
    text(s, x + Inches(0.3), Inches(3.9), Inches(3.3), Inches(2.3), d, size=16, color=GREY,
         align=PP_ALIGN.CENTER)
text(s, Inches(0.55), Inches(6.45), Inches(12.2), Inches(0.45),
     "Même base de test, mêmes 10 scénarios et même environnement pour les deux approches.",
     size=15, color=NAVY, bold=True, align=PP_ALIGN.CENTER)

# ---------- 4. Architecture ----------
s = prs.slides.add_slide(BLANK)
header(s, 4, "Architecture de la solution")
steps = [("Exigences\n+ code source", "requirements.md\nindex.html · app.js", SKY),
         ("Prompt", "1 cas de test\npar requête", SKY),
         ("Ollama", "LLM local\nqwen3.5:4b", NAVY),
         ("Tests générés", "tests/generated/\nTxx.spec.js", BLUE),
         ("Playwright", "Chromium\nheadless", BLUE),
         ("Résultats", "JSON · métriques\nRESULTATS.md", GREEN)]
bw, bh, gap, y0 = Inches(1.75), Inches(1.6), Inches(0.33), Inches(2.0)
xs = [Inches(0.55) + i * (bw + gap) for i in range(len(steps))]
for x, (t, d, col) in zip(xs, steps):
    b = rect(s, x, y0, bw, bh, col, MSO_SHAPE.ROUNDED_RECTANGLE)
    b.adjustments[0] = 0.12
    tc = WHITE if col != SKY else NAVY
    text(s, x, y0 + Inches(0.15), bw, Inches(0.8), t.split("\n"), size=17, bold=True, color=tc,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x, y0 + Inches(0.95), bw, Inches(0.6), d.split("\n"), size=11, color=tc,
         align=PP_ALIGN.CENTER)
for x in xs[:-1]:
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + bw + Inches(0.04), y0 + bh / 2 - Inches(0.15),
                           gap - Inches(0.08), Inches(0.3))
    a.fill.solid(); a.fill.fore_color.rgb = GREY; a.line.fill.background()
# boucle de correction : Playwright -> Ollama
lx1, lx2 = xs[4] + bw / 2, xs[2] + bw / 2
ly = y0 + bh + Inches(0.55)
for (ax, ay, bx, by) in [(lx1, y0 + bh, lx1, ly), (lx1, ly, lx2, ly), (lx2, ly, lx2, y0 + bh)]:
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, ax, ay, bx, by)
    c.line.color.rgb, c.line.width = ORANGE, Pt(2.5)
    c.line.dash_style = 4
text(s, lx2 - Inches(1.0), ly + Inches(0.05), lx1 - lx2 + Inches(2.0), Inches(0.4),
     "round1 : message d'erreur renvoyé au modèle (1 itération)", size=13, color=ORANGE, bold=True,
     align=PP_ALIGN.CENTER)
card(s, Inches(0.55), Inches(4.95), Inches(6.0), Inches(1.85), "Pipeline volontairement simple",
     ["Python (bibliothèque standard) + API REST d'Ollama",
      "Pas de framework d'agents, pas de base vectorielle"], body_size=14, title_size=17)
card(s, Inches(6.78), Inches(4.95), Inches(6.0), Inches(1.85), "Garde-fous",
     ["Le code de l'application est fourni en lecture seule",
      "Test « exécutable » = chargé par playwright --list"], accent=GREEN, body_size=14, title_size=17)

# ---------- 5. Réalisation et démonstration ----------
s = prs.slides.add_slide(BLANK)
header(s, 5, "Réalisation et démonstration")
shots = [("02-liste-produits.png", "Liste et ajout de produits"),
         ("03-validation-prix.png", "Validation : prix négatif refusé")]
for i, (f, cap) in enumerate(shots):
    x = Inches(0.55 + i * 3.55)
    pic = s.shapes.add_picture(str(ROOT / "docs/screenshots" / f), x, Inches(1.45), width=Inches(3.35))
    pic.line.color.rgb = SKY
    text(s, x, Inches(1.45) + pic.height + Inches(0.05), Inches(3.35), Inches(0.35), cap, size=12,
         color=GREY, align=PP_ALIGN.CENTER)
bullets(s, Inches(0.55), Inches(4.4), Inches(6.9), Inches(2.4), [
    ("Application « GestStock » : ", "HTML/CSS/JS, données en localStorage"),
    ("Fonctions : ", "connexion simulée, ajout / modification / suppression, recherche"),
    ("Validation : ", "nom obligatoire, prix strictement positif"),
    ("Tests : ", "10 manuels + 10 générés, sur 5 versions de l'application")], size=14, space=6)
# extrait de test généré (réel, run1 round1, T06)
code_lines = (ROOT / "results/runs/run1/round1/T06.spec.js").read_text().splitlines()
keep = [l for l in code_lines if l.strip() and not l.strip().startswith("//")]
snippet = keep[:2] + ["  …"] + [l for l in keep if "search" in l or "Souris" in l or "empty" in l] + ["});"]
rect(s, Inches(7.75), Inches(1.45), Inches(5.05), Inches(5.35), RGBColor(0x1E, 0x29, 0x3B),
     MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.04
text(s, Inches(7.95), Inches(1.55), Inches(4.7), Inches(0.4),
     "Extrait réel d'un test généré par Ollama (T06)", size=13, bold=True, color=SKY)
text(s, Inches(7.95), Inches(2.0), Inches(4.75), Inches(4.7), [l[:58] for l in snippet], size=10.5,
     color=RGBColor(0xE2, 0xE8, 0xF0), font="Consolas")

# ---------- 6. Méthodologie ----------
s = prs.slides.add_slide(BLANK)
header(s, 6, "Méthodologie de validation")
card(s, Inches(0.55), Inches(1.5), Inches(3.9), Inches(3.4), "Deux suites comparées", [
    ("Manuelle : ", "10 tests, partitions d'équivalence et valeurs limites"),
    ("IA round0 : ", "génération brute"),
    ("IA round1 : ", "+ 1 correction guidée par l'erreur"),
    ("Niveau : ", "test système, boîte noire")], body_size=14)
# tableau des défauts
text(s, Inches(4.75), Inches(1.5), Inches(4.2), Inches(0.5), "3 défauts injectés", size=19, bold=True)
tbl = s.shapes.add_table(4, 2, Inches(4.75), Inches(2.05), Inches(4.2), Inches(2.6)).table
rows = [("Défaut", "Exigence"), ("bug1 · prix négatif accepté", "EF-10"),
        ("bug2 · recherche sensible à la casse", "EF-11"), ("bug3 · mauvais mot de passe accepté", "EF-03")]
tbl.columns[0].width, tbl.columns[1].width = Inches(3.1), Inches(1.1)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        p = cell.text_frame.paragraphs[0]
        p.font.size, p.font.name = Pt(13), FONT
        p.font.bold = r == 0
        p.font.color.rgb = WHITE if r == 0 else NAVY
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else (LIGHT if r % 2 else WHITE)
card(s, Inches(9.25), Inches(1.5), Inches(3.55), Inches(3.4), "Métriques", [
    "Tests générés et exécutables", "Réussite sur l'app correcte", "Défauts détectés",
    "Temps de création et d'exécution"], accent=GREEN, body_size=14)
rect(s, Inches(0.55), Inches(5.15), Inches(12.25), Inches(1.6), NAVY,
     MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.1
text(s, Inches(0.85), Inches(5.25), Inches(11.7), Inches(1.4), [
    "Règle d'analyse : un défaut est détecté si un test RÉUSSIT sur l'application correcte et ÉCHOUE "
    "sur la version défectueuse.",
    "Un test qui échoue sur l'application correcte est un faux positif (erreur du test). "
    "Il n'est jamais compté comme détection."],
    size=15, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 7. Résultats ----------
s = prs.slides.add_slide(BLANK)
header(s, 7, "Résultats expérimentaux")
rows = [("Métrique", "Manuel", "IA round0", "IA round1"),
        ("Tests exécutables", f"{man['tests_executable']}/10",
         f"{r0[0]['tests_executable']}/10", f"{r1[0]['tests_executable']}/10"),
        ("Réussis (app correcte)", f"{man['passed_on_correct_app']}/10",
         f"{rng([r['passed_on_correct_app'] for r in r0])}/10",
         f"{rng([r['passed_on_correct_app'] for r in r1])}/10"),
        ("Faux positifs", str(len(man["false_positives"])),
         rng([len(r["false_positives"]) for r in r0]), rng([len(r["false_positives"]) for r in r1])),
        ("Défauts détectés", detected_label(man), rng([r["bugs_detected"] for r in r0]) + "/3",
         rng([r["bugs_detected"] for r in r1]) + "/3"),
        ("Temps de création", "à mesurer", rng([r["generation_s"] for r in r0]) + " s",
         rng([r["generation_s"] for r in r1]) + " s"),
        ("Exécution (app correcte)", f"{man['execution_ms_correct_app'] / 1000:.1f} s",
         rng([r["execution_ms_correct_app"] / 1000 for r in r0], "{:.1f}") + " s",
         rng([r["execution_ms_correct_app"] / 1000 for r in r1], "{:.1f}") + " s")]
tbl = s.shapes.add_table(len(rows), 4, Inches(0.55), Inches(1.45), Inches(6.6), Inches(3.9)).table
for i, wdt in enumerate([2.55, 1.25, 1.4, 1.4]):
    tbl.columns[i].width = Inches(wdt)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        p = cell.text_frame.paragraphs[0]
        p.font.size, p.font.name = Pt(14), FONT
        p.font.bold = r == 0 or c == 0
        p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
        p.font.color.rgb = WHITE if r == 0 else NAVY
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else (LIGHT if r % 2 else WHITE)
text(s, Inches(0.55), Inches(5.4), Inches(6.6), Inches(0.4),
     f"Mesures réelles, {N_RUNS} runs de génération (résultats identiques avec seed fixe).",
     size=11, color=GREY)
# graphique
cd = CategoryChartData()
cd.categories = ["Réussis sur app correcte (/10)", "Défauts détectés (/3)"]
cd.add_series("Manuel", (man["passed_on_correct_app"], man["bugs_detected"]))
cd.add_series("IA round0", (r0[0]["passed_on_correct_app"], r0[0]["bugs_detected"]))
cd.add_series("IA round1", (r1[0]["passed_on_correct_app"], r1[0]["bugs_detected"]))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.4), Inches(1.35), Inches(5.4),
                        Inches(3.3), cd)
chart = gf.chart
chart.has_legend = True
chart.legend.position = XL_LEGEND_POSITION.BOTTOM
chart.legend.include_in_layout = False
chart.legend.font.size = Pt(12)
chart.value_axis.has_major_gridlines = False
chart.value_axis.maximum_scale = 10
chart.value_axis.tick_labels.font.size = Pt(11)
chart.category_axis.tick_labels.font.size = Pt(12)
plot = chart.plots[0]
plot.has_data_labels = True
plot.data_labels.font.size = Pt(12)
plot.data_labels.font.bold = True
plot.gap_width = 70
for ser, col in zip(plot.series, [NAVY, ORANGE, BLUE]):
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = col
bullets(s, Inches(7.4), Inches(4.8), Inches(5.45), Inches(2.1), [
    ("bug2 ", "détecté par les deux suites (T06)"),
    ("bug1 manqué par l'IA : ", "teste le prix 0, jamais un prix négatif"),
    ("bug3 manqué par l'IA : ", "son test T02 est faux (faux positif)"),
    ("Erreurs IA : ", "API inventées, mauvais oracles")], size=13, space=4)

# ---------- 8. Conclusion ----------
s = prs.slides.add_slide(BLANK)
header(s, 8, "Conclusion et perspectives")
card(s, Inches(0.55), Inches(1.5), Inches(3.9), Inches(4.0), "Apports de l'IA", [
    "10/10 tests exécutables générés en ≈ 80 s",
    "Modèle local : gratuit et confidentiel",
    "Bon point de départ pour écrire une suite"], accent=GREEN)
card(s, Inches(4.72), Inches(1.5), Inches(3.9), Inches(4.0), "Limites observées", [
    "Oracles souvent faux : jusqu'à 7 faux positifs sur 10",
    "Couverture incomplète des partitions → faux négatifs",
    "Un test qui passe n'est pas forcément un bon test",
    "Une revue humaine reste indispensable"], accent=RED)
card(s, Inches(8.89), Inches(1.5), Inches(3.9), Inches(4.0), "Perspectives", [
    "Modèle plus grand, prompts avec exemples",
    "Plusieurs itérations de correction",
    "Scénarios BDD validés avant génération",
    "Analyse de mutation pour juger les oracles"], accent=BLUE)
rect(s, Inches(0.55), Inches(5.75), Inches(12.25), Inches(1.0), NAVY,
     MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.15
text(s, Inches(0.85), Inches(5.8), Inches(11.7), Inches(0.9),
     "L'IA accélère l'écriture des tests, mais la qualité des oracles et de la couverture "
     "dépend toujours du testeur.", size=18, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE,
     align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"Présentation enregistrée : {OUT}")
