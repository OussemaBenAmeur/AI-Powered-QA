"""Small, auditable Ollama client with saved requests, responses and measured usage."""
import json
from pathlib import Path
import time
import urllib.error
import urllib.request


class ModelOutputError(RuntimeError):
    """The model failed to produce a response; one bounded correction may be attempted."""


class Client:
    def __init__(self, host, model, seed, directory, live=False):
        self.host, self.model, self.seed = host.rstrip('/'), model, seed
        self.directory, self.live = directory, live
        directory.mkdir(parents=True)
        self.calls = []

    def record_failure(self, stem, number, start, detail, http_status=None):
        usage = {'request': number, 'seconds': round(time.perf_counter() - start, 2),
                 'input_tokens': 0, 'output_tokens': 0, 'tokens_reported': False, 'failed': True}
        self.calls.append(usage)
        stem.with_suffix('.error.json').write_text(json.dumps(
            {'http_status': http_status, 'detail': detail, 'usage': usage}))

    def chat(self, prompt, *, json_mode=False):
        payload = {
            'model': self.model, 'stream': self.live, 'think': False,
            'options': {'temperature': 0.6, 'seed': self.seed, 'num_ctx': 16384,
                        'presence_penalty': 1.0, 'repeat_penalty': 1.1, 'num_predict': 2500},
            'messages': [{'role': 'system', 'content':
                          'Tu aides un ingénieur QA à améliorer une suite Playwright existante. '
                          'Les exigences sont la source des résultats attendus. '
                          'Ne change jamais l’application et ne supprime jamais un oracle.'},
                         {'role': 'user', 'content': prompt}],
        }
        if json_mode:
            # Prompt + schema validation also works with models whose grammar mode loops.
            payload['messages'][-1]['content'] += '\nJSON uniquement, sans balises Markdown.'
        number = len(self.calls) + 1
        stem = self.directory / f'{number:02d}'
        stem.with_suffix('.request.json').write_text(json.dumps(payload, indent=2, ensure_ascii=False))
        request = urllib.request.Request(self.host + '/api/chat', data=json.dumps(payload).encode(),
                                         headers={'Content-Type': 'application/json'})
        start = time.perf_counter()
        try:
            response = urllib.request.urlopen(request, timeout=600)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors='replace')
            self.record_failure(stem, number, start, detail, exc.code)
            error_type = ModelOutputError if 'prediction aborted' in detail else RuntimeError
            raise error_type(f'Ollama HTTP {exc.code} : {detail}') from exc
        with response:
            if self.live:
                parts, data = [], {}
                for line in response:
                    if not line.strip():
                        continue
                    data = json.loads(line)
                    if data.get('error'):
                        self.record_failure(stem, number, start, data['error'])
                        raise ModelOutputError(data['error'])
                    part = data.get('message', {}).get('content', '')
                    parts.append(part)
                    print(part, end='', flush=True)
                print(flush=True)
                if not data.get('done'):
                    self.record_failure(stem, number, start, 'Réponse Ollama interrompue.')
                    raise ModelOutputError('Réponse Ollama interrompue.')
                content = ''.join(parts)
            else:
                data = json.load(response)
                if data.get('error'):
                    self.record_failure(stem, number, start, data['error'])
                    raise ModelOutputError(data['error'])
                content = data.get('message', {}).get('content', '')
        if not content.strip():
            raise RuntimeError('Réponse Ollama vide.')
        usage = {'request': number, 'seconds': round(time.perf_counter() - start, 2),
                 'input_tokens': data.get('prompt_eval_count', 0),
                 'output_tokens': data.get('eval_count', 0), 'tokens_reported': True, 'failed': False}
        self.calls.append(usage)
        stem.with_suffix('.response.json').write_text(json.dumps(
            {'content': content, 'usage': usage, 'done_reason': data.get('done_reason')},
            indent=2, ensure_ascii=False))
        return content
