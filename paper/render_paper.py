"""Render the Korean research manuscript to A4 using ReportLab."""

import argparse
import os
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Flowable, Frame, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle


NAVY = colors.HexColor("#0a1527")
PANEL = colors.HexColor("#102741")
CYAN = colors.HexColor("#54d8ed")
VIOLET = colors.HexColor("#b4a7ff")
INK = colors.HexColor("#172a43")
MUTED = colors.HexColor("#465d75")
RULE = colors.HexColor("#c8d8e5")
PALE = colors.HexColor("#edf5fb")
WHITE = colors.white
PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 52
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN


def register_fonts(regular, bold):
    pdfmetrics.registerFont(TTFont("Paper", str(regular)))
    pdfmetrics.registerFont(TTFont("Paper-Bold", str(bold)))
    pdfmetrics.registerFontFamily("Paper", normal="Paper", bold="Paper-Bold", italic="Paper", boldItalic="Paper-Bold")


def styles():
    base = ParagraphStyle("Body", fontName="Paper", fontSize=10.5, leading=17.4, textColor=INK, wordWrap="CJK", spaceAfter=8.5)
    return {
        "body": base,
        "heading": ParagraphStyle("Heading", parent=base, fontName="Paper-Bold", fontSize=22, leading=29, spaceAfter=19, keepWithNext=True),
        "sub": ParagraphStyle("Subheading", parent=base, fontName="Paper-Bold", fontSize=12, leading=17, spaceBefore=8, spaceAfter=5, keepWithNext=True),
        "cell": ParagraphStyle("Cell", parent=base, fontSize=9.2, leading=13.1, spaceAfter=0),
        "table_head": ParagraphStyle("TableHeader", parent=base, fontName="Paper-Bold", fontSize=9.3, leading=13.1, textColor=WHITE, spaceAfter=0),
        "toc": ParagraphStyle("ToC", parent=base, fontSize=10.1, leading=13.8, spaceAfter=0),
    }


