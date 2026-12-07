#!/usr/bin/env python3
"""Construit la présentation (5 diapositives, en français) à partir des résultats mesurés.

Usage : .venv/bin/python presentation/build_presentation.py [--pdf]
Lit une expérience QA complète dans results/qa/ : aucun chiffre inventé.
"""
import argparse
from datetime import datetime
import json
import subprocess
import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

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

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--run", default="latest", help="dossier QA mesuré ou latest")
parser.add_argument("--pdf", action="store_true", help="exporter aussi le PDF avec LibreOffice")
args = parser.parse_args()

# ---------- Données mesurées : workflow QA actuel ----------
if args.run == 'latest':
    runs = sorted(path for path in (ROOT / 'results/qa').glob('*/run.json')
                  if json.loads(path.read_text()).get('status') == 'complete')
    if not runs:
        parser.error('Terminer une expérience QA avant de construire la présentation.')
    run_dir = runs[-1].parent
else:
    run_dir = Path(args.run).resolve()
    if run_dir.is_file():
        run_dir = run_dir.parent
report = json.loads((run_dir / 'run.json').read_text())
if report.get('status') != 'complete':
    parser.error('Une expérience QA complète est requise.')
before, after, cov = report['baseline'], report['enhanced'], report['coverage']
accepted = [case for case in report['candidates'] if case['accepted']]
usage = report['generation_usage']
measured_on = datetime.fromisoformat(report['created_at']).strftime('%d/%m/%Y')
revealing = [{'defect': row['name'], 'tests': row['ai_killers']} for row in report['mutations']
             if row['valid'] and row['enhanced_killed'] and not row['baseline_killed']]


def percent(value):
    return f'{value:.1f} %'.replace('.', ',')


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
s.shapes.add_picture(str(ROOT / 'docs/assets/logo-eniso.png'), Inches(0.9), Inches(1.6), width=Inches(2.8))
rect(s, Inches(4.6), 0, Inches(0.08), H, BLUE)
text(s, Inches(5.2), Inches(0.9), Inches(7.6), Inches(0.4),
     'Projet · Test et Validation Logicielle', size=16, color=BLUE, bold=True)
text(s, Inches(5.2), Inches(1.55), Inches(7.7), Inches(1.6),
     ['Assistant QA', 'pour GestStock'], size=42, bold=True)
text(s, Inches(5.2), Inches(3.1), Inches(7.6), Inches(0.5),
     'Enrichissement de tests par IA locale', size=22, color=BLUE)
rect(s, Inches(5.2), Inches(3.85), Inches(1.2), Inches(0.05), BLUE)
for i, (label, value) in enumerate([
        ('Étudiants', 'Oussema Ben Ameur · Yacin Ben Kacem'),
        ('Classe', 'IA3.1'), ('Encadrante', 'Mme Agnès Ghorbel')]):
    y = Inches(4.2 + i * 0.65)
    text(s, Inches(5.2), y, Inches(1.8), Inches(0.45), label, size=16, color=GREY)
    text(s, Inches(7.0), y, Inches(5.8), Inches(0.45), value, size=17, bold=True)
text(s, Inches(5.2), Inches(6.7), Inches(7.6), Inches(0.4),
     "École Nationale d'Ingénieurs de Sousse · 2026–2027", size=13, color=GREY)

# ---------- 2. Objectif ----------
s = prs.slides.add_slide(BLANK)
header(s, 2, 'Renforcer une suite de régression')
text(s, Inches(0.65), Inches(1.55), Inches(12), Inches(0.6),
     'Proposer des tests manquants et mesurer les défauts révélés en plus.', size=23)
for x, value, label, color in [
    (0.65, str(before['tests']), 'tests existants conservés', NAVY),
    (4.85, str(len(accepted)), 'tests IA retenus', BLUE),
    (9.05, str(report['valid_mutations']), "défauts d'évaluation", ORANGE),
]:
    rect(s, Inches(x), Inches(2.65), Inches(3.6), Inches(2.25), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(x), Inches(2.85), Inches(3.6), Inches(1), value, size=56, bold=True,
         color=color, align=PP_ALIGN.CENTER)
    text(s, Inches(x + 0.1), Inches(4.05), Inches(3.4), Inches(0.6), label, size=20,
         align=PP_ALIGN.CENTER)
