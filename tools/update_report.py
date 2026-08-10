from copy import deepcopy
from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches


ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "resources"
GENERATED = RESOURCES / "generated"

SOURCE_DOCX = RESOURCES / "Attendance_Management_System_Report.docx"
OUTPUT_DOCX = RESOURCES / "Attendance_Management_System_Report_Final.docx"

LOGO_IMAGE = RESOURCES / "extracted" / "image1.jpeg"
CERTIFICATE_BANNER = RESOURCES / "extracted" / "image2.jpeg"
SYSTEM_DIAGRAMS = RESOURCES / "system-diagrams.png"
SCREENSHOT_1 = RESOURCES / "ppt" / "ppt" / "media" / "image3.png"
SCREENSHOT_2 = RESOURCES / "ppt" / "ppt" / "media" / "image4.png"
SCREENSHOT_3 = RESOURCES / "ppt" / "ppt" / "media" / "image5.png"


def ensure_generated_dir() -> None:
    GENERATED.mkdir(parents=True, exist_ok=True)


def crop_system_diagrams() -> dict[str, Path]:
    ensure_generated_dir()
    output_paths = {
        "block": GENERATED / "block-diagram.png",
        "dataflow": GENERATED / "data-flow-diagram.png",
        "usecase": GENERATED / "use-case-diagram.png",
    }
    with Image.open(SYSTEM_DIAGRAMS) as img:
        crops = {
            "block": (20, 35, 740, 430),
            "dataflow": (795, 35, 1515, 635),
            "usecase": (35, 610, 735, 920),
        }
        for key, box in crops.items():
            img.crop(box).save(output_paths[key])
    return output_paths


def set_no_borders(table) -> None:
    tbl_pr = table._element.tblPr
    tbl_borders = tbl_pr.first_child_found_in("w:tblBorders")
    if tbl_borders is None:
        tbl_borders = OxmlElement("w:tblBorders")
        tbl_pr.append(tbl_borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        edge_el = tbl_borders.find(qn(f"w:{edge}"))
        if edge_el is None:
            edge_el = OxmlElement(f"w:{edge}")
            tbl_borders.append(edge_el)
        edge_el.set(qn("w:val"), "nil")


def insert_image_before_paragraph(paragraph, image_path: Path, width_inches: float) -> None:
    new_para = paragraph.insert_paragraph_before()
    new_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    new_para.paragraph_format.space_after = 0
    run = new_para.add_run()
    run.add_picture(str(image_path), width=Inches(width_inches))


def replace_placeholder_table_with_image(table, image_path: Path, width_inches: float) -> None:
    cell = table.cell(0, 0)
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.add_picture(str(image_path), width=Inches(width_inches))
    set_no_borders(table)


def replace_text_in_document(doc: Document, replacements: dict[str, str]) -> None:
    for paragraph in doc.paragraphs:
        for source, target in replacements.items():
            if source in paragraph.text:
                for run in paragraph.runs:
                    run.text = run.text.replace(source, target)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    for source, target in replacements.items():
                        if source in paragraph.text:
                            for run in paragraph.runs:
                                run.text = run.text.replace(source, target)


def find_paragraph(doc: Document, text: str):
    for paragraph in doc.paragraphs:
        if paragraph.text.strip() == text:
            return paragraph
    raise ValueError(f"Paragraph not found: {text}")


def find_table_by_snippet(doc: Document, text: str):
    for table in doc.tables:
        snippet = "\n".join(cell.text for row in table.rows for cell in row.cells)
        if text in snippet:
            return table
    raise ValueError(f"Table not found: {text}")


def update_list_of_figures(doc: Document) -> None:
    table = doc.tables[2]
    table.rows[4].cells[1].text = "Faculty Attendance Dashboard"
    table.rows[5].cells[1].text = "Student Attendance Analytics Dashboard"
    table.rows[6].cells[1].text = "Leave Request Communication Interface"


def update_result_captions(doc: Document) -> None:
    replacements = {
        "Figure 4: Login Page – Attendance Management System": "Figure 4: Faculty Attendance Dashboard",
        "Figure 5: Teacher Dashboard – Attendance Marking Interface": "Figure 5: Student Attendance Analytics Dashboard",
        "Figure 6: Attendance Report Generation View": "Figure 6: Leave Request Communication Interface",
        "The login interface provides a clean and straightforward entry point for all authorized users. Users enter their registered credentials to access the system, and the role-based routing logic directs them to the appropriate dashboard upon successful authentication.": (
            "The faculty dashboard presents a compact overview of the daily attendance workflow. "
            "It highlights student counts, present and absent totals, and quick actions that allow staff to move directly into attendance entry with minimal delay."
        ),
        "The teacher dashboard provides an organized view of assigned classes and subjects, with direct access to the attendance marking interface. Teachers can mark attendance with minimal navigation, reducing the time required to complete the task relative to manual methods.": (
            "The student analytics dashboard provides a clear summary of attendance percentage, class count, and recent trends. "
            "This view makes it easier for students to monitor their attendance status and understand subject-wise performance at a glance."
        ),
        "The report generation view allows users to specify filter criteria and retrieve formatted attendance summaries. The output clearly presents individual student attendance percentages alongside the total number of sessions conducted and attended, providing an immediate overview of academic standing.": (
            "The communication interface supports follow-up actions such as responding to leave requests and sending structured messages to students. "
            "This helps faculty handle attendance-related communication within the same digital workflow instead of relying on separate manual follow-up."
        ),
    }
    replace_text_in_document(doc, replacements)


def build_final_docx() -> Path:
    cropped = crop_system_diagrams()
    doc = Document(str(SOURCE_DOCX))

    by_paragraph = find_paragraph(doc, "BY")
    insert_image_before_paragraph(by_paragraph, LOGO_IMAGE, 2.25)

    certificate_heading = find_paragraph(doc, "CERTIFICATE")
    insert_image_before_paragraph(certificate_heading, CERTIFICATE_BANNER, 6.45)

    replace_placeholder_table_with_image(
        find_table_by_snippet(doc, "Figure 1: Block Diagram"), cropped["block"], 6.3
    )
    replace_placeholder_table_with_image(
        find_table_by_snippet(doc, "Figure 2: Data Flow Diagram"), cropped["dataflow"], 6.3
    )
    replace_placeholder_table_with_image(
        find_table_by_snippet(doc, "Figure 3: Use Case Diagram"), cropped["usecase"], 5.9
    )
    replace_placeholder_table_with_image(
        find_table_by_snippet(doc, "Figure 4: Login Page"), SCREENSHOT_1, 6.2
    )
    replace_placeholder_table_with_image(
        find_table_by_snippet(doc, "Figure 5: Teacher Dashboard"), SCREENSHOT_2, 6.2
    )
    replace_placeholder_table_with_image(
        find_table_by_snippet(doc, "Figure 6: Attendance Report Generation View"), SCREENSHOT_3, 6.2
    )

    update_list_of_figures(doc)
    update_result_captions(doc)

    doc.save(str(OUTPUT_DOCX))
    return OUTPUT_DOCX


if __name__ == "__main__":
    output = build_final_docx()
    print(output)
