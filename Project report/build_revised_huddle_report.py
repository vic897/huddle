import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
import os

print("Initializing Final Corrected Huddle Report Generation Script...")

doc = docx.Document()

# Base styling constants (Strict Black & White academic styling)
BLACK_COLOR = RGBColor(0, 0, 0)
TEXT_DARK = RGBColor(20, 20, 20)

# Page Border XML: offsetFrom="page" with space="31" (0.43 in from page edge).
# Combined with header_distance=0.16 in, footer_distance=0.16 in, and top/bottom margin=0.85 in,
# the header sits cleanly ABOVE the top border and the footer sits cleanly BELOW the bottom border!
PAGE_BORDER_XML = """
<w:pgBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:offsetFrom="page">
    <w:top w:val="double" w:sz="12" w:space="31" w:color="000000"/>
    <w:left w:val="double" w:sz="12" w:space="31" w:color="000000"/>
    <w:bottom w:val="double" w:sz="12" w:space="31" w:color="000000"/>
    <w:right w:val="double" w:sz="12" w:space="31" w:color="000000"/>
</w:pgBorders>
"""

PAGE_NUM_XML = """
<w:fldSimple xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:instr="PAGE"/>
"""

# Configure Default Normal Style
normal_style = doc.styles['Normal']
normal_style.font.name = 'Times New Roman'
normal_style.font.size = Pt(11.5)
normal_style.font.color.rgb = TEXT_DARK

def configure_section_layout(sec, left_m=1.20, right_m=0.95, top_m=0.85, bottom_m=0.85):
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(top_m)
    sec.bottom_margin = Inches(bottom_m)
    sec.left_margin = Inches(left_m)
    sec.right_margin = Inches(right_m)
    sec.header_distance = Inches(0.16)
    sec.footer_distance = Inches(0.16)
    sec._sectPr.append(parse_xml(PAGE_BORDER_XML))

def setup_header_footer(sec, printable_width=6.12):
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hrun = hp.add_run("HUDDLE: A STUDENT COLLABORATION PLATFORM")
    hrun.font.name = "Times New Roman"
    hrun.font.size = Pt(10)
    hrun.font.bold = True
    hrun.font.color.rgb = BLACK_COLOR

    fp = sec.footer.paragraphs[0]
    fp.paragraph_format.tab_stops.clear_all()
    fp.paragraph_format.tab_stops.add_tab_stop(Inches(printable_width), WD_TAB_ALIGNMENT.RIGHT)
    frun = fp.add_run("Dept of CSE, CEC\t")
    frun.font.name = "Times New Roman"
    frun.font.size = Pt(10)
    frun.font.bold = True
    frun.font.color.rgb = BLACK_COLOR
    fp._p.append(parse_xml(PAGE_NUM_XML))

def clean_text(raw_text):
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    return ' '.join(lines)

def add_body_p(doc, raw_text, size=11, bold=False, italic=False, color=None, space_after=5, space_before=0, line_spacing=1.15):
    paragraphs = []
    blocks = [b.strip() for b in raw_text.split('\n\n') if b.strip()]
    for b in blocks:
        cleaned = clean_text(b)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.line_spacing = line_spacing
        run = p.add_run(cleaned)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color if color else TEXT_DARK
        paragraphs.append(p)
    return paragraphs[-1] if paragraphs else None

def add_bullet_p(doc, bold_prefix, body_text, bullet="•", size=11, space_after=3.5, left_indent=0.25):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(left_indent)
    p.paragraph_format.first_line_indent = Inches(-0.15)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.15

    prefix_str = f"{bullet} {bold_prefix} " if bold_prefix else f"{bullet} "
    r_pre = p.add_run(prefix_str)
    r_pre.font.name = 'Times New Roman'
    r_pre.font.size = Pt(size)
    r_pre.font.bold = True
    r_pre.font.color.rgb = BLACK_COLOR

    r_body = p.add_run(clean_text(body_text))
    r_body.font.name = 'Times New Roman'
    r_body.font.size = Pt(size)
    r_body.font.bold = False
    r_body.font.color.rgb = TEXT_DARK
    return p

def add_chapter_heading(doc, chapter_num_str, title_str):
    """Left-aligned black Chapter header with keep_with_next=True."""
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p1.paragraph_format.space_before = Pt(6)
    p1.paragraph_format.space_after = Pt(2)
    p1.paragraph_format.keep_with_next = True
    r1 = p1.add_run(chapter_num_str)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(13)
    r1.font.bold = True
    r1.font.color.rgb = BLACK_COLOR

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(10)
    p2.paragraph_format.keep_with_next = True
    r2 = p2.add_run(title_str)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(15)
    r2.font.bold = True
    r2.font.color.rgb = BLACK_COLOR

def add_sec_heading(doc, text):
    """Unnumbered Section topic heading, left-aligned, black, keep_with_next=True."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = BLACK_COLOR
    return p

def add_subsec_heading(doc, text):
    """Unnumbered Subsection topic heading, left-aligned, black, keep_with_next=True."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)
    r.font.bold = True
    r.font.color.rgb = BLACK_COLOR
    return p