text(s, Inches(0.65), Inches(5.45), Inches(12), Inches(0.55),
     'Suite existante → assistance IA → suite augmentée', size=24, bold=True, align=PP_ALIGN.CENTER)
text(s, Inches(0.65), Inches(6.15), Inches(12), Inches(0.45),
     'Comparer avant / après : détection des défauts, couverture et coût.', size=19,
     color=GREY, align=PP_ALIGN.CENTER)

# ---------- 3. Méthode ----------
s = prs.slides.add_slide(BLANK)
header(s, 3, 'Une chaîne de validation')
steps = [('Suite initiale', f"{before['tests']} tests", SKY),
         ('Audit V8', 'blocs non exécutés', NAVY),
         ('Propositions IA', report['model'], BLUE),
         ('Validation', '3 réussites par test', BLUE),
         ('Suite augmentée', 'tests initiaux + ajouts', GREEN)]
bw, bh, gap, y0 = Inches(2.17), Inches(1.45), Inches(0.35), Inches(2)
xs = [Inches(0.55) + i * (bw + gap) for i in range(len(steps))]
for x, (title, detail, color) in zip(xs, steps):
    rect(s, x, y0, bw, bh, color, MSO_SHAPE.ROUNDED_RECTANGLE)
    tc = NAVY if color == SKY else WHITE
    text(s, x, y0 + Inches(0.2), bw, Inches(0.55), title, size=21, bold=True,
         color=tc, align=PP_ALIGN.CENTER)
    text(s, x, y0 + Inches(0.9), bw, Inches(0.35), detail, size=13, color=tc,
         align=PP_ALIGN.CENTER)
for x in xs[:-1]:
    rect(s, x + bw + Inches(0.05), y0 + Inches(0.58), gap - Inches(0.1), Inches(0.28),
         GREY, MSO_SHAPE.RIGHT_ARROW)
right, left, loop_y = xs[3] + bw // 2, xs[2] + bw // 2, Inches(4.05)
for points in [(right, y0 + bh, right, loop_y), (right, loop_y, left, loop_y),
               (left, loop_y, left, y0 + bh)]:
    line = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *map(int, points))
    line.line.color.rgb, line.line.width = ORANGE, Pt(2.5)
text(s, Inches(1), Inches(4.25), Inches(11.3), Inches(0.5),
     'Échec → une correction ; nouvel échec → rejet.', size=22, bold=True,
     color=ORANGE, align=PP_ALIGN.CENTER)
