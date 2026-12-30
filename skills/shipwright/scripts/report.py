# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab==5.2.0"]
# ///
"""Render a local Shipwright report from a UTF-8 JSON document."""
import argparse
from datetime import date
from io import BytesIO
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Flowable, Frame, PageTemplate, PageBreak, Paragraph,
    Table, TableStyle,
)
from reportlab.platypus.doctemplate import LayoutError

W, H = A4
M = 52
WIDTH = W - 2 * M
NAVY = colors.HexColor('#102945')
BODY = colors.HexColor('#223B53')
BLUE = colors.HexColor('#1257B1')
MUTED = colors.HexColor('#50667D')
LINE = colors.HexColor('#CFDCE7')
TINT = colors.HexColor('#EEF5FC')
WHITE = colors.white
FONT, BOLD = 'ReportVera', 'ReportVeraBold'


def load_fonts():
    fonts = Path(reportlab.__file__).parent / 'fonts'
    for font, filename in [(FONT, 'Vera.ttf'), (BOLD, 'VeraBd.ttf')]:
        pdfmetrics.registerFont(TTFont(font, str(fonts / filename)))
    pdfmetrics.registerFontFamily(FONT, normal=FONT, bold=BOLD)


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Preencha os textos ou remova os campos vazios.')
    value = ' '.join(value.split())
    widths = pdfmetrics.getFont(FONT).face.charWidths
    invalid = sorted(set(c for c in value if ord(c) not in widths))
    if invalid:
        raise ValueError('Substitua caracteres sem glifo na fonte: ' + repr(invalid))
    return value


def sequence(items, name):
    if not isinstance(items, list) or not items:
        raise ValueError(f'{name} deve ser uma lista preenchida.')
    return items


def fields(obj, required, optional=()):
    if not isinstance(obj, dict):
        raise ValueError('Objeto JSON esperado.')
    missing = set(required) - obj.keys()
    unknown = obj.keys() - set(required) - set(optional)
    if missing or unknown:
        raise ValueError(f'Campos ausentes: {sorted(missing)}. Desconhecidos: {sorted(unknown)}.')


def paragraph(value, size=10.5, leading=16, color=BODY, font=FONT, *, emphasis=False, **kwargs):
    style = ParagraphStyle('report', fontName=font, fontSize=size, leading=leading,
                           textColor=color, allowWidows=0, allowOrphans=0, **kwargs)
    content = escape(text(value))
    if emphasis:
        parts = content.split('**')
        if len(parts) % 2 == 0:
            raise ValueError('Feche o destaque com **.')
        content = ''.join(f'<b>{part}</b>' if i % 2 else part for i, part in enumerate(parts))
    return Paragraph(content, style)


class SplitBar(Flowable):
    """Two contributions to a single total, with labels on opposite sides."""
    def __init__(self, items):
        super().__init__()
        if len(sequence(items, 'split')) != 2:
            raise ValueError('split exige duas parcelas.')
        self.width, self.height = WIDTH, 46
        self.labels = []
        amounts = []
        for item in items:
            fields(item, ['label', 'value'])
            amount = item['value']
            if type(amount) not in (int, float) or not 0 < amount <= 1e18:
                raise ValueError('As duas parcelas devem ser positivas.')
            amounts.append(amount)
        self.fraction = amounts[0] / math.fsum(amounts)
        left = round(self.fraction * 100, 1)
        for item, share in zip(items, [left, 100 - left]):
            pct = f'{share:.1f}'.removesuffix('.0').replace('.', ',')
            self.labels.append(f"{text(item['label'])}  ·  {pct}%")
        if sum(pdfmetrics.stringWidth(label, BOLD, 9.5) for label in self.labels) > WIDTH - 20:
            raise ValueError('Encurte os rótulos do gráfico.')

    def draw(self):
        canvas = self.canv
        canvas.setFont(BOLD, 9.5)
        canvas.setFillColor(NAVY)
        canvas.drawString(0, 29, self.labels[0])
        canvas.drawRightString(WIDTH, 29, self.labels[1])
        canvas.setFillColor(colors.HexColor('#9DC5EB'))
        canvas.rect(0, 11, WIDTH, 10, fill=1, stroke=0)
        canvas.setFillColor(BLUE)
        canvas.rect(0, 11, WIDTH * self.fraction, 10, fill=1, stroke=0)


