from html import escape
from pathlib import Path

from docx import Document
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "resources"
SOURCE_DOCX = RESOURCES / "Attendance_Management_System_Report_Final.docx"
OUTPUT_PDF = RESOURCES / "Attendance_Management_System_Report_Final.pdf"

LOGO_IMAGE = RESOURCES / "extracted" / "image1.jpeg"
CERTIFICATE_BANNER = RESOURCES / "extracted" / "image2.jpeg"
FIGURE_IMAGES = {
    3: RESOURCES / "generated" / "block-diagram.png",
    4: RESOURCES / "generated" / "data-flow-diagram.png",
    5: RESOURCES / "generated" / "use-case-diagram.png",
    8: RESOURCES / "ppt" / "ppt" / "media" / "image3.png",
    9: RESOURCES / "ppt" / "ppt" / "media" / "image4.png",
    10: RESOURCES / "ppt" / "ppt" / "media" / "image5.png",
}


def iter_block_items(parent):
    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import Table as DocxTable
    from docx.text.paragraph import Paragraph as DocxParagraph

    for child in parent.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield DocxParagraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield DocxTable(child, parent)


def normalize(text: str) -> str:
    return (
        text.replace("\xa0", " ")
        .replace("—", "-")
        .replace("–", "-")
        .replace("“", '"')
        .replace("”", '"')
        .replace("’", "'")
        .strip()
    )


