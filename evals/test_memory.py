"""Temporary roots and isolated homes only. No user database is read."""
from contextlib import contextmanager
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT / 'SKILL.md').exists():
    ROOT /= 'skills/shipwright'
SCRIPT = ROOT / 'scripts/memory.py'
spec = importlib.util.spec_from_file_location('memory', SCRIPT)
mem = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mem)
run = mem.run
TASK = dict(summary='Monthly chart', state='active', next='Review legend', module='orders')
DEC = dict(summary='Use settlement', reason='Match finance', origin='user',
           module='orders', terms=['gráfico', 'monthly'], sources=['docs/orders.md'])


class MemoryTests(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.home = base / 'usér'
        self.home.mkdir()
        self.enterContext(patch.dict(os.environ, USERPROFILE=str(self.home), HOME=str(self.home)))
        self.root = base / 'project A'
        self.other = base / 'project B'
        self.root.mkdir()
        self.other.mkdir()
        self.enterContext(self.cwd(self.root))
        self.assertTrue(mem.location().is_relative_to(self.home))

    @contextmanager
    def cwd(self, path):
        prior = Path.cwd()
        try:
            os.chdir(path)
            yield
        finally:
            os.chdir(prior)

    def cli(self, *args, data=None, ok=True):
        raw = json.dumps(data, ensure_ascii=False).encode('utf-8-sig') if data else None
        result = subprocess.run([sys.executable, '-B', str(SCRIPT), *args], input=raw, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        if ok:
            return json.loads(result.stdout)
        return result.stderr

    def test_new_sessions_and_long_history(self):
        self.cli('save', 'profile', '--auto', '--expect', '0',
                 data=dict(summary='Orders', sources=['README.md']))
        self.cli('save', 'decision:month', '--auto', '--expect', '0', data=DEC)
        run('save', 'chart', 0, TASK, auto=True)
        for n in range(35):
            run('save', f'task-{n}', 0, dict(TASK, state='done'), auto=True)
        result = self.cli('recall', '--module', 'orders', '--query', 'grafico monthly')
        self.assertEqual(result['mode'], 'enabled')
        self.assertEqual(result['profile']['summary'], 'Orders')
        self.assertEqual(result['decisions'][0]['reason'], DEC['reason'])
        self.assertNotIn('task', result)
        resumed = run('recall', resume=True)
        self.assertEqual(resumed['task']['key'], 'chart')
        self.assertEqual(resumed['decisions'][0]['key'], 'decision:month')
        self.assertEqual(len(run('list')), 30)
        self.assertEqual(len(run('list', offset=30)), 8)
        self.assertFalse(any(self.root.iterdir()))

    def test_default_disabled_and_revocation(self):
        self.assertEqual(run('recall'), dict(mode='enabled', decisions=[]))
        self.assertEqual(run('list'), [])
        self.assertFalse(mem.location().exists())
        self.assertTrue(run('save', 'decision:month', 0, DEC, auto=True)['first'])
        self.assertNotIn('first', run('save', 'chart', 0, TASK, auto=True))
        run('disable')
        self.assertEqual(run('recall', module='orders'), dict(mode='disabled', decisions=[]))
        with self.assertRaises(ValueError):
            run('save', 'decision:month', 1, dict(summary='Other'), auto=True)
        self.assertEqual(run('show', 'decision:month')['version'], 1)
        run('enable')
        self.assertEqual(len(run('recall', module='orders')['decisions']), 1)

    def test_disable_before_first_use_persists(self):
        self.cli('disable')
        self.assertEqual(self.cli('recall'), dict(mode='disabled', decisions=[]))
        self.assertEqual(self.cli('list'), [])
        self.cli('save', 'chart', '--auto', '--expect', '0', data=TASK, ok=False)
        with self.cwd(self.other):
            self.assertEqual(run('recall')['mode'], 'enabled')

    def test_choice_from_3_0_is_kept(self):
        path = mem.location()
        path.parent.mkdir(parents=True)
        for mode in ('disabled', 'enabled'):
            # 3.0 could store a preference before any note table existed.
            with sqlite3.connect(path) as db:
                db.execute('CREATE TABLE IF NOT EXISTS preferences (id INTEGER PRIMARY KEY, mode TEXT)')
                db.execute('INSERT OR REPLACE INTO preferences VALUES (1, ?)', (mode,))
            db.close()
            self.assertEqual(run('recall')['mode'], mode)
        path.write_bytes(b'')
        self.assertEqual(run('list'), [])
        self.assertEqual(run('recall')['mode'], 'enabled')

    def test_git_root_is_found_without_crossing_projects(self):
        (self.root / '.git').mkdir()
        nested = self.root / 'src/api'
        nested.mkdir(parents=True)
        with self.cwd(nested):
            run('save', 'decision:month', 0, DEC, auto=True)
        self.assertEqual(len(run('recall', module='orders')['decisions']), 1)
        # A folder that already has its own memory keeps it.
        own = mem.storage(nested.resolve())
        own.write_bytes(b'')
        with self.cwd(nested):
            self.assertEqual(mem.location(), own)
        # A repository in the home folder must not merge unrelated projects.
        (self.home / '.git').mkdir()
        inside = [self.home / 'a', self.home / 'b']
        for path in inside:
            path.mkdir()
        self.assertNotEqual(*map(mem.location, inside))
        with self.cwd(self.home), self.assertRaises(ValueError):
            run('save', 'chart', 0, TASK, auto=True)

    def test_preferences_are_shared_and_separate(self):
        pref = dict(summary='Answer with the summary first', origin='user')
        self.assertTrue(self.cli('save', 'preference:summary', '--auto', '--expect', '0', data=pref)['first'])
        self.assertFalse(mem.location().exists())
        run('save', 'preference:tests', 0, dict(summary='Use pytest', origin='user', terms=['tests']))
        run('save', 'preference:tabs', 0, dict(summary='Uses tabs', origin='observed'))
        with self.assertRaises(ValueError):
            run('save', 'preference:tabs', 1, dict(state='active'))
        with self.cwd(self.other):
            result = run('recall', query='create tests')
            self.assertEqual([p['key'] for p in result['preferences']], ['preference:tests', 'preference:summary'])
            self.assertEqual(run('recall', query='screen')['preferences'][0]['key'], 'preference:summary')
            self.assertEqual(run('list'), [])
            self.assertEqual(len(run('list', personal=True)), 3)
            run('disable')
            self.assertNotIn('preferences', run('recall'))
            with self.assertRaises(ValueError):
                run('save', 'preference:new', 0, pref, auto=True)
        run('save', 'preference:tabs', 1, dict(state='active', origin='user'))
        for n in range(4):
            run('save', f'preference:p{n}', 0, pref)
        result = run('recall')
        self.assertEqual((len(result['preferences']), result['more_preferences']), (5, 2))
        shared = run('recall', from_root=self.root, confirm=True)
        self.assertNotIn('preferences', shared)
        run('disable', personal=True)
        self.assertNotIn('preferences', run('recall'))
        self.assertEqual(run('recall')['mode'], 'enabled')
        run('enable', personal=True)
        run('save', 'chart', 0, TASK)
        with self.assertRaises(ValueError):
            run('forget-preferences')
        self.assertEqual(run('forget-preferences', confirm=True), dict(removed=7, mode='disabled'))
        self.assertEqual(len(run('list')), 1)
        mem.personal_location().write_bytes(b'corrupted database file')
        self.assertTrue(run('recall', resume=True)['preferences_unavailable'])

    def test_concurrent_first_write(self):
        def start(n):
            return subprocess.Popen([sys.executable, '-B', str(SCRIPT), 'save', f'task-{n}', '--auto', '--expect', '0'],
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        procs = [start(n) for n in range(6)]
        for proc in procs:
            _, err = proc.communicate(json.dumps(TASK).encode())
            self.assertEqual(proc.returncode, 0, err)
        self.assertEqual(len(run('list')), 6)

    def test_sensitive_and_personal_data(self):
        for text in ('CPF 123.456.789-09', 'Tell maria@example.com', 'SSN 123-45-6789', 'github_pat_' + 'a' * 30,
                     'glpat-' + 'a' * 20, 'eyJ' + 'a' * 20 + '.' + 'b' * 20 + '.c', 'postgres://u:p@host/db'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                run('save', 'a', 0, dict(TASK, next=text), auto=True)
        self.assertFalse(mem.location().exists())
        run('save', 'a', 0, dict(TASK, next='Clone git@github.com:org/repo and use @types/node'), auto=True)

    def test_old_database_read_only_then_upgrade(self):
        path = mem.location()
        path.parent.mkdir(parents=True)
        data = dict(TASK, decisions=['Use issue date'], checks=['Passed'], round=2)
        with sqlite3.connect(path) as db:
            db.execute('CREATE TABLE notes (key TEXT PRIMARY KEY, version INTEGER, updated TEXT, '
                       'summary TEXT, state TEXT, data TEXT)')
            db.execute('INSERT INTO notes VALUES (?,?,?,?,?,?)',
                       ('old', 4, '2026-01-01', data['summary'], 'active', json.dumps(data)))
        db.close()
        before = path.read_bytes()
        self.assertTrue(run('recall', 'old')['task']['unverified_legacy'])
        self.assertEqual(run('recall', module='orders')['decisions'], [])
        self.assertEqual(before, path.read_bytes())
        run('save', 'old', 4, {'next': 'Finish'})
        self.assertEqual(run('show', 'old')['record'], dict(data, next='Finish'))
        with self.assertRaises(ValueError):
            run('save', 'old', 4, {'next': 'Lost'})
        run('save', 'old', 5, {'state': 'done'}, unset=['checks'])
        self.assertNotIn('checks', run('show', 'old')['record'])
        self.assertNotIn('task', run('recall', resume=True))
        self.assertEqual(run('recall', 'old')['task']['state'], 'done')

    def test_ranking_scope_and_candidates(self):
        for i in range(6):
            run('save', f'decision:rule-{i}', 0, dict(DEC, terms=[f'term{i}']))
        run('save', 'decision:other', 0, dict(DEC, module='inventory'))
        run('save', 'decision:uncertain', 0, dict(DEC, origin='legacy', state='candidate'))
        result = run('recall', module='orders', query='term0')
        self.assertEqual(len(result['decisions']), 3)
        self.assertEqual(result['more_decisions'], 3)
        self.assertEqual(result['decisions'][0]['key'], 'decision:rule-0')
        self.assertEqual(run('recall', query='grafico')['decisions'][0]['key'], 'decision:other')
        self.assertFalse(run('recall', module='payments', query='grafico')['decisions'])
        run('save', 'a', 0, TASK)
        run('save', 'b', 0, TASK)
        result = run('recall', resume=True, module='orders')
        self.assertEqual(set(result['candidates']), {'a', 'b'})
        self.assertNotIn('task', result)

    def test_replacement_atomicity_and_forget(self):
        run('save', 'decision:month', 0, DEC)
        for record, version in [(DEC, 0), (dict(DEC, reason=''), 1), (dict(DEC, module='other'), 1)]:
            with self.assertRaises(ValueError):
                run('save', 'decision:new', 0, record, replaces='decision:month', previous=version)
            self.assertEqual(run('show', 'decision:month')['version'], 1)
        run('save', 'decision:new', 0, dict(DEC, summary='Use issue date'),
            replaces='decision:month', previous=1)
        self.assertEqual(run('show', 'decision:month')['record']['state'], 'superseded')
        self.assertEqual([x['key'] for x in run('recall', module='orders')['decisions']], ['decision:new'])
        with self.assertRaises(ValueError):
            run('save', 'decision:month', 2, {'state': 'active'})
        with self.assertRaises(ValueError):
            run('forget', 'decision:new', 0)
        run('forget', 'decision:new', 1)
        self.assertEqual(run('recall', module='orders')['decisions'], [])
        run('enable')
        with self.assertRaises(ValueError):
            run('forget-project')
        self.assertEqual(run('forget-project', confirm=True)['removed'], 1)
        self.assertEqual(run('list'), [])
        self.assertEqual(run('recall')['mode'], 'disabled')
        with self.assertRaises(ValueError):
            run('save', 'chart', 0, TASK, auto=True)

    def test_legacy_is_never_promoted_implicitly(self):
        run('save', 'decision:month', 0, dict(DEC, origin='legacy'))
        for change, unset in [({'summary': 'Other'}, ['state']), ({'state': 'active'}, [])]:
            with self.assertRaises(ValueError):
                run('save', 'decision:month', 1, change, unset=unset)
        self.assertEqual(run('recall', module='orders')['decisions'], [])
        run('save', 'decision:month', 1, dict(origin='document', state='active'))
        run('save', 'decision:other', 0, dict(DEC, module='inventory'))
        run('save', 'chart', 0, TASK)
        selected = run('recall', 'chart', module='inventory')
        self.assertEqual([d['key'] for d in selected['decisions']], ['decision:month'])

    def test_other_root_never_shares_tasks_or_permissions(self):
        run('enable')
        run('save', 'open', 0, TASK)
        run('save', 'decision:month', 0, DEC)
        with self.cwd(self.other):
            self.assertFalse(run('recall', module='orders')['decisions'])
            with self.assertRaises(ValueError):
                run('recall', from_root=self.root)
            with self.assertRaises(ValueError):
                run('recall', from_root=self.root, confirm=True, resume=True)
            result = run('recall', module='orders', from_root=self.root, confirm=True)
            self.assertNotIn('task', result)
            self.assertNotEqual(result['mode'], 'enabled')
            self.assertTrue(result['decisions'])
            self.assertFalse(mem.location().exists())

    def test_invalid_input_is_not_written(self):
        for payload in (dict(DEC, state='superseded'), dict(DEC, supersedes='decision:other')):
            with self.assertRaises(ValueError):
                run('save', 'decision:month', 0, payload)
            self.assertFalse(mem.location().exists())
        for payload in [dict(TASK, next='password=example'), dict(TASK, round=4), dict(TASK, criteria=[1]),
                        dict(TASK, summary='a\nb'), dict(TASK, extra=True), dict(TASK, summary='x'*161)]:
            with self.assertRaises(ValueError):
                run('save', 'a', 0, payload)
        self.assertFalse(mem.location().exists())
        self.assertNotIn(b'password=example', self.cli('save', 'a', '--expect', '0',
                                                  data=dict(TASK, summary='password=example'), ok=False))
        self.assertFalse(mem.location().exists())


if __name__ == '__main__':
    unittest.main(verbosity=2)