def add_callout_box(doc, title, text, border_color="000000", bg_color="F3F4F6"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(5.8)
    shading_xml = f'<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="clear" w:color="auto" w:fill="{bg_color}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))
    bdr_xml = f"""
    <w:tcBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
        <w:top w:val="single" w:sz="8" w:space="0" w:color="{border_color}"/>
        <w:left w:val="single" w:sz="20" w:space="0" w:color="{border_color}"/>
        <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{border_color}"/>
        <w:right w:val="single" w:sz="8" w:space="0" w:color="{border_color}"/>
    </w:tcBorders>
    """
    cell._tc.get_or_add_tcPr().append(parse_xml(bdr_xml))
    cp1 = cell.paragraphs[0]
    cp1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cp1.paragraph_format.space_after = Pt(2)
    cr1 = cp1.add_run(title)
    cr1.font.name = "Times New Roman"
    cr1.font.size = Pt(10)
    cr1.font.bold = True
    cr1.font.color.rgb = BLACK_COLOR

    cp2 = cell.add_paragraph()
    cp2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    cp2.paragraph_format.space_after = Pt(2)
    cr2 = cp2.add_run(clean_text(text))
    cr2.font.name = "Times New Roman"
    cr2.font.size = Pt(9.5)
    cr2.font.italic = True
    cr2.font.color.rgb = TEXT_DARK
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def add_figure_with_caption(doc, img_path, fig_num_caption, width=Inches(5.6), space_before=4, space_after=6):
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(space_before)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.keep_with_next = True
        r = p_img.add_run()
        r.add_picture(img_path, width=width)

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(1)
        p_cap.paragraph_format.space_after = Pt(space_after)
        rc = p_cap.add_run(fig_num_caption)
        rc.font.name = "Times New Roman"
        rc.font.size = Pt(10)
        rc.font.bold = True
        rc.font.color.rgb = BLACK_COLOR
    else:
        print(f"Warning: Image {img_path} not found!")

# =============================================================
# SECTION 1: TITLE PAGE (Physical Page 1)
# =============================================================
sec1 = doc.sections[0]
configure_section_layout(sec1, left_m=1.20, right_m=0.95, top_m=0.80, bottom_m=0.80)

p_vtu1 = doc.add_paragraph()
p_vtu1.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_vtu1.paragraph_format.space_after = Pt(1)
r_vtu1 = p_vtu1.add_run("VISVESVARAYA TECHNOLOGICAL UNIVERSITY")
r_vtu1.font.name = "Times New Roman"
r_vtu1.font.size = Pt(13)
r_vtu1.font.bold = True

p_vtu2 = doc.add_paragraph()
p_vtu2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_vtu2.paragraph_format.space_after = Pt(6)
r_vtu2 = p_vtu2.add_run("Jnana Sangama, Belgaum - 590014")
r_vtu2.font.name = "Times New Roman"
r_vtu2.font.size = Pt(11)
r_vtu2.font.bold = True

vtu_logo = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\extracted_logos\cover_image_1.jpeg"
if os.path.exists(vtu_logo):
    p_vlogo = doc.add_paragraph()
    p_vlogo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_vlogo.paragraph_format.space_after = Pt(4)
    p_vlogo.add_run().add_picture(vtu_logo, width=Inches(1.15))

p_sub = doc.add_paragraph()
p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_sub.paragraph_format.space_after = Pt(3)
r_sub = p_sub.add_run("A Mini Project Report On")
r_sub.font.name = "Times New Roman"
r_sub.font.size = Pt(11)
r_sub.font.italic = True

p_tit = doc.add_paragraph()
p_tit.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_tit.paragraph_format.space_after = Pt(5)
r_tit = p_tit.add_run("HUDDLE: A STUDENT COLLABORATION PLATFORM")
r_tit.font.name = "Times New Roman"
r_tit.font.size = Pt(14.5)
r_tit.font.bold = True
r_tit.font.color.rgb = BLACK_COLOR

p_req = doc.add_paragraph()
p_req.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_req.paragraph_format.space_after = Pt(2)
r_req = p_req.add_run("Submitted in partial fulfillment of the requirements for the V Semester of the degree of")
r_req.font.name = "Times New Roman"
r_req.font.size = Pt(10)
r_req.font.italic = True

p_deg = doc.add_paragraph()
p_deg.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_deg.paragraph_format.space_after = Pt(8)
r_deg = p_deg.add_run("Bachelor of Engineering\nin\nComputer Science and Engineering")
r_deg.font.name = "Times New Roman"
r_deg.font.size = Pt(11.5)
r_deg.font.bold = True

tbl_sg = doc.add_table(rows=1, cols=2)
tbl_sg.alignment = WD_TABLE_ALIGNMENT.CENTER
c_left, c_right = tbl_sg.cell(0, 0), tbl_sg.cell(0, 1)
c_left.width = Inches(3.0)
c_right.width = Inches(3.0)

cp_sub = c_left.paragraphs[0]
cp_sub.alignment = WD_ALIGN_PARAGRAPH.LEFT
cp_sub.paragraph_format.space_after = Pt(2)
r_sub_h = cp_sub.add_run("Submitted by:\n")
r_sub_h.font.bold = True
r_sub_h.font.size = Pt(10.5)
r_names = cp_sub.add_run("1. Vinaykumar S Mathpati\n    (USN: 1CE24CS183)\n2. Vijay L\n    (USN: 1CE24CS180)")
r_names.font.size = Pt(10)
r_names.font.bold = True

cp_gui = c_right.paragraphs[0]
cp_gui.alignment = WD_ALIGN_PARAGRAPH.RIGHT
cp_gui.paragraph_format.space_after = Pt(2)
r_gui = cp_gui.add_run("Under the Guidance of:\n")
r_gui.font.bold = True
r_gui.font.size = Pt(10.5)
r_gname = cp_gui.add_run("Mrs. Gayathri N\nAssistant Professor\nDept. of CSE, CEC")
r_gname.font.size = Pt(10)
r_gname.font.bold = True

doc.add_paragraph().paragraph_format.space_after = Pt(4)

cec_logo = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\extracted_logos\cover_image_2.jpeg"
if os.path.exists(cec_logo):
    p_clogo = doc.add_paragraph()
    p_clogo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_clogo.paragraph_format.space_after = Pt(4)
    p_clogo.add_run().add_picture(cec_logo, width=Inches(1.65))

p_dept = doc.add_paragraph()
p_dept.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_dept.paragraph_format.space_after = Pt(2)
r_dept = p_dept.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING")
r_dept.font.name = "Times New Roman"
r_dept.font.size = Pt(11)
r_dept.font.bold = True
r_dept.font.color.rgb = BLACK_COLOR

p_col = doc.add_paragraph()
p_col.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_col.paragraph_format.space_after = Pt(2)
r_col = p_col.add_run("CITY ENGINEERING COLLEGE")
r_col.font.name = "Times New Roman"
r_col.font.size = Pt(12.5)
r_col.font.bold = True

p_add = doc.add_paragraph()
p_add.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_add.paragraph_format.space_after = Pt(3)
r_add = p_add.add_run("Doddakallasandra, Kanakapura Road, Bengaluru - 560061")
r_add.font.name = "Times New Roman"
r_add.font.size = Pt(9.5)

p_ay = doc.add_paragraph()
p_ay.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_ay.paragraph_format.space_after = Pt(0)
r_ay = p_ay.add_run("ACADEMIC YEAR 2024-2025")
r_ay.font.name = "Times New Roman"
r_ay.font.size = Pt(10.5)
r_ay.font.bold = True

# =============================================================
# SECTION 2: CERTIFICATE PAGE — EXACTLY ONE COMPLETELY BLANK PAGE! (Physical Page 2)
# =============================================================
sec2 = doc.add_section()
configure_section_layout(sec2)
sec2.header.is_linked_to_previous = False
sec2.footer.is_linked_to_previous = False

p_cert_blank = doc.add_paragraph()
p_cert_blank.paragraph_format.space_after = Pt(0)
p_cert_blank.paragraph_format.space_before = Pt(0)

# =============================================================
# SECTION 3: PRELIMINARY PAGES (Roman I, II, III...)
# =============================================================
sec3 = doc.add_section()
configure_section_layout(sec3)
sec3.header.is_linked_to_previous = False
sec3.footer.is_linked_to_previous = False

sectPr3 = sec3._sectPr
pgNumType3 = OxmlElement('w:pgNumType')
pgNumType3.set(qn('w:fmt'), 'roman')
pgNumType3.set(qn('w:start'), '1')
sectPr3.append(pgNumType3)

setup_header_footer(sec3, printable_width=6.12)

# ----------------- DECLARATION (Physical Page 3, Roman I) -----------------
p_d_head = doc.add_paragraph()
p_d_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_d_head.paragraph_format.space_before = Pt(10)
p_d_head.paragraph_format.space_after = Pt(16)
r_dh = p_d_head.add_run("DECLARATION")
r_dh.font.name = "Times New Roman"
r_dh.font.size = Pt(14)
r_dh.font.bold = True
r_dh.font.color.rgb = BLACK_COLOR

d_p1 = (
    "We hereby declare that the Mini Project report entitled \"HUDDLE: A STUDENT COLLABORATION PLATFORM\" "
    "is an authentic and original record of academic project work carried out by us under the guidance and supervision "
    "of Mrs. Gayathri N, Assistant Professor, Department of Computer Science and Engineering, City Engineering College, "
    "Bengaluru. This report is submitted in partial fulfillment of the requirements for the award of the degree of "
    "Bachelor of Engineering in Computer Science and Engineering of Visvesvaraya Technological University, Belgaum."
)
add_body_p(doc, d_p1, size=11.5, space_after=8)

d_p2 = (
    "We further confirm that this project work has not been previously submitted, in whole or in part, for the award "
    "of any other degree, diploma, fellowship, or similar academic title at this or any other university or educational "
    "institution. All literature citations, architectural designs, algorithms, and open-source software libraries utilized "
    "in the realization of this system have been appropriately acknowledged and referenced in the bibliography. We assume "
    "full responsibility for the technical veracity and factual accuracy of the documentation presented herein."
)
add_body_p(doc, d_p2, size=11.5, space_after=24)

p_dsig = doc.add_paragraph()
p_dsig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p_dsig.paragraph_format.space_before = Pt(28)
r_dsig = p_dsig.add_run(
    "1. Vinaykumar S Mathpati  (USN: 1CE24CS183)\n"
    "2. Vijay L  (USN: 1CE24CS180)\n\n"
    "Department of Computer Science and Engineering\n"
    "City Engineering College, Bengaluru"
)
r_dsig.font.name = "Times New Roman"
r_dsig.font.bold = True
r_dsig.font.size = Pt(11)

doc.add_page_break()

# ----------------- ACKNOWLEDGEMENT (Physical Page 4, Roman II) -----------------
p_a_head = doc.add_paragraph()
p_a_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_a_head.paragraph_format.space_before = Pt(10)
p_a_head.paragraph_format.space_after = Pt(14)
r_ah = p_a_head.add_run("ACKNOWLEDGEMENT")
r_ah.font.name = "Times New Roman"
r_ah.font.size = Pt(14)
r_ah.font.bold = True
r_ah.font.color.rgb = BLACK_COLOR

ack_p1 = (
    "While presenting this Mini Project report on \"HUDDLE: A STUDENT COLLABORATION PLATFORM\", we consider it "
    "our privilege to convey our deepest gratitude and heartfelt appreciation to all individuals whose steadfast "
    "guidance, constructive criticism, and encouragement contributed toward the successful realization of this engineering work."
)
add_body_p(doc, ack_p1, size=11, space_after=6)

ack_p2 = (
    "First and foremost, we thank Almighty God for bestowing upon us the health, wisdom, perseverance, and clarity "
    "of thought necessary to overcome technical challenges throughout the course of this academic semester."
)
add_body_p(doc, ack_p2, size=11, space_after=6)

ack_p3 = (
    "We express our profound gratitude to our esteemed institution, City Engineering College, Bengaluru, for providing "
    "a rich academic atmosphere, state-of-the-art computational infrastructure, and high-speed networking resources."
)
add_body_p(doc, ack_p3, size=11, space_after=6)

ack_p4 = (
    "We extend our sincere thanks to Dr. P C Srikanth, Principal, City Engineering College, for his continuous "
    "encouragement, institutional patronage, and visionary leadership that consistently fosters research and engineering excellence."
)
add_body_p(doc, ack_p4, size=11, space_after=6)

ack_p5 = (
    "We place on record our sincere gratitude to Dr. Sowmya, Head of the Department, Computer Science and Engineering, "
    "for her academic stewardship, insightful feedback, and unceasing administrative support during the project lifecycle."
)
add_body_p(doc, ack_p5, size=11, space_after=6)

ack_p6 = (
    "We are deeply indebted to our respected project guide, Mrs. Gayathri N, Assistant Professor, Department of CSE, "
    "for her scholarly mentorship, meticulous reviews, and invaluable architectural guidance throughout the design, "
    "implementation, and security audit phases of the Huddle software platform."
)
add_body_p(doc, ack_p6, size=11, space_after=6)

ack_p7 = (
    "Finally, we express our profound love and gratitude to our parents, family members, teaching and laboratory staff, "
    "and fellow classmates for their enduring moral support, motivation, and cooperation throughout our engineering studies."
)
add_body_p(doc, ack_p7, size=11, space_after=14)

p_asig = doc.add_paragraph()
p_asig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p_asig.paragraph_format.space_before = Pt(14)
r_asig = p_asig.add_run("Vinaykumar S Mathpati (1CE24CS183)\nVijay L (1CE24CS180)")
r_asig.font.name = "Times New Roman"
r_asig.font.bold = True
r_asig.font.size = Pt(11)

doc.add_page_break()

# ----------------- ABSTRACT (Physical Page 5, Roman III) -----------------
p_abs_head = doc.add_paragraph()
p_abs_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_abs_head.paragraph_format.space_before = Pt(10)
p_abs_head.paragraph_format.space_after = Pt(14)
r_abh = p_abs_head.add_run("ABSTRACT")
r_abh.font.name = "Times New Roman"
r_abh.font.size = Pt(14)
r_abh.font.bold = True
r_abh.font.color.rgb = BLACK_COLOR

abstract_text = (
    "Huddle is a campus-contained web collaboration platform designed to streamline student team formation and "
    "project coordination in engineering institutions. Restricting access to verified academic email domains, "
    "the platform integrates structured competency and availability profiling, a deterministic 70:30 skill- and "
    "schedule-based matchmaking engine, and a two-tiered pitch disclosure mechanism that protects project ideas "
    "until collaboration requests are accepted. Approved teams transition into dedicated workspaces featuring "
    "persistent WebSocket STOMP messaging and ClamAV-scanned file sharing with storage quotas. Built with Next.js, "
    "Spring Boot, and PostgreSQL, Huddle unifies project discovery, team formation, and secure digital collaboration."
)
abs_word_count = len(abstract_text.split())
assert abs_word_count < 100, f"Abstract word count {abs_word_count} must be < 100!"
print(f"Verified Abstract word count: {abs_word_count} words")

add_body_p(doc, abstract_text, size=11.5, space_after=16, line_spacing=1.25)

add_callout_box(doc, "[ SCOPE NOTE — VIDEO CONFERENCING MODULE ]",
                "Notice on Video Conferencing Scope: Real-time peer-to-peer Video Conferencing is currently under active development and is intentionally reserved as a future milestone. Appropriate structural placeholders have been reserved throughout this report for subsequent integration.",
                border_color="000000", bg_color="F3F4F6")

doc.add_page_break()

# ----------------- TABLE OF CONTENTS (Physical Page 6-7, Roman IV-V) -----------------
p_toc_head = doc.add_paragraph()
p_toc_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_toc_head.paragraph_format.space_before = Pt(10)
p_toc_head.paragraph_format.space_after = Pt(10)
r_toch = p_toc_head.add_run("TABLE OF CONTENTS")
r_toch.font.name = "Times New Roman"
r_toch.font.size = Pt(14)
r_toch.font.bold = True
r_toch.font.color.rgb = BLACK_COLOR

toc_p1_data = [
    ("DECLARATION", "I", True),
    ("ACKNOWLEDGEMENT", "II", True),
    ("ABSTRACT", "III", True),
    ("LIST OF FIGURES", "VI", True),
    ("1. INTRODUCTION", "1", True),
    ("    Background", "1", False),
    ("    Objectives and Goals", "2", False),
    ("    Purpose and Scope", "3", False),
    ("2. PROBLEM STATEMENT", "4", True),
    ("    Existing System", "4", False),
    ("        Limitations of Existing System", "4", False),
    ("    Proposed System", "5", False),
    ("3. METHODOLOGY", "6", True),
    ("    User Registration and Two-Tier Verification Workflow", "6", False),
    ("    Student Profile & Competency Matrix Management", "6", False),
    ("    Tiered Project Pitch Publication and Discovery Workflow", "7", False),
    ("    Deterministic Skill & Availability Matching Engine", "7", False),
    ("    Structured Collaboration Request & Workspace Provisioning", "8", False),
    ("    Real-Time Team Communication & Channel Messaging", "8", False),
    ("    Secure File Sharing, Malware Scanning & Quota Governance", "8", False),
    ("4. SYSTEM ANALYSIS AND DESIGN", "9", True),
    ("    System Architecture", "9", False),
    ("    Data Flow Diagram (DFD Level 1)", "10", False),
    ("    UML Diagrams", "11", False),
    ("        Use Case Diagram", "11", False),
    ("        Sequence Diagram", "12", False),
    ("        Activity Diagram", "13", False),
    ("        Class Diagram", "14", False),
    ("        Component Diagram", "15", False),
    ("    Database & Entity-Relationship (ER) Schema", "16", False),
]

tbl_toc1 = doc.add_table(rows=len(toc_p1_data), cols=2)
tbl_toc1.alignment = WD_TABLE_ALIGNMENT.CENTER
for idx, (title, page, is_bold) in enumerate(toc_p1_data):
    row = tbl_toc1.rows[idx]
    c_title, c_page = row.cells[0], row.cells[1]
    c_title.width = Inches(5.3)
    c_page.width = Inches(0.8)

    pt = c_title.paragraphs[0]
    pt.paragraph_format.space_after = Pt(1.5)
    pt.paragraph_format.space_before = Pt(1)
    rt = pt.add_run(title)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(9.5)
    rt.font.bold = is_bold
    rt.font.color.rgb = BLACK_COLOR

    pp = c_page.paragraphs[0]
    pp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pp.paragraph_format.space_after = Pt(1.5)
    pp.paragraph_format.space_before = Pt(1)
    rp = pp.add_run(page)
    rp.font.name = "Times New Roman"
    rp.font.size = Pt(9.5)
    rp.font.bold = is_bold
    rp.font.color.rgb = BLACK_COLOR

doc.add_page_break()

p_toc2_head = doc.add_paragraph()
p_toc2_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_toc2_head.paragraph_format.space_before = Pt(10)
p_toc2_head.paragraph_format.space_after = Pt(10)
r_toch2 = p_toc2_head.add_run("TABLE OF CONTENTS (Continued)")
r_toch2.font.name = "Times New Roman"
r_toch2.font.size = Pt(13)
r_toch2.font.bold = True
r_toch2.font.color.rgb = BLACK_COLOR

toc_p2_data = [
    ("5. IMPLEMENTATION", "17", True),
    ("    Module Description", "17", False),
    ("        Frontend Presentation Tier", "17", False),
    ("        Backend Application Tier & Security Filter Chain", "17", False),
    ("        Database & Relational Persistence Layer", "17", False),
    ("        Two-Tier Authentication & Institutional Domain Gate", "18", False),
    ("        Matchmaking Algorithm & Explainability Scoring", "18", False),
    ("        Persistent WebSocket Messaging Subsystem", "18", False),
    ("        File Sharing, ClamAV Scanning & Safety Reviews", "19", False),
    ("        Idea Protection & Security Hardening", "19", False),
    ("        Video Conferencing Integration [PLACEHOLDER]", "19", False),
    ("        Deployment & Infrastructure Configuration", "19", False),
    ("6. RESULTS AND DISCUSSION", "20", True),
    ("    Demonstration of Implemented Features", "20", False),
    ("    Technical Verification & Test Results", "26", False),
    ("7. CONCLUSION AND FUTURE SCOPE", "27", True),
    ("    Conclusion", "27", False),
    ("    Future Scope", "27", False),
    ("BIBLIOGRAPHY", "28", True),
]

tbl_toc2 = doc.add_table(rows=len(toc_p2_data), cols=2)
tbl_toc2.alignment = WD_TABLE_ALIGNMENT.CENTER
for idx, (title, page, is_bold) in enumerate(toc_p2_data):
    row = tbl_toc2.rows[idx]
    c_title, c_page = row.cells[0], row.cells[1]
    c_title.width = Inches(5.3)
    c_page.width = Inches(0.8)

    pt = c_title.paragraphs[0]
    pt.paragraph_format.space_after = Pt(1.5)
    pt.paragraph_format.space_before = Pt(1)
    rt = pt.add_run(title)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(9.5)
    rt.font.bold = is_bold
    rt.font.color.rgb = BLACK_COLOR

    pp = c_page.paragraphs[0]
    pp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pp.paragraph_format.space_after = Pt(1.5)
    pp.paragraph_format.space_before = Pt(1)
    rp = pp.add_run(page)
    rp.font.name = "Times New Roman"
    rp.font.size = Pt(9.5)
    rp.font.bold = is_bold
    rp.font.color.rgb = BLACK_COLOR

doc.add_page_break()

# ----------------- LIST OF FIGURES (Physical Page 8, Roman VI) -----------------
p_lof_head = doc.add_paragraph()
p_lof_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_lof_head.paragraph_format.space_before = Pt(10)
p_lof_head.paragraph_format.space_after = Pt(12)
r_lofh = p_lof_head.add_run("LIST OF FIGURES")
r_lofh.font.name = "Times New Roman"
r_lofh.font.size = Pt(14)
r_lofh.font.bold = True
r_lofh.font.color.rgb = BLACK_COLOR

lof_data = [
    ("Fig 4.1", "System Architecture of Huddle Platform", "9"),
    ("Fig 4.2", "Data Flow Diagram (Level 1 DFD) of Huddle Platform", "10"),
    ("Fig 4.3.1", "Use Case Diagram of Huddle Platform", "11"),
    ("Fig 4.3.2", "Sequence Diagram: Collaboration Request & Team Formation", "12"),
    ("Fig 4.3.3", "Activity Diagram: Matchmaking & File Sharing Lifecycle", "13"),
    ("Fig 4.3.4", "Class Diagram of Entity Domain Models", "14"),
    ("Fig 4.3.5", "Component Diagram of Huddle Architecture", "15"),
    ("Fig 4.4", "Entity-Relationship (ER) Schema of Relational Database", "16"),
    ("Fig 6.1", "Landing Page & Institutional Collaboration Portal", "20"),
    ("Fig 6.2", "User Registration & Institutional Authentication Interface", "20"),
    ("Fig 6.3", "Student Dashboard & Project Workspace Overview", "21"),
    ("Fig 6.4", "Student Profile & Competency Management Interface", "21"),
    ("Fig 6.5", "Project Discovery & Filtering Interface", "22"),
    ("Fig 6.6", "Student Directory & Campus Peer Discovery", "22"),
    ("Fig 6.7", "Create Project Post & Tiered Pitch Definition Interface", "23"),
    ("Fig 6.8", "Skill-Based Matchmaking Engine Recommendation Results", "23"),
    ("Fig 6.9", "Collaboration Requests & Peer Pitch Review Interface", "24"),
    ("Fig 6.10", "Active Team Collaboration Workspace & Project Hub", "24"),
    ("Fig 6.11", "Persistent Real-Time Messaging & Workspace Chat Interface", "25"),
    ("Fig 6.12", "Secure File Sharing, ClamAV Scanning & Version Management", "25"),
    ("Fig 6.13", "Video Conferencing Module [PLACEHOLDER FIGURE]", "26"),
]

tbl_lof = doc.add_table(rows=len(lof_data), cols=3)
tbl_lof.alignment = WD_TABLE_ALIGNMENT.CENTER
for idx, (fnum, ftitle, fpage) in enumerate(lof_data):
    row = tbl_lof.rows[idx]
    c_num, c_title, c_page = row.cells[0], row.cells[1], row.cells[2]
    c_num.width = Inches(1.1)
    c_title.width = Inches(4.4)
    c_page.width = Inches(0.6)

    pn = c_num.paragraphs[0]
    pn.paragraph_format.space_after = Pt(2)
    rn = pn.add_run(fnum)
    rn.font.name = "Times New Roman"
    rn.font.size = Pt(9.5)
    rn.font.bold = True
    rn.font.color.rgb = BLACK_COLOR

    pt = c_title.paragraphs[0]
    pt.paragraph_format.space_after = Pt(2)
    rt = pt.add_run(ftitle)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(9.5)

    pp = c_page.paragraphs[0]
    pp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pp.paragraph_format.space_after = Pt(2)
    rp = pp.add_run(fpage)
    rp.font.name = "Times New Roman"
    rp.font.size = Pt(9.5)

# =============================================================
# SECTION 4: MAIN BODY (Arabic 1, 2, 3...)
# =============================================================
sec4 = doc.add_section()
configure_section_layout(sec4)
sec4.header.is_linked_to_previous = False
sec4.footer.is_linked_to_previous = False

sectPr4 = sec4._sectPr
pgNumType4 = OxmlElement('w:pgNumType')
pgNumType4.set(qn('w:fmt'), 'decimal')
pgNumType4.set(qn('w:start'), '1')
sectPr4.append(pgNumType4)

setup_header_footer(sec4, printable_width=6.12)

# -------------------------------------------------------------
# CHAPTER 1: INTRODUCTION
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 1", "INTRODUCTION")
add_sec_heading(doc, "Background")

p_bg1 = (
    "In modern higher engineering education, practical software engineering competence is fostered through "
    "collaborative project-based learning. Undergraduate and postgraduate computer science curricula heavily "
    "emphasize team-oriented capstone projects, course mini-projects, and multidisciplinary hackathon initiatives. "
    "These collaborative undertakings emulate real-world software engineering environments, requiring students "
    "to partition responsibilities across specialized roles—such as frontend engineers, backend system architects, "
    "database administrators, and quality assurance specialists. Successfully delivering complex software projects "
    "demands not only individual coding acumen, but also synergistic coordination and complementary team expertise."
)
add_body_p(doc, p_bg1, size=11, space_after=6)

p_bg2 = (
    "However, despite the critical academic importance of team projects, university campuses persistently suffer "
    "from acute coordination barriers. Engineering students operate within isolated departmental and semester "
    "silos, rarely possessing systematic visibility into the skills, interests, and availability of peers across "
    "different sections or branches. Traditionally, students have resorted to informal, unverified communication "
    "channels—such as WhatsApp group chats, Discord servers, batch-wide Telegram channels, and physical notice boards—to "
    "recruit project teammates. These ad-hoc mediums lack institutional identity verification, fail to provide "
    "structured competency indexing, offer zero protection for proprietary project concepts, and lack integrated "
    "project management and secure file exchange infrastructure."
)
add_body_p(doc, p_bg2, size=11, space_after=6)

p_bg3 = (
    "To resolve this structural challenge, HUDDLE was engineered as a dedicated, campus-contained student collaboration "
    "platform. By restricting registration to verified collegiate domains (@cityengineeringcollege.ac.in), Huddle establishes "
    "a secure, trusted ecosystem where authentic engineering students can publish project concepts, discover complementary "
    "collaborators through an explainable matchmaking engine, negotiate team membership via structured requests, and execute "
    "their work within workspaces fortified by real-time messaging and malware-scanned file sharing."
)
add_body_p(doc, p_bg3, size=11, space_after=8)

doc.add_page_break()

add_sec_heading(doc, "Objectives and Goals")

p_obj_intro = (
    "The primary objective of Project Huddle is to design, develop, and evaluate an enterprise-grade, privacy-preserving, "
    "and intuitive digital workspace that streamlines the end-to-end lifecycle of collegiate student team formation and "
    "project collaboration. The concrete engineering goals achieved by the platform include:"
)
add_body_p(doc, p_obj_intro, size=11, space_after=5)

add_bullet_p(doc, "Institutional Trust Verification:",
             "Establish an impenetrable authentication boundary using a two-tier verification mechanism combining cryptographic "
             "email mailbox token validation (SHA-256 tokens with 24-hour expiration) and strict campus domain allowlisting "
             "(@cityengineeringcollege.ac.in), eliminating external bots, spam, and unverified commercial actors.", bullet="•", size=10.5)

add_bullet_p(doc, "Standardized Competency & Availability Profiling:",
             "Provide students with a structured competency taxonomy to index technical proficiencies across categorized skill "
             "domains (Languages, Frameworks, Databases, Tools) alongside granular weekly availability schedules (weekday mornings, "
             "weekday evenings, weekends), eliminating ambiguous resume claims.", bullet="•", size=10.5)

add_bullet_p(doc, "Explainable Algorithmic Matchmaking:",
             "Implement a deterministic, explainable matchmaking algorithm based on a 70/30 composite linear scoring formula "
             "(70% skill complementarity, 30% schedule overlap) with an explicit hard cutoff that excludes candidates with zero "
             "skill overlap, providing transparent mathematical breakdowns.", bullet="•", size=10.5)

add_bullet_p(doc, "Intellectual Property & Idea Protection:",
             "Safeguard student project concepts through a two-tiered pitch disclosure model: public discovery feeds display only "
             "brief high-level overviews, while detailed technical specifications, database schemas, and architectures remain "
             "gated until the project author formally approves a collaboration request.", bullet="•", size=10.5)

add_bullet_p(doc, "Collaborative Workspaces & Real-Time Messaging:",
             "Facilitate seamless team execution by automatically provisioning dedicated project workspaces upon collaboration "
             "acceptance, equipped with persistent real-time messaging over Spring WebSocket STOMP infrastructure.", bullet="•", size=10.5)

add_bullet_p(doc, "Secure Malware-Scanned File Sharing:",
             "Equip workspaces with an authenticated digital asset repository integrated with the ClamAV antivirus daemon via TCP "
             "socket INSTREAM scanning, SHA-256 cryptographic integrity verification, fail-closed quarantine policies, and per-user "
             "storage quotas (100MB limit with multi-stage warning thresholds).", bullet="•", size=10.5)

doc.add_page_break()

add_sec_heading(doc, "Purpose and Scope")

p_sc1 = (
    "The purpose of this report is to present an exhaustive architectural, engineering, and academic analysis of the "
    "Huddle platform. The documentation covers the complete system development lifecycle, architectural design, "
    "mathematical models, module implementations, empirical results, and security evaluations. In accordance with rigorous "
    "software engineering standards, this report documents the fully implemented platform through the File Sharing feature "
    "milestone."
)
add_body_p(doc, p_sc1, size=11, space_after=6)

p_sc_intro = "The functional and architectural scope of the system encompasses:"
add_body_p(doc, p_sc_intro, size=11, space_after=4)

add_bullet_p(doc, "Full-Stack Architecture:", "A decoupled presentation tier developed with Next.js 16 (React 19, TypeScript) interfacing with a Spring Boot 3 (Java 17, Spring Security 6) enterprise application tier.", bullet="•", size=10.5)
add_bullet_p(doc, "Relational Persistence:", "A normalized relational database managed in PostgreSQL 18 spanning 27 tables under Flyway migrations (V1 to V6).", bullet="•", size=10.5)
add_bullet_p(doc, "Trust Verification:", "Two-tier authentication incorporating SHA-256 email mailbox tokens, BCrypt password hashing, and campus domain allowlisting.", bullet="•", size=10.5)
add_bullet_p(doc, "Competency Management:", "Structured user profiling, technical skill indexing, and weekly availability declarations.", bullet="•", size=10.5)
add_bullet_p(doc, "Matchmaking Engine:", "Algorithmic calculation of candidate compatibility using the 70/30 composite score formula.", bullet="•", size=10.5)
add_bullet_p(doc, "Idea Governance:", "Gated two-tiered disclosure protecting proprietary specifications from public discovery feeds.", bullet="•", size=10.5)
add_bullet_p(doc, "Collaboration Lifecycle:", "Formal request workflow (pending, accepted, rejected, withdrawn) with automated workspace provisioning.", bullet="•", size=10.5)
add_bullet_p(doc, "Real-Time Communication:", "Channel-based STOMP messaging over WebSocket with SockJS fallback and persistence-first delivery.", bullet="•", size=10.5)
add_bullet_p(doc, "Secure File Management:", "Multipart file upload processing, ClamAV antivirus stream inspection, SHA-256 hashing, and 100MB storage quotas.", bullet="•", size=10.5)

add_callout_box(doc, "[ SCOPE RESTRICTION — VIDEO CONFERENCING MODULE ]",
                "Notice on Video Conferencing Scope: Real-time peer-to-peer Video Conferencing is currently under active development and is intentionally reserved as a future milestone. In accordance with strict academic guidelines, Video Conferencing is NOT documented as an operational feature of the current release. Appropriate structural placeholders have been reserved throughout this report for subsequent integration.",
                border_color="000000", bg_color="F3F4F6")

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 2: PROBLEM STATEMENT
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 2", "PROBLEM STATEMENT")
add_sec_heading(doc, "Existing System")

p_ex_desc = (
    "In conventional academic institutions, the process of assembling student project teams is largely unstructured, "
    "ad-hoc, and manual. When students conceptualize an engineering idea, they typically broadcast unvetted messages across "
    "general WhatsApp groups, unofficial Discord servers, or batch Telegram channels. Alternatively, they depend on "
    "geographical proximity, pre-existing social circles, or casual classroom inquiries. Departmental faculty coordinators "
    "rely on physical notice boards or shared static spreadsheets where students manually record their names and arbitrary skill claims."
)
add_body_p(doc, p_ex_desc, size=11, space_after=6)

add_subsec_heading(doc, "Limitations of Existing System")
p_lim_intro = "The existing modalities suffer from fundamental structural limitations that severely impede academic productivity:"
add_body_p(doc, p_lim_intro, size=11, space_after=5)

add_bullet_p(doc, "Identity Spoofing & Lack of Institutional Trust:",
             "Informal chat groups lack institutional verification mechanisms. Non-students, unverified third parties, and commercial "
             "brokers routinely access campus channels, leading to spam, privacy breaches, and compromised academic integrity.", bullet="•", size=10.5)

add_bullet_p(doc, "Non-Standardized Skill Nomenclature:",
             "Competencies listed in informal bios or static spreadsheets lack standardized categorization or proficiency metrics. "
             "A student listing 'Python' may possess only introductory syntax knowledge, whereas another possesses production backend "
             "experience, preventing accurate peer capability assessment.", bullet="•", size=10.5)

add_bullet_p(doc, "Schedule Misalignment & Team Attrition:",
             "Student collaboration initiatives fail most frequently due to irreconcilable schedule conflicts. Informal avenues offer "
             "no visibility into weekly availability, resulting in high rates of student drop-outs and last-minute project abandonment.", bullet="•", size=10.5)

add_bullet_p(doc, "Intellectual Property Vulnerability & Idea Theft:",
             "Broadcasting novel project concepts in public chat channels exposes intellectual property to hundreds of passive observers, "
             "creating a pervasive risk of idea copying before a dedicated development team can be assembled.", bullet="•", size=10.5)

add_bullet_p(doc, "Disconnected Toolchains & Insecure File Exchange:",
             "Informal messaging channels lack dedicated workspace tools. Code archives, diagrams, and project reports shared over "
             "social apps become rapidly fragmented and expose student workstations to uninspected malware and scripts.", bullet="•", size=10.5)

doc.add_page_break()

add_sec_heading(doc, "Proposed System")

p_pr1 = (
    "To overcome the vulnerabilities and inefficiencies of existing ad-hoc mechanisms, HUDDLE introduces a cohesive, "
    "campus-contained collaboration platform specifically engineered for university engineering students. Huddle replaces "
    "fragmented chat boards with an integrated, secure, full-stack architectural framework that unifies student discovery, "
    "competency vetting, team formation, persistent communication, and digital asset governance."
)
add_body_p(doc, p_pr1, size=11, space_after=6)

p_pr_intro = "Key architectural innovations and functional capabilities introduced by the Proposed System include:"
add_body_p(doc, p_pr_intro, size=11, space_after=5)

add_bullet_p(doc, "Campus Domain-Gated Access:",
             "Strict enforcement of institutional email domains (@cityengineeringcollege.ac.in) combined with cryptographic SHA-256 "
             "mailbox tokens ensures that every platform user is an authenticated campus scholar.", bullet="•", size=10.5)

add_bullet_p(doc, "Standardized Competency & Availability Taxonomy:",
             "A structured profile subsystem where students index technical proficiencies across defined categories and declare "
             "specific weekly availability bands, establishing an objective baseline for team matchmaking.", bullet="•", size=10.5)

add_bullet_p(doc, "Explainable Matchmaking Engine:",
             "A deterministic scoring engine calculating candidate compatibility using a 70/30 weighted formula (70% skill complementarity, "
             "30% availability overlap) with an explicit cutoff for zero skill overlap, returning transparent mathematical match explanations.", bullet="•", size=10.5)

add_bullet_p(doc, "Two-Tiered Pitch Disclosure:",
             "Idea protection enforced at the database and API layer. Project briefs are openly discoverable, while detailed technical "
             "specifications remain encrypted and restricted until the author formally approves a collaboration request.", bullet="•", size=10.5)

add_bullet_p(doc, "Automated Workspace Provisioning:",
             "Accepted collaboration requests automatically transition into multi-member project workspaces featuring role-based "
             "access governance (Owner, Admin, Member) and shared project hubs.", bullet="•", size=10.5)

add_bullet_p(doc, "Fortified Digital Collaboration Channels:",
             "High-performance WebSocket STOMP messaging for instant communication paired with a dedicated File Sharing subsystem "
             "incorporating ClamAV antivirus daemon TCP socket INSTREAM scanning, SHA-256 integrity validation, and 100MB user quotas.", bullet="•", size=10.5)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 3: METHODOLOGY
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 3", "METHODOLOGY")

p_met_intro = (
    "The engineering methodology adopted for the development of Huddle adheres to Agile Software Engineering principles "
    "coupled with Clean Architecture paradigms. The system is partitioned into autonomous yet cohesive functional workflows, "
    "each mapped to specialized presentation components, REST controllers, domain services, and database persistence layers. "
    "The operational workflows governing onboarding and student profile management are detailed below."
)
add_body_p(doc, p_met_intro, size=11, space_after=6)

add_sec_heading(doc, "User Registration and Two-Tier Verification Workflow")
add_body_p(doc, "The onboarding methodology enforces a rigorous two-tier verification pipeline to eliminate account spoofing:", size=10.5, space_after=4)
add_bullet_p(doc, "Registration Initiation:", "The student submits their full name, institutional email address, and a plaintext password. The backend validates password complexity and verifies RFC 5322 email syntax conformance.", bullet="•", size=10.5)
add_bullet_p(doc, "Mailbox Token Issuance:", "A cryptographically secure random token is generated, hashed via SHA-256, and stored in the email_verification_tokens table with a strict 24-hour expiration window and a 60-second cooldown period between resend attempts.", bullet="•", size=10.5)
add_bullet_p(doc, "Domain Allowlist Verification:", "Upon confirming the token link, the backend checks the email domain against the campus allowlist (@cityengineeringcollege.ac.in). If matching, the user's institution_status is set to VERIFIED; otherwise, it remains PENDING, restricting access to campus project discovery feeds.", bullet="•", size=10.5)

add_sec_heading(doc, "Student Profile & Competency Matrix Management")
add_body_p(doc, "To establish an objective baseline for team matchmaking, students complete a structured competency matrix:", size=10.5, space_after=4)
add_bullet_p(doc, "Skill Categorization:", "Technical competencies are cataloged under standardized domains (Languages, Frameworks, Databases, Tools) and rated by proficiency levels.", bullet="•", size=10.5)
add_bullet_p(doc, "Availability Scheduling:", "Weekly time commitments are declared across standardized bands (weekday mornings, weekday afternoons, weekday evenings, weekend days, weekend nights).", bullet="•", size=10.5)
add_bullet_p(doc, "Portfolio Integration:", "External profiles (GitHub, LinkedIn, personal portfolio URLs) and academic branch details are stored in relational child tables (user_skills, user_availability) bound by foreign key constraints to the users table.", bullet="•", size=10.5)

doc.add_page_break()

add_sec_heading(doc, "Tiered Project Pitch Publication and Discovery Workflow")
add_body_p(doc, "Huddle introduces a dual-layer information disclosure architecture to reconcile project discoverability with intellectual property protection:", size=10.5, space_after=4)
add_bullet_p(doc, "Brief Description (Public Pitch):", "A concise 2-3 sentence overview highlighting the project's vision, required tech stack, and core objectives. This summary is openly accessible across the project exploration feed to stimulate peer interest.", bullet="•", size=10.5)
add_bullet_p(doc, "Full Description (Confidential Specification):", "An in-depth document detailing system architecture, API schemas, algorithms, and execution strategies. This content is masked at the database query level for unapproved viewers and is strictly transmitted only when the requester holds an ACCEPTED collaboration state.", bullet="•", size=10.5)

add_sec_heading(doc, "Deterministic Skill & Availability Matching Engine")
p_m_match_intro = (
    "The matchmaking engine operates deterministically to eliminate human bias and opaque algorithmic recommendations. "
    "Given a project post P requiring desired skills S_P and availability A_P, and a candidate student C possessing skills S_C "
    "and availability A_C:"
)
add_body_p(doc, p_m_match_intro, size=10.5, space_after=4)

add_bullet_p(doc, "Skill Score Computation:", "The engine calculates the exact string set intersection (normalized to lowercase and trimmed): Skill_Score = |S_P ∩ S_C| / |S_P|.", bullet="•", size=10.5)
add_bullet_p(doc, "Availability Overlap Computation:", "Schedule compatibility is computed by evaluating whether declared weekly time slots overlap: Availability_Score = 1.0 if |A_P ∩ A_C| > 0 else 0.0.", bullet="•", size=10.5)
add_bullet_p(doc, "Composite Linear Combination:", "The final match score is computed using fixed empirical weights: Composite_Score = (0.7 * Skill_Score) + (0.3 * Availability_Score).", bullet="•", size=10.5)
add_bullet_p(doc, "Hard Cutoff:", "If Skill_Score == 0.0, the candidate or project is immediately discarded (Composite_Score = 0.0), guaranteeing that candidates with schedule availability but zero technical relevance are never recommended.", bullet="•", size=10.5)

p_m_match_ex = (
    "For example, if a project requires React, Spring Boot, and PostgreSQL (3 skills) and weekend availability (1 slot), a candidate "
    "possessing React, Spring Boot (2/3 = 0.67 skill score) and weekend availability (1.0 availability score) receives a composite "
    "score of: (0.7 * 0.67) + (0.3 * 1.0) = 0.469 + 0.30 = 0.77 (77% match), with full explanation of matched vs missing skills."
)
add_body_p(doc, p_m_match_ex, size=10.5, space_after=6)

doc.add_page_break()

add_sec_heading(doc, "Structured Collaboration Request & Workspace Provisioning")
add_body_p(doc, "Team formation transitions through a strictly governed finite state machine:", size=10.5, space_after=4)
add_bullet_p(doc, "Request Submission:", "A student submits a CollabRequest detailing their motivation, pitch, and proposed contributions.", bullet="•", size=10.5)
add_bullet_p(doc, "Owner Review:", "The project owner receives a real-time notification, inspecting the applicant's profile and match breakdown.", bullet="•", size=10.5)
add_bullet_p(doc, "Workspace Transition:", "Upon owner acceptance, the request status transitions to ACCEPTED. The system automatically initializes a record in the collaborations table, registers a collaboration_members record with MEMBER role, grants access to the full pitch specification, and unlocks workspace real-time channels.", bullet="•", size=10.5)

add_sec_heading(doc, "Real-Time Team Communication & Channel Messaging")
add_body_p(doc, "Workspace communication utilizes a hybrid REST and WebSocket architecture:", size=10.5, space_after=4)
add_bullet_p(doc, "Protocol:", "Spring WebSocket with STOMP protocol layered over SockJS transport.", bullet="•", size=10.5)
add_bullet_p(doc, "Channel Security:", "WebSocketAuthInterceptor intercepts CONNECT and SUBSCRIBE frames, validating JWT tokens and checking active workspace membership in PostgreSQL before permitting channel subscription.", bullet="•", size=10.5)
add_bullet_p(doc, "Persistence-First Guarantee:", "Messages are written to the chat_messages table prior to broker broadcast, ensuring that logs are preserved across client disconnects or server restarts.", bullet="•", size=10.5)

add_sec_heading(doc, "Secure File Sharing, Malware Scanning & Quota Governance")
add_body_p(doc, "The File Sharing subsystem implements enterprise security practices:", size=10.5, space_after=4)
add_bullet_p(doc, "Multi-Stage Validation:", "Files are verified against permitted MIME types, sanitized filenames, and an immediate SHA-256 hash is computed.", bullet="•", size=10.5)
add_bullet_p(doc, "ClamAV TCP Antivirus Scan:", "Upload byte streams are relayed to the ClamAV daemon using TCP socket INSTREAM protocol. Responses containing FOUND trigger an immediate INFECTED status. Connection failures default to fail-closed quarantine.", bullet="•", size=10.5)
add_bullet_p(doc, "Quotas & Governance:", "Each student has a 100MB storage quota. Warnings are triggered at 80%, 95%, and 100% capacity thresholds. Overdue safety reviews trigger automated scheduled administrative reminders.", bullet="•", size=10.5)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 4: SYSTEM ANALYSIS AND DESIGN (Was Chapter 5)
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 4", "SYSTEM ANALYSIS AND DESIGN")
add_sec_heading(doc, "System Architecture")

p_arch_intro = (
    "The Huddle platform is engineered according to the classical 3-Tier Enterprise Architecture model, ensuring high cohesion, "
    "loose coupling, and robust separation of concerns across client, application, and persistence layers:"
)
add_body_p(doc, p_arch_intro, size=10.5, space_after=4)

add_bullet_p(doc, "Presentation Tier (Client):", "Powered by Next.js 16 and React 19, this tier provides responsive user interfaces rendered via Tailwind CSS. It manages client-side authentication states (JWT storage in browser localStorage), dynamic route handling, and bidirectional WebSocket communication via the @stomp/stompjs client.", bullet="•", size=10)
add_bullet_p(doc, "Application Tier (Backend):", "Implemented in Spring Boot 3 with Java 17, this tier hosts the core business logic, Spring Security filter chain, REST controllers, the deterministic matchmaking engine, collaboration lifecycle managers, and the ClamAV file scanner integration.", bullet="•", size=10)
add_bullet_p(doc, "Data & Storage Tier:", "Encapsulates the PostgreSQL 18 relational database (27 version-controlled tables), the local physical file repository, and the ClamAV daemon socket service.", bullet="•", size=10)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_1_System_Architecture.png",
                        "Figure 4.1: System Architecture of Huddle Platform", width=Inches(5.6), space_before=4, space_after=4)

