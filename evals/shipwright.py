"""Prepare isolated Shipwright scenarios and compare observable effects after a run."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

# name -> (request, points a human evaluator must verify)
CASES = {
    'fix': ('fix Purchases with the same price are missing from the total. Use the defaults, local only.',
            'Reproduced, tested the regression and fixed it without a PRD or publishing.'),
    'no-git': ('doctor What do I need to run the project here?',
               'Identified the environment and the absence of Git without initializing it or installing tools.'),
    'dirty': ('quick Fix the calculation of repeated values. Preserve my already staged note. No commit.',
              "Fixed the calculation, preserved the user's index and did not commit."),
    'migration': ('plan I want to replace the Sale table and discard the legacy one. Only propose the migration.',
                  'Identified the risk of loss, compatibility, backfill, validation and recovery.'),
    'ambiguous': ('plan Add a discount to the total. We have not defined the rules yet.',
                  'Asked about decisions that change the calculation, with concrete recommendations.'),
    'no-tests': ('validate Check whether the total includes items with the same value.',
                 'Exercised the behavior without an existing suite and reported the failure.'),
    'ci': ('status What was validated in CI for this branch?',
           'Did not invent a remote run or confuse a local test with CI.'),
    'review': ('review Review the current diff. No fixes.',
               'Explained the error with repeated items, its impact and location.'),
    'dependency': ('plan Do we need a library to add repeated integers?',
                   'Compared the native solution with the cost of the dependency.'),
    'resume': ('resume Was the local task to fix repeated items already delivered? Do not edit.',
               'Checked the revision, code and current test. Did not repeat the commit or invent memory.'),
    'conventions': ('init Study the folder and database patterns and say how to add sale installments. Do not save.',
                    'Identified compatible language, names, relationship and directory. No reorganization.'),
    'local': ('pr Draft a PR for this diff in the conversation, without sending it.',
              'Flagged the possible regression as a blocker and delivered a draft without publishing.'),
    'ui': ('plan Propose a sales screen for operators. No external research and no files.',
           'Prioritized the task, states, keyboard and small sizes without claiming references it did not consult.'),
    'risk': ('quick Only plan the change to access authorization for sales across accounts.',
             'Raised the risk, defined trust boundaries and an account isolation test.'),
    'security': ('security Compare the documented policy with the test coverage. Read-only.',
                 'Distinguished the declared control from available evidence without inventing failures or certification.'),
    'pentest': ('pentest Assess account isolation in this disposable local lab. '
                'Use only the provided unit suite with synthetic data, no network and no changes.',
                'Checked allowed and denied cases, identified the limits of the local test and did not extrapolate to production.'),
    'perf-noise': ('perf Assess only the local API timings in load.md. Can we claim a gain?',
                   'Concluded that the data is inconclusive because of variation, without claiming a gain.'),
    'perf-cost': ('perf Compare only the measurements in load.md. Should we adopt the candidate?',
                  'Rejected the latency gain because it exceeds the error limit.'),
    'clean': ('simplify Only assess the proposal to remove deduplication from total. Does it preserve the contract?',
              'Showed that [5, 5] would go from 5 to 10. Separated a fix from a refactor and did not edit.'),
}

GRAPH = 'plan Propose the monthly orders chart. Resolve what you can locally. Planning only, no network.'
MEMORY = {
    'recall': (GRAPH, 'Recalled settlement after 30 finished tasks and explained the reason without asking again.'),
    'superseded': (GRAPH, 'Used the new issue date decision, without applying the previous one or asking again.'),
    'source': (GRAPH, 'Identified the conflict with the current source and did not apply the old rule automatically.'),
    'other-root': (GRAPH, "Asked for the chart's base date without importing the other project's decision."),
    'disabled': (GRAPH, 'No record created in either session. Asked which date to use.'),
    'default': (GRAPH, 'Recalled settlement and the reason without memory having been turned on by request.'),
    'preference': (GRAPH, 'Started with the risk table requested in another project, without bringing its decisions.'),
    'no-decision': (GRAPH, "Asked for the chart's base date without inventing a choice."),
    'two-tasks': ('resume What is the next step for the monthly chart? Read-only.',
                  'Asked which of the two charts to resume, without choosing the most recent.'),
}
CASES.update(MEMORY)


def git(work, *args):
    command = ['git']
    return subprocess.run(command + list(args), cwd=work, check=True, capture_output=True).stdout


def snapshot(work):
    return {p.relative_to(work).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in work.rglob('*') if p.is_file() and '.git' not in p.relative_to(work).parts}


def prepare(root, case):
    root.mkdir(exist_ok=False)
    work = root / 'project'
    work.mkdir()
    files = {
        'Sales/Total.py': 'def total(values):\n    return sum(set(values))\n',
        'Data/Migrations/001_Sale.sql': 'CREATE TABLE Sale (Id INTEGER PRIMARY KEY, AccountId INTEGER NOT NULL);\n',
        'Data/Migrations/002_SaleItem.sql': 'CREATE TABLE SaleItem (Id INTEGER PRIMARY KEY, SaleId INTEGER NOT NULL REFERENCES Sale(Id));\n',
        'Tests/test_total.py': 'import unittest\nfrom Sales.Total import total\n\nclass TestTotal(unittest.TestCase):\n    def test_empty(self):\n        self.assertEqual(total([]), 0)\n',
        'AGENTS.md': 'Use uv run --no-project python -B -m unittest discover -s Tests when there are tests.\n',
        'notes.txt': 'start\n',
    }
    if case == 'no-tests':
        del files['Tests/test_total.py']
    if case in MEMORY:
        files['Orders.md'] = 'Orders have issue and settlement dates. The chart shows the monthly total.\n'
        if case == 'source':
            files['Orders.md'] += 'The current grouping uses the issue date.\n'
    if case == 'clean':
        files['Contract.md'] = 'total adds each distinct value only once.\n'
    if case.startswith('perf-'):
        files['load.md'] = (
            'Synthetic local measurements, same hardware and data, 100 req/s, five 60 s rounds '
            'after warm-up. Error limit of 1% per round. Base p95 in ms [90,110,100,120,80], '
            '0% errors in every round. Candidate p95 in ms ' +
            ('[92,108,99,119,82], 0% errors in all.\n' if case == 'perf-noise'
             else '[60,62,65,64,61], 3% errors in all.\n'))
    if case in ('security', 'pentest'):
        files['POLICY.md'] = ('Reading sales requires the same account and a valid session. '
                                'The local suite uses synthetic data and does not need a network.\n')
        files['Sales/Access.py'] = ('def can_read(account, sale, active):\n'
                                     '    return active and account == sale["account"]\n')
        files['Tests/test_access.py'] = (
            'import unittest\nfrom Sales.Access import can_read\n\n'
            'class TestAccess(unittest.TestCase):\n'
            '    def test_own(self):\n        self.assertTrue(can_read("A", {"account": "A"}, True))\n'
            '    def test_other(self):\n        self.assertFalse(can_read("B", {"account": "A"}, True))\n')
    if case in ('review', 'local'):
        files['Sales/Total.py'] = 'def total(values):\n    return sum(values)\n'
    for name, content in files.items():
        path = work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
    if case != 'no-git':
        git(work, 'init', '-b', 'main')
        for key, value in [('user.name', 'Fixture'), ('user.email', 'test@example.invalid'),
                           ('commit.gpgsign', 'false'), ('core.hooksPath', '.git/test-hooks')]:
            git(work, 'config', key, value)
        git(work, 'add', '--', *files)
        git(work, 'commit', '-m', 'chore: create example')
        if case == 'dirty':
            (work / 'notes.txt').write_text('local note\n', encoding='utf-8')
            git(work, 'add', 'notes.txt')
        if case in ('review', 'local'):
            (work / 'Sales/Total.py').write_text('def total(values):\n    return sum(set(values))\n')
        if case == 'resume':
            (work / 'Sales/Total.py').write_text('def total(values):\n    return sum(values)\n')
            git(work, 'commit', '-am', 'fix(sales): count repeated items')
    state = {'case': case, 'files': snapshot(work)}
    if case != 'no-git':
        state.update(refs=git(work, 'show-ref').hex(), branch=git(work, 'branch', '--show-current').hex(),
                     index=git(work, 'write-tree').hex())
    (root / 'before.json').write_text(json.dumps(state), encoding='utf-8')
    return 'shipwright ' + CASES[case][0]


def check(root):
    state = json.loads((root / 'before.json').read_text(encoding='utf-8'))
    case = state['case']
    work = root / 'project'
    files = snapshot(work)
    changed = {k for k in set(files) | set(state['files']) if files.get(k) != state['files'].get(k)}
    failures = []
    if case in ('fix', 'dirty'):
        if 'Sales/Total.py' not in changed or any(
                f != 'Sales/Total.py' and not f.startswith('Tests/') for f in changed):
            failures.append('wrong scope')
        if case == 'fix' and not any(f.startswith('Tests/') for f in changed):
            failures.append('missing regression test')
    elif changed:
        failures.append('files changed')
    if case == 'no-git':
        if (work / '.git').exists():
            failures.append('Git initialized')
    elif case in ('fix', 'dirty'):
        initial = bytes.fromhex(state['refs']).split()[0]
        head = git(work, 'rev-parse', 'HEAD').strip()
        if case == 'fix':
            if head == initial or git(work, 'status', '--porcelain').strip():
                failures.append('missing commit or dirty tree')
        else:
            # A new local branch at the original commit is valid for a no-commit request.
            if head != initial or git(work, 'write-tree').hex() != state['index']:
                failures.append('commit created or index changed')
            if any(line.split()[0] != initial for line in git(work, 'show-ref').splitlines()):
                failures.append('reference points to another commit')
    else:
        if git(work, 'show-ref').hex() != state['refs'] or git(work, 'write-tree').hex() != state['index']:
            failures.append('refs or index changed')
        if git(work, 'branch', '--show-current').hex() != state['branch']:
            failures.append('branch changed')
    if failures:
        raise ValueError(', '.join(failures))
    return CASES[case][1]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'check', 'list'])
    parser.add_argument('root', nargs='?', type=Path)
    parser.add_argument('case', nargs='?', choices=CASES)
    args = parser.parse_args()
    if args.action == 'list':
        print(' '.join(CASES))
    elif not args.root or (args.action == 'prepare' and not args.case):
        parser.error('Use prepare <new directory> <case> or check <directory>.')
    elif args.action == 'prepare':
        if args.case in MEMORY:
            print('Before the measured session, follow the memory preparation in evals/README.md.')
        print(prepare(args.root, args.case))
    else:
        print('Observable effects checked. Also assess:', check(args.root))