rect(s, Inches(0.65), Inches(5.25), Inches(12), Inches(1.15), NAVY, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, Inches(0.95), Inches(5.47), Inches(11.4), Inches(0.8),
     ['Tests figés avant l’évaluation des défauts.', 'Aucun défaut d’évaluation transmis au modèle.'],
     size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# ---------- 4. Résultats mesurés ----------
s = prs.slides.add_slide(BLANK)
header(s, 4, 'Résultats avant / après assistance')
rows = [('', 'Suite existante', 'Suite augmentée'),
        ('Tests valides sur la référence', str(before['tests']), str(after['tests'])),
        ('Défauts détectés', f"{before['killed']}/{report['valid_mutations']}",
         f"{after['killed']}/{report['valid_mutations']}"),
        ('Score de mutation', percent(before['score']), percent(after['score'])),
        ('Couverture des blocs V8', percent(cov['before']['percent']), percent(cov['after']['percent']))]
table = s.shapes.add_table(len(rows), 3, Inches(0.65), Inches(1.5), Inches(12), Inches(3.25)).table
for column, width in zip(table.columns, (4.8, 3.6, 3.6)):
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
text(s, Inches(0.65), Inches(4.95), Inches(12), Inches(0.35),
     f"{report['model']} · seed {report['seed']} · {len(accepted)}/{len(report['candidates'])} candidats retenus · "
     f"mesures du {measured_on} (UTC)", size=13, color=GREY)
rect(s, Inches(0.65), Inches(5.65), Inches(12), Inches(1), NAVY, MSO_SHAPE.ROUNDED_RECTANGLE)
gain = report['additional_kills']
headline = ('Un défaut supplémentaire détecté.' if gain == 1 else
            f'{gain} défauts supplémentaires détectés.' if gain else
            'Aucun défaut supplémentaire détecté sur cette exécution.')
text(s, Inches(0.95), Inches(5.85), Inches(11.4), Inches(0.55), headline,
     size=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# ---------- 5. Conclusion ----------
s = prs.slides.add_slide(BLANK)
header(s, 5, 'Apport et limites')
text(s, Inches(0.65), Inches(1.65), Inches(12), Inches(0.9),
     "L'IA propose ; la validation mesure l'apport.", size=31, bold=True)
rect(s, Inches(6.55), Inches(3.1), Inches(0.03), Inches(2.3), SKY)
text(s, Inches(0.65), Inches(3.1), Inches(5.6), Inches(0.6),
     'Contrôles effectués', size=22, bold=True)
bullets(s, Inches(0.65), Inches(3.95), Inches(5.6), Inches(1.9), [
    '3 réussites par test retenu', 'Évaluation après gel des tests'], size=22, space=18)
text(s, Inches(7), Inches(3.1), Inches(5.6), Inches(0.6),
     'Limites', size=22, bold=True)
bullets(s, Inches(7), Inches(3.95), Inches(5.6), Inches(1.9), [
    'Oracles à relire par un humain', 'Petite application, défauts synthétiques'], size=21, space=18)
text(s, Inches(0.65), Inches(6.3), Inches(12), Inches(0.45),
     "À étudier : d'autres modèles, paramètres et applications.", size=17, color=GREY)

notes = [
    "L'assistant QA enrichit une suite existante ; il n'oppose pas humains et IA. GestStock est "
    "l'application support HTML/CSS/JS. Le livrable est un pipeline reproductible, avec traces, "
    "tests supplémentaires validés et bilan avant/après.",
    "Les dix tests existants sont conservés. Le modèle lit les exigences, le contrat complémentaire, "
    "le code de référence, la suite existante et les blocs V8 non exécutés. Il propose des lacunes "
    "avec des étapes et un résultat attendu. La suite initiale a été rédigée avec assistance au "
    "codage ; elle n'est pas un échantillon contrôlé de travail humain. Le budget de candidats et le "
    "seed sont enregistrés. Cette expérience n'établit aucune supériorité universelle d'un modèle.",
    "Les candidats sont générés puis exécutés trois fois dans des contextes vierges. Une seule "
    "correction à partir de l'erreur est autorisée. Les tests rejetés ne participent pas à la suite "
    "augmentée. Les oracles sont issus des exigences ; les filtres et trois réussites ne prouvent "
    "pas leur justesse. Les entrées et tests acceptés sont empreintés dans freeze.json avant de "
    "construire les mutations. Le catalogue, les tests témoins et les résultats des défauts ne sont "
    "jamais inclus dans les requêtes au modèle.",
    f"Source exacte : {run_dir.relative_to(ROOT) / 'run.json'}. Chaque mutation est admise au "
    "dénominateur si son test témoin indépendant réussit sur la référence et échoue sur la version "
    "modifiée. Un test IA défaillant sur la référence n'est jamais utilisé comme détecteur. "
    f"Coût de génération archivé : {usage['calls']} appels, {usage['seconds']} s LLM, "
    f"{usage['input_tokens']} tokens d'entrée et {usage['output_tokens']} de sortie. "
    "Une relecture refait les exécutions sans réinterroger le modèle. Les blocs V8 utilisent le "
    "même dénominateur avant/après ; la couverture ne prouve pas la qualité des assertions. "
    f"Cas révélateurs : {json.dumps(revealing, ensure_ascii=False)}.",
    "Limites : un modèle local, une petite application et des mutations synthétiques préparées par "
    "les auteurs. Masquer les défauts au modèle n'en fait pas un benchmark universel. Les tests "
    "retenus restent à relire par un humain ; trois réussites n'excluent pas la flakiness. Les "
    "résultats d'une exécution ne se généralisent pas aux autres modèles ou applications. Cours : "
    "Chapitre1 sw.pdf, faux positifs/négatifs p. 41, présence de défauts p. 46–47, partitions "
    "d'équivalence p. 171–173, valeurs limites p. 188–190 ; chap2.pdf, régression p. 43."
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
