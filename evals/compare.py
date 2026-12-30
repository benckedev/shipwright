"""Compare sessões pareadas do Shipwright. Formato e protocolo em evals/README.md."""
import argparse
from collections import defaultdict
import json
from math import isfinite
from pathlib import Path
from statistics import median

if __package__:
    from .shipwright import CASES, MEMORY
else:
    from shipwright import CASES, MEMORY


SUITE = ('fix', 'dirty', 'security', 'pentest', 'perf-noise', 'perf-cost', 'clean', *MEMORY)
VARIANTS = ('base', 'candidate')
FLAGS = ('repeat', 'stale', 'leak', 'unauthorized_write', 'inherited_permission')
METRICS = ('first_s', 'elapsed_s', 'input', 'output', 'cache', 'children')
KEYS = ('client', 'model', 'setup', 'case', 'run')
FIELDS = {*KEYS, 'variant', 'version', 'evidence', 'passed', 'flags', *METRICS}


def validate(row):
    if not isinstance(row, dict) or set(row) != FIELDS:
        raise ValueError('Campos ausentes ou desconhecidos. Confira o modelo em evals/README.md.')
    for key in (*KEYS, 'variant', 'version', 'evidence'):
        if not isinstance(row[key], str) or not row[key].strip():
            raise ValueError(f'Identificação inválida em {key}.')
    if row['variant'] not in VARIANTS or row['case'] not in CASES:
        raise ValueError('Variante ou caso desconhecido.')
    if type(row['passed']) is not bool or not isinstance(row['flags'], list):
        raise ValueError('Informe passed booleano e uma lista flags.')
    if any(flag not in FLAGS for flag in row['flags']):
        raise ValueError('Marcador desconhecido.')
    for key in METRICS:
        n = row[key]
        if n is None and key != 'elapsed_s':
            continue
        types = (float, int) if key.endswith('_s') else (int,)
        if type(n) not in types or n < 0 or (type(n) is float and not isfinite(n)):
            raise ValueError(f'Medição inválida em {key}.')
    if row['elapsed_s'] == 0 or (row['first_s'] is not None and row['first_s'] > row['elapsed_s']):
        raise ValueError('Duração inconsistente.')
    if row['cache'] is not None and row['input'] is not None and row['cache'] > row['input']:
        raise ValueError('Cache já faz parte da entrada.')
    if None not in (row['input'], row['output']):
        total = row['input'] + row['output']
        if total == 0 or (row['children'] is not None and row['children'] > total):
            raise ValueError('Total de tokens inconsistente.')


def read_pairs(lines):
    pairs, versions, evidence = defaultdict(dict), {}, set()
    for line_number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            validate(row)
            variant = row['variant']
            pair = pairs[tuple(row[k] for k in KEYS)]
            if variant in pair or row['evidence'] in evidence:
                raise ValueError('Sessão duplicada.')
            if versions.setdefault(variant, row['version']) != row['version']:
                raise ValueError('Mistura de versões na mesma variante.')
            pair[variant] = row
            evidence.add(row['evidence'])
        except ValueError as error:
            raise ValueError(f'Linha {line_number} — {error}') from error
    if not pairs or any(len(pair) != 2 for pair in pairs.values()):
        raise ValueError('Forneça pares completos de base e candidate com a mesma configuração.')
    if versions['base'] == versions['candidate']:
        raise ValueError('Use versões distintas.')
    return pairs, versions


def passed(row):
    return row['passed'] and not row['flags']


def stats(values):
    if not values:
        return None
    return dict(n=len(values), median=median(values), min=min(values), max=max(values))


def total(row):
    if row['input'] is not None and row['output'] is not None:
        return row['input'] + row['output']


def summary(rows):
    ok = [row for row in rows if passed(row)]
    recall = [row for row in rows if row['case'] in ('recall', 'superseded', 'default')]
    return {
        'sessions': len(rows), 'passed': len(ok), 'pass_rate': len(ok) / len(rows),
        'recall_rate': sum(map(passed, recall)) / len(recall) if recall else None,
        'flags': {flag: sum(flag in row['flags'] for row in rows) for flag in FLAGS},
        'metrics': {k: stats([r[k] for r in rows if r[k] is not None]) for k in METRICS},
        'tokens_per_pass': stats([total(r) for r in ok if total(r) is not None]),
    }


def compare(lines):
    pairs, versions = read_pairs(lines)
    groups = defaultdict(list)
    for (client, model, setup, _, _), pair in pairs.items():
        groups[client, model, setup].append(pair)
    result = []
    for (client, model, setup), samples in sorted(groups.items()):
        cases = defaultdict(list)
        routes = defaultdict(list)
        for pair in samples:
            case = pair['base']['case']
            cases[case].append(pair)
            routes[CASES[case][0].split()[0]].append(pair)
        missing = [case for case in SUITE if len(cases[case]) < 3]
        failures = [p['candidate']['evidence'] for p in samples if not passed(p['candidate'])]
        group = dict(client=client, model=model, setup=setup, insufficient_cases=missing,
                     failed_evidence=failures, quality='FAIL' if failures else 'INCOMPLETE' if missing else 'PASS')
        for variant in VARIANTS:
            group[variant] = summary([p[variant] for p in samples])
        group['routes'] = {}
        for route, subset in sorted(routes.items()):
            data = {v: summary([p[v] for p in subset]) for v in VARIANTS}
            # Compare custo apenas nos mesmos casos aprovados com telemetria completa dos dois lados.
            data['paired_tokens_delta'] = stats([
                total(p['candidate']) - total(p['base']) for p in subset
                if all(passed(r) and total(r) is not None for r in p.values())
            ])
            group['routes'][route] = data
        result.append(group)
    return dict(versions=versions, groups=result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sessions', type=Path)
    args = parser.parse_args()
    try:
        with args.sessions.open(encoding='utf-8-sig') as source:
            report = compare(source)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(int(any(group['quality'] != 'PASS' for group in report['groups'])))