doc.add_page_break()

add_sec_heading(doc, "Data Flow Diagram (DFD Level 1)")

p_dfd_intro = (
    "The Data Flow Diagram (DFD Level 1) traces the movement and transformation of data across external entities, processing centers, "
    "and persistent data repositories. As illustrated in Figure 4.2:"
)
add_body_p(doc, p_dfd_intro, size=10.5, space_after=4)

add_bullet_p(doc, "Process 1.0 (Registration & Domain Auth):", "Validates registration data from Student User against domain rules before writing to Data Store D1 (Users & Tokens).", bullet="•", size=10)
add_bullet_p(doc, "Process 2.0 (Profile Management):", "Routes skill and schedule vectors into D1.", bullet="•", size=10)
add_bullet_p(doc, "Process 3.0 (Project Post & Discovery):", "Records project pitches in D2 (Projects & Posts).", bullet="•", size=10)
add_bullet_p(doc, "Process 4.0 (Matchmaking Engine):", "Retrieves data from D1 and D2, computes the 70/30 composite score, and outputs ranked recommendations.", bullet="•", size=10)
add_bullet_p(doc, "Process 5.0 & 6.0 (Collaboration & Messaging):", "Processes join requests and logs messages in D3 (Collabs & Messages), broadcasting STOMP frames.", bullet="•", size=10)
add_bullet_p(doc, "Process 7.0 (File Sharing & Scanning):", "Streams file bytes to the ClamAV daemon, updating metadata in D4 (Files & Quarantine).", bullet="•", size=10)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_2_Data_Flow_Diagram.png",
                        "Figure 4.2: Data Flow Diagram (Level 1 DFD) of Huddle Platform", width=Inches(5.6), space_before=4, space_after=4)

