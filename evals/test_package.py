"""Package checks: links, routes, roles and generated shortcuts."""
import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/shipwright'


class PackageTests(unittest.TestCase):
    def test_local_links(self):
        for doc in ROOT.rglob('*.md'):
            for link in re.findall(r'\]\(([^)\s]+)\)', doc.read_text(encoding='utf-8')):
                if '://' not in link and not link.startswith('#'):
                    self.assertTrue((doc.parent / link.split('#')[0]).is_file(), (doc.name, link))

    def test_routes_match_commands(self):
        guide = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        commands = json.loads((SKILL / 'assets/commands.json').read_text(encoding='utf-8'))
        self.assertEqual(set(re.findall(r'^\| `([a-z]+)` \|', guide, re.M)), set(commands))
        self.assertEqual(len(commands), 20)

    def test_roles_are_listed(self):
        listed = re.findall(r'\.\./roles/([a-z-]+)\.md', (SKILL / 'references/roles.md').read_text(encoding='utf-8'))
        self.assertEqual(sorted(listed), sorted(p.stem for p in (SKILL / 'roles').glob('*.md')))
        self.assertEqual(len(listed), 11)

    def test_shortcuts_in_sync(self):
        spec = importlib.util.spec_from_file_location('shortcuts', ROOT / 'tools/shortcuts.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        found = {p.parent.name: p.read_text(encoding='utf-8')
                 for p in (ROOT / 'skills').glob('shipwright-*/SKILL.md')}
        self.assertEqual(found, module.render())


if __name__ == '__main__':
    unittest.main(verbosity=2)
