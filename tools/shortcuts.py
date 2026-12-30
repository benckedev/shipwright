"""Generate the shortcut skills used by `npx skills add`. Run after editing commands.json."""
import json
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / 'skills'


def render():
    """Map each shortcut folder to its SKILL.md content, neutral to the client."""
    routes = json.loads((SKILLS / 'shipwright/assets/commands.json').read_text(encoding='utf-8'))
    return {f'shipwright-{command}': f"""---
name: shipwright-{command}
description: {json.dumps(f'Shipwright shortcut. {summary}.', ensure_ascii=False)}
disable-model-invocation: true
---

Read the [main skill](../shipwright/SKILL.md) from this shortcut's folder. If it is not
installed, tell the user and suggest `npx skills add benckedev/shipwright`.
Run only the `{command}` route with the user's request. Resolve references from the main
skill's folder. Preserve the limits and authorizations of the conversation.
""" for command, summary in routes.items()}


if __name__ == '__main__':
    for name, text in render().items():
        (SKILLS / name).mkdir(exist_ok=True)
        (SKILLS / name / 'SKILL.md').write_bytes(text.encode())
    print(len(render()), 'shortcuts generated.')
