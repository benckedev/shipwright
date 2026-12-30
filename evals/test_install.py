"""Offline installation scenarios with temporary profiles. No provider login required."""
import importlib.util
import json
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
script = ROOT / 'install.py'
spec = importlib.util.spec_from_file_location('install', script)
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.codex = self.root / 'Codex usuário'
        self.claude = self.root / 'Claude usuário'
        self.enterContext(patch.dict(os.environ, CODEX_HOME=str(self.codex),
                                     CLAUDE_CONFIG_DIR=str(self.claude)))

    def test_both_profiles(self):
        installer.install('both', preview=True)
        self.assertFalse(any(self.root.iterdir()))
        installer.install('both')
        for client, root in [('codex', self.codex), ('claude', self.claude)]:
            self.assertFalse(installer.plan(root, client))
            self.assertEqual(len(list((root / 'skills').glob('*/SKILL.md'))), 21)
            self.assertEqual(len(list((root / 'agents').iterdir())), 11)
            base = root / 'skills/shipwright'
            guide = (base / 'SKILL.md').read_text(encoding='utf8')
            for ref in re.findall(r'\]\(([^)]+)\)', guide):
                self.assertTrue((base / ref).is_file(), ref)
            for doc in (base / 'references').glob('*.md'):
                source = doc.read_text(encoding='utf8')
                for link in re.findall(r'\]\(([^)]+)\)', source):
                    if '://' not in link:
                        self.assertTrue((doc.parent / link.split('#')[0]).is_file(), (doc, link))
            roles = (base / 'references/agents.md').read_text(encoding='utf8')
            self.assertEqual(roles.count('../../../agents/shipwright-' if client == 'claude'
                                         else '../agents/shipwright_'), 11)
            for key in installer.commands(installer.SOURCE):
                alias = (root / f'skills/shipwright-{key}/SKILL.md').read_text(encoding='utf8')
                self.assertIn('$ARGUMENTS' if client == 'claude'
                              else f'$shipwright {key}', alias)
        self.assertNotIn('$shipwright', guide)
        for agent in ['appsec', 'supply-chain', 'pentest']:
            data = (self.claude / f'agents/shipwright-{agent}.md').read_text(encoding='utf8')
            self.assertIn('tools: Read, Grep, Glob\n', data)
            self.assertNotIn('Bash', data)
        installer.install('claude', uninstall=True)
        self.assertTrue((self.codex / 'skills/shipwright/SKILL.md').is_file())
        self.assertFalse(any((self.claude / 'skills').iterdir()))

    def test_existing_files_not_adopted(self):
        path = self.claude / 'agents/shipwright-appsec.md'
        path.parent.mkdir(parents=True)
        path.write_bytes(b'personal')
        with self.assertRaises(ValueError):
            installer.install('both')
        self.assertFalse(self.codex.exists())
        payload = installer.bundle(installer.SOURCE, 'claude')['agents/shipwright-appsec.md']
        path.write_bytes(payload)
        installer.install('claude')
        installer.install('claude', uninstall=True)
        self.assertEqual(path.read_bytes(), payload)

    def test_local_edits_protected_and_upgrade(self):
        installer.install('codex')
        guide = self.codex / 'skills/shipwright/SKILL.md'
        original = guide.read_bytes()
        guide.write_bytes(b'local')
        for uninstall in [False, True]:
            with self.assertRaises(ValueError):
                installer.install('codex', uninstall=uninstall)
            self.assertEqual(guide.read_bytes(), b'local')
        guide.write_bytes(original)
        bundle = installer.bundle(installer.SOURCE, 'codex')
        bundle['skills/shipwright/SKILL.md'] += b'\n'
        with patch.object(installer, 'bundle', return_value=bundle):
            installer.install('codex')
        self.assertEqual(guide.read_bytes(), original + b'\n')

    def test_reject_unsafe_paths_and_same_profile(self):
        with patch.dict(os.environ, CLAUDE_CONFIG_DIR=str(self.codex)), self.assertRaises(ValueError):
            installer.install('both')
        self.codex.mkdir()
        (self.codex / installer.STATE).write_text(json.dumps(
            {'client': 'codex', 'files': {'../other': 'test'}}))
        with self.assertRaises(ValueError):
            installer.install('codex', uninstall=True)

    def test_npx_shortcuts_in_sync(self):
        spec = importlib.util.spec_from_file_location('shortcuts', ROOT / 'tools/shortcuts.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        expected = module.render()
        found = {p.parent.name: p.read_text(encoding='utf8')
                 for p in (ROOT / 'skills').glob('shipwright-*/SKILL.md')}
        self.assertEqual(found, expected)
        self.assertEqual(len(found), 20)

    def test_rollback(self):
        original = installer.replace
        def fail(path, data):
            if path == self.claude / installer.STATE:
                raise OSError('manifest failure')
            original(path, data)
        with patch.object(installer, 'replace', fail), self.assertRaises(OSError):
            installer.install('both')
        self.assertFalse([p for p in self.root.rglob('*') if p.is_file()])


if __name__ == '__main__':
    unittest.main(verbosity=2)