def build_styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=13,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "italic_center": ParagraphStyle(
            "italic_center",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=10,
            leading=13,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "name": ParagraphStyle(
            "name",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=16,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "heading1": ParagraphStyle(
            "heading1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            alignment=TA_LEFT,
            spaceBefore=8,
            spaceAfter=8,
        ),
        "heading2": ParagraphStyle(
            "heading2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            alignment=TA_LEFT,
            spaceBefore=6,
            spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
        ),
        "body_center": ParagraphStyle(
            "body_center",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "caption": ParagraphStyle(
            "caption",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=12,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            leftIndent=16,
            firstLineIndent=0,
            spaceAfter=4,
        ),
    }


def add_cover_pages(story, styles):
    signatory_table = Table(
        [
            ["Coordinator", "Convener"],
            ["Dr. M. Rajesh", "Dr. K. Vinay Kumar"],
            ["Assistant Professor", "Assistant Professor"],
        ],
        colWidths=[3.0 * inch, 3.0 * inch],
    )
    signatory_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.extend(
        [
            Spacer(1, 0.45 * inch),
            Paragraph("MINI PROJECT REPORT", styles["title"]),
            Spacer(1, 0.06 * inch),
            Paragraph("Submitted to the faculty of Engineering and Technology", styles["subtitle"]),
            Paragraph("VI Semester B.Tech (Autonomous Batch)", styles["subtitle"]),
            Spacer(1, 0.1 * inch),
            Paragraph("A Mini Project Report on", styles["italic_center"]),
            Spacer(1, 0.08 * inch),
            Paragraph("ATTENDANCE MANAGEMENT SYSTEM WITH REPORTS", styles["name"]),
            Spacer(1, 0.1 * inch),
            Image(str(LOGO_IMAGE), width=2.1 * inch, height=2.9 * inch, hAlign="CENTER"),
            Spacer(1, 0.12 * inch),
            Paragraph("BY", styles["body_center"]),
            Spacer(1, 0.04 * inch),
            Paragraph("MANISH", styles["name"]),
            Paragraph("B23DS060", styles["name"]),
            Spacer(1, 0.1 * inch),
            Paragraph("Under the Guidance of", styles["italic_center"]),
            Spacer(1, 0.04 * inch),
            Paragraph("P. SWATHY", styles["name"]),
            Paragraph("Assistant Professor", styles["subtitle"]),
            Spacer(1, 0.18 * inch),
            Paragraph("Department of Computer Science & Engineering (AI&ML)", styles["body_center"]),
            Spacer(1, 0.04 * inch),
            Paragraph("KAKATIYA INSTITUTE OF TECHNOLOGY & SCIENCE", styles["name"]),
            Paragraph("(An Autonomous Institute under Kakatiya University)", styles["italic_center"]),
            Paragraph("Warangal, Telangana State 2025-26", styles["subtitle"]),
            PageBreak(),
            Image(str(CERTIFICATE_BANNER), width=6.4 * inch, height=1.4 * inch, hAlign="CENTER"),
            Spacer(1, 0.18 * inch),
            Paragraph("CERTIFICATE", styles["heading1"]),
            Spacer(1, 0.06 * inch),
            Paragraph(
                escape(
                    'This is to certify that MANISH bearing roll no: B23DS060 of the VI Semester '
                    'B.Tech. Computer Science and Engineering (AI&ML) (Autonomous) has satisfactorily '
                    'completed the Mini Project dissertation work entitled "ATTENDANCE MANAGEMENT '
                    'SYSTEM WITH REPORTS", in partial fulfillment of the requirements of the B.Tech '
                    'degree during the academic year 2025-26.'
                ),
                styles["body"],
            ),
            Spacer(1, 0.3 * inch),
            Paragraph("Supervisor", styles["body_center"]),
            Paragraph("P. SWATHY", styles["body_center"]),
            Paragraph("Assistant Professor", styles["body_center"]),
            Spacer(1, 0.3 * inch),
            signatory_table,
            Spacer(1, 0.35 * inch),
            Paragraph("Head of the Department", styles["body_center"]),
            Paragraph("Dr. Jothi Prabha Appadurai", styles["body_center"]),
            Paragraph("Associate Professor", styles["body_center"]),
            PageBreak(),
        ]
    )


def style_basic_table(table: Table) -> None:
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f1f1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("LEADING", (0, 0), (-1, -1), 11),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )


def scaled_image(path: Path, max_width: float, max_height: float) -> Image:
    with PILImage.open(path) as img:
        width_px, height_px = img.size
    width = max_width
    height = width * height_px / width_px
    if height > max_height:
        height = max_height
        width = height * width_px / height_px
    return Image(str(path), width=width, height=height, hAlign="CENTER")


def build_story_from_doc(doc: Document, story, styles):
    from docx.table import Table as DocxTable
    from docx.text.paragraph import Paragraph as DocxParagraph

    start_rendering = False
    page_break_markers = {
        "ACKNOWLEDGEMENT",
        "ABSTRACT",
        "CONTENTS",
        "LIST OF FIGURES",
        "CHAPTER 1",
        "CHAPTER 2",
        "CHAPTER 3",
        "CHAPTER 4",
        "CHAPTER 5",
        "RESULTS",
        "CHAPTER 7",
        "REFERENCES",
    }

    for block in iter_block_items(doc):
        if isinstance(block, DocxParagraph):
            text = normalize(block.text)
            if text == "ACKNOWLEDGEMENT":
                start_rendering = True
            if not start_rendering:
                continue
            if text in page_break_markers and story and not isinstance(story[-1], PageBreak):
                story.append(PageBreak())
            if not text:
                story.append(Spacer(1, 0.08 * inch))
                continue
            safe_text = escape(text)
            style_name = block.style.name if block.style is not None else ""
            if style_name == "Heading 1":
                story.append(Paragraph(safe_text, styles["heading1"]))
            elif style_name == "Heading 2":
                story.append(Paragraph(safe_text, styles["heading2"]))
            elif style_name == "List Paragraph":
                story.append(Paragraph(safe_text, styles["bullet"], bulletText="•"))
            elif text.startswith("Figure "):
                story.append(Paragraph(safe_text, styles["caption"]))
            else:
                story.append(Paragraph(safe_text, styles["body"]))
        elif isinstance(block, DocxTable):
            table_idx = next(
                idx for idx, table in enumerate(doc.tables) if table._element == block._element
            )
            if table_idx in FIGURE_IMAGES:
                widths = {3: 6.2, 4: 6.2, 5: 5.8, 8: 6.0, 9: 6.0, 10: 6.0}
                heights = {3: 3.5, 4: 5.2, 5: 2.6, 8: 6.8, 9: 6.2, 10: 6.0}
                story.append(
                    scaled_image(
                        FIGURE_IMAGES[table_idx],
                        widths[table_idx] * inch,
                        heights[table_idx] * inch,
                    )
                )
                story.append(Spacer(1, 0.08 * inch))
                continue
            data = [[normalize(cell.text) for cell in row.cells] for row in block.rows]
            if not any("".join(row).strip() for row in data):
                continue
            col_count = len(data[0])
            if col_count == 2:
                col_widths = [4.7 * inch, 1.3 * inch]
            elif col_count == 3:
                col_widths = [1.3 * inch, 4.1 * inch, 0.8 * inch]
            else:
                col_widths = None
            pdf_table = Table(data, colWidths=col_widths, repeatRows=1)
            style_basic_table(pdf_table)
            story.append(pdf_table)
            story.append(Spacer(1, 0.12 * inch))


def export_pdf() -> Path:
    doc = Document(str(SOURCE_DOCX))
    styles = build_styles()
    story = []

    add_cover_pages(story, styles)
    build_story_from_doc(doc, story, styles)

    pdf = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
    )
    pdf.build(story)
    return OUTPUT_PDF


if __name__ == "__main__":
    output = export_pdf()
    print(output)
