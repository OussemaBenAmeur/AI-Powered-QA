"""Summarize recorded QA executions without confusing replays with new generations."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-report', action='store_true', help='actualiser docs/RAPPORT.md')
    args = parser.parse_args()
    rows = [(path.parent, json.loads(path.read_text()))
            for path in sorted((ROOT / 'results/qa').glob('*/run.json'))]
    complete = [(path, row) for path, row in rows if row['status'] == 'complete']
    if not complete:
        parser.error('Aucune expérience QA complète.')
    lines = ['# Historique des exécutions QA', '',
             'Chaque ligne est une exécution mesurée. Une relecture ne constitue pas une génération indépendante.',
             'Les paramètres, prompts, versions et corrections ont évolué pendant le développement ; '
             'cet historique n’est pas une comparaison statistique entre modèles.', '',
             '| Exécution UTC | Mode | Modèle | Seed | Tests avant/après | Défauts avant/après | Gain |',
             '|---|---|---|---:|---:|---:|---:|']
    for directory, row in complete:
        mode = 'Relecture' if row['replay_of'] else 'Génération'
        lines.append(f"| [{directory.name}]({directory.name}/REPORT.md) | {mode} | {row['model']} | "
                     f"{row['seed']} | {row['baseline']['tests']} → {row['enhanced']['tests']} | "
                     f"{row['baseline']['killed']} → {row['enhanced']['killed']} / {row['valid_mutations']} | "
                     f"+{row['additional_kills']} |")
    errors = [(path, row) for path, row in rows if row['status'] != 'complete']
    if errors:
        lines += ['', '## Exécutions sans résultat scientifique complet', '',
                  'Les erreurs de génération ou de mise au point sont conservées. Elles ne sont pas comptées comme des expériences réussies.', '']
        for directory, row in errors:
            reason = row.get('error', 'En cours').replace('\n', ' ')[:240]
            lines.append(f"- `{directory.name}` : {row['status']} — {reason}")
    summary = ROOT / 'results/qa/SUMMARY.md'
    summary.write_text('\n'.join(lines) + '\n')
    print(summary)
    if not args.write_report:
        return
    directory, row = complete[-1]
    before, after, cov = row['baseline'], row['enhanced'], row['coverage']
    generation = row['generation_usage']
    added = [f"{m['id']} — {m['name']} ({', '.join(m['ai_killers'])})" for m in row['mutations']
             if m['valid'] and m['enhanced_killed'] and not m['baseline_killed']]
    text = f'''# Rapport — Assistant QA pour l’enrichissement de tests

**ENISo · IA3.1 · Test et Validation Logicielle**
Oussema Ben Ameur · Yacin Ben Kacem — Encadrante : Agnès Ghorbel

## 1. Problème et objectif

Une suite de régression peut réussir tout en omettant des comportements importants. Le projet aide
un ingénieur QA à identifier ces lacunes, produire des propositions de tests et mesurer leur valeur.
La comparaison porte sur **la même suite avant et après assistance**, sans classement entre un humain
et un modèle. GestStock reste une application support volontairement petite.

## 2. Méthode

L’assistant exécute les dix tests existants et recueille les blocs V8 observés dans Chromium. Il fournit
au modèle la base de test (`requirements.md`, `qa/contract.md`), le code de référence, la suite existante
et les blocs non exécutés. Le modèle propose des scénarios, des exigences couvertes et des oracles,
puis produit les tests correspondants.

Un candidat doit réussir trois exécutions indépendantes sur la référence. Une seule correction du test
à partir de l’erreur et de l’état réel de la page est autorisée. Les tests rejetés sont archivés ; les tests
initiaux ne sont jamais supprimés. Les candidats retenus restent soumis à une revue humaine des oracles.

## 3. Évaluation de l’apport

Les tests sont figés avant de construire les versions défectueuses. Le modèle ne reçoit ni le catalogue
de mutations, ni les tests témoins, ni les résultats de cette évaluation pendant la génération.

Les 13 défauts synthétiques couvrent authentification, espaces, validation, recherche, persistance,
annulation et suppression. Chaque défaut entre dans le dénominateur uniquement si son témoin passe
sur la référence et échoue sur la version modifiée. Un détecteur doit lui aussi réussir sur la référence.

## 4. Dernière exécution complète

Source : [`{directory.name}`](../results/qa/{directory.name}/REPORT.md).
Modèle `{row['model']}`, seed {row['seed']}, date UTC {row['created_at']}.
Mode : {'relecture de tests archivés' if row['replay_of'] else 'nouvelle génération'}.

| Indicateur | Avant | Après |
|---|---:|---:|
| Tests valides sur la référence | {before['tests']} | {after['tests']} |
| Défauts détectés / {row['valid_mutations']} | {before['killed']} | {after['killed']} |
| Score de mutation | {before['score']} % | {after['score']} % |
| Couverture des blocs V8 | {cov['before']['percent']} % | {cov['after']['percent']} % |

**Apport mesuré : +{row['additional_kills']} défaut(s) détecté(s).**

Défauts supplémentaires : {' ; '.join(added) if added else 'aucun sur cette exécution'}.

La génération archivée de ces tests a utilisé {generation['calls']} appels et {generation['seconds']} s LLM.
Les compteurs rapportés sont {generation['input_tokens']} tokens d’entrée et {generation['output_tokens']}
tokens de sortie. {'Certains appels interrompus n’ont pas communiqué leurs tokens : ces compteurs sont partiels.' if generation.get('unreported_token_calls') else ''}
Les coûts de relecture et de génération sont distingués. Les traces complètes incluent les empreintes,
requêtes, réponses, candidats rejetés, rapports Playwright et témoins des mutations.

## 5. Limites et lien avec le cours

Le benchmark est synthétique et spécifique à l’application ; il ne permet pas une conclusion générale
sur les modèles ou les humains. Masquer les défauts au LLM évite un ajustement direct aux résultats,
mais ne rend pas ce catalogue universel. La couverture V8 utilise un dénominateur commun avant/après ;
elle reste un indicateur secondaire qui ne prouve pas la justesse des assertions. Trois réussites ne
prouvent pas l’absence de flakiness. Les résultats peuvent ne montrer aucun gain.

Le projet applique les notions du cours : **oracle**, partitions d’équivalence, valeurs limites,
faux positifs/négatifs et régression. Les références de pages se trouvent dans les notes du diaporama.
L’[historique complet](../results/qa/SUMMARY.md) conserve les résultats nuls, relectures et erreurs de
développement ; il ne faut pas en déduire une moyenne de générations indépendantes.

L’ancien rapport comparant une suite dite manuelle à dix tests générés est conservé dans
[`archives/RAPPORT_COMPARAISON.md`](archives/RAPPORT_COMPARAISON.md). Ses mesures ne sont pas celles
de ce nouveau workflow.
'''
    # Use paragraph breaks rather than trailing-space Markdown hard breaks.
    text = '\n'.join(line.rstrip() for line in text.splitlines()) + '\n'
    (ROOT / 'docs/RAPPORT.md').write_text(text)
    print(ROOT / 'docs/RAPPORT.md')


if __name__ == '__main__':
    main()
