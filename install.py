# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Install Shipwright for the current user. Windows and macOS, Python 3.11+."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

if sys.version_info < (3, 11):
    sys.exit('Use Python 3.11+ ou instale o uv em https://docs.astral.sh/uv/.')
import tomllib

HERE = Path(__file__).resolve().parent
SOURCE = HERE if (HERE / 'SKILL.md').is_file() else HERE / 'skills/shipwright'
CLIENTS = {'codex': ('CODEX_HOME', '.codex'), 'claude': ('CLAUDE_CONFIG_DIR', '.claude')}
STATE = '.shipwright-install.json'
READ_ONLY = {'appsec', 'supply_chain', 'pentest', 'reviewer', 'release', 'qa'}


def commands(source):
    data = json.loads((source / 'assets/commands.json').read_text(encoding='utf-8'))
    if not data or any(not re.fullmatch('[a-z][a-z0-9-]*', name) for name in data):
        raise ValueError('Nomes de atalhos inválidos.')
    return data


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def shortcut(command, summary, client='codex'):
    name = f'shipwright-{command}'
    if client == 'claude':
        guide = f"""---
name: {name}
description: {quote(summary)}
disable-model-invocation: true
---

Leia a skill principal em `${{CLAUDE_SKILL_DIR}}/../shipwright/SKILL.md`.
Execute somente a rota `{command}` com o pedido abaixo. Resolva as referências a partir
da pasta da skill principal. Preserve os limites e as autorizações do usuário.

$ARGUMENTS
"""
        return {'SKILL.md': guide.encode()}
    label = 'PR' if command == 'pr' else command.capitalize()
    guide = f"""---
name: {name}
description: "Atalho para $shipwright {command}. {summary}."
---

Leia a [skill principal](../shipwright/SKILL.md) a partir da pasta deste atalho.
Execute a rota `{command}` como se o usuário tivesse escrito `$shipwright {command}`,
preservando o restante do pedido, seus limites e as autorizações da conversa.
Resolva as referências da skill principal a partir da pasta dela.
"""
    metadata = f"""interface:
  display_name: "Shipwright · {label}"
  short_description: "{summary}"
  default_prompt: "Use ${name} para {summary[0].lower() + summary[1:]}."
"""
    return {'SKILL.md': guide.encode(), 'agents/openai.yaml': metadata.encode()}


def bundle(source, client):
    """Build a relative file map without modifying either profile."""
    if client not in CLIENTS:
        raise ValueError('Cliente desconhecido.')
    base = 'skills/shipwright/'
    guide = (source / 'SKILL.md').read_text(encoding='utf-8')
    routes = commands(source)
    if set(re.findall(r'^\| `([a-z]+)` \|', guide, re.M)) != set(routes):
        raise ValueError('Atalhos e comandos da skill divergentes.')
    files = {}
    for folder, pattern in [('references', '*.md'), ('assets', '*.json'), ('scripts', '*.py')]:
        for path in sorted((source / folder).glob(pattern)):
            data = path.read_bytes()
            if client == 'claude' and folder == 'references':
                data = data.replace(b'$shipwright', b'/shipwright')
            files[base + folder + '/' + path.name] = data
    if client == 'codex':
        files[base + 'agents/openai.yaml'] = (source / 'agents/openai.yaml').read_bytes()
    else:
        guide = guide.replace('$shipwright', '/shipwright')
    for path in sorted((source / 'agents').glob('shipwright_*.toml')):
        raw = path.read_bytes()
        agent = tomllib.loads(raw.decode('utf-8'))
        if agent['name'] != path.stem or not re.fullmatch('shipwright_[a-z_]+', path.stem):
            raise ValueError(f'Agente inválido: {path.name}')
        if client == 'codex':
            files['agents/' + path.name] = raw
            files[base + 'agents/' + path.name] = raw
        else:
            role = path.stem.removeprefix('shipwright_')
            name = path.stem.replace('_', '-')
            tools = 'tools: Read, Grep, Glob\n' if role in READ_ONLY else ''
            body = agent['developer_instructions'].strip()
            files[f'agents/{name}.md'] = (
                f"---\nname: {name}\ndescription: {quote(agent['description'])}\n"
                f"{tools}---\n\n{body}\n").encode()
            guide = guide.replace('agents/' + path.name, f'../../agents/{name}.md')
            guide = guide.replace(path.stem, name)
            roles = base + 'references/agents.md'
            if roles in files:
                files[roles] = files[roles].replace(
                    f'../agents/{path.name}'.encode(), f'../../../agents/{name}.md'.encode()
                ).replace(path.stem.encode(), name.encode())
    for command, summary in routes.items():
        for suffix, data in shortcut(command, summary, client).items():
            files[f'skills/shipwright-{command}/{suffix}'] = data
    files[base + 'SKILL.md'] = (source / 'SKILL.md').read_bytes() if client == 'codex' else guide.encode()
    for ref in re.findall(r'\]\(([^)]+)\)', guide):
        if '://' in ref:
            continue
        key = os.path.normpath(base + ref.partition('#')[0]).replace('\\', '/')
        if key not in files:
            raise ValueError(f'Referência ausente na distribuição: {ref}')
    return files


