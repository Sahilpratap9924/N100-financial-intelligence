from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet

styles = getSampleStyleSheet()

TITLE = ParagraphStyle(
    "TITLE",
    parent=styles["Heading1"],
    alignment=TA_CENTER,
    fontName="Helvetica-Bold",
    fontSize=22,
    textColor=colors.white,
    spaceAfter=12,
)

COMPANY = ParagraphStyle(
    "COMPANY",
    parent=styles["Heading1"],
    alignment=TA_LEFT,
    fontName="Helvetica-Bold",
    fontSize=20,
    textColor=colors.black,
)

HEADING = ParagraphStyle(
    "HEADING",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=14,
    textColor=colors.darkblue,
    spaceBefore=10,
    spaceAfter=8,
)

NORMAL = ParagraphStyle(
    "NORMAL",
    parent=styles["BodyText"],
    fontSize=10,
    leading=14,
)

GREEN = ParagraphStyle(
    "GREEN",
    parent=NORMAL,
    textColor=colors.green,
)

RED = ParagraphStyle(
    "RED",
    parent=NORMAL,
    textColor=colors.red,
)

BADGE = ParagraphStyle(
    "BADGE",
    parent=styles["Heading3"],
    alignment=TA_CENTER,
    textColor=colors.white,
    fontName="Helvetica-Bold",
)
