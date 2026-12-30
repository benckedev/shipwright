# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab==5.2.0", "pymupdf>=1.25,<2"]
# ///
"""Run with uv run --no-project --script evals/test_report.py."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT / 'SKILL.md').is_file():
    ROOT = ROOT / 'skills/shipwright'
sys.path.insert(0, str(ROOT / 'scripts'))
import report


class ReportTests(unittest.TestCase):
    def extract(self, data):
        pdf, count = report.render(data)
        with pymupdf.open(stream=pdf, filetype='pdf') as doc:
            self.assertEqual(len(doc), count)
            self.assertEqual(doc.metadata['title'], data['title'])
            pages = []
            for i, page in enumerate(doc, 1):
                self.assertFalse(page.get_images())
                for x0, y0, x1, y1, *_ in page.get_text('blocks'):
                    self.assertGreaterEqual(x0, 50)
                    self.assertLessEqual(x1, page.rect.width - 50)
                    self.assertGreaterEqual(y0, 25)
                    self.assertLessEqual(y1, page.rect.height - 22)
                content = ' '.join(page.get_text().split())
                self.assertIn(f'{i:02d} / {count:02d}', content)
                pages.append(content)
            return pages

    def test_example(self):
        example = json.loads((ROOT / 'assets/report-example.json').read_text(encoding='utf-8'))
        pages = self.extract(example)
        self.assertEqual(len(pages), 3)
        self.assertTrue(all('Dados simulados' in p for p in pages))
        self.assertIn('75%', pages[0])
        self.assertIn('25%', pages[0])
        self.assertIn('R$ 120,00', pages[1])
        self.assertIn('06 Exporte o resultado', pages[2])
        self.assertNotIn('**', pages[2])

    def test_single_page_without_tutorial(self):
        title = 'Alterações no controle de estoque e na classificação dos itens disponíveis para entrega'
        pages = self.extract({'title': title, 'date': '2026-01-02', 'sections': [
            {'blocks': [{'text': 'Saldo < 0 & alerta > 1. Ação pendente.'}]}]})
        self.assertEqual(len(pages), 1)
        self.assertIn(title, pages[0])
        self.assertIn('02/01/2026', pages[0])
        self.assertIn('Saldo < 0 & alerta > 1.', pages[0])
        self.assertNotIn('repasses', pages[0])

    def test_table_continuation(self):
        table = {'columns': ['Código', 'Resultado'], 'rows': [[f'ITEM-{i:03}', 'Concluído'] for i in range(65)]}
        pages = self.extract({'title': 'Auditoria', 'sections': [{'blocks': [{'table': table}]}]})
        self.assertGreater(len(pages), 1)
        self.assertTrue(all('Código' in p and 'Resultado' in p for p in pages))
        self.assertEqual(' '.join(pages).count('ITEM-'), 65)

    def test_invalid_blocks(self):
        for invalid in [{'table': {'columns': ['A', 'B'], 'rows': [['única']]}},
                        {'steps': []}, {'logo': 'imagem'}, {'text': '**ênfase'},
                        {'split': [{'label': 'A', 'value': -1}, {'label': 'B', 'value': 1}]}]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                report.render({'title': 'Teste', 'sections': [{'blocks': [invalid]}]})

    def test_existing_file_is_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'meu relatório.pdf'
            target.write_bytes(b'original')
            args = ['report.py', str(ROOT / 'assets/report-example.json'), str(target)]
            with patch.object(sys, 'argv', args), redirect_stderr(StringIO()), \
                    redirect_stdout(StringIO()), self.assertRaises(SystemExit) as ctx:
                report.main()
            self.assertNotEqual(ctx.exception.code, 0)
            self.assertEqual(target.read_bytes(), b'original')


if __name__ == '__main__':
    unittest.main(verbosity=2)