def grid(block):
    fields(block, ['columns', 'rows'], ['widths', 'right'])
    labels = sequence(block['columns'], 'columns')
    n = len(labels)
    widths = block.get('widths', [1] * n)
    right = block.get('right', [])
    if not (2 <= n <= 5 and isinstance(widths, list) and len(widths) == n
            and all(type(w) in (float, int) and 0 < w <= 100 for w in widths)
            and min(widths) / sum(widths) >= .11):
        raise ValueError('Use de 2 a 5 colunas com larguras positivas de pelo menos 11% cada.')
    if not isinstance(right, list) or any(type(i) is not int or not 0 <= i < n for i in right):
        raise ValueError('right usa índices de coluna iniciados em zero.')

    def row(values, header=False):
        if not isinstance(values, list) or len(values) != n:
            raise ValueError('A quantidade de células deve coincidir com as colunas.')
        return [paragraph(v, 9 if header else 9.5, 13.5,
                          WHITE if header else NAVY if i == 0 else BODY,
                          BOLD if header or i == 0 else FONT,
                          alignment=TA_RIGHT if i in right else 0)
                for i, v in enumerate(values)]

    data = [row(labels, True)] + [row(r) for r in sequence(block['rows'], 'rows')]
    return Table(data, [WIDTH * w / sum(widths) for w in widths], repeatRows=1,
                 spaceBefore=3, spaceAfter=10, style=TableStyle([
                     ('BACKGROUND', (0, 0), (-1, 0), NAVY),
                     ('LINEBELOW', (0, 1), (-1, -1), .5, LINE),
                     ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                     ('LEFTPADDING', (0, 0), (-1, -1), 9),
                     ('RIGHTPADDING', (0, 0), (-1, -1), 9),
                     ('TOPPADDING', (0, 0), (-1, -1), 8),
                     ('BOTTOMPADDING', (0, 0), (-1, -1), 9)]))


def numbered(items, numbers):
    rows = []
    for i, item in enumerate(sequence(items, 'steps' if numbers else 'bullets'), 1):
        body = []
        if numbers:
            fields(item, ['title', 'detail'])
            body.append(paragraph(item['title'], 11.5, 16, NAVY, BOLD, spaceAfter=3))
            body.append(paragraph(item['detail'], emphasis=True))
        else:
            body.append(paragraph(item))
        label = paragraph(f'{i:02d}' if numbers else '•', 11.5, 16, BLUE, BOLD)
        rows.append([label, body])
    style = [('VALIGN', (0, 0), (-1, -1), 'TOP'),
             ('LEFTPADDING', (0, 0), (-1, -1), 0),
             ('RIGHTPADDING', (0, 0), (-1, -1), 0),
             ('TOPPADDING', (0, 0), (-1, -1), 9 if numbers else 3),
             ('BOTTOMPADDING', (0, 0), (-1, -1), 11 if numbers else 4)]
    if numbers:
        style.append(('LINEBELOW', (0, 0), (-1, -2), .5, LINE))
    indent = 34 if numbers else 17
    return Table(rows, [indent, WIDTH - indent], style=TableStyle(style), spaceAfter=6)


def block_flow(block):
    if not isinstance(block, dict) or len(block) != 1:
        raise ValueError('Cada bloco deve ter um único tipo.')
    kind, value = next(iter(block.items()))
    if kind == 'heading':
        return paragraph(value, 14, 19, NAVY, BOLD, spaceBefore=10, spaceAfter=7, keepWithNext=True)
    if kind == 'text':
        return paragraph(value, spaceAfter=9, emphasis=True)
    if kind == 'split':
        return SplitBar(value)
    if kind == 'table':
        return grid(value)
    if kind in ('steps', 'bullets'):
        return numbered(value, kind == 'steps')
    if kind == 'note':
        fields(value, ['title', 'text'])
        content = [paragraph(value['title'], 10, 14, BLUE, BOLD, spaceAfter=3),
                   paragraph(value['text'], 10, 15)]
        return Table([[content]], [WIDTH], spaceBefore=6, spaceAfter=8, style=TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), TINT),
            ('LINEBEFORE', (0, 0), (-1, -1), 2.5, BLUE),
            ('LEFTPADDING', (0, 0), (-1, -1), 14),
            ('RIGHTPADDING', (0, 0), (-1, -1), 14),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12)]))
    raise ValueError(f'Tipo de bloco desconhecido: {kind}')