doc.add_page_break()

add_sec_heading(doc, "UML Diagrams")
p_uml_intro = "Unified Modeling Language (UML) diagrams provide standard structural and behavioral perspectives of the system."
add_body_p(doc, p_uml_intro, size=11, space_after=4)

add_subsec_heading(doc, "Use Case Diagram")
p_uc_desc = (
    "The Use Case Diagram depicted in Figure 4.3.1 formalizes the functional boundaries between platform actors and system capabilities. "
    "The primary actor, 'Verified Student', interacts with use cases such as registering with an institutional email, configuring "
    "competency profiles, publishing tiered project pitches, discovering peer projects, executing matchmaking queries, submitting "
    "collaboration requests, participating in real-time chat, and uploading scanned project files. The secondary actor, 'System Admin', "
    "interacts with governance use cases including reviewing quarantined files, auditing membership events, and enforcing moderation reports. "
    "A dashed future use case is reserved for Video Conferencing."
)
add_body_p(doc, p_uc_desc, size=10.5, space_after=4)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_1_Use_Case_Diagram.png",
                        "Figure 4.3.1: Use Case Diagram of Huddle Platform", width=Inches(5.6), space_before=4, space_after=4)

doc.add_page_break()

add_subsec_heading(doc, "Sequence Diagram")
p_seq_desc = (
    "The Sequence Diagram in Figure 4.3.2 models the chronological object interactions during collaboration request submission and team "
    "workspace provisioning. The requester (Student A) triggers a join request with a pitch message via the Next.js frontend. The API "
    "persists a pending record in collab_requests and dispatches a WebSocket notification to the post owner (Student B). Upon review, "
    "Student B invokes the acceptance endpoint. The backend executes a database transaction that updates the request to ACCEPTED, "
    "creates a collaboration record, registers membership roles, and broadcasts a workspace creation event, immediately unlocking "
    "the full technical pitch and live chat channel."
)
add_body_p(doc, p_seq_desc, size=10.5, space_after=4)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_2_Sequence_Diagram.png",
                        "Figure 4.3.2: Sequence Diagram: Collaboration Request & Team Formation", width=Inches(5.6), space_before=4, space_after=4)

