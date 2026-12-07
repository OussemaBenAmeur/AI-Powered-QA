"""Regression checks for scoring and acceptance rules (no model or browser required)."""
import unittest

from qa.assist import check_candidate, evaluation_pattern, normalize_requirements, plan_tests, verify_archive
from qa.llm import Client, ModelOutputError
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import io
import hashlib
import json
import re
import urllib.error
from qa.runner import Coverage, coverage_comparison, passed


class CoverageTests(unittest.TestCase):
    def test_nested_zero_range_is_not_hidden_by_executed_parent(self):
        value = Coverage()
        value.executions = [[{'startOffset': 0, 'endOffset': 100, 'count': 1},
                             {'startOffset': 10, 'endOffset': 30, 'count': 0}]]
        self.assertFalse(value.was_covered('15:25'))
        self.assertTrue(value.was_covered('40:50'))

    def test_path_covered_in_another_execution_without_identical_range(self):
        value = Coverage()
        value.executions = [[{'startOffset': 0, 'endOffset': 100, 'count': 1},
                             {'startOffset': 10, 'endOffset': 30, 'count': 0}],
                            [{'startOffset': 0, 'endOffset': 100, 'count': 1}]]
        self.assertTrue(value.was_covered('10:30'))

    def test_before_after_use_same_union_of_ranges(self):
        before, after = Coverage(), Coverage()
        before['0:100'] = {}
        before.executions = [[{'startOffset': 0, 'endOffset': 100, 'count': 1}]]
        after.update({'0:100': {}, '10:30': {}})
        after.executions = [[{'startOffset': 0, 'endOffset': 100, 'count': 1},
                             {'startOffset': 10, 'endOffset': 30, 'count': 1}]]
        result = coverage_comparison(before, after)
        self.assertEqual(result['before']['total'], result['after']['total'])
        self.assertEqual(result['before']['covered'], 2)


class AcceptanceTests(unittest.TestCase):
    def test_replay_refuses_a_modified_accepted_test(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'accepted').mkdir()
            test = root / 'accepted/QA01.spec.js'
            test.write_text('original test')
            digest = hashlib.sha256(test.read_bytes()).hexdigest()
            (root / 'freeze.json').write_text(json.dumps({'accepted': {test.name: digest}}))
            report = {'candidates': [{'accepted': True, 'file': 'accepted/QA01.spec.js'}]}
            verify_archive(root, report)
            test.write_text('changed test')
            with self.assertRaises(ValueError):
                verify_archive(root, report)

    def test_explicit_requirement_ids_are_normalized_without_inventing_refs(self):
        self.assertEqual(normalize_requirements(['EF-01', 'Critère complémentaire EF-01']), ['EF-01'])
        self.assertEqual(normalize_requirements(['EF-06 / EF-08']), ['EF-06', 'EF-08'])
        for value in (['EF-14'], ['Critère complémentaire']):
            with self.assertRaises(ValueError):
                normalize_requirements(value)

    def test_evaluation_selects_full_playwright_titles_and_only_target_witness(self):
        pattern = evaluation_pattern('W01')
        for title in ('chromium 00-app.spec.js T01 - connexion',
                      'chromium 01-QA02.spec.js QA02 - validation',
                      'chromium 02-W01.spec.js W01 - M01'):
            self.assertIsNotNone(re.search(pattern, title))
        self.assertIsNone(re.search(pattern, 'chromium 03-W02.spec.js W02 - M02'))

    def test_exactly_three_passes_are_required(self):
        sample = {'tests': {'QA01': [{'status': 'passed'}] * 3}}
        self.assertTrue(passed(sample, 'QA01', 3))
        self.assertFalse(passed(sample, 'QA01', 1))
        self.assertFalse(passed(sample, 'missing', 3))
        sample['tests']['QA01'][1] = {'status': 'failed'}
        self.assertFalse(passed(sample, 'QA01', 3))

    def test_skipped_and_missing_tests_are_never_successes(self):
        self.assertFalse(passed({'tests': {'QA01': [{'status': 'skipped'}]}}, 'QA01'))
        self.assertFalse(passed({'tests': {}}, 'QA01'))

    def test_empty_or_disabled_oracles_and_ui_bypasses_are_rejected(self):
        prefix = "const {test, expect}=require('@playwright/test');\n"
        for body in ('test.skip("QA01",()=>{});',
                     'test("QA01",async({page})=>{await page.evaluate(()=>true);expect(true).toBe(true)});',
                     'test("QA01",async({page})=>{await page.goto("/")});'):
            self.assertIsNotNone(check_candidate(prefix + body))
        self.assertIsNone(check_candidate(prefix +
            'test("QA01",async({page})=>{await page.goto("/");await expect(page.locator("#login-section")).toBeVisible()});'))

    def test_storage_mentioned_in_comment_is_not_a_storage_bypass(self):
        code = "const {test,expect}=require('@playwright/test');\n// Vérifie la persistance localStorage.\n"
        code += 'test("QA01",async({page})=>{await page.reload();await expect(page.locator("#welcome")).toBeVisible()});'
        self.assertIsNone(check_candidate(code))
        self.assertIsNotNone(check_candidate(code + "localStorage.clear();"))


class ModelFailureTests(unittest.TestCase):
    def test_failed_request_is_counted_and_not_overwritten_by_retry(self):
        failure = urllib.error.HTTPError('http://local', 500, 'error', {},
                                         io.BytesIO(b'{"error":"prediction aborted"}'))
        success = io.BytesIO(json.dumps({'message': {'content': 'ok'}, 'prompt_eval_count': 3,
                                         'eval_count': 1}).encode())
        with TemporaryDirectory() as directory:
            client = Client('http://local', 'test', 1, Path(directory) / 'llm')
            with patch('qa.llm.urllib.request.urlopen', side_effect=[failure, success]):
                with self.assertRaises(ModelOutputError):
                    client.chat('first')
                self.assertEqual(client.chat('retry'), 'ok')
            self.assertEqual(len(client.calls), 2)
            self.assertFalse(client.calls[0]['tokens_reported'])
            self.assertTrue((client.directory / '01.error.json').exists())
            self.assertTrue((client.directory / '02.response.json').exists())
            first = json.loads((client.directory / '01.request.json').read_text())
            self.assertEqual(first['messages'][-1]['content'], 'first')

    def test_model_output_failure_has_only_one_planning_retry(self):
        class Broken:
            calls = 0
            def chat(self, *args, **kwargs):
                self.calls += 1
                raise ModelOutputError('interrupted')
        client = Broken()
        with self.assertRaises(RuntimeError):
            plan_tests(client, 'requirements', 1)
        self.assertEqual(client.calls, 2)


if __name__ == '__main__':
    unittest.main()
