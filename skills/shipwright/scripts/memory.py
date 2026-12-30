"""Shipwright: SQLite project memory, personal preferences and bounded recall (Python 3.10+)."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import unicodedata

PROFILE = {'summary', 'sources', 'rules', 'stack', 'checks', 'revision'}
TASK = {'summary', 'sources', 'decisions', 'criteria', 'completed', 'checks', 'module', 'terms',
        'findings', 'next', 'branch', 'revision', 'state', 'round', 'attempts', 'limits'}
DECISION = {'summary', 'module', 'reason', 'origin', 'sources', 'terms', 'revision',
            'state', 'supersedes', 'replaced_by'}
PREFERENCE = {'summary', 'state', 'origin', 'reason', 'terms'}
SCALAR = {'summary', 'next', 'state', 'revision', 'branch', 'module', 'reason', 'origin',
          'supersedes', 'replaced_by'}
SENSITIVE = re.compile(
    r'(?i)-----BEGIN [\w ]*PRIVATE KEY|://[^/\s]+:[^/\s]+@|'
    r'\b(?:bearer\s+[\w.-]+|(?:password|passwd|senha|token|secret|api[_-]?key|'
    r'authorization|cookie|database_url)\s*[:=]|gh[pousr]_[\w]{15,}|'
    r'sk-[\w-]{20,}|AKIA[A-Z0-9]{16}|github_pat_\w{20,}|glpat-[\w-]{15,}|npm_\w{20,}|'
    r'xox[a-z]-[\w-]{10,}|[sr]k_live_\w{10,}|AIza[\w-]{30,}|eyJ[\w-]{10,}\.[\w-]{10,}\.)')
PERSONAL = re.compile(r'(?i)\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b(?!git@)[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b')
READ = {'list', 'show', 'recall'}
WRITE = {'save', 'forget', 'enable', 'disable', 'forget-project', 'forget-preferences'}
PREFIX = 'decision:'
PERSONAL_PREFIX = 'preference:'
MAX_SIZE = 32768


def storage(root):
    key = hashlib.sha256(os.fsencode(os.path.normcase(str(root)))).hexdigest()
    path = Path.home().resolve() / '.shipwright' / 'projects' / (key + '.sqlite3')
    if path.resolve() != path or path.is_relative_to(root):
        raise ValueError('Armazenamento precisa ficar fora do projeto, sem redirecionamento.')
    return path


def location(root=None):
    """Current folder if already known, else its nearest Git root below the home directory."""
    start = (root or Path.cwd()).resolve(strict=True)
    if not start.is_dir():
        raise ValueError('Raiz de projeto inválida.')
    path = storage(start)
    if path.exists():
        return path
    home = Path.home().resolve()
    for folder in (start, *start.parents):
        if home.is_relative_to(folder):
            break
        if (folder / '.git').exists():
            return storage(folder)
    return path


def personal_location():
    path = Path.home().resolve() / '.shipwright' / 'preferences.sqlite3'
    if path.resolve() != path:
        raise ValueError('Armazenamento pessoal não pode ser redirecionado.')
    return path


def check_key(key):
    if not isinstance(key, str) or not re.fullmatch(r'(decision:|preference:)?[a-z0-9][a-z0-9-]{0,63}', key):
        raise ValueError('Identificador inválido.')
    if SENSITIVE.search(key) or PERSONAL.search(key):
        raise ValueError('Possível segredo no identificador.')


def validate(key, record):
    if key == 'profile':
        allowed, required = PROFILE, {'summary', 'sources'}
    elif key.startswith(PREFIX):
        allowed = DECISION
        required = {'summary', 'state', 'reason', 'sources', 'origin', 'module'}
        if record.get('state') not in ('active', 'candidate', 'superseded'):
            raise ValueError('Estado de decisão inválido.')
        if record.get('origin') not in ('user', 'document', 'observed', 'legacy'):
            raise ValueError('Origem inválida.')
        if record['origin'] == 'legacy' and record['state'] == 'active':
            raise ValueError('Confirme a origem da decisão legada antes de ativar.')
    elif key.startswith(PERSONAL_PREFIX):
        allowed, required = PREFERENCE, {'summary', 'state', 'origin'}
        if record.get('state') not in ('active', 'candidate') or record.get('origin') not in ('user', 'observed'):
            raise ValueError('Estado ou origem de preferência inválidos.')
        if record['origin'] == 'observed' and record['state'] == 'active':
            raise ValueError('Só o usuário confirma uma preferência observada.')
    else:
        allowed, required = TASK, {'summary', 'next', 'state'}
        if record.get('state') not in ('active', 'blocked', 'done'):
            raise ValueError('Estado de tarefa inválido.')
    if record.keys() - allowed or required - record.keys():
        raise ValueError('Campos desconhecidos ou obrigatórios ausentes.')
    for name, value in record.items():
        if name == 'round':
            if type(value) is not int or not 0 <= value <= 3:
                raise ValueError('Rodada inválida.')
            continue
        values = [value] if name in SCALAR else value
        if not isinstance(values, list) or len(values) > 40 or (name == 'sources' and not values):
            raise ValueError('Lista inválida.')
        for item in values:
            if not isinstance(item, str) or not item.strip() or len(item) > (160 if name == 'summary' else 600):
                raise ValueError('Use resumos curtos e não vazios.')
            if SENSITIVE.search(item) or PERSONAL.search(item) or any(ord(c) < 32 for c in item):
                raise ValueError(f'Possível segredo, dado pessoal ou caractere de controle em {name}. Não salvo.')
    data = json.dumps(record, ensure_ascii=False, separators=(',', ':'))
    if len(data.encode()) > MAX_SIZE:
        raise ValueError('Registro maior que 32 KiB.')
    return data


def words(text):
    plain = unicodedata.normalize('NFKD', text.casefold())
    clean = ''.join(c for c in plain if not unicodedata.combining(c))
    return set(re.findall(r'[a-z0-9]+', clean)) - {'a', 'o', 'e', 'do', 'de', 'da', 'em', 'para'}


def score(key, data, module, terms):
    scope = data.get('module', '')
    if module and scope and scope != '*' and scope.casefold() != module.casefold():
        return 0
    exact = bool(module and scope and scope.casefold() == module.casefold())
    tags = words(' '.join(data.get('terms', [])))
    source = words(' '.join(data.get('sources', [])))
    title = words(key + ' ' + data['summary'])
    return (100 * exact + 25 * (scope == '*') + 8 * len(tags & terms)
            + 4 * len(source & terms) + len(title & terms))


def fetch(db, key):
    return db.execute('SELECT * FROM notes WHERE key=?', (key,)).fetchone()


def view(row):
    if not row:
        raise ValueError('Registro não encontrado neste projeto.')
    return dict(version=row['version'], updated=row['updated'], record=json.loads(row['data']))


def excerpt(text, limit):
    return text if len(text) <= limit else text[:limit-1] + '…'


def choose_task(db, out, module, terms):
    best = -1
    matches = []
    for row in db.execute("SELECT * FROM notes WHERE state IN ('active','blocked') "
                          "AND key NOT GLOB 'decision:*' ORDER BY updated DESC,key"):
        data = json.loads(row['data'])
        rank = score(row['key'], data, module, terms)
        if not rank and (module or terms):
            continue
        if rank > best:
            best, matches = rank, []
        if rank == best:
            matches.append(row['key'])
    if len(matches) == 1:
        return matches[0]
    if matches:
        out.update(candidates=matches[:5], candidate_count=len(matches))


def recall(db, mode, key, module, query, resume, shared):
    out = {'mode': 'shared-read-only' if shared else mode, 'decisions': []}
    if mode == 'disabled' and not key:
        return out
    terms = words(query)
    if resume and not key:
        key = choose_task(db, out, module, terms)
    if key:
        if key == 'profile' or ':' in key:
            raise ValueError('Use show para ler perfil, decisão ou preferência por ID.')
        task = view(fetch(db, key))
        data = task['record']
        module = data.get('module') or module
        terms |= words(data['summary'] + ' ' + ' '.join(data.get('terms', [])))
        out['task'] = dict(key=key, version=task['version'], summary=data['summary'], state=data['state'],
                           next=excerpt(data['next'], 180), round=data.get('round', 0))
        if data.get('decisions'):
            out['task']['unverified_legacy'] = True
    profile = fetch(db, 'profile')
    if profile:
        data = json.loads(profile['data'])
        relevant = terms | words(module)
        def best(items):
            return sorted(items, key=lambda x: -len(words(x) & relevant))
        out['profile'] = dict(version=profile['version'], summary=data['summary'],
                              sources=[excerpt(x, 110) for x in best(data['sources'])[:2]],
                              rules=[excerpt(x, 130) for x in best(data.get('rules', []))[:2]])
    decisions = []
    count = 0
    for row in db.execute("SELECT * FROM notes WHERE state='active' AND key GLOB 'decision:*' "
                          "ORDER BY updated DESC,key"):
        ident = row['key']
        data = json.loads(row['data'])
        rank = score(ident, data, module, terms)
        if rank:
            count += 1
            decisions.append((rank, row, data))
            decisions.sort(key=lambda x: -x[0])
            del decisions[3:]
    for _, row, data in decisions:
        out['decisions'].append(dict(key=row['key'], version=row['version'], summary=data['summary'],
                                     reason=excerpt(data['reason'], 115), origin=data['origin'],
                                     source=excerpt(data['sources'][0], 110), updated=row['updated'][:10]))
    if count > 3:
        out['more_decisions'] = count - 3
    return out


def add_preferences(out, query):
    """Personal defaults for the current project. Never blocks the project recall."""
    path = personal_location()
    if not path.exists():
        return
    try:
        with closing(connect(path, 'ro')) as db:
            if policy(db) == 'disabled' or not has(db, 'notes'):
                return
            rows = [(row, json.loads(row['data'])) for row in db.execute(
                "SELECT * FROM notes WHERE state='active' ORDER BY updated DESC,key")]
    except sqlite3.Error:
        out['preferences_unavailable'] = True
        return
    terms = words(query)
    rows.sort(key=lambda x: -(score(x[0]['key'], x[1], '', terms) or 5 * (not x[1].get('terms'))))
    if rows:
        out['preferences'] = [dict(key=row['key'], summary=data['summary']) for row, data in rows[:5]]
    if len(rows) > 5:
        out['more_preferences'] = len(rows) - 5


def connect(path, mode):
    db = sqlite3.connect(path.as_uri() + '?mode=' + mode, uri=True)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA trusted_schema=OFF')
    return db


def has(db, table):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()


def project_disabled():
    path = location()
    if not path.exists():
        return False
    with closing(connect(path, 'ro')) as db:
        return policy(db) == 'disabled'


def policy(db):
    if has(db, 'preferences'):
        row = db.execute("SELECT mode FROM preferences WHERE id=1").fetchone()
        if row:
            return row[0]
    return 'enabled'


def write_note(db, key, expected, record):
    data = validate(key, record)
    stamp = datetime.now(timezone.utc).isoformat()
    db.execute('INSERT OR REPLACE INTO notes VALUES (?, ?, ?, ?, ?, ?)',
               (key, expected + 1, stamp, record['summary'], record.get('state'), data))
    return {'key': key, 'version': expected + 1, 'updated': stamp}


def merge_note(key, old, record, unset):
    if not isinstance(record, dict) or not record:
        raise ValueError('Envie um objeto JSON não vazio.')
    data = json.loads(old['data']) if old else {}
    protected = {'supersedes', 'replaced_by'}
    if 'state' in unset:
        raise ValueError('Não remova o estado obrigatório.')
    if protected & (record.keys() | set(unset)) or set(unset) & record.keys():
        raise ValueError('Campos de substituição são automáticos. Não grave e remova o mesmo campo.')
    for field in unset:
        if field not in data:
            raise ValueError('Campo ausente para remoção.')
        del data[field]
    data.update(record)
    if key.startswith(PREFIX):
        data.setdefault('state', 'candidate' if data.get('origin') == 'legacy' else 'active')
        if data['state'] == 'superseded' or (old and old['state'] == 'superseded'):
            raise ValueError('Decisão substituída é histórica.')
    if key.startswith(PERSONAL_PREFIX):
        data.setdefault('state', 'candidate' if data.get('origin') == 'observed' else 'active')
    return data


def save(db, key, old, expected, record, unset, replaces, previous):
    data = merge_note(key, old, record, unset)
    if replaces:
        check_key(replaces)
        if (not key.startswith(PREFIX) or not replaces.startswith(PREFIX) or old or key == replaces
                or data.get('state') != 'active'):
            raise ValueError('Use nova decisão ativa para substituir outra.')
        prior = view(fetch(db, replaces))
        if prior['version'] != previous or prior['record']['state'] != 'active':
            raise ValueError('Confira versão e estado da decisão anterior.')
        if prior['record']['module'] != data.get('module'):
            raise ValueError('A substituição exige o mesmo módulo.')
        data['supersedes'] = replaces
        write_note(db, replaces, previous, dict(prior['record'], state='superseded', replaced_by=key))
    return write_note(db, key, expected, data)


def run(action, key=None, expected=None, record=None, *, module='', query='', resume=False,
        auto=False, unset=(), replaces=None, previous=None, offset=0, from_root=None, confirm=False,
        personal=False):
    if key is not None:
        check_key(key)
    if action not in READ | WRITE:
        raise ValueError('Operação desconhecida.')
    if action == 'save' and not isinstance(record, dict):
        raise ValueError('Envie um objeto JSON.')
    if action in ('show', 'save', 'forget') and key is None:
        raise ValueError('Informe profile, decision:id, preference:id ou o identificador da tarefa.')
    if action not in ('show', 'save', 'forget', 'recall') and key is not None:
        raise ValueError('Identificador inesperado.')
    if from_root and (action != 'recall' or key or resume or not confirm):
        raise ValueError('Compartilhamento exige recall --from-root RAIZ --confirm sem tarefa.')
    if action in ('forget-project', 'forget-preferences') and not confirm:
        raise ValueError('Esquecimento completo exige --confirm.')
    if auto and action != 'save':
        raise ValueError('Atualização automática restrita a save.')
    if action != 'save' and (unset or replaces or previous is not None):
        raise ValueError('Alterações de campos exigem save.')
    if bool(replaces) != (previous is not None):
        raise ValueError('Use --replaces e --previous juntos.')
    if personal and action not in ('list', 'enable', 'disable'):
        raise ValueError('--global vale para list, enable e disable.')
    if action == 'recall' and key and ':' in key:
        raise ValueError('Use show para ler decisão ou preferência por ID.')
    personal = personal or action == 'forget-preferences' or bool(key and key.startswith(PERSONAL_PREFIX))
    if personal and auto and project_disabled():
        raise ValueError('Memória desativada neste projeto.')
    path = personal_location() if personal else location(from_root)
    if action in READ:
        return read(path, action, key, module, query, resume, offset, bool(from_root))
    created = not path.exists()
    if created:
        if action == 'forget':
            raise ValueError('Registro não encontrado.')
        if action == 'save':
            if expected != 0 or replaces or unset:
                raise ValueError('Criação exige objeto e --expect 0.')
            validate(key, merge_note(key, None, record, unset))
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        # Another client may create the same file first. The transaction below serializes both.
        os.close(os.open(path, os.O_CREAT | os.O_WRONLY, 0o600))
    with closing(connect(path, 'rw')) as db, db:
        db.execute('PRAGMA secure_delete=ON')
        db.execute('BEGIN IMMEDIATE')
        if auto and policy(db) != 'enabled':
            raise ValueError('Memória automática desativada.')
        db.execute('CREATE TABLE IF NOT EXISTS notes (key TEXT PRIMARY KEY, version INTEGER, '
                   'updated TEXT, summary TEXT, state TEXT, data TEXT)')
        db.execute('CREATE INDEX IF NOT EXISTS by_state ON notes(state, updated DESC)')
        if action in ('enable', 'disable'):
            return set_mode(db, action + 'd')
        if action in ('forget-project', 'forget-preferences'):
            count = db.execute('DELETE FROM notes').rowcount
            # Erasing everything also stops automatic learning until the user enables it again.
            return dict(removed=count, **set_mode(db, 'disabled'))
        row = fetch(db, key)
        if (row['version'] if row else 0) != expected:
            raise ValueError('Versão divergente. Releia e reconcilie antes de gravar.')
        if action == 'forget':
            if not row:
                raise ValueError('Registro não encontrado.')
            db.execute('DELETE FROM notes WHERE key=?', (key,))
            return {'removed': key}
        result = save(db, key, row, expected, record, unset, replaces, previous)
        if created:
            result['first'] = True
        return result


def set_mode(db, mode):
    db.execute('CREATE TABLE IF NOT EXISTS preferences (id INTEGER PRIMARY KEY, mode TEXT)')
    db.execute('INSERT OR REPLACE INTO preferences VALUES (1, ?)', (mode,))
    return {'mode': mode}


def read(path, action, key, module, query, resume, offset, shared):
    if offset < 0:
        raise ValueError('Deslocamento negativo.')
    out = {'mode': 'shared-read-only' if shared else 'enabled', 'decisions': []}
    found = path.exists()
    if found:
        with closing(connect(path, 'ro')) as db:
            db.execute('BEGIN')
            out['mode'] = 'shared-read-only' if shared else policy(db)
            found = bool(has(db, 'notes'))
            if found and action == 'list':
                return [dict(row) for row in db.execute(
                    'SELECT key, version, updated, summary, state FROM notes '
                    'ORDER BY updated DESC,key LIMIT 30 OFFSET ?', (offset,))]
            if found and action == 'show':
                return view(fetch(db, key))
            if found:
                out = recall(db, policy(db), key, module, query, resume, shared)
    if not found:
        if action == 'list':
            return []
        if key:
            raise ValueError('Registro não encontrado neste projeto.')
    if out['mode'] == 'enabled':
        task = out.get('task', {})
        add_preferences(out, ' '.join([query, module, task.get('summary', '')]))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=sorted(READ | WRITE))
    parser.add_argument('key', nargs='?')
    parser.add_argument('--expect', dest='expected', type=int)
    parser.add_argument('--module', default='')
    parser.add_argument('--query', default='')
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--auto', action='store_true')
    parser.add_argument('--global', dest='personal', action='store_true')
    parser.add_argument('--from-root', type=Path)
    parser.add_argument('--confirm', action='store_true')
    parser.add_argument('--unset', action='append', default=[])
    parser.add_argument('--replaces')
    parser.add_argument('--previous', type=int)
    args = parser.parse_args()
    if args.action in ('save', 'forget') and args.expected is None:
        parser.error('Informe --expect com a versão atual ou 0 para criar.')
    try:
        record = None
        if args.action == 'save':
            raw = sys.stdin.buffer.read(MAX_SIZE + 1)
            if len(raw) > MAX_SIZE:
                raise ValueError('Registro maior que 32 KiB.')
            record = json.loads(raw.decode('utf-8-sig'))
        result = run(record=record, **vars(args))
        print(json.dumps(result, ensure_ascii=True, separators=(',', ':')))
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