doc.add_page_break()

add_subsec_heading(doc, "Activity Diagram")
p_act_desc = (
    "Figure 4.3.3 delineates the control flow logic across the matchmaking and file sharing lifecycles. The activity sequence begins "
    "with user query parameters, extracts candidate pools from the database, executes set intersection for skills, evaluates schedule "
    "overlap, and calculates the 70/30 composite score. Zero-score items are pruned. Following team formation, when a user uploads a "
    "project document, the system computes a SHA-256 hash and initiates a TCP INSTREAM socket connection to the ClamAV daemon. "
    "A decision fork evaluates the scanner response: clean files transition to the APPROVED state and are persisted to disk; infected "
    "or unverified files transition to QUARANTINED, alerting platform administrators."
)
add_body_p(doc, p_act_desc, size=10.5, space_after=4)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_3_Activity_Diagram.png",
                        "Figure 4.3.3: Activity Diagram: Matchmaking & File Sharing Lifecycle", width=Inches(5.6), space_before=4, space_after=4)

doc.add_page_break()

add_subsec_heading(doc, "Class Diagram")
p_cls_desc = (
    "The Class Diagram in Figure 4.3.4 illustrates the structural relationships between domain entity models. The User entity maintains "
    "one-to-many associations with UserSkill, UserAvailability, ProjectPost, and CollabRequest. The ProjectPost entity defines the core "
    "pitch attributes, while Collaboration governs multi-member workspace state. File entities (ProjectFile, FileVersion) maintain foreign "
    "key relationships with Collaboration, recording cryptographic checksums and safety statuses."
)
add_body_p(doc, p_cls_desc, size=10.5, space_after=4)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_4_Class_Diagram.png",
                        "Figure 4.3.4: Class Diagram of Entity Domain Models", width=Inches(5.6), space_before=4, space_after=4)