def story(data):
    flow = []
    for i, section in enumerate(sequence(data['sections'], 'sections')):
        fields(section, ['blocks'] if i == 0 else ['title', 'blocks'], ['lead', 'label'])
        if i:
            flow.append(PageBreak())
        if 'label' in section:
            flow.append(paragraph(text(section['label']).upper(), 9, 13, BLUE, BOLD,
                                  spaceAfter=8, keepWithNext=True))
        title = data['title'] if not i else section['title']
        flow.append(paragraph(title, 26 if not i else 23, 32 if not i else 29,
                              NAVY, BOLD, spaceAfter=10, keepWithNext=True))
        if 'lead' in section:
            flow.append(paragraph(section['lead'], 12, 18, MUTED, spaceAfter=13, keepWithNext=True))
        flow.extend(block_flow(block) for block in sequence(section['blocks'], 'blocks'))
        if isinstance(flow[-1], Paragraph) and flow[-1].getKeepWithNext():
            raise ValueError('Não termine uma seção com um subtítulo.')
    return flow


def render(data):
    load_fonts()
    fields(data, ['title', 'sections'], ['header', 'footer', 'date'])
    title = text(data['title'])
    header = text(data.get('header', title)).upper()
    footer = text(data.get('footer', title))
    stamp = date.fromisoformat(data.get('date', date.today().isoformat())).strftime('%d/%m/%Y')
    if 'header' not in data and pdfmetrics.stringWidth(header, BOLD, 9) > WIDTH - 95:
        header = 'RELATÓRIO'
    if 'footer' not in data and pdfmetrics.stringWidth(footer, FONT, 8.5) > WIDTH - 90:
        footer = stamp
    if pdfmetrics.stringWidth(header, BOLD, 9) > WIDTH - 95 or pdfmetrics.stringWidth(footer, FONT, 8.5) > WIDTH - 90:
        raise ValueError('Encurte o texto de header ou footer.')

    def draw_page(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(.7)
        canvas.line(M, H-57, W-M, H-57)
        canvas.line(M, 55, W-M, 55)
        canvas.setFillColor(NAVY)
        canvas.setFont(BOLD, 9)
        canvas.drawString(M, H-43, header)
        canvas.setFillColor(MUTED)
        canvas.setFont(FONT, 9)
        canvas.drawRightString(W-M, H-43, stamp)
        canvas.setFont(FONT, 8.5)
        canvas.drawString(M, 34, footer)
        canvas.setFillColor(BLUE)
        canvas.setFont(BOLD, 9)
        canvas.drawRightString(W-M, 34, f'{doc.page:02d}  /  {total:02d}')
        canvas.restoreState()

    total = 0
    for _ in range(2):
        output = BytesIO()
        doc = BaseDocTemplate(output, pagesize=A4, title=title, author='', pageCompression=1)
        frame = Frame(M, 72, WIDTH, H-150, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        doc.addPageTemplates(PageTemplate(id='report', frames=[frame], onPage=draw_page))
        doc.build(story(data))
        total = doc.page
    return output.getvalue(), total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != '.pdf':
            raise ValueError('Use um destino com extensão .pdf.')
        data = json.loads(args.input.read_text(encoding='utf-8-sig'))
        pdf, pages = render(data)
        with args.output.open('xb') as handle:
            handle.write(pdf)
        print(f'{args.output} ({pages} pages)')
    except FileExistsError:
        parser.error('O destino já existe. Use outro nome para preservar o PDF anterior.')
    except (ValueError, TypeError, OSError, LayoutError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
