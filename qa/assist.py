#!/usr/bin/env python3
"""Audit an existing test suite, propose additions, validate them and measure added QA value.

python3 -m qa.assist --candidates 4 --model qwen3.5:4b
python3 -m qa.assist --replay latest
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import time

from qa.llm import Client, ModelOutputError
from qa.runner import ROOT, coverage, coverage_comparison, free_port, input_hashes, passed, prepare_suite, run_suite

RESULTS = ROOT / 'results/qa'
BASELINE = ROOT / 'tests/manual/app.spec.js'
REPETITIONS = 3


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False))


def stage(number, title, guided=False):
    if guided and sys.stdin.isatty():
        input('\n  Entrée pour continuer…')
    print(f'\n{"═" * 70}\n  {number}. {title}\n{"═" * 70}', flush=True)


def code_from(answer):
    blocks = re.findall(r'```(?:javascript|js)?\s*\n(.*?)```', answer, re.S)
    return (max(blocks, key=len) if blocks else answer).strip() + '\n'


def check_candidate(code):
    """Reject bypasses of the UI and empty/disabled oracles; this is not an oracle proof."""
    for pattern in (r'\.evaluate\s*\(', r'addInitScript', r'\.route\s*\(', r'setContent\s*\(',
                    r'\blocalStorage[ \t]*(?:\.[ \t]*[A-Za-z_$]|\[)',
                    r'\bsessionStorage[ \t]*(?:\.[ \t]*[A-Za-z_$]|\[)',
                    r'test\.(?:skip|fixme|fail)\s*\('):
        if re.search(pattern, code):
            return f'Le test doit vérifier l’interface sans contourner son comportement : {pattern}'
    imports = re.findall(r'require\(\s*[\'"]([^\'"]+)[\'"]\s*\)', code)
    if imports != ['@playwright/test']:
        return 'Un seul import CommonJS est autorisé : require("@playwright/test").'
    if not re.search(r'\bexpect\s*\(', code):
        return 'Le test doit contenir un oracle observable via expect.'
    return None


def context(blocks):
    gaps = [block for block in blocks.values() if not block['covered']]
    return '\n\n'.join([
        '## Exigences\n' + (ROOT / 'requirements.md').read_text(),
        '## Critères complémentaires\n' + (ROOT / 'qa/contract.md').read_text(),
        '## HTML de référence (lecture seule)\n' + (ROOT / 'app/index.html').read_text(),
        '## JavaScript de référence (lecture seule)\n' + (ROOT / 'app/app.js').read_text(),
        '## Suite de régression existante, à conserver intégralement\n' + BASELINE.read_text(),
        '## Blocs V8 non exécutés par la suite existante\n' + json.dumps(gaps, ensure_ascii=False),
    ])


def normalize_requirements(values):
    # Preserve the original labels, but extract explicit IDs without inventing mappings.
    refs = list(dict.fromkeys(ref for value in values for ref in re.findall(r'\bEF-\d{2}\b', value)))
    if not refs or any(not re.fullmatch(r'EF-(?:0[1-9]|1[0-3])', ref) for ref in refs):
        raise ValueError('Référence à une exigence inconnue ou absente')
    return refs


def plan_tests(client, material, limit):
    prompt = material + f'''

## Mission QA
Trouve {limit} scénarios supplémentaires à forte valeur, absents de la suite existante.
Priorise les comportements exigés mais non vérifiés et les blocs non exécutés.
Une couverture élevée ne suffit pas : propose des résultats attendus précis et observables.
Ne répète pas les cas déjà testés. Tu peux combiner des variantes d'un même comportement.
Réponds en JSON : {{"candidates":[{{"title":"...", "requirements":["EF-..."],
"gap":"Ce que les tests existants ne vérifient pas", "steps":["..."],
"expected":"Résultat attendu exact selon les exigences"}}]}}.
Il faut exactement {limit} candidats. Chaque scénario doit être réalisable via le HTML fourni.
Les références doivent être des identifiants individuels de EF-01 à EF-13, pas des noms de sections.
'''
    for attempt in range(2):
        try:
            answer = client.chat(prompt, json_mode=True)
            cleaned = re.sub(r'^\s*```(?:json)?\s*\n|\n```\s*$', '', answer.strip())
            data = json.loads(cleaned)
            cases = data['candidates']
            if not isinstance(cases, list) or len(cases) != limit:
                raise ValueError(f'{limit} candidats requis')
            for index, case in enumerate(cases, 1):
                if not isinstance(case, dict):
                    raise ValueError('Chaque candidat doit être un objet')
                for key in ('title', 'gap', 'expected'):
                    if not isinstance(case.get(key), str) or not case[key].strip():
                        raise ValueError(f'Champ absent : {key}')
                for key in ('requirements', 'steps'):
                    if (not isinstance(case.get(key), list) or not case[key]
                            or not all(isinstance(item, str) and item.strip() for item in case[key])):
                        raise ValueError(f'Liste absente : {key}')
                case['raw_requirements'] = case['requirements']
                case['requirements'] = normalize_requirements(case['requirements'])
                case['id'] = f'QA{index:02d}'
            return cases
        except (ValueError, KeyError, TypeError, ModelOutputError) as exc:
            if attempt:
                raise RuntimeError(f'Plan QA invalide après correction : {exc}') from exc
            prompt += f'\nTa réponse était invalide : {exc}. Recommence avec le JSON demandé.'


def generate_candidate(client, material, case, archive, work, port, visible):
    tid = case['id']
    prompt = material + '\n\n## Scénario QA à ajouter\n' + json.dumps(case, ensure_ascii=False) + f'''

Écris un seul fichier JavaScript CommonJS. Un seul test, nommé « {tid} - {case['title']} ».
Commence par const {{ test, expect }} = require('@playwright/test');
Utilise page.goto('/') et une connexion si nécessaire. Chaque test a un navigateur vierge.
Utilise page.locator et await expect(Locator), jamais page.$ ni ElementHandle.
Ne crée pas de contexte navigateur et ne modifie ni le stockage, ni le DOM, ni l'application.
Tout doit passer par les champs et boutons HTML. Pas de page.evaluate, de mocks ou d'imports supplémentaires.
Vérifie le résultat attendu, pas seulement la présence d'un élément.
Rappels tirés du HTML/JS et de Playwright :
- Un rechargement conserve la session. Cliquer #logout-btn avant de tester une autre connexion.
- #message reste présent même vide : vérifier toHaveText(''), pas toBeHidden().
- Annuler est #cancel-btn dans le formulaire, pas dans une ligne du tableau.
- Après une recherche, seuls les produits correspondants sont affichés.
- toHaveValue attend une chaîne ; pour plusieurs lignes, filtrer la ligne avant de vérifier son prix.
Réponds uniquement avec un bloc de code ```javascript. Inspire-toi des sélecteurs et API de la suite existante.
'''
    history = ''
    record = {**case, 'accepted': False, 'review': 'human review required', 'attempts': []}
    for attempt in range(2):
        print(f"  {tid} · {case['title']} · essai {attempt + 1}", flush=True)
        try:
            answer = client.chat(prompt + history)
        except ModelOutputError as exc:
            record['attempts'].append({'attempt': attempt, 'accepted': False, 'reason': str(exc),
                                       'duration_ms': 0})
            history = f'\nTa réponse a été interrompue : {exc}. Écris un test court, sans répétitions.'
            print(f'  ✗ {tid} : réponse du modèle interrompue.', flush=True)
            continue
        code = code_from(answer)
        path = archive / f'{tid}.attempt{attempt}.js'
        path.write_text(code)
        reason = check_candidate(code)
        outcome = None
        if not reason:
            suite = work / f'{tid}-attempt{attempt}'
            try:
                prepare_suite(suite, [path])
                outcome = run_suite(suite, archive / f'{tid}.attempt{attempt}.json', port=port,
                                    allow_invalid=True, repeat=REPETITIONS, visible=visible)
                ok = set(outcome['tests']) == {tid} and passed(outcome, tid, REPETITIONS)
                if not ok:
                    reason = '\n'.join(outcome['errors']) or '\n'.join(
                        result['error'] or result['status']
                        for results in outcome['tests'].values() for result in results
                        if result['status'] != 'passed')
                    reason = reason or f'Exactement un test nommé {tid} est requis.'
            except ValueError as exc:
                reason = str(exc)
        record['attempts'].append({'attempt': attempt, 'accepted': not bool(reason),
                                   'reason': reason, 'file': path.name,
                                   'duration_ms': outcome['duration_ms'] if outcome else 0})
        if not reason:
            record['accepted'] = True
            record['file'] = f'accepted/{tid}.spec.js'
            accepted = archive / record['file']
            accepted.parent.mkdir(exist_ok=True)
            accepted.write_text(code)
            print(f'  ✓ {tid} retenu : {REPETITIONS}/{REPETITIONS} exécutions réussies.', flush=True)
            return record
        print(f'  ✗ {tid} non retenu : {reason[:300]}', flush=True)
        history = '\n\n## Ton dernier test\n' + code + '\n## Échec de validation\n' + reason[:3000] + (
            '\nCorrige uniquement le test. Garde le scénario et ses oracles. Un seul bloc JavaScript.')
    return record


def replay_input(value):
    if value == 'latest':
        choices = sorted(p for p in RESULTS.glob('*/run.json') if json.loads(p.read_text()).get('status') == 'complete')
        if not choices:
            raise ValueError('Aucune exécution QA complète à rejouer.')
        return choices[-1].parent
    path = Path(value).resolve()
    if path.is_file():
        path = path.parent
    return path


def verify_archive(directory, report):
    frozen = json.loads((directory / 'freeze.json').read_text())
    declared = {Path(c['file']).name: directory / c['file']
                for c in report['candidates'] if c['accepted']}
    if set(declared) != set(frozen['accepted']):
        raise ValueError('La liste des tests archivés ne correspond pas au gel de l’expérience.')
    for name, path in declared.items():
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != frozen['accepted'][name]:
            raise ValueError(f'Test archivé modifié ou absent : {name}')


def generation_usage(directory, seen=None):
    seen = set() if seen is None else seen
    directory = directory.resolve()
    if directory in seen:
        raise ValueError('Origine de relecture cyclique.')
    seen.add(directory)
    files = list((directory / 'llm').glob('*.response.json')) + list((directory / 'llm').glob('*.error.json'))
    calls = [json.loads(path.read_text())['usage'] for path in files
             if 'usage' in json.loads(path.read_text())]
    if not calls and (directory / 'run.json').exists():
        origin = json.loads((directory / 'run.json').read_text()).get('replay_of')
        if origin:
            return generation_usage(ROOT / origin, seen)
    return {'calls': len(calls), 'seconds': round(sum(c['seconds'] for c in calls), 2),
            'input_tokens': sum(c['input_tokens'] for c in calls),
            'output_tokens': sum(c['output_tokens'] for c in calls),
            'failed_calls': sum(c.get('failed', False) for c in calls),
            'unreported_token_calls': sum(not c.get('tokens_reported', True) for c in calls)}


def evaluation_pattern(witness):
    # Playwright's grep matches project + file + title, not just the test title.
    return rf'\b(?:T\d\d|QA\d\d|{re.escape(witness)})\s+-'


def write_report(directory, report):
    before, after = report['baseline'], report['enhanced']
    cov = report['coverage']
    lines = ['# Assistant QA — amélioration de la suite de régression', '',
             f"Modèle : `{report['model']}` · seed {report['seed']} · {report['created_at']}", '',
             '## Résultat mesuré : avant / après assistance', '',
             '| Indicateur | Suite existante | Suite augmentée |', '|---|---:|---:|',
             f"| Tests valides sur la version correcte | {before['tests']} | {after['tests']} |",
             f"| Mutations détectées, sur {report['valid_mutations']} valides | {before['killed']} | {after['killed']} |",
             f"| Score de mutation | {before['score']} % | {after['score']} % |",
             f"| Blocs V8 exécutés (même dénominateur) | {cov['before']['percent']} % | {cov['after']['percent']} % |", '',
             f"**Gain : {report['additional_kills']} mutation(s) détectée(s) en plus.**", '',
             f"Candidats proposés : {len(report['candidates'])} ; retenus : {after['tests'] - before['tests']}.",
             'Les candidats sont retenus après 3 exécutions réussies dans des contextes vierges, au maximum une correction.', '',
             '## Candidats IA et traçabilité', '',
             '| Cas | Lacune identifiée par le modèle | Exigences | Décision |', '|---|---|---|---|']
    def cell(value):
        return str(value).replace('|', '/').replace('\n', ' ')
    for case in report['candidates']:
        lines.append(f"| {case['id']} | {cell(case['gap'])} | {', '.join(case['requirements'])} | "
                     + ('Retenu — revue humaine à effectuer' if case['accepted'] else 'Rejeté') + ' |')
    lines += ['', '## Évaluation des défauts (jamais transmis au LLM)', '',
              '| Mutation | Comportement modifié | Validation du témoin | Avant | Après | Tests supplémentaires révélateurs |',
              '|---|---|---|---|---|---|']
    for mutation in report['mutations']:
        lines.append(f"| {mutation['id']} | {cell(mutation['name'])} | "
                     f"{'Valide' if mutation['valid'] else 'Exclue'} | "
                     f"{'Détectée' if mutation['baseline_killed'] else 'Survivante'} | "
                     f"{'Détectée' if mutation['enhanced_killed'] else 'Survivante'} | "
                     f"{', '.join(mutation['ai_killers']) or '—'} |")
    usage = report['usage']
    lines += ['', '## Coût mesuré', '', f"- Appels LLM : {usage['calls']}.",
              f"- Temps LLM : {usage['seconds']} s ; tokens d'entrée : {usage['input_tokens']} ; de sortie : {usage['output_tokens']}.",
              f"- Durée totale de cette exécution : {report['duration_s']} s.", '',
              '## Limites et interprétation', '',
              '- Comparaison avant/après de la même suite ; aucune conclusion sur une supériorité humaine ou IA.',
              '- La suite initiale reste intégralement conservée. Aucun test défaillant sur la référence ne sert de détecteur.',
              '- Les scénarios, prompts et corrections sont figés avant de construire ou tester les mutations.',
              '- Chaque mutation est vérifiée par un test témoin indépendant : il passe sur la référence et échoue sur cette mutation.',
              '- Ces défauts sont synthétiques et conçus pour cette petite application ; ils ne représentent pas tous les défauts réels.',
              '- La couverture mesure les blocs observés par V8, pas une preuve de couverture sémantique ; elle peut être affectée par les rechargements.',
              '- Trois réussites et les filtres automatiques ne prouvent pas la qualité des oracles. Les tests retenus demandent une revue humaine.',
              '- Les résultats dépendent du modèle, du seed, du contexte et des critères. Aucun résultat favorable n’est imposé.',
              '- Les fichiers de requête permettent de vérifier que le catalogue de mutations et les tests témoins ne figurent pas dans les entrées du LLM.', '']
    if report['generation_usage'].get('unreported_token_calls'):
        lines += ["Les appels interrompus sont comptés dans le nombre d'appels et le temps. "
                  "Ollama n'a pas communiqué leurs tokens : les compteurs de tokens sont partiels.", '']
    if report.get('replay_of'):
        original = report['generation_usage']
        lines += ['## Génération archivée utilisée pour la relecture', '',
                  f"Origine : `{report['replay_of']}`. La génération avait utilisé {original['calls']} appels, "
                  f"{original['seconds']} s LLM, {original['input_tokens']} tokens d'entrée et "
                  f"{original['output_tokens']} tokens de sortie. Une relecture n'est pas une nouvelle génération.", '']
    (directory / 'REPORT.md').write_text('\n'.join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', default='qwen3.5:4b')
    parser.add_argument('--host', default='http://127.0.0.1:11434')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--port', type=int, default=0, help='0 = choisir un port libre')
    parser.add_argument('--candidates', type=int, choices=range(1, 7), default=4)
    parser.add_argument('--replay', help='réexécuter des tests précédemment générés, chemin ou latest')
    parser.add_argument('--live', action='store_true')
    parser.add_argument('--guided', action='store_true')
    parser.add_argument('--visible', action='store_true')
    args = parser.parse_args()
    if args.port and not 1024 <= args.port <= 65535:
        parser.error('Le port doit être compris entre 1024 et 65535.')
    start = time.perf_counter()
    original_hashes = input_hashes()
    old_dir, old_report = None, None
    if args.replay:
        old_dir = replay_input(args.replay)
        old_report = json.loads((old_dir / 'run.json').read_text())
        if not (old_dir / 'freeze.json').exists():
            parser.error('Cette exécution ne contient pas de candidats figés et validés.')
        if 'candidates' not in old_report:
            old_report['candidates'] = json.loads((old_dir / 'candidates.json').read_text())
        try:
            verify_archive(old_dir, old_report)
        except ValueError as exc:
            parser.error(str(exc))
        if old_report['input_hashes'] != original_hashes:
            parser.error('Les entrées ont changé ; une nouvelle génération est nécessaire.')
        args.model, args.seed = old_report['model'], old_report['seed']
    else:
        from ai.generate_tests import check_environment
        check_environment(args.host, args.model)
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    directory = RESULTS / run_id
    directory.mkdir(parents=True)
    work = ROOT / 'build/qa' / run_id
    work.mkdir(parents=True)
    report = {'format_version': 1, 'status': 'running', 'created_at': datetime.now(timezone.utc).isoformat(),
              'model': args.model, 'seed': args.seed, 'input_hashes': original_hashes,
              'replay_of': str(old_dir.relative_to(ROOT)) if old_dir and old_dir.is_relative_to(ROOT) else str(old_dir) if old_dir else None}
    save(directory / 'run.json', report)
    print(f'  Dossier de preuves : {directory.relative_to(ROOT)}', flush=True)
    port = args.port or free_port()
    try:
        stage(1, 'Auditer la suite existante et sa couverture Chromium')
        baseline_dir = work / 'baseline'
        prepare_suite(baseline_dir, [BASELINE])
        baseline_run = run_suite(baseline_dir, directory / 'baseline.json', port=port,
                                 coverage_dir=directory / 'coverage-before', visible=args.visible)
        baseline_ids = set(baseline_run['tests'])
        if len(baseline_ids) != 10 or not all(passed(baseline_run, tid) for tid in baseline_ids):
            raise RuntimeError('La suite de référence doit réussir intégralement avant assistance.')
        before = coverage(directory / 'coverage-before')
        print(f'  {len(baseline_ids)}/{len(baseline_ids)} tests réussis ; '
              f"{sum(not block['covered'] for block in before.values())} blocs V8 non exécutés.", flush=True)

        stage(2, 'Identifier les lacunes et proposer des tests supplémentaires', args.guided)
        client = None
        if old_report:
            cases = json.loads((old_dir / 'plan.json').read_text())
        else:
            client = Client(args.host, args.model, args.seed, directory / 'llm', args.live)
            material = context(before)
            cases = plan_tests(client, material, args.candidates)
        save(directory / 'plan.json', cases)
        for case in cases:
            print(f"  {case['id']} · {case['title']}\n    Lacune : {case['gap']}", flush=True)

        stage(3, 'Valider les candidats : 3 réussites, une correction maximum', args.guided)
        candidates = []
        for case in cases:
            if old_report:
                old = next(c for c in old_report['candidates'] if c['id'] == case['id'])
                record = {**old, 'attempts': []}
                if old['accepted']:
                    target = directory / old['file']
                    target.parent.mkdir(exist_ok=True)
                    shutil.copy2(old_dir / old['file'], target)
                    suite = work / f"replay-{case['id']}"
                    prepare_suite(suite, [target])
                    outcome = run_suite(suite, directory / f"{case['id']}.replay.json", port=port,
                                        repeat=REPETITIONS, visible=args.visible)
                    record['accepted'] = passed(outcome, case['id'], REPETITIONS)
                candidates.append(record)
            else:
                candidates.append(generate_candidate(client, material, case, directory, work, port, args.visible))
            save(directory / 'candidates.json', candidates)
            report['candidates'] = candidates
            save(directory / 'run.json', report)
        accepted = [directory / c['file'] for c in candidates if c['accepted']]
        print(f'  {len(accepted)}/{len(candidates)} candidats retenus. Suite initiale inchangée.', flush=True)
        save(directory / 'freeze.json', {'frozen_at': datetime.now(timezone.utc).isoformat(),
             'inputs': original_hashes,
             'accepted': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in accepted}})

        stage(4, 'Mesurer la suite augmentée sur la version correcte', args.guided)
        enhanced_dir = work / 'enhanced'
        prepare_suite(enhanced_dir, [BASELINE] + accepted)
        enhanced_run = run_suite(enhanced_dir, directory / 'enhanced.json', port=port,
                                 coverage_dir=directory / 'coverage-after')
        ai_ids = {c['id'] for c in candidates if c['accepted']}
        if set(enhanced_run['tests']) != baseline_ids | ai_ids or not all(
                passed(enhanced_run, tid) for tid in enhanced_run['tests']):
            raise RuntimeError('La suite augmentée ne réussit pas intégralement sur la référence.')
        cov = coverage_comparison(before, coverage(directory / 'coverage-after'))

        stage(5, 'Évaluer sur des défauts non transmis au modèle', args.guided)
        # Import/build only AFTER tests have been generated, validated and frozen.
        from qa.mutations import CATALOG, build
        variant_dir = work / 'mutations'
        witnesses = build(variant_dir)
        witness_dir = work / 'witnesses'
        prepare_suite(witness_dir, witnesses)
        witness_reference = run_suite(witness_dir, directory / 'witness-reference.json', port=port)
        benchmark_dir = work / 'benchmark'
        prepare_suite(benchmark_dir, [BASELINE] + accepted + witnesses)
        mutations = []
        for index, mutation in enumerate(CATALOG, 1):
            witness = 'W' + mutation.id[1:]
            outcome = run_suite(benchmark_dir, directory / 'evaluation' / f'{mutation.id}.json',
                                app_dir=variant_dir / mutation.id, port=port,
                                grep=evaluation_pattern(witness))
            expected = baseline_ids | ai_ids | {witness}
            if set(outcome['tests']) != expected:
                raise RuntimeError(f'{mutation.id} : matrice d’exécution incomplète.')
            valid = passed(witness_reference, witness) and not passed(outcome, witness)
            killed_before = any(not passed(outcome, tid) for tid in baseline_ids)
            ai_killers = sorted(tid for tid in ai_ids if not passed(outcome, tid))
            row = {'id': mutation.id, 'name': mutation.name, 'requirement': mutation.requirement,
                   'valid': valid, 'baseline_killed': killed_before,
                   'enhanced_killed': killed_before or bool(ai_killers), 'ai_killers': ai_killers}
            mutations.append(row)
            print(f"  [{index}/{len(CATALOG)}] {mutation.id} · {mutation.name} · "
                  f"avant {'détectée' if killed_before else 'survivante'}, "
                  f"après {'détectée' if row['enhanced_killed'] else 'survivante'}"
                  + ('' if valid else ' · EXCLUE : témoin invalide'), flush=True)
        valid = [row for row in mutations if row['valid']]
        if not valid:
            raise RuntimeError('Aucune mutation valide : résultats non interprétables.')
        killed_before = sum(row['baseline_killed'] for row in valid)
        killed_after = sum(row['enhanced_killed'] for row in valid)
        calls = client.calls if client else []
        usage = {'calls': len(calls), 'seconds': round(sum(c['seconds'] for c in calls), 2),
                 'input_tokens': sum(c['input_tokens'] for c in calls),
                 'output_tokens': sum(c['output_tokens'] for c in calls)}
        report.update(status='complete', candidates=candidates, mutations=mutations,
                      valid_mutations=len(valid), additional_kills=killed_after - killed_before,
                      baseline={'tests': len(baseline_ids), 'killed': killed_before,
                                'score': round(100 * killed_before / len(valid), 1)},
                      enhanced={'tests': len(baseline_ids) + len(ai_ids), 'killed': killed_after,
                                'score': round(100 * killed_after / len(valid), 1)},
                      coverage=cov, usage=usage,
                      generation_usage=(old_report.get('generation_usage') or generation_usage(old_dir)) if old_report
                      else generation_usage(directory),
                      duration_s=round(time.perf_counter() - start, 2))
        if input_hashes() != original_hashes:
            raise RuntimeError('Une entrée de référence a été modifiée pendant l’expérience.')
        save(directory / 'run.json', report)
        write_report(directory, report)
        stage(6, 'Bilan : valeur ajoutée de l’assistance QA')
        print(f"  Suite : {len(baseline_ids)} → {len(baseline_ids) + len(ai_ids)} tests valides")
        print(f"  Défauts détectés : {killed_before}/{len(valid)} → {killed_after}/{len(valid)}")
        print(f"  Gain mesuré : +{killed_after - killed_before} défaut(s)")
        print(f"  Couverture blocs V8 : {cov['before']['percent']} % → {cov['after']['percent']} %")
        print(f"  Rapport : {directory / 'REPORT.md'}", flush=True)
    except BaseException as exc:
        report.update(status='interrupted' if isinstance(exc, KeyboardInterrupt) else 'error', error=str(exc))
        save(directory / 'run.json', report)
        raise


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
