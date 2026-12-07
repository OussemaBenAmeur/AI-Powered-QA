"""Run isolated browser suites and aggregate Chromium V8 block coverage."""
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import subprocess

ROOT = Path(__file__).resolve().parent.parent
IMPORT = re.compile(r"require\(\s*(['\"])@playwright/test\1\s*\)")


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def prepare_suite(directory, files):
    """Copy inputs to an isolated collection directory; never change original tests."""
    directory.mkdir(parents=True, exist_ok=True)
    for index, source in enumerate(files):
        code = source.read_text()
        if not IMPORT.search(code):
            raise ValueError(f"Import CommonJS @playwright/test absent : {source.name}")
        code = IMPORT.sub(lambda _: f"require({json.dumps(str(ROOT / 'qa/coverage_fixture.cjs'))})", code)
        (directory / f"{index:02d}-{source.stem}.spec.js").write_text(code)


def run_suite(directory, report_path, app_dir=None, *, port, coverage_dir=None, grep=None,
              allow_invalid=False, repeat=1, visible=False):
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.unlink(missing_ok=True)
    env = {**os.environ, 'PORT': str(port), 'APP_DIR': str(app_dir or ROOT / 'app'),
           'TEST_DIR': str(directory), 'PLAYWRIGHT_JSON_OUTPUT_NAME': str(report_path),
           'QA_TEST_OUTPUT': str(report_path.parent / (report_path.stem + '-artifacts')),
           'QA_COVERAGE_DIR': str(coverage_dir) if coverage_dir else '',
           'HEADED': '1' if visible else '', 'SLOWMO': '150' if visible else '0'}
    cmd = ['npx', 'playwright', 'test', '--config', str(ROOT / 'qa/playwright.config.cjs'),
           '--repeat-each', str(repeat)]
    if grep:
        cmd += ['--grep', grep]
    proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
    if not report_path.exists():
        raise RuntimeError(f"Rapport Playwright absent : {(proc.stdout + proc.stderr)[-1500:]}")
    data = json.loads(report_path.read_text())
    errors = [e.get('message', str(e)) for e in data.get('errors', [])]
    if errors and (not allow_invalid or any(
            re.search(r'webServer|EADDRINUSE|Timed out waiting|ECONNREFUSED', e) for e in errors)):
        raise RuntimeError('Erreur du moteur de test : ' + '\n'.join(errors))
    outcomes = {}

    def walk(suite):
        for spec in suite.get('specs', []):
            tid = spec['title'].split()[0]
            for test in spec.get('tests', []):
                for result in test.get('results', []):
                    message = (result.get('error') or {}).get('message', '')
                    if re.search(r'browserType.launch:|browser.newContext:|Target closed', message):
                        raise RuntimeError('Chromium indisponible : ' + message)
                    if message and allow_invalid:
                        for attachment in result.get('attachments', []):
                            if attachment.get('name') == 'error-context' and attachment.get('path'):
                                context_path = Path(attachment['path']).resolve()
                                if context_path.is_relative_to(report_path.parent.resolve()) and context_path.exists():
                                    message += '\nÉtat réel de la page :\n' + context_path.read_text()[:2000]
                    outcomes.setdefault(tid, []).append({
                        'status': result['status'],
                        'error': re.sub(r'\x1b\[[0-9;]*m', '', message)[:3000],
                    })
        for child in suite.get('suites', []):
            walk(child)

    for suite in data.get('suites', []):
        walk(suite)
    if not outcomes and not allow_invalid:
        raise RuntimeError('Aucun test exécuté.')
    if not allow_invalid and any(r['status'] not in {'passed', 'failed', 'timedOut'}
                                 for results in outcomes.values() for r in results):
        raise RuntimeError('Exécution incomplète : test ignoré ou interrompu.')
    return {'tests': outcomes, 'errors': errors, 'exit_code': proc.returncode,
            'duration_ms': round(data.get('stats', {}).get('duration', 0))}


def passed(outcome, tid, repetitions=1):
    results = outcome['tests'].get(tid, [])
    return len(results) == repetitions and all(r['status'] == 'passed' for r in results)


class Coverage(dict):
    """Retain raw ranges: V8 emits different nested ranges depending on the executed path."""
    def __init__(self):
        super().__init__()
        self.executions = []

    def was_covered(self, key):
        start, end = map(int, key.split(':'))
        for execution in self.executions:
            containing = [r for r in execution if r['startOffset'] <= start and r['endOffset'] >= end]
            if containing:
                region = min(containing, key=lambda r: r['endOffset'] - r['startOffset'])
                if region['count'] > 0:
                    return True
        return False


def coverage(directory):
    """Ranges are V8 execution blocks, not a claim of full semantic/branch coverage."""
    blocks = Coverage()
    source = (ROOT / 'app/app.js').read_text()
    for path in directory.glob('*.json'):
        data = json.loads(path.read_text())
        for entry in data['entries']:
            if entry.get('source') != source:
                raise RuntimeError('La couverture ne correspond pas au code de référence.')
            blocks.executions.append([region for function in entry['functions'] for region in function['ranges']])
            for function in entry['functions']:
                for region in function['ranges']:
                    key = f"{region['startOffset']}:{region['endOffset']}"
                    count = region['count']
                    if key in blocks:
                        blocks[key]['covered'] |= count > 0
                    else:
                        start, end = region['startOffset'], region['endOffset']
                        blocks[key] = {'covered': count > 0,
                                       'line': source[:start].count('\n') + 1,
                                       'function': function['functionName'] or 'callback',
                                       'excerpt': source[start:min(end, start + 400)]}
    if not blocks:
        raise RuntimeError('Couverture V8 absente : vérifier la collecte Chromium.')
    for key, block in blocks.items():
        block['covered'] = blocks.was_covered(key)
    return blocks


def coverage_comparison(before, after):
    keys = set(before) | set(after)
    def score(mapping):
        covered = sum(mapping.was_covered(key) for key in keys)
        return {'covered': covered, 'total': len(keys), 'percent': round(100 * covered / len(keys), 1)}
    return {'metric': 'V8 execution blocks; union of observed ranges on reference app',
            'before': score(before), 'after': score(after)}


def input_hashes():
    names = ['requirements.md', 'qa/contract.md', 'app/app.js', 'app/index.html', 'tests/manual/app.spec.js']
    return {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in names}