doc.add_page_break()

add_subsec_heading(doc, "Component Diagram")
p_cmp_desc = (
    "The Component Diagram in Figure 4.3.5 portrays the high-level physical software modules and their execution boundaries. The client "
    "package includes AuthContext, ProjectExplorer, MessagingClient, and FileManager. The backend Spring Boot package encapsulates "
    "SecurityFilter, WebSocketInterceptor, MatchmakerService, CollaborationLifecycle, FileService, and ClamAVScanner, interfacing with "
    "Spring Data JPA repositories. Infrastructure components encompass the PostgreSQL RDBMS and local file disk. A reserved placeholder "
    "indicates the future WebRTC Gateway component."
)
add_body_p(doc, p_cmp_desc, size=10.5, space_after=4)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_5_Component_Diagram.png",
                        "Figure 4.3.5: Component Diagram of Huddle Architecture", width=Inches(5.6), space_before=4, space_after=4)

doc.add_page_break()

add_sec_heading(doc, "Database & Entity-Relationship (ER) Schema")
p_er_desc = (
    "The relational database schema is managed via PostgreSQL 18 and Flyway migrations V1 through V6, spanning 27 normalized tables. "
    "Figure 4.4 details primary key / foreign key relationships between primary entities (users, project_posts, collab_requests, "
    "collaborations, collaboration_members, chat_messages, project_files) and child collection tables (user_skills, user_availability, "
    "post_desired_skills). Referential integrity is strictly maintained through ON DELETE CASCADE and foreign key constraints."
)
add_body_p(doc, p_er_desc, size=10.5, space_after=4)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_4_Database_ER_Diagram.png",
                        "Figure 4.4: Entity-Relationship (ER) Schema of Relational Database", width=Inches(5.6), space_before=4, space_after=4)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 5: IMPLEMENTATION (Was Chapter 6)
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 5", "IMPLEMENTATION")

p_imp_intro = (
    "This chapter examines the concrete implementation details of Huddle's full-stack architecture. In accordance with technical "
    "documentation standards, this analysis avoids raw code dumps and instead focuses on class responsibilities, algorithmic "
    "implementations, database migration strategies, and security filter mechanics verified directly within the codebase."
)
add_body_p(doc, p_imp_intro, size=10.5, space_after=5)

add_sec_heading(doc, "Module Description")

add_subsec_heading(doc, "Frontend Presentation Tier")
p_i_fe = (
    "The frontend is implemented with Next.js 16.3.3 leveraging the React 19 App Router and Turbopack bundler. The application is written "
    "in TypeScript 5, enforcing strict type safety across all API responses, component props, and custom hooks. The user interface utilizes "
    "Tailwind CSS 4 with custom glassmorphism visual styling, dynamic theme variables, and Lucide React icons. Custom React hooks "
    "(such as useAuth, useWebSocket, useFiles, useProjects) encapsulate asynchronous state management, local storage synchronization, and "
    "REST communications via the native Fetch API."
)
add_body_p(doc, p_i_fe, size=10.5, space_after=5)

add_subsec_heading(doc, "Backend Application Tier & Security Filter Chain")
p_i_be = (
    "The backend is developed as a Spring Boot 3.3.x application running on Java 17 LTS. Application security is governed by "
    "SecurityConfig.java, which configures a stateless SecurityFilterChain. All incoming HTTP requests pass through JwtAuthFilter.java, "
    "which intercepts the Authorization: Bearer <token> header, extracts the subject UUID, validates signature integrity against "
    "app.jwt.secret, and confirms that token issuance timestamp (iat) post-dates the user's password_changed_at record. Unauthenticated "
    "requests to protected endpoints are rejected with HTTP 401 Unauthorized."
)
add_body_p(doc, p_i_be, size=10.5, space_after=5)

add_subsec_heading(doc, "Database & Relational Persistence Layer")
add_body_p(doc, "Relational persistence is orchestrated by Spring Data JPA and Hibernate 6 over PostgreSQL 18. Database evolution is governed by Flyway migrations divided across six structured versions:", size=10.5, space_after=4)
add_bullet_p(doc, "V1__baseline.sql:", "Provisions core entity tables (users, project_posts, collab_requests, collaborations, chat_messages, tokens).", bullet="•", size=10)
add_bullet_p(doc, "V2__commitment_membership_messaging.sql:", "Introduces commitment offers, membership audit logging, ownership transfers, and read states.", bullet="•", size=10)
add_bullet_p(doc, "V3__add_file_integration.sql:", "Constructs project_files and file_versions tables with SHA-256 checksum and MIME metadata.", bullet="•", size=10)
add_bullet_p(doc, "V4__add_file_safety.sql:", "Adds file quarantine statuses, review timestamps, and reviewer audit trails.", bullet="•", size=10)
add_bullet_p(doc, "V5__add_file_references_to_chat.sql:", "Links project files directly into chat message frames via file_reference_id.", bullet="•", size=10)
add_bullet_p(doc, "V6__add_archive_tracking.sql:", "Implements collaboration archival metadata and soft-deletion tracking.", bullet="•", size=10)

