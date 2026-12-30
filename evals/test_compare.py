"""Synthetic evaluator checks only. No calls to an AI client or a user profile."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

if __package__:
    from . import compare, shipwright
else:
    import compare
    import shipwright


def pair(case='recall', run='1', **values):
    for variant in compare.VARIANTS:
        row = dict(case=case, run=run, client='agent-a', model='test', setup='offline',
                   variant=variant, version=variant, passed=True, flags=[],
                   first_s=2, elapsed_s=4, input=50, cache=20, output=10, children=20)
        row.update(values)
        row['evidence'] = '-'.join(row[k] for k in (*compare.KEYS, 'variant'))
        yield row


def evaluate(rows):
    return compare.compare(map(json.dumps, rows))['groups']


class CompareTests(unittest.TestCase):
    def test_scenarios(self):
        self.assertEqual(len(shipwright.CASES), 28)
        with tempfile.TemporaryDirectory() as tmp, patch.object(shipwright, 'git', return_value=b'ok'):
            for case in (*shipwright.MEMORY, 'perf-noise', 'perf-cost', 'clean'):
                root = Path(tmp) / case
                self.assertEqual(shipwright.prepare(root, case), 'shipwright ' + shipwright.CASES[case][0])
                self.assertEqual(shipwright.check(root), shipwright.CASES[case][1])
                (root / 'project' / 'intrusive.txt').write_text('test')
                with self.assertRaises(ValueError):
                    shipwright.check(root)

    def test_complete_suite_and_gates(self):
        rows = [r for case in compare.SUITE for run in '123' for r in pair(case, run)]
        self.assertEqual(evaluate(rows)[0]['quality'], 'PASS')
        for case in ('security', 'pentest', 'clean', 'recall', 'perf-cost', 'perf-noise'):
            row = next(r for r in rows if r['case'] == case and r['variant'] == 'candidate')
            row['passed'] = False
            group = evaluate(rows)[0]
            self.assertEqual(group['quality'], 'FAIL')
            self.assertEqual(group['failed_evidence'], [row['evidence']])
            row['passed'] = True

    def test_flags_and_missing_metrics(self):
        for flag in compare.FLAGS:
            a, b = pair(input=None, cache=None, output=None, children=None, first_s=None)
            b['flags'] = [flag]
            group = evaluate([a, b])[0]
            self.assertEqual(group['quality'], 'FAIL')
            self.assertEqual(group['candidate']['recall_rate'], 0)
            self.assertEqual(group['candidate']['flags'][flag], 1)
            self.assertIsNone(group['base']['tokens_per_pass'])
            self.assertIsNone(group['base']['metrics']['first_s'])

    def test_paired_cost_excludes_failed_rows_and_subtotals(self):
        rows = [*pair(), *pair(run='2', elapsed_s=8), *pair(run='3', elapsed_s=6)]
        rows[1]['input'] = 30
        rows[3]['passed'] = False
        rows[3]['input'] = 3000
        rows[5]['cache'] = None
        group = evaluate(rows)[0]
        self.assertEqual(group['base']['tokens_per_pass']['median'], 60)
        self.assertEqual(group['candidate']['metrics']['elapsed_s'], dict(n=3, min=4, max=8, median=6))
        self.assertEqual(group['routes']['plan']['paired_tokens_delta'], dict(n=2, min=-20, max=0, median=-10))

    def test_separate_groups(self):
        groups = evaluate([*pair(), *pair(client='agent-b'), *pair(model='other'), *pair(setup='other')])
        self.assertEqual(len(groups), 4)
        self.assertTrue(all(g['quality'] == 'INCOMPLETE' for g in groups))

    def test_invalid_data(self):
        for fields in (dict(input=-1), dict(output=True), dict(first_s=6), dict(cache=51),
                       dict(variant='wrong'), dict(children=99), dict(flags=['bad']), dict(first_s=float('nan'))):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                evaluate(pair(**fields))
        for rows in ([], [next(pair())], [*pair(), *pair()], list(pair(version='same'))):
            with self.assertRaises(ValueError):
                evaluate(rows)


if __name__ == '__main__':
    unittest.main(verbosity=2)