def inline(text):
    """Parse bold spans and public HTTPS reference links from the manuscript."""
    text = escape(text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return re.sub(r'\[([^\]]+)\]\((https://[^\s)]+)\)', r'<a href="\2" color="#155978"><u>\1</u></a>', text)


def table(rows, palette, toc=False):
    if toc:
        widths = [CONTENT_WIDTH - 58, 58]
    elif len(rows[0]) == 3:
        widths = [CONTENT_WIDTH * .25, CONTENT_WIDTH * .30, CONTENT_WIDTH * .45]
    elif rows[0][0] == "사례":
        widths = [CONTENT_WIDTH * .27, CONTENT_WIDTH * .73]
    else:
        widths = [CONTENT_WIDTH * .34, CONTENT_WIDTH * .66]
    if len(rows[0]) == 3 and rows[0][0] == "사례":
        widths = [CONTENT_WIDTH * .22, CONTENT_WIDTH * .30, CONTENT_WIDTH * .48]
    cells = [[Paragraph(inline(cell), palette["table_head" if i == 0 else ("toc" if toc else "cell")]) for cell in row] for i, row in enumerate(rows)]
    grid = Table(cells, colWidths=widths, hAlign="LEFT", repeatRows=1, spaceAfter=10)
    grid.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PANEL),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PALE, WHITE]),
        ("LINEBELOW", (0, 0), (-1, 0), 1, CYAN),
        ("LINEBELOW", (0, -1), (-1, -1), .6, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return grid


class EvidenceChart(Flowable):
    """Use six equal segments as the denominator for the archived B count."""

    def __init__(self):
        super().__init__()
        self.width = CONTENT_WIDTH
        self.height = 72

    def draw(self):
        canvas = self.canv
        canvas.setFillColor(PANEL)
        canvas.roundRect(0, 5, self.width, 65, 8, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont("Paper-Bold", 10)
        canvas.drawString(14, 49, "원관찰 · 전체 작업 폴더에서 검증 기준을 충족한 사례")
        segment_width = (self.width - 100) / 6
        for index in range(6):
            canvas.setFillColor(VIOLET if index < 2 else colors.HexColor("#314b65"))
            canvas.roundRect(14 + index * segment_width, 19, segment_width - 5, 12, 3, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.drawRightString(self.width - 14, 20, "2/6건")


def cover(canvas, document):
    canvas.setTitle("AI 협업 프로젝트의 산출물 재검증")
    canvas.setAuthor("박동희")
    canvas.setSubject("작업 사본 6건의 사례 연구와 재현성 보완")
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, fill=1, stroke=0)
    canvas.setStrokeColor(colors.HexColor("#17324f"))
    canvas.setLineWidth(.45)
    for x in range(0, int(PAGE_WIDTH), 42):
        canvas.line(x, 0, x, PAGE_HEIGHT)
    for y in range(0, int(PAGE_HEIGHT), 42):
        canvas.line(0, y, PAGE_WIDTH, y)
    canvas.setFillColor(CYAN)
    canvas.setFont("Paper-Bold", 11)
    canvas.drawString(MARGIN, 734, "과제 10  /  연구 논문")
    canvas.roundRect(MARGIN, 700, 40, 3, 1, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Paper-Bold", 32)
    canvas.drawString(MARGIN, 640, "AI 협업 프로젝트의")
    canvas.drawString(MARGIN, 593, "산출물 재검증")
    canvas.setFont("Paper", 12)
    canvas.setFillColor(colors.HexColor("#b2c9df"))
    canvas.drawString(MARGIN, 551, "작업 사본 6건의 검증 자료와 실행 환경을 비교한 사례 연구")
    canvas.drawString(MARGIN, 497, "박동희")
    canvas.drawString(MARGIN, 471, "2026.12.17 초판   /   2026.12.28 보완")
    card_width = (CONTENT_WIDTH - 24) / 3
    metrics = [("6건", "원관찰 프로젝트"), ("2/6건", "원관찰 기준 충족"), ("6/6개", "보완 점검 파일 일치")]
    for index, (value, label) in enumerate(metrics):
        x = MARGIN + index * (card_width + 12)
        canvas.setFillColor(PANEL)
        canvas.roundRect(x, 208, card_width, 89, 7, fill=1, stroke=0)
        canvas.setFillColor(VIOLET if index == 1 else CYAN)
        canvas.setFont("Paper-Bold", 23)
        canvas.drawString(x + 13, 254, value)
        canvas.setFillColor(WHITE)
        canvas.setFont("Paper", 9.5)
        canvas.drawString(x + 13, 227, label)
    canvas.setFont("Paper", 9)
    canvas.setFillColor(colors.HexColor("#b2c9df"))
    canvas.drawString(MARGIN, 69, "AI 셀프브랜딩 및 프로젝트")


def body_page(canvas, document):
    canvas.setFillColor(NAVY)
    canvas.rect(0, PAGE_HEIGHT - 43, PAGE_WIDTH, 43, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Paper-Bold", 9.3)
    canvas.drawString(MARGIN, PAGE_HEIGHT - 27, "AI 협업 프로젝트의 산출물 재검증")
    canvas.setFillColor(CYAN)
    canvas.setFont("Paper", 8.5)
    canvas.drawRightString(PAGE_WIDTH - MARGIN, PAGE_HEIGHT - 27, "2026.12.28 보완")
    canvas.setStrokeColor(RULE)
    canvas.line(MARGIN, 41, PAGE_WIDTH - MARGIN, 41)
    canvas.setFont("Paper", 8.5)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(PAGE_WIDTH - MARGIN, 26, f"{document.page:02d}")


def render(manuscript, output):
    palette = styles()
    source = manuscript.read_text(encoding="utf-8").strip()
    sections = re.split(r"^## ", source, flags=re.M)[1:]
    if not sections:
        raise ValueError("The manuscript must contain second-level headings.")
    frame = Frame(MARGIN, 55, CONTENT_WIDTH, PAGE_HEIGHT - 121, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    document = BaseDocTemplate(str(output), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN)
    document.addPageTemplates([
        PageTemplate(id="cover", frames=[frame], onPage=cover, autoNextPageTemplate="body"),
        PageTemplate(id="body", frames=[frame], onPage=body_page),
    ])

    story = [Spacer(1, 1), PageBreak()]
    toc = [["구성", "쪽"]] + [[section.splitlines()[0], str(i)] for i, section in enumerate(sections[1:], 3)]
    for section_index, section in enumerate(sections):
        title, body = section.split("\n", 1)
        if section_index:
            story.append(PageBreak())
        story.append(Paragraph(inline(title), palette["heading"]))
        if title.startswith("5. "):
            story.append(EvidenceChart())
        for block in re.split(r"\n\s*\n", body.strip()):
            if block == "@toc":
                story.append(table(toc, palette, toc=True))
            elif block.startswith("### "):
                story.append(Paragraph(inline(block[4:]), palette["sub"]))
            elif block.startswith("|"):
                rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in block.splitlines()]
                if not rows or len(rows) < 3:
                    raise ValueError("Table requires a header, separator, and at least one row.")
                story.append(table(rows[:1] + rows[2:], palette))
            else:
                story.append(Paragraph(inline(" ".join(block.splitlines())), palette["body"]))
    document.build(story)


def main():
    font_dir = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manuscript", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--font", type=Path, default=font_dir / "malgun.ttf")
    parser.add_argument("--bold-font", type=Path, default=font_dir / "malgunbd.ttf")
    args = parser.parse_args()
    register_fonts(args.font, args.bold_font)
    render(args.manuscript, args.output)


if __name__ == "__main__":
    main()