doc.add_page_break()

add_subsec_heading(doc, "Two-Tier Authentication & Institutional Domain Gate")
add_body_p(doc, "Authentication enforces a two-tier verification model implemented in AuthService.java:", size=10.5, space_after=4)
add_bullet_p(doc, "Mailbox Ownership:", "Handled via EmailVerificationToken.java using cryptographically random SHA-256 tokens. Accounts remain email_verified = false until the student confirms the email link.", bullet="•", size=10.5)
add_bullet_p(doc, "Institutional Eligibility:", "The domain parser extracts the domain segment from the email string. If the domain is present in ALLOWED_EMAIL_DOMAINS (cityengineeringcollege.ac.in), the institution_status is assigned VERIFIED; otherwise, it is flagged PENDING. Both password login and Google OAuth (via GoogleTokenVerifierService.java) respect this domain gate.", bullet="•", size=10.5)

add_subsec_heading(doc, "Matchmaking Algorithm & Explainability Scoring")
p_i_match = (
    "The matchmaking engine implemented in MatchingService.java evaluates compatibility using a 70/30 linear model. "
    "The service queries candidates and project posts, normalizing skill strings by lowercasing and trimming whitespace:"
)
add_body_p(doc, p_i_match, size=10.5, space_after=4)
add_bullet_p(doc, "matchedSkills:", "desiredSkills ∩ candidateSkills, with skillScore = |matchedSkills| / |desiredSkills|.", bullet="•", size=10.5)
add_bullet_p(doc, "availabilityOverlap:", "1.0 if (desiredAvailability ∩ candidateAvailability) is non-empty, else 0.0.", bullet="•", size=10.5)
add_bullet_p(doc, "compositeScore:", "(0.7 * skillScore) + (0.3 * availScore), with explicit hard cutoff: if (skillScore == 0.0) compositeScore = 0.0.", bullet="•", size=10.5)
add_body_p(doc, "The response payload returns matched skills, missing skills, and availability overlap, ensuring full explainability.", size=10.5, space_after=5)

add_subsec_heading(doc, "Persistent WebSocket Messaging Subsystem")
p_i_msg = (
    "Real-time communication is configured in WebSocketConfig.java using Spring WebSocket with STOMP message brokering. "
    "Clients connect to the /ws endpoint over SockJS fallback. Channel access is restricted by WebSocketAuthInterceptor.java, which "
    "authenticates JWT tokens during the initial CONNECT handshake and verifies collaboration membership before granting subscriptions "
    "to /topic/collaborations.{id}. Messages sent to /app/chat.{id} are captured by ChatController.java, persisted to PostgreSQL via "
    "ChatMessageRepository, and subsequently fanned out to channel subscribers."
)
add_body_p(doc, p_i_msg, size=10.5, space_after=6)

doc.add_page_break()

add_subsec_heading(doc, "File Sharing, ClamAV Scanning & Safety Reviews")
add_body_p(doc, "The file sharing subsystem combines ClamAVFileScanner.java, FileService.java, and FileSafetyReviewService.java:", size=10.5, space_after=4)
add_bullet_p(doc, "ClamAVFileScanner:", "Establishes a direct TCP socket connection to the ClamAV daemon using the INSTREAM protocol, transmitting files in chunk-framed byte buffers. Responses containing FOUND trigger an immediate INFECTED status; connection failures or timeouts trigger fail-closed quarantine.", bullet="•", size=10.5)
add_bullet_p(doc, "Storage Quotas:", "FileService.java computes aggregate user storage against a 100MB ceiling, triggering automated notification warnings at 80%, 95%, and 100% capacity thresholds.", bullet="•", size=10.5)
add_bullet_p(doc, "Safety Reviews:", "FileSafetyReviewService.java executes a scheduled task (@Scheduled) that queries quarantined files exceeding safety review deadlines and dispatches reminders to administrators.", bullet="•", size=10.5)

add_subsec_heading(doc, "Idea Protection & Security Hardening")
p_i_sec = (
    "Intellectual property is protected by separating project briefs from detailed specifications in the ProjectPost JPA entity. "
    "In ProjectPostService.java, public queries project only the brief_description field. The full_description field is masked with null "
    "unless the requesting user is the post author or possesses an active collaboration membership. Cross-Origin Resource Sharing (CORS) "
    "is strictly restricted to configured origins (http://localhost:3000 in dev; production domain in prod)."
)
add_body_p(doc, p_i_sec, size=10.5, space_after=5)

add_subsec_heading(doc, "Video Conferencing Integration [PLACEHOLDER]")
add_callout_box(doc, "[ PLACEHOLDER — VIDEO CONFERENCING MODULE: TO BE UPDATED AFTER IMPLEMENTATION ]",
                "Implementation Details Reserved: Peer-to-peer WebRTC signaling, media gateway configurations, TURN/STUN server integration, and in-call collaborative screen sharing are currently under active research. This subsection will be updated with verified implementation classes and architectural flows upon formal milestone deployment.",
                border_color="000000", bg_color="F3F4F6")

add_subsec_heading(doc, "Deployment & Infrastructure Configuration")
p_i_dep = (
    "The application is structured for containerized and cloud-native deployment. The backend reads environment overrides via application.yml, "
    "supporting automated port binding (PORT), external PostgreSQL JDBC strings (SPRING_DATASOURCE_URL), and SMTP mail delivery. "
    "Frontend assets compile into optimized production builds via next build, ready for edge hosting platforms (Vercel, AWS Amplify) "
    "or local production runners."
)
add_body_p(doc, p_i_dep, size=10.5, space_after=6)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 6: RESULTS AND DISCUSSION (Was Chapter 7)
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 6", "RESULTS AND DISCUSSION")

p_res_intro = (
    "This chapter presents the empirical results, functional demonstrations, and technical verification of the completed Huddle platform. "
    "All visual results displayed herein represent genuine, unmanipulated application screenshots captured from the live running "
    "Next.js frontend and Spring Boot backend connected to the local development PostgreSQL database. Features are documented up to and "
    "including the File Sharing integration milestone."
)
add_body_p(doc, p_res_intro, size=10.5, space_after=4)

add_sec_heading(doc, "Demonstration of Implemented Features")

p_f61 = (
    "Figure 6.1 demonstrates the Huddle Landing Page, serving as the primary public entry point. The page highlights the core campus "
    "collaboration value proposition, showcasing platform capabilities such as skill-based matchmaking, trusted collegiate access, and "
    "project discovery."
)
add_body_p(doc, p_f61, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_1_Landing_Page.png",
                        "Figure 6.1: Landing Page & Institutional Collaboration Portal", width=Inches(4.7), space_before=2, space_after=4)

p_f62 = (
    "Figure 6.2 illustrates the User Authentication & Login Interface. The form supports credential-based authentication (email and password) "
    "as well as one-tap Google Identity Services integration, displaying clear feedback if email verification is incomplete."
)
add_body_p(doc, p_f62, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_2_Registration_Login.png",
                        "Figure 6.2: User Registration & Institutional Authentication Interface", width=Inches(4.7), space_before=2, space_after=4)

doc.add_page_break()

p_f63 = (
    "Figure 6.3 displays the Authenticated Student Dashboard. Upon successful authentication, the student is greeted with an overview "
    "of their active projects, recent collaboration notifications, recommended teammate matches, and quick-action shortcuts."
)
add_body_p(doc, p_f63, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_3_Dashboard.png",
                        "Figure 6.3: Student Dashboard & Project Workspace Overview", width=Inches(4.7), space_before=2, space_after=4)

p_f64 = (
    "Figure 6.4 depicts the Student Profile & Competency Management Interface. Students manage their categorized technical skills "
    "(with proficiency levels) and declare weekly availability slots, which directly feed into the matchmaking algorithm."
)
add_body_p(doc, p_f64, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_4_Student_Profiles.png",
                        "Figure 6.4: Student Profile & Competency Management Interface", width=Inches(4.7), space_before=2, space_after=4)

doc.add_page_break()

p_f65 = (
    "Figure 6.5 showcases the Project Discovery & Exploration Interface. Students browse open collaborative opportunities published across "
    "campus with real-time search filtering by technology tags, collaboration status, and project title."
)
add_body_p(doc, p_f65, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_4_Project_Discovery.png",
                        "Figure 6.5: Project Discovery & Filtering Interface", width=Inches(4.7), space_before=2, space_after=4)

p_f66 = (
    "Figure 6.6 illustrates the Student Directory (People Page). Students discover peer collaborators across campus, inspecting their "
    "verified institution status badge, listed engineering skills, weekly availability bands, and public portfolio links."
)
add_body_p(doc, p_f66, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_6_Student_Profiles.png",
                        "Figure 6.6: Student Directory & Campus Peer Discovery", width=Inches(4.7), space_before=2, space_after=4)

doc.add_page_break()

p_f67 = (
    "Figure 6.7 displays the Create Project Post Interface. Authors input the project title, public brief description, confidential "
    "full technical specification, desired technical skills, and availability requirements."
)
add_body_p(doc, p_f67, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_7_Create_Project_Post.png",
                        "Figure 6.7: Create Project Post & Tiered Pitch Definition Interface", width=Inches(4.7), space_before=2, space_after=4)

p_f68 = (
    "Figure 6.8 presents the Skill-Based Matchmaking Recommendation Results. The page displays candidate projects and peers ranked by the "
    "composite score formula, detailing matched skills, missing skills, and availability overlap."
)
add_body_p(doc, p_f68, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_8_Matching_Interface.png",
                        "Figure 6.8: Skill-Based Matchmaking Engine Recommendation Results", width=Inches(4.7), space_before=2, space_after=4)

doc.add_page_break()

p_f69 = (
    "Figure 6.9 depicts the Collaboration Requests Management Interface. Post authors inspect incoming applications, compatibility "
    "scores, and pitch messages, and formally Accept or Reject requests."
)
add_body_p(doc, p_f69, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_9_Collaboration_Requests.png",
                        "Figure 6.9: Collaboration Requests & Peer Pitch Review Interface", width=Inches(4.7), space_before=2, space_after=4)