def digest(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def read(path):
    return path.read_bytes() if path.exists() else None


def replace(path, data):
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        tmp = Path(handle.name)
        handle.write(data)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def profile(client):
    variable, default = CLIENTS[client]
    path = Path(os.environ.get(variable) or Path.home() / default).expanduser()
    if not path.is_absolute():
        raise ValueError(f'{variable} deve ser absoluto.')
    return path.resolve()


def plan(root, client, uninstall=False):
    manifest = root / STATE
    if manifest.is_symlink():
        raise ValueError('Manifesto redirecionado.')
    original = read(manifest)
    old = json.loads(original) if original is not None else {'client': client, 'files': {}}
    if old.get('client') != client or not isinstance(old.get('files'), dict):
        raise ValueError(f'Manifesto incompatível em {root}')
    previous = old['files']
    desired = {} if uninstall else bundle(SOURCE, client)
    changes, managed = {}, {}
    for key in sorted(previous.keys() | desired.keys()):
        if not re.fullmatch(r'(?:agents/shipwright[-_][a-z_-]+\.(?:md|toml)|'
                            r'skills/shipwright(?:-[a-z0-9-]+)?/(?:SKILL\.md|'
                            r'(?:agents|references|scripts|assets)/[A-Za-z0-9_.-]+))', key):
            raise ValueError(f'Caminho inesperado no manifesto: {key}')
        path = root / key
        if path.resolve() != path or path.is_symlink():
            raise ValueError(f'Caminho redirecionado: {path}')
        current = read(path)
        new = desired.get(key)
        if key in previous:
            if current is not None and digest(current) != previous[key]:
                raise ValueError(f'Edição local preservada: {path}')
        elif current is not None:
            if current == new:
                continue
            raise ValueError(f'Arquivo existente preservado: {path}. Remova ou mova a cópia manual antes de instalar.')
        if new is not None:
            managed[key] = digest(new)
        if new != current:
            changes[path] = (current, new)
    state = json.dumps({'client': client, 'files': managed}, indent=2).encode() if managed else None
    if original != state:
        changes[manifest] = (original, state)
    return changes


def install(target, preview=False, uninstall=False):
    clients = list(CLIENTS) if target == 'both' else [target]
    roots = {client: profile(client) for client in clients}
    if len(set(roots.values())) != len(clients):
        raise ValueError('Codex e Claude Code precisam de diretórios de perfil distintos.')
    changes = {}
    for client, root in roots.items():
        delta = plan(root, client, uninstall)
        print(f'{client} | {root} | {len(delta)} alterações')
        changes.update(delta)
    if preview:
        for path, (before, after) in changes.items():
            print('remover' if after is None else 'criar' if before is None else 'atualizar', path)
        return
    done = []
    try:
        for path, (before, after) in changes.items():
            if read(path) != before:
                raise ValueError(f'Arquivo alterado durante a instalação: {path}')
            replace(path, after)
            done.append(path)
    except BaseException:
        for path in reversed(done):
            replace(path, changes[path][0])
        raise
    for path in done:
        if changes[path][1] is not None:
            continue
        parent = path.parent
        while any(parent.is_relative_to(root / 'skills') and parent != root / 'skills'
                  for root in roots.values()):
            try:
                parent.rmdir()
            except OSError:
                break
            parent = parent.parent
    print('Concluído. Abra uma nova sessão.' if changes else 'Nenhum arquivo a alterar.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', choices=['both', *CLIENTS])
    parser.add_argument('--preview', action='store_true')
    parser.add_argument('--uninstall', action='store_true')
    args = parser.parse_args()
    target = args.target
    if not target:
        print('Shipwright | Perfil pessoal | Todos os projetos')
        print('1. Codex e Claude Code\n2. Só Codex\n3. Só Claude Code')
        target = {'1': 'both', '2': 'codex', '3': 'claude'}.get(input('Escolha ou Enter para sair: ').strip())
        if not target:
            return
        if not args.preview:
            for client in CLIENTS if target == 'both' else [target]:
                print(client, profile(client))
            action = 'Remover' if args.uninstall else 'Instalar ou atualizar'
            if input(f'{action} neste perfil? [s/N] ').strip().lower() not in ('s', 'sim'):
                return
    install(target, args.preview, args.uninstall)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, EOFError, KeyboardInterrupt) as exc:
        sys.exit(str(exc) or 'Cancelado.')
