from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path


def export_pdf(rows, headers, title: str, path: str, font_path: str | None = None):
    styles = getSampleStyleSheet()
    if font_path and Path(font_path).exists():
        pdfmetrics.registerFont(TTFont("Persian", font_path))
        styles.add(ParagraphStyle(name="Persian", parent=styles["Normal"], fontName="Persian",
                                  alignment=TA_RIGHT, fontSize=8, leading=12))
        style = styles["Persian"]
    else:
        style = ParagraphStyle(name="Fallback", parent=styles["Normal"], alignment=TA_RIGHT,
                               fontSize=8, leading=11)
    doc = SimpleDocTemplate(path, pagesize=landscape(A4), rightMargin=24, leftMargin=24)
    content = [Paragraph(title, style), Spacer(1, 12)]
    table_data = [[Paragraph(str(x), style) for x in headers]]
    for row in rows:
        table_data.append([Paragraph(str(x if x is not None else ""), style) for x in row])
    table = Table(table_data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F4C5C")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D7DEE5")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F7F9")]),
        ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    content.append(table)
    doc.build(content)