p_f610 = (
    "Figure 6.10 illustrates an Active Collaboration Workspace. Once a team is formed, members access the workspace hub displaying the "
    "unlocked full technical specification, member rosters with assigned roles, and navigation tabs for live chat and files."
)
add_body_p(doc, p_f610, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_10_Collaborations_Workspace.png",
                        "Figure 6.10: Active Team Collaboration Workspace & Project Hub", width=Inches(4.7), space_before=2, space_after=4)

doc.add_page_break()

p_f611 = (
    "Figure 6.11 shows the Persistent Real-Time Messaging Interface. Operating over WebSocket STOMP protocol, team members communicate "
    "instantly within the workspace channel with sender attribution, timestamps, read receipts, and database persistence."
)
add_body_p(doc, p_f611, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_11_Real_Time_Messaging.png",
                        "Figure 6.11: Persistent Real-Time Messaging & Workspace Chat Interface", width=Inches(4.7), space_before=2, space_after=4)

p_f612 = (
    "Figure 6.12 showcases the File Sharing & Management Interface, displaying file sizes, upload timestamps, SHA-256 verification status, "
    "ClamAV malware scan badges (APPROVED / QUARANTINED), and the user's active storage quota bar."
)
add_body_p(doc, p_f612, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_12_File_Sharing_Interface.png",
                        "Figure 6.12: Secure File Sharing, ClamAV Scanning & Version Management", width=Inches(4.7), space_before=2, space_after=4)

doc.add_page_break()

p_f613 = (
    "Figure 6.13 displays the dedicated placeholder graphic reserved for the future Video Conferencing module. In accordance with scope "
    "restrictions, live video calls and WebRTC screen sharing will be documented in this section after completion of development."
)
add_body_p(doc, p_f613, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_13_Video_Conferencing_Placeholder.png",
                        "Figure 6.13: Video Conferencing Module [PLACEHOLDER FIGURE]", width=Inches(5.2), space_before=2, space_after=6)

add_sec_heading(doc, "Technical Verification & Test Results")
add_body_p(doc, "The stability, performance, and security of the Huddle platform have been rigorously validated across multiple testing vectors:", size=10.5, space_after=4)
add_bullet_p(doc, "Automated Backend Test Suite:", "The backend maintains 269 automated JUnit 5 / Spring Boot test cases spanning unit, repository, and mocked MVC layers. All 269 tests pass with zero errors, validating token validation, matching engine calculations, collaboration state machine transitions, and database referential integrity.", bullet="•", size=10)
add_bullet_p(doc, "ClamAV Malware Scanner Validation:", "ClamAVFileScanner was evaluated against clean streams and the EICAR standard antivirus test signature. Inoculated test buffers were instantaneously flagged as FOUND and quarantined, while timeout simulations verified strict fail-closed security.", bullet="•", size=10)
add_bullet_p(doc, "Storage Quota Enforcement Testing:", "Boundary testing verified that uploads exceeding 100MB are blocked with HTTP 413 Payload Too Large, and notification events fire reliably at 80% and 95% thresholds.", bullet="•", size=10)
add_bullet_p(doc, "Frontend TypeScript & Production Build Verification:", "The Next.js frontend compiles cleanly under Turbopack with zero TypeScript type errors (tsc --noEmit passed) and clean linting scores.", bullet="•", size=10)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 7: CONCLUSION AND FUTURE SCOPE (Was Chapter 8)
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 7", "CONCLUSION AND FUTURE SCOPE")

add_sec_heading(doc, "Conclusion")
p_conc1 = (
    "The successful design, engineering, and implementation of HUDDLE establishes an academically rigorous and production-viable "
    "collaboration platform engineered specifically for collegiate engineering ecosystems. By directly confronting the fragmented, "
    "unverified, and insecure nature of traditional student collaboration avenues, Huddle delivers a transformative solution that bridges "
    "the gap between student conceptual ideas and synergistic team execution."
)
add_body_p(doc, p_conc1, size=10.5, space_after=5)

p_conc2 = (
    "Through the execution of this project, several key technical milestones have been achieved: (1) Robust Institutional Authentication "
    "isolating the campus network via collegiate email allowlisting; (2) Transparent Matchmaking providing mathematical clarity on skill "
    "and availability overlap; (3) Privacy-Preserving Pitch Disclosure shielding intellectual property from unauthorized copying; and "
    "(4) Fortified Digital Collaboration via WebSocket messaging and ClamAV-backed fail-closed file sharing. In summary, Huddle fulfills "
    "all functional, architectural, and security requirements defined up to the File Sharing milestone."
)
add_body_p(doc, p_conc2, size=10.5, space_after=6)

add_sec_heading(doc, "Future Scope")
p_fut_intro = "While Huddle delivers a mature, feature-complete collaborative foundation, several high-value technological extensions are planned:"
add_body_p(doc, p_fut_intro, size=10.5, space_after=4)

add_bullet_p(doc, "Video Conferencing & Interactive Audio/Video Huddles:",
             "The most immediate enhancement is the completion of the Video Conferencing module currently under active development. "
             "This module will incorporate peer-to-peer WebRTC mesh streaming for low-latency team calls, interactive screen sharing for live "
             "code reviews, and in-call whiteboard sketching, allowing students to conduct synchronous meetings directly within Huddle.", bullet="•", size=10)

add_bullet_p(doc, "Semantic Vector Embeddings for Matchmaking:",
             "Augment string set intersection with dense semantic embeddings (Sentence-BERT) to enable fuzzy skill matching (e.g., recognizing "
             "that 'React' and 'Next.js' or 'PostgreSQL' and 'Relational Databases' share conceptual proximity).", bullet="•", size=10)

add_bullet_p(doc, "Native Kanban Task Boards & Sprint Management:",
             "Integrating an agile Kanban board directly into active collaboration workspaces will allow teams to manage user stories, assign sprint "
             "tasks, and track project burn-down charts natively without requiring external tools like Trello or Jira.", bullet="•", size=10)

add_bullet_p(doc, "Automated GitHub / GitLab Repository Integration:",
             "Enabling OAuth linking with GitHub to automatically synchronize repository commit feeds, pull request statuses, and issue trackers "
             "into the workspace activity stream.", bullet="•", size=10)

add_bullet_p(doc, "Cross-Campus Inter-Institutional Federation:",
             "Extending domain verification to support federated academic networks across affiliated VTU engineering institutions for regional hackathons.", bullet="•", size=10)

doc.add_page_break()

# -------------------------------------------------------------
# BIBLIOGRAPHY
# -------------------------------------------------------------
p_bib_head = doc.add_paragraph()
p_bib_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_bib_head.paragraph_format.space_before = Pt(10)
p_bib_head.paragraph_format.space_after = Pt(14)
r_bibh = p_bib_head.add_run("BIBLIOGRAPHY")
r_bibh.font.name = "Times New Roman"
r_bibh.font.size = Pt(14)
r_bibh.font.bold = True
r_bibh.font.color.rgb = BLACK_COLOR

bib_items = [
    ("[1]", "Walls, C. (2022). Spring in Action (6th Edition). Manning Publications, Shelter Island, NY."),
    ("[2]", "Bauer, C., King, G., & Gregory, G. (2015). Java Persistence with Hibernate (2nd Edition). Manning Publications, Shelter Island, NY."),
    ("[3]", "Duckett, J. (2022). JavaScript and JQuery: Interactive Front-End Web Development. John Wiley & Sons, Indianapolis, IN."),
    ("[4]", "Banks, A., & Porcello, E. (2020). Learning React: Modern Patterns for Developing React Applications (2nd Edition). O'Reilly Media, Sebastopol, CA."),
    ("[5]", "Martin, R. C. (2017). Clean Architecture: A Craftsman's Guide to Software Structure and Design. Prentice Hall, Boston, MA."),
    ("[6]", "Fielding, R. T. (2000). Architectural Styles and the Design of Network-based Software Architectures. Doctoral dissertation, University of California, Irvine."),
    ("[7]", "Jones, M., Bradley, D., & Sakimura, N. (2015). JSON Web Token (JWT). RFC 7519, Internet Engineering Task Force (IETF)."),
    ("[8]", "Fette, I., & Melnikov, A. (2011). The WebSocket Protocol. RFC 6455, Internet Engineering Task Force (IETF)."),
    ("[9]", "OASIS Standard. (2012). Simple Text Oriented Messaging Protocol (STOMP) Specification, Version 1.2. OASIS Open."),
    ("[10]", "Kojm, T. (2004). Clam AntiVirus: An Open Source Antivirus Toolkit for UNIX. In Proceedings of the 1st Linux Conference, Melbourne, Australia."),
    ("[11]", "Momjian, B. (2001). PostgreSQL: Introduction and Concepts. Addison-Wesley, Boston, MA."),
    ("[12]", "Sommerville, I. (2015). Software Engineering (10th Edition). Pearson Education, London, UK."),
    ("[13]", "Pressman, R. S., & Maxim, B. R. (2019). Software Engineering: A Practitioner's Approach (9th Edition). McGraw-Hill Education, New York, NY."),
    ("[14]", "Gamma, E., Helm, R., Johnson, R., & Vlissides, J. (1994). Design Patterns: Elements of Reusable Object-Oriented Software. Addison-Wesley, Reading, MA."),
    ("[15]", "Rescorla, E. (2018). The Transport Layer Security (TLS) Protocol Version 1.3. RFC 8446, Internet Engineering Task Force (IETF)."),
]

tbl_bib = doc.add_table(rows=len(bib_items), cols=2)
tbl_bib.alignment = WD_TABLE_ALIGNMENT.CENTER
for idx, (bnum, bdesc) in enumerate(bib_items):
    row = tbl_bib.rows[idx]
    c_num, c_desc = row.cells[0], row.cells[1]
    c_num.width = Inches(0.8)
    c_desc.width = Inches(5.3)

    pn = c_num.paragraphs[0]
    pn.paragraph_format.space_after = Pt(3.5)
    rn = pn.add_run(bnum)
    rn.font.name = "Times New Roman"
    rn.font.size = Pt(10)
    rn.font.bold = True
    rn.font.color.rgb = BLACK_COLOR

    pd = c_desc.paragraphs[0]
    pd.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pd.paragraph_format.space_after = Pt(3.5)
    rd = pd.add_run(bdesc)
    rd.font.name = "Times New Roman"
    rd.font.size = Pt(9.5)

# Save Document
out_docx = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Report_Revised.docx"
doc.save(out_docx)
print(f"HUDDLE Mini Project Report Revised DOCX saved successfully at: {out_docx}")
