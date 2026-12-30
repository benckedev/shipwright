"""Generate the shortcut skills used by `npx skills add`. Run after editing commands.json."""
import json
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / 'skills'


def render():
    """Map each shortcut folder to its SKILL.md content, neutral to the client."""
    routes = json.loads((SKILLS / 'shipwright/assets/commands.json').read_text(encoding='utf-8'))
    return {f'shipwright-{command}': f"""---
name: shipwright-{command}
description: {json.dumps(f'Atalho do Shipwright. {summary}.', ensure_ascii=False)}
disable-model-invocation: true
---

Leia a [skill principal](../shipwright/SKILL.md) a partir da pasta deste atalho. Se ela não
estiver instalada, avise o usuário e indique `npx skills add benckedev/shipwright`.
Execute somente a rota `{command}` com o pedido do usuário. Resolva as referências a partir
da pasta da skill principal. Preserve os limites e as autorizações da conversa.
""" for command, summary in routes.items()}


if __name__ == '__main__':
    for name, text in render().items():
        (SKILLS / name).mkdir(exist_ok=True)
        (SKILLS / name / 'SKILL.md').write_bytes(text.encode())
    print(len(render()), 'atalhos gerados.')
