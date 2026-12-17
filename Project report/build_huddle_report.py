import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import os

print("Starting Huddle Report Generation Script...")

doc = docx.Document()

# Base styling helper
RED_COLOR = RGBColor(192, 0, 0) # College Maroon/Red #C00000
TEXT_DARK = RGBColor(31, 41, 55)

# Page Border XML
PAGE_BORDER_XML = """
<w:pgBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:offsetFrom="page">
    <w:top w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
    <w:left w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
    <w:bottom w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
    <w:right w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
</w:pgBorders>
"""

# Header Border XML
HEADER_BORDER_XML = """
<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
    <w:bottom w:val="double" w:sz="12" w:space="4" w:color="C00000"/>
</w:pBdr>
"""

# Footer Border XML
FOOTER_BORDER_XML = """
<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
    <w:top w:val="double" w:sz="12" w:space="4" w:color="C00000"/>
</w:pBdr>
"""

PAGE_NUM_XML = """
<w:fldSimple xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:instr="PAGE"/>
"""

# Configure Default Normal Style
normal_style = doc.styles['Normal']
normal_style.font.name = 'Times New Roman'
normal_style.font.size = Pt(12)
normal_style.font.color.rgb = TEXT_DARK

def set_para_font(p, name="Times New Roman", size=12, bold=False, italic=False, color=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6, space_before=0, line_spacing=1.15):
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = line_spacing
    for run in p.runs:
        run.font.name = name
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        if color:
            run.font.color.rgb = color

def add_styled_para(doc, text, name="Times New Roman", size=12, bold=False, italic=False, color=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6, space_before=0, line_spacing=1.15):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = line_spacing
    run = p.add_run(text)
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    return p

def add_chapter_heading(doc, chapter_num_str, title_str):
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(12)
    p1.paragraph_format.space_after = Pt(4)
    r1 = p1.add_run(chapter_num_str)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(14)
    r1.font.bold = True
    r1.font.color.rgb = RED_COLOR

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(16)
    r2 = p2.add_run(title_str)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(16)
    r2.font.bold = True
    r2.font.color.rgb = RGBColor(0, 0, 0)

def add_sec_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_subsec_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_callout_box(doc, title, text, border_color="C00000", bg_color="FFFBEB"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.0)
    # Set cell shading and border
    shading_xml = f'<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="clear" w:color="auto" w:fill="{bg_color}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))
    bdr_xml = f"""
    <w:tcBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
        <w:top w:val="single" w:sz="12" w:space="0" w:color="{border_color}"/>
        <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>
        <w:bottom w:val="single" w:sz="12" w:space="0" w:color="{border_color}"/>
        <w:right w:val="single" w:sz="12" w:space="0" w:color="{border_color}"/>
    </w:tcBorders>
    """
    cell._tc.get_or_add_tcPr().append(parse_xml(bdr_xml))
    cp1 = cell.paragraphs[0]
    cp1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cp1.paragraph_format.space_after = Pt(2)
    cr1 = cp1.add_run(title)
    cr1.font.name = "Times New Roman"
    cr1.font.size = Pt(10.5)
    cr1.font.bold = True
    cr1.font.color.rgb = RED_COLOR

    cp2 = cell.add_paragraph()
    cp2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    cp2.paragraph_format.space_after = Pt(2)
    cr2 = cp2.add_run(text)
    cr2.font.name = "Times New Roman"
    cr2.font.size = Pt(10)
    cr2.font.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

def add_figure_with_caption(doc, img_path, fig_num_caption, width=Inches(5.8)):
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        r = p_img.add_run()
        r.add_picture(img_path, width=width)

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(10)
        rc = p_cap.add_run(fig_num_caption)
        rc.font.name = "Times New Roman"
        rc.font.size = Pt(10.5)
        rc.font.bold = True
        rc.font.color.rgb = RGBColor(0, 0, 0)
    else:
        print(f"Warning: Image {img_path} not found!")

# =============================================================
# SECTION 1: TITLE PAGE (Page 1)
# =============================================================
sec1 = doc.sections[0]
sec1.page_width = Inches(8.27)
sec1.page_height = Inches(11.69)
sec1.top_margin = Inches(0.8)
sec1.bottom_margin = Inches(0.8)
sec1.left_margin = Inches(1.2)
sec1.right_margin = Inches(1.0)
sec1._sectPr.append(parse_xml(PAGE_BORDER_XML))

# Title page text
p_vtu1 = add_styled_para(doc, "VISVESVARAYA TECHNOLOGICAL UNIVERSITY", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=1, space_before=0, color=RGBColor(0,0,0))
p_vtu2 = add_styled_para(doc, "Jnana Sangama, Belgaum - 590014", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8, space_before=0, color=RGBColor(0,0,0))

# VTU Logo
vtu_logo = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\extracted_logos\cover_image_1.jpeg"
if os.path.exists(vtu_logo):
    p_vlogo = doc.add_paragraph()
    p_vlogo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_vlogo.paragraph_format.space_before = Pt(0)
    p_vlogo.paragraph_format.space_after = Pt(6)
    p_vlogo.add_run().add_picture(vtu_logo, width=Inches(1.2))

add_styled_para(doc, "A Mini Project Report On", size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, space_before=2)
add_styled_para(doc, "HUDDLE: A STUDENT COLLABORATION PLATFORM", size=15, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6, space_before=2, color=RED_COLOR)
add_styled_para(doc, "Submitted in partial fulfillment of the requirements for the V Semester of the degree of", size=10, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2, space_before=0)
add_styled_para(doc, "Bachelor of Engineering\nin\nComputer Science and Engineering", size=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10, space_before=2)

# Student & Guide Table
tbl_sg = doc.add_table(rows=1, cols=2)
tbl_sg.alignment = WD_TABLE_ALIGNMENT.CENTER
c_left = tbl_sg.cell(0, 0)
c_right = tbl_sg.cell(0, 1)
c_left.width = Inches(3.0)
c_right.width = Inches(3.0)

# Left: Submitted by
cp_sub = c_left.paragraphs[0]
cp_sub.alignment = WD_ALIGN_PARAGRAPH.LEFT
cp_sub.paragraph_format.space_after = Pt(2)
r_sub = cp_sub.add_run("Submitted by:\n")
r_sub.font.bold = True
r_sub.font.size = Pt(10.5)
r_names = cp_sub.add_run("1. Vinaykumar S Mathpati\n    (USN: 1CE24CS183)\n2. Vijay L\n    (USN: 1CE24CS180)")
r_names.font.size = Pt(10)
r_names.font.bold = True

# Right: Under Guidance of
cp_gui = c_right.paragraphs[0]
cp_gui.alignment = WD_ALIGN_PARAGRAPH.RIGHT
cp_gui.paragraph_format.space_after = Pt(2)
r_gui = cp_gui.add_run("Under the Guidance of:\n")
r_gui.font.bold = True
r_gui.font.size = Pt(10.5)
r_gname = cp_gui.add_run("Mrs. Gayathri N\nAssistant Professor\nDept. of CSE, CEC")
r_gname.font.size = Pt(10)
r_gname.font.bold = True

doc.add_paragraph().paragraph_format.space_after = Pt(8)

# CEC Logo
cec_logo = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\extracted_logos\cover_image_2.jpeg"
if os.path.exists(cec_logo):
    p_clogo = doc.add_paragraph()
    p_clogo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_clogo.paragraph_format.space_before = Pt(0)
    p_clogo.paragraph_format.space_after = Pt(6)
    p_clogo.add_run().add_picture(cec_logo, width=Inches(1.8))

add_styled_para(doc, "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", size=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2, space_before=0, color=RED_COLOR)
add_styled_para(doc, "CITY ENGINEERING COLLEGE", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2, space_before=0)
add_styled_para(doc, "Doddakallasandra, Kanakapura Road, Bengaluru - 560061", size=10, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, space_before=0)
add_styled_para(doc, "ACADEMIC YEAR 2024-2025", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0, space_before=2)

# =============================================================
# SECTION 2: CERTIFICATE PAGE — EXACTLY ONE COMPLETELY BLANK PAGE!
# =============================================================
sec2 = doc.add_section()
sec2.page_width = Inches(8.27)
sec2.page_height = Inches(11.69)
sec2.top_margin = Inches(1.0)
sec2.bottom_margin = Inches(1.0)
sec2.left_margin = Inches(1.25)
sec2.right_margin = Inches(1.0)
sec2.header.is_linked_to_previous = False
sec2.footer.is_linked_to_previous = False
sec2._sectPr.append(parse_xml(PAGE_BORDER_XML))

# One empty paragraph for blank certificate page
p_cert_blank = doc.add_paragraph()
p_cert_blank.paragraph_format.space_after = Pt(0)
p_cert_blank.paragraph_format.space_before = Pt(0)

# =============================================================
# SECTION 3: PRELIMINARY PAGES (Declaration, Ack, Abstract, TOC, LOF)
# Roman numerals I, II, III, IV...
# =============================================================
sec3 = doc.add_section()
sec3.page_width = Inches(8.27)
sec3.page_height = Inches(11.69)
sec3.top_margin = Inches(1.0)
sec3.bottom_margin = Inches(1.0)
sec3.left_margin = Inches(1.25)
sec3.right_margin = Inches(1.0)
sec3.header.is_linked_to_previous = False
sec3.footer.is_linked_to_previous = False
sec3._sectPr.append(parse_xml(PAGE_BORDER_XML))

# Set page numbering to Roman numerals starting at I
sectPr3 = sec3._sectPr
pgNumType3 = OxmlElement('w:pgNumType')
pgNumType3.set(qn('w:fmt'), 'roman')
pgNumType3.set(qn('w:start'), '1')
sectPr3.append(pgNumType3)

# Header for Prelims
hp3 = sec3.header.paragraphs[0]
hp3.alignment = WD_ALIGN_PARAGRAPH.LEFT
hrun3 = hp3.add_run("HUDDLE: A STUDENT COLLABORATION PLATFORM")
hrun3.font.name = "Times New Roman"
hrun3.font.size = Pt(10)
hrun3.font.bold = True
hrun3.font.color.rgb = RED_COLOR
hp3._p.get_or_add_pPr().append(parse_xml(HEADER_BORDER_XML))

# Footer for Prelims
fp3 = sec3.footer.paragraphs[0]
frun3_1 = fp3.add_run("Dept of CSE , CEC\t\t")
frun3_1.font.name = "Times New Roman"
frun3_1.font.size = Pt(10)
frun3_1.font.bold = True
frun3_1.font.color.rgb = RED_COLOR
fp3._p.append(parse_xml(PAGE_NUM_XML))
fp3._p.get_or_add_pPr().append(parse_xml(FOOTER_BORDER_XML))

# ----------------- DECLARATION -----------------
add_styled_para(doc, "DECLARATION", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18, color=RED_COLOR)

decl_text = (
    "We hereby declare that the Mini Project report entitled \"HUDDLE: A STUDENT COLLABORATION PLATFORM\" "
    "is an authentic and original work carried out by us under the supervision and guidance of Mrs. Gayathri N, "
    "Assistant Professor, Department of Computer Science and Engineering, City Engineering College, Bengaluru. "
    "This project work has been submitted in partial fulfillment of the requirements for the award of the degree "
    "of Bachelor of Engineering in Computer Science and Engineering of Visvesvaraya Technological University, Belgaum.\n\n"
    "We further confirm that this work has not been previously submitted, either in part or in full, for the award "
    "of any degree, diploma, associateship, or other academic recognition in this or any other university or institution. "
    "All information, architecture, algorithms, and references utilized from published literature, open-source documentation, "
    "and institutional sources have been duly credited and cited in the bibliography. We take full responsibility for "
    "the integrity, factual authenticity, and academic rigor of the content presented in this report."
)
add_styled_para(doc, decl_text, size=11.5, space_after=24)

# Signatures
p_dsig = doc.add_paragraph()
p_dsig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p_dsig.paragraph_format.space_before = Pt(36)
r_dsig = p_dsig.add_run("1. Vinaykumar S Mathpati  (1CE24CS183)\n2. Vijay L  (1CE24CS180)\n\nDepartment of CSE\nCity Engineering College, Bengaluru")
r_dsig.font.bold = True
r_dsig.font.size = Pt(11)

doc.add_page_break()

# ----------------- ACKNOWLEDGEMENT -----------------
add_styled_para(doc, "ACKNOWLEDGEMENT", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, color=RED_COLOR)

ack_text1 = (
    "While presenting this Mini-Project report on \"HUDDLE: A STUDENT COLLABORATION PLATFORM\", we feel that "
    "it is our duty and privilege to express our profound gratitude to all the individuals whose guidance, encouragement, "
    "and support contributed towards the successful realization of this engineering initiative.\n\n"
    "Firstly, we thank Almighty God for bestowing his divine blessings, health, and wisdom upon us throughout our academic endeavors.\n\n"
    "We are immensely grateful to our esteemed institution, City Engineering College, Bengaluru, for providing a highly "
    "congenial learning environment, modern computing infrastructure, and the resources necessary to bring this project to fruition.\n\n"
    "We wish to express our heartfelt gratitude to Dr. Thipeswamy H N, Principal, City Engineering College, for his constant "
    "encouragement, visionary leadership, and institutional patronage.\n\n"
    "We express our sincere gratitude and deep sense of respect to Dr. Sowmya, Head of the Department, Computer Science "
    "and Engineering, for her continuous academic support, inspiring leadership, and constructive feedback throughout the course of this work.\n\n"
    "We are deeply indebted to our project guide, Mrs. Gayathri N, Assistant Professor, Department of CSE, for her scholarly "
    "mentorship, keen oversight, and constructive critique at every phase of the Huddle software development and integration process. "
    "Her valuable insights on system architecture and secure file integration proved instrumental in achieving a robust outcome.\n\n"
    "We convey our warmest regards and gratitude to our parents, family members, and friends for their enduring moral, emotional, "
    "and material encouragement throughout our academic journey.\n\n"
    "Finally, we extend our heartfelt thanks to all the teaching faculty, technical laboratory staff, and peer reviewers "
    "who contributed bits, bytes, and words towards the successful completion of this project."
)
add_styled_para(doc, ack_text1, size=11, space_after=18)

p_asig = doc.add_paragraph()
p_asig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p_asig.paragraph_format.space_before = Pt(16)
r_asig = p_asig.add_run("Vinaykumar S Mathpati (1CE24CS183)\nVijay L (1CE24CS180)")
r_asig.font.bold = True
r_asig.font.size = Pt(11)

doc.add_page_break()

# ----------------- ABSTRACT -----------------
add_styled_para(doc, "ABSTRACT", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, color=RED_COLOR)

abs_text = (
    "In contemporary academic engineering environments, undergraduate and postgraduate students face pronounced challenges "
    "in assembling multidisciplinary project teams. Traditional informal collaboration avenues—including ad-hoc social messaging "
    "channels, campus bulletin boards, and static notice groups—suffer from systemic vulnerabilities: lack of institutional trust "
    "verification, non-standardized competency profiles, absence of idea intellectual property protection, and disconnected "
    "communication and file-sharing toolchains. This report presents HUDDLE, a dedicated, campus-focused student collaboration platform "
    "engineered to overcome these institutional frictions through a unified, trust-verified, and privacy-preserving architectural paradigm.\n\n"
    "Huddle is architected as an enterprise-grade full-stack mono-repository consisting of a Next.js 16 (React 19, TypeScript) "
    "frontend utilizing Turbopack and Tailwind CSS, a Spring Boot 3 (Java 17) backend engine powered by Spring Data JPA and Spring Security 6, "
    "and a PostgreSQL relational database managing 27 specialized schemas under Flyway version-controlled migrations (V1 through V6). "
    "To establish trust, Huddle introduces a two-tier authentication architecture that couples cryptographic mailbox email validation "
    "(SHA-256 tokens, 24-hour expiration, single-use enforcement) with an institutional email domain allowlist "
    "(@cityengineeringcollege.ac.in), ensuring that platform participants represent verified campus scholars.\n\n"
    "To solve the team formation bottleneck, Huddle implements a deterministic, explainable matchmaking engine that evaluates "
    "skill complementarity and schedule availability using a 70/30 composite linear scoring formula: "
    "Score = (0.7 * Skill Score) + (0.3 * Availability Score), excluding candidates with zero skill overlap. Idea protection is "
    "enforced via a two-tier disclosure mechanism, wherein high-level project pitches are publicly discoverable while comprehensive "
    "technical specifications remain strictly gated until project owners formally accept collaboration requests. Transitioned teams "
    "gain access to dedicated workspaces featuring persistent real-time messaging via Spring WebSocket STOMP infrastructure, accompanied "
    "by a secure File Sharing subsystem incorporating ClamAV antivirus daemon malware scanning (via TCP socket INSTREAM protocol), "
    "SHA-256 cryptographic checksums, fail-closed security reviews, and per-user storage quotas.\n\n"
    "Live Video Conferencing is currently under active development and is intentionally reserved as a future milestone. "
    "Empirical verification across 269 automated backend tests and live end-to-end frontend workflows validates that Huddle delivers "
    "a secure, responsive, and robust collaborative environment tailored specifically to collegiate engineering ecosystems."
)
add_styled_para(doc, abs_text, size=11, space_after=12)

# Placeholder notice in abstract
add_callout_box(doc, "[ SCOPE NOTE — VIDEO CONFERENCING MODULE ]", 
                "Video Conferencing capabilities are currently under active development and are not part of the completed implementation documented herein. Appropriate structural placeholders have been reserved across system architecture, requirements, implementation, and results chapters for post-integration updates.",
                border_color="D97706", bg_color="FFFBEB")

doc.add_page_break()

# ----------------- TABLE OF CONTENTS -----------------
add_styled_para(doc, "TABLE OF CONTENTS", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, color=RED_COLOR)

toc_data = [
    ("DECLARATION", "I", True),
    ("ACKNOWLEDGEMENT", "II", True),
    ("ABSTRACT", "III", True),
    ("LIST OF FIGURES", "VI", True),
    ("1. INTRODUCTION", "1", True),
    ("    1.1 Background", "1", False),
    ("    1.2 Objectives and Goals", "2", False),
    ("    1.3 Purpose and Scope", "3", False),
    ("2. PROBLEM STATEMENT", "4", True),
    ("    2.1 Existing System", "4", False),
    ("        2.1.1 Limitations of Existing System", "4", False),
    ("    2.2 Proposed System", "5", False),
    ("3. METHODOLOGY", "6", True),
    ("    3.1 User Registration and Two-Tier Verification Workflow", "6", False),
    ("    3.2 Student Profile & Competency Matrix Management", "6", False),
    ("    3.3 Tiered Project Pitch Publication and Discovery Workflow", "7", False),
    ("    3.4 Deterministic Skill & Availability Matching Engine", "7", False),
    ("    3.5 Structured Collaboration Request & Workspace Provisioning", "7", False),
    ("    3.6 Real-Time Team Communication & Channel Messaging", "8", False),
    ("    3.7 Secure File Sharing, Malware Scanning & Quota Governance", "8", False),
    ("4. SYSTEM REQUIREMENTS SPECIFICATION", "9", True),
    ("    4.1 Functional Requirements", "9", False),
    ("    4.2 Hardware Requirements", "10", False),
    ("    4.3 Software Requirements", "10", False),
    ("    4.4 Non-Functional Requirements", "11", False),
    ("5. SYSTEM ANALYSIS AND DESIGN", "12", True),
    ("    5.1 System Architecture", "12", False),
    ("    5.2 Data Flow Diagram (DFD Level 0 & Level 1)", "14", False),
    ("    5.3 UML Diagrams", "15", False),
    ("        5.3.1 Use Case Diagram", "15", False),
    ("        5.3.2 Sequence Diagram", "16", False),
    ("        5.3.3 Activity Diagram", "17", False),
    ("        5.3.4 Class Diagram", "18", False),
    ("        5.3.5 Component Diagram", "19", False),
    ("    5.4 Database & Entity-Relationship (ER) Schema", "20", False),
    ("6. IMPLEMENTATION", "21", True),
    ("    6.1 Module Description", "21", False),
    ("        6.1.1 Frontend Presentation Tier", "21", False),
    ("        6.1.2 Backend Application Tier & Security Filter Chain", "21", False),
    ("        6.1.3 Database & Relational Persistence Layer", "21", False),
    ("        6.1.4 Two-Tier Authentication & Institutional Domain Gate", "22", False),
    ("        6.1.5 Matchmaking Algorithm & Explainability Scoring", "22", False),
    ("        6.1.6 Persistent WebSocket Messaging Subsystem", "22", False),
    ("        6.1.7 File Sharing, ClamAV Scanning & Safety Reviews", "23", False),
    ("        6.1.8 Idea Protection & Security Hardening", "23", False),
    ("        6.1.9 Video Conferencing Integration [PLACEHOLDER]", "23", False),
    ("        6.1.10 Deployment & Infrastructure Configuration", "23", False),
    ("7. RESULTS AND DISCUSSION", "24", True),
    ("    7.1 Demonstration of Implemented Features", "24", False),
    ("    7.2 Technical Verification & Test Results", "36", False),
    ("8. CONCLUSION AND FUTURE SCOPE", "37", True),
    ("    8.1 Conclusion", "37", False),
    ("    8.2 Future Scope", "37", False),
    ("BIBLIOGRAPHY", "39", True),
]

tbl_toc = doc.add_table(rows=len(toc_data), cols=2)
tbl_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
for idx, (title, page, is_bold) in enumerate(toc_data):
    row = tbl_toc.rows[idx]
    c_title, c_page = row.cells[0], row.cells[1]
    c_title.width = Inches(5.2)
    c_page.width = Inches(0.8)
    
    p_t = c_title.paragraphs[0]
    p_t.paragraph_format.space_after = Pt(2)
    p_t.paragraph_format.space_before = Pt(1)
    rt = p_t.add_run(title)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(10)
    rt.font.bold = is_bold
    if is_bold and title[0].isdigit():
        rt.font.color.rgb = RED_COLOR
        
    p_p = c_page.paragraphs[0]
    p_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_p.paragraph_format.space_after = Pt(2)
    p_p.paragraph_format.space_before = Pt(1)
    rp = p_p.add_run(page)
    rp.font.name = "Times New Roman"
    rp.font.size = Pt(10)
    rp.font.bold = is_bold

doc.add_page_break()

# ----------------- LIST OF FIGURES -----------------
add_styled_para(doc, "LIST OF FIGURES", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, color=RED_COLOR)

lof_data = [
    ("Fig 5.1", "System Architecture of Huddle Platform", "13"),
    ("Fig 5.2", "Data Flow Diagram (Level 1 DFD) of Huddle Platform", "14"),
    ("Fig 5.3.1", "Use Case Diagram of Huddle Platform", "15"),
    ("Fig 5.3.2", "Sequence Diagram: Collaboration Request & Team Formation", "16"),
    ("Fig 5.3.3", "Activity Diagram: Matchmaking & File Sharing Lifecycle", "17"),
    ("Fig 5.3.4", "Class Diagram of Entity Domain Models", "18"),
    ("Fig 5.3.5", "Component Diagram of Huddle Architecture", "19"),
    ("Fig 5.4", "Entity-Relationship (ER) Schema of Relational Database", "20"),
    ("Fig 7.1", "Landing Page & Institutional Collaboration Portal", "24"),
    ("Fig 7.2", "User Registration & Institutional Authentication Interface", "25"),
    ("Fig 7.3", "Student Dashboard & Project Workspace Overview", "26"),
    ("Fig 7.4", "Student Profile & Competency Management Interface", "27"),
    ("Fig 7.5", "Project Discovery & Filtering Interface", "28"),
    ("Fig 7.6", "Student Directory & Campus Peer Discovery", "29"),
    ("Fig 7.7", "Create Project Post & Tiered Pitch Definition Interface", "30"),
    ("Fig 7.8", "Skill-Based Matchmaking Engine Recommendation Results", "31"),
    ("Fig 7.9", "Collaboration Requests & Peer Pitch Review Interface", "32"),
    ("Fig 7.10", "Active Team Collaboration Workspace & Project Hub", "33"),
    ("Fig 7.11", "Persistent Real-Time Messaging & Workspace Chat Interface", "34"),
    ("Fig 7.12", "Secure File Sharing, ClamAV Scanning & Version Management", "35"),
    ("Fig 7.13", "Video Conferencing Module [PLACEHOLDER FIGURE]", "36"),
]

tbl_lof = doc.add_table(rows=len(lof_data), cols=3)
tbl_lof.alignment = WD_TABLE_ALIGNMENT.CENTER
for idx, (fnum, ftitle, fpage) in enumerate(lof_data):
    row = tbl_lof.rows[idx]
    c_num, c_title, c_page = row.cells[0], row.cells[1], row.cells[2]
    c_num.width = Inches(1.2)
    c_title.width = Inches(4.2)
    c_page.width = Inches(0.6)
    
    pn = c_num.paragraphs[0]
    pn.paragraph_format.space_after = Pt(2)
    rn = pn.add_run(fnum)
    rn.font.name = "Times New Roman"
    rn.font.size = Pt(10)
    rn.font.bold = True
    rn.font.color.rgb = RED_COLOR

    pt = c_title.paragraphs[0]
    pt.paragraph_format.space_after = Pt(2)
    rt = pt.add_run(ftitle)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(10)

    pp = c_page.paragraphs[0]
    pp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pp.paragraph_format.space_after = Pt(2)
    rp = pp.add_run(fpage)
    rp.font.name = "Times New Roman"
    rp.font.size = Pt(10)

# =============================================================
# SECTION 4: MAIN BODY CHAPTERS 1 TO 8 & BIBLIOGRAPHY
# Arabic numerals 1, 2, 3, 4...
# =============================================================
sec4 = doc.add_section()
sec4.page_width = Inches(8.27)
sec4.page_height = Inches(11.69)
sec4.top_margin = Inches(1.0)
sec4.bottom_margin = Inches(1.0)
sec4.left_margin = Inches(1.25)
sec4.right_margin = Inches(1.0)
sec4.header.is_linked_to_previous = False
sec4.footer.is_linked_to_previous = False
sec4._sectPr.append(parse_xml(PAGE_BORDER_XML))

# Restart numbering to decimal starting at 1
sectPr4 = sec4._sectPr
pgNumType4 = OxmlElement('w:pgNumType')
pgNumType4.set(qn('w:fmt'), 'decimal')
pgNumType4.set(qn('w:start'), '1')
sectPr4.append(pgNumType4)

# Header for Body
hp4 = sec4.header.paragraphs[0]
hp4.alignment = WD_ALIGN_PARAGRAPH.LEFT
hrun4 = hp4.add_run("HUDDLE: A STUDENT COLLABORATION PLATFORM")
hrun4.font.name = "Times New Roman"
hrun4.font.size = Pt(10)
hrun4.font.bold = True
hrun4.font.color.rgb = RED_COLOR
hp4._p.get_or_add_pPr().append(parse_xml(HEADER_BORDER_XML))

# Footer for Body
fp4 = sec4.footer.paragraphs[0]
frun4_1 = fp4.add_run("Dept of CSE , CEC\t\t")
frun4_1.font.name = "Times New Roman"
frun4_1.font.size = Pt(10)
frun4_1.font.bold = True
frun4_1.font.color.rgb = RED_COLOR
fp4._p.append(parse_xml(PAGE_NUM_XML))
fp4._p.get_or_add_pPr().append(parse_xml(FOOTER_BORDER_XML))

# -------------------------------------------------------------
# CHAPTER 1: INTRODUCTION
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 1", "INTRODUCTION")

add_sec_heading(doc, "1.1 Background")
p_intro1 = (
    "In the modern higher education paradigm, practical software engineering competence is fostered through project-based learning. "
    "Undergraduate and postgraduate computer science curricula heavily emphasize team-based capstone projects, mini-projects, "
    "and extracurricular hackathon initiatives. These collaborative endeavors mirror real-world industry settings, compelling students "
    "to integrate heterogeneous technologies, manage distributed codebases, and coordinate work across cross-functional roles such as "
    "frontend engineers, backend architects, database administrators, and UI/UX designers.\n\n"
    "However, despite the critical academic importance of team projects, university campuses persistently suffer from an acute "
    "coordination breakdown. Engineering students operate in departmental silos, rarely possessing systematic visibility into the skills, "
    "interests, and availability of their peers across different semesters, sections, or engineering disciplines. Traditionally, "
    "students have relied on fragmented and informal communication channels—such as WhatsApp group chats, Discord servers, Telegram "
    "channels, and physical notice boards—to recruit teammates. These ad-hoc mediums lack identity verification, fail to provide "
    "structured competency indexing, offer zero protection for proprietary project concepts, and completely lack integrated "
    "collaboration infrastructure.\n\n"
    "To resolve this structural deficiency, HUDDLE was conceived as a campus-contained, trust-verified student collaboration platform. "
    "By restricting registration to verified collegiate domains (such as @cityengineeringcollege.ac.in), Huddle establishes a walled "
    "garden where authentic engineering scholars can post project concepts, discover complementary talent via an explainable matchmaking "
    "engine, negotiate collaboration terms through formal request lifecycles, and execute their work within real-time communication "
    "channels fortified by malware-scanned file sharing."
)
add_styled_para(doc, p_intro1)

add_sec_heading(doc, "1.2 Objectives and Goals")
p_obj = (
    "The primary objective of Project Huddle is to engineer an enterprise-grade, privacy-preserving, and intuitive digital workspace "
    "that streamlines the end-to-end lifecycle of collegiate student team formation and project collaboration. The specific technical goals "
    "achieved by the system include:\n\n"
    "1. Institutional Trust Verification: Establish a tamper-proof authentication boundary using a two-tier verification mechanism that "
    "combines cryptographic email mailbox verification with strict campus domain allowlisting, thereby eliminating external bots, "
    "malicious actors, and unverified commercial entities.\n\n"
    "2. Standardized Competency & Availability Profiling: Provide students with a structured profile engine to index technical "
    "proficiencies across categorized skill domains (frontend, backend, database, AI/ML, DevOps) alongside granular weekly availability "
    "time slots (weekday mornings, weekday evenings, weekends).\n\n"
    "3. Explainable Skill & Schedule Matchmaking: Implement an explainable matchmaking engine based on a weighted composite formula "
    "(70% skill complementarity, 30% availability overlap) that ranks projects and peer candidates without opaque black-box heuristics.\n\n"
    "4. Intellectual Property & Idea Protection: Safeguard student project innovations through a two-tiered pitch disclosure model, "
    "ensuring that public discovery summaries are visible to browse while confidential architectural designs, algorithms, and code "
    "specifications remain encrypted and restricted until project owners formally approve collaboration requests.\n\n"
    "5. Collaborative Workspace & Persistent Real-Time Messaging: Facilitate seamless peer coordination by transitioning accepted "
    "collaboration requests into persistent workspaces equipped with real-time WebSocket STOMP messaging, read receipts, and channel history.\n\n"
    "6. Secure Malware-Scanned File Sharing: Equip project workspaces with an authenticated file management system incorporating "
    "ClamAV antivirus daemon scanning via TCP socket streaming, SHA-256 integrity validation, automated quarantine for suspicious files, "
    "and per-user storage quota enforcement (100MB limit with multi-stage warning thresholds)."
)
add_styled_para(doc, p_obj)

add_sec_heading(doc, "1.3 Purpose and Scope")
p_scope = (
    "The purpose of this document is to provide a comprehensive architectural, engineering, and academic evaluation of the Huddle "
    "platform. The scope of the implementation documented within this report encompasses the complete full-stack web application "
    "up to and including the File Sharing feature integration.\n\n"
    "The system scope strictly encompasses:\n"
    "• Full-stack architecture utilizing Next.js 16 (React 19, TypeScript) and Spring Boot 3 (Java 17, Spring Security 6).\n"
    "• Relational database management with PostgreSQL 18 across 27 normalized tables and Flyway database migrations.\n"
    "• Two-tier authentication incorporating JWT stateless session management, BCrypt password hashing, and campus domain checks.\n"
    "• User profile management, competency tracking, and project pitch publication.\n"
    "• 70/30 composite score matchmaking algorithm and explainability breakdown.\n"
    "• Collaboration request state machine (pending, accepted, rejected, withdrawn) and team formation.\n"
    "• Persistent real-time messaging using WebSocket STOMP infrastructure over SockJS fallback.\n"
    "• File sharing module integrated with ClamAV antivirus daemon, fail-closed security reviews, and storage quota governance."
)
add_styled_para(doc, p_scope)

add_callout_box(doc, "[ SCOPE RESTRICTION — VIDEO CONFERENCING MODULE ]", 
                "Notice on Video Conferencing Scope: Real-time peer-to-peer Video Conferencing is currently under active research and development. In accordance with strict academic reporting standards, Video Conferencing is NOT documented as an operational feature of the current release. Appropriate structural placeholders have been reserved throughout this report, and genuine documentation will be incorporated upon formal completion.",
                border_color="D97706", bg_color="FFFBEB")

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 2: PROBLEM STATEMENT
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 2", "PROBLEM STATEMENT")

add_sec_heading(doc, "2.1 Existing System")
p_ex1 = (
    "In conventional academic institutions, the process of finding collaborators for engineering projects is predominantly informal, "
    "unstructured, and inefficient. When students conceptualize an engineering idea, they typically broadcast messages across general "
    "WhatsApp groups, batch-wide Telegram channels, or unofficial Discord servers. Alternatively, they rely on personal friendships, "
    "word-of-mouth recommendations, or brief announcements made during physical classroom sessions.\n\n"
    "Similarly, faculty project coordinators post capstone requirements on departmental notice boards or distribute static spreadsheet "
    "directories where students manually enter their names and arbitrary lists of skills. In certain instances, students attempt to "
    "utilize generic professional platforms such as LinkedIn or open-source repositories like GitHub to identify peers."
)
add_styled_para(doc, p_ex1)

add_subsec_heading(doc, "2.1.1 Limitations of Existing System")
p_ex_lim = (
    "The existing modalities suffer from numerous systemic limitations that severely impede productive academic collaboration:\n\n"
    "1. Lack of Institutional Verification & Identity Spoofing: Unofficial chat groups have no mechanism to verify enrollment or institutional "
    "standing. Non-students, commercial project brokers, and unauthorized third parties frequently infiltrate these channels, generating "
    "spam and compromising academic integrity.\n\n"
    "2. Non-Standardized & Unverified Skill Representation: Skills listed in chat bios or static spreadsheets lack standardized nomenclature "
    "or proficiency metrics. One student writing 'Python' may refer to basic syntax familiarity, while another refers to production FastAPI "
    "backends. Without structured profiles, students cannot reliably evaluate peer capabilities.\n\n"
    "3. Schedule Misalignment & Collaborative Ghosting: Projects fail most frequently not due to technical incapacity, but because of "
    "irreconcilable schedule conflicts. Existing avenues provide zero visibility into candidate time commitments, leading to high rates "
    "of team attrition and last-minute project abandonment.\n\n"
    "4. Idea Intellectual Property Vulnerability: In open group chats, broadcasting a novel capstone concept exposes the entire pitch "
    "to hundreds of passive observers. Innovators face the constant threat of having their project concepts prematurely copied or stolen "
    "before a dedicated team can even be assembled.\n\n"
    "5. Disconnected Collaboration Tooling: Informal chat groups lack integrated project workspace features. Code snippets, design diagrams, "
    "and documents shared over WhatsApp quickly become disorganized, overwritten, or lost. Furthermore, unmonitored file sharing exposes "
    "student machines to malware, scripts, and corrupted archives without automated antivirus scanning."
)
add_styled_para(doc, p_ex_lim)

add_sec_heading(doc, "2.2 Proposed System")
p_prop = (
    "To surmount the limitations of existing ad-hoc mechanisms, HUDDLE introduces a cohesive, campus-contained collaboration platform "
    "specifically designed for university engineering students. Huddle replaces fragmented messaging boards with an integrated, "
    "secure, full-stack architectural framework that unifies team discovery, vetting, communication, and digital asset governance.\n\n"
    "Key innovations of the Proposed System include:\n\n"
    "• Campus Domain-Gated Access: Automatic enforcement of institutional email domains (@cityengineeringcollege.ac.in) paired with "
    "SHA-256 cryptographic mailbox tokens to guarantee that every platform user is an authenticated campus student.\n\n"
    "• Standardized Competency Taxonomy: A structured profile management subsystem where students define proficiencies across standardized "
    "technology stacks and declare specific weekly availability schedules.\n\n"
    "• Explainable Matchmaking Engine: An algorithmic scoring engine that matches project posts with prospective candidates based on "
    "exact string set intersection of skills (70% weight) and schedule slot overlap (30% weight), presenting a transparent mathematical "
    "match percentage.\n\n"
    "• Two-Tier Pitch Disclosure: Idea protection enforced at the database and API layer. Project briefs are public for discovery, but "
    "in-depth technical architectures and requirements remain hidden until the post author approves a formal collaboration request.\n\n"
    "• Structured Request Lifecycle & Team Provisioning: Formal collaboration requests with applicant pitch messages that automatically "
    "transition into multi-member project workspaces upon owner approval, complete with role governance (Owner, Admin, Member).\n\n"
    "• Fortified Collaboration Channels: High-performance WebSocket STOMP messaging for instant communication and a dedicated File Sharing "
    "subsystem integrated with the ClamAV antivirus daemon for stream-based malware detection, SHA-256 checksum integrity, and user quotas."
)
add_styled_para(doc, p_prop)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 3: METHODOLOGY
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 3", "METHODOLOGY")

p_meth_intro = (
    "The engineering methodology adopted for the development of Huddle adheres to Agile Software Engineering principles coupled with "
    "Clean Architecture paradigms. The system is partitioned into autonomous yet interconnected functional workflows, each mapped to "
    "specialized controllers, domain services, database entities, and frontend reactive components. The methodology governing each "
    "major workflow is detailed below."
)
add_styled_para(doc, p_meth_intro)

add_sec_heading(doc, "3.1 User Registration and Two-Tier Verification Workflow")
p_m_auth = (
    "The onboarding methodology employs a two-tier verification pipeline to ensure zero account spoofing:\n"
    "1. Registration Initiation: The student submits their full name, institutional email address, and a plaintext password. "
    "The backend validates password complexity and verifies that the email conforms to RFC 5322 standards.\n"
    "2. Mailbox Token Issuance: A cryptographically secure random token is generated, hashed via SHA-256, and stored in the "
    "email_verification_tokens table with a strict 24-hour expiration window. The system enforces a 60-second cooldown period between resend attempts.\n"
    "3. Domain Allowlist Verification: Upon confirming the token link, the backend checks the email domain against the campus allowlist "
    "(configured via app.allowed-email-domains=cityengineeringcollege.ac.in). If matching, the user's institution_status is set to "
    "VERIFIED; otherwise, it remains PENDING, restricting access to sensitive campus project feeds."
)
add_styled_para(doc, p_m_auth)

add_sec_heading(doc, "3.2 Student Profile & Competency Matrix Management")
p_m_prof = (
    "To establish an objective baseline for team matchmaking, students complete a structured competency matrix:\n"
    "• Skills: Indexed across predefined categories (Languages, Frameworks, Databases, Tools) and rated by proficiency levels.\n"
    "• Availability Slots: Declared across standardized time bands (weekday-mornings, weekday-afternoons, weekday-evenings, weekend-days, weekend-nights).\n"
    "• Portfolio Integration: Links to GitHub, LinkedIn, personal portfolio sites, and academic department details are stored and displayed.\n"
    "The profile data is persisted in relational child tables (user_skills, user_availability) bound by foreign key constraints to the users table."
)
add_styled_para(doc, p_m_prof)

add_sec_heading(doc, "3.3 Tiered Project Pitch Publication and Discovery Workflow")
p_m_pitch = (
    "Huddle introduces a dual-layer information disclosure pattern to balance project discoverability with intellectual property security:\n"
    "1. Brief Description (Public Pitch): A concise 2-3 sentence overview highlighting the project's vision, required tech stack, and goals. "
    "This summary is openly accessible across the project exploration feed to stimulate student interest.\n"
    "2. Full Description (Confidential Specification): A detailed document outlining system architecture, database design, API schemas, "
    "and implementation strategies. This content is masked at the database query level for unapproved viewers and is strictly transmitted "
    "only when the requester holds an ACCEPTED collaboration state."
)
add_styled_para(doc, p_m_pitch)

add_sec_heading(doc, "3.4 Deterministic Skill & Availability Matching Engine")
p_m_match = (
    "The matchmaking engine operates deterministically to eliminate human bias and opaque algorithmic recommendations. "
    "Given a project post P requiring desired skills S_P and availability A_P, and a candidate student C possessing skills S_C and availability A_C:\n\n"
    "1. Skill Score Computation: The engine calculates the exact string set intersection (normalized to lowercase and trimmed):\n"
    "   Skill_Score = |S_P ∩ S_C| / |S_P|\n\n"
    "2. Availability Overlap Computation: The schedule compatibility is determined by intersecting declared time slots:\n"
    "   Availability_Score = |A_P ∩ A_C| / |A_P|\n\n"
    "3. Composite Linear Combination: The final match score is computed using fixed weights:\n"
    "   Composite_Score = (0.7 * Skill_Score) + (0.3 * Availability_Score)\n\n"
    "4. Hard Cutoff: If Skill_Score == 0.0, the candidate or project is immediately discarded (Score = 0.0), ensuring that candidates with "
    "schedule compatibility but zero technical relevance are never recommended."
)
add_styled_para(doc, p_m_match)

add_sec_heading(doc, "3.5 Structured Collaboration Request & Workspace Provisioning")
p_m_collab = (
    "Team formation transitions through a strictly governed state machine:\n"
    "1. Request Submission: An interested student submits a CollabRequest detailing their motivation, pitch, and proposed contributions.\n"
    "2. Owner Review: The project owner receives a real-time notification and reviews the applicant's profile and match breakdown.\n"
    "3. Workspace Transition: Upon owner acceptance, the request status becomes ACCEPTED. The system automatically initializes a "
    "record in the collaborations table, creates a collaboration_members record with MEMBER role, grants access to the full pitch spec, "
    "and unlocks the workspace communication channels."
)
add_styled_para(doc, p_m_collab)

add_sec_heading(doc, "3.6 Real-Time Team Communication & Channel Messaging")
p_m_chat = (
    "Collaboration communication relies on a hybrid REST and WebSocket architecture:\n"
    "• Protocol: Spring WebSocket with STOMP protocol layered over SockJS transport.\n"
    "• Channel Security: The WebSocketAuthInterceptor intercepts CONNECT and SUBSCRIBE frames, validating JWT tokens and checking "
    "active workspace membership in PostgreSQL before permitting channel subscription.\n"
    "• Persistence-First Guarantee: Inbound messages are written to the chat_messages relational table before being relayed to the broker, "
    "ensuring that chat logs are never lost due to client disconnects or server restarts."
)
add_styled_para(doc, p_m_chat)

add_sec_heading(doc, "3.7 Secure File Sharing, Malware Scanning & Quota Governance")
p_m_file = (
    "The File Sharing subsystem implements enterprise security practices:\n"
    "1. Multi-Stage Validation: Inbound files are checked for size, MIME type, and extension restrictions. A cryptographic SHA-256 "
    "digest is computed immediately upon streaming.\n"
    "2. ClamAV TCP Antivirus Scan: The file stream is transmitted to a local ClamAV daemon using the TCP socket INSTREAM protocol. "
    "The scanner parses the daemon response (STREAM OK vs FOUND malware). Under fail-closed design, scanner connectivity failures result "
    "in automatic quarantine.\n"
    "3. Storage Quotas & Safety Governance: Each user is allotted a 100MB storage ceiling. Storage warnings are automatically dispatched "
    "at 80%, 95%, and 100% capacity thresholds. Overdue safety reviews trigger scheduled automated administrative reminders."
)
add_styled_para(doc, p_m_file)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 4: SYSTEM REQUIREMENTS SPECIFICATION (SRS)
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 4", "SYSTEM REQUIREMENTS SPECIFICATION")

add_sec_heading(doc, "4.1 Functional Requirements")
p_srs_fr = (
    "The functional requirements delineate the core operations and services that the Huddle platform provides to its users:"
)
add_styled_para(doc, p_srs_fr)

fr_table_data = [
    ("FR-01", "User Registration", "The system shall permit students to register using their academic email address, password, and display name."),
    ("FR-02", "Email Verification", "The system shall issue cryptographic SHA-256 verification tokens and require email confirmation prior to password login."),
    ("FR-03", "Domain Verification", "The system shall automatically categorize users as VERIFIED if their email domain matches cityengineeringcollege.ac.in."),
    ("FR-04", "JWT Authentication", "The system shall generate stateless HMAC-SHA256 signed JWT tokens upon login, expiring in 24 hours."),
    ("FR-05", "Password Management", "The system shall provide secure password reset links and invalidate existing JWT tokens upon password changes."),
    ("FR-06", "Student Profiling", "The system shall allow users to record technical skills, proficiencies, schedule availability, and external portfolio links."),
    ("FR-07", "Project Creation", "The system shall enable students to post projects with a public brief, a gated full technical pitch, and desired skills."),
    ("FR-08", "Project Discovery", "The system shall provide searchable, filterable exploration feeds displaying project briefs and tag attributes."),
    ("FR-09", "Skill Match Engine", "The system shall calculate match scores using the formula: Score = 0.7 * Skill_Score + 0.3 * Avail_Score."),
    ("FR-10", "Score Explainability", "The system shall display matched vs missing skills and availability overlap for every project recommendation."),
    ("FR-11", "Collaboration Requests", "The system shall allow students to submit formal requests with pitch messages to join open projects."),
    ("FR-12", "Request State Machine", "The system shall allow project owners to ACCEPT or REJECT requests, updating the request lifecycle state."),
    ("FR-13", "Workspace Provisioning", "Upon request acceptance, the system shall provision a collaborative workspace and add the applicant as a member."),
    ("FR-14", "Pitch Disclosure", "The system shall reveal the full confidential project pitch only to accepted collaboration members and the author."),
    ("FR-15", "Real-Time Messaging", "The system shall deliver instant messages to active channel subscribers via Spring WebSocket STOMP protocol."),
    ("FR-16", "Chat Persistence", "The system shall persist all chat messages to PostgreSQL prior to broadcast, maintaining chronological history."),
    ("FR-17", "Read Receipts", "The system shall track message read timestamps and conversation read states across workspace members."),
    ("FR-18", "File Upload & Hashing", "The system shall support multipart file uploads, computing SHA-256 checksums and validating MIME types."),
    ("FR-19", "ClamAV Malware Scan", "The system shall stream uploaded files to ClamAV via TCP INSTREAM, marking files APPROVED or QUARANTINED."),
    ("FR-20", "Fail-Closed Security", "The system shall quarantine files if the ClamAV daemon is unreachable, timing out, or encounters errors."),
    ("FR-21", "Storage Quota Warnings", "The system shall enforce a 100MB per-user storage quota, dispatching warnings at 80%, 95%, and 100% usage."),
    ("FR-22", "File Safety Reviews", "The system shall dispatch scheduled reminders for quarantined files exceeding safety review thresholds."),
    ("FR-23", "User Moderation & Blocking", "The system shall enable bidirectional user blocking and administrative reporting for safety violations."),
    ("FR-24", "Admin Moderation Panel", "The system shall provide administrative views to inspect flagged content, audit events, and user statuses."),
    ("FR-25", "Video Conferencing", "[PLACEHOLDER — VIDEO CONFERENCING MODULE: TO BE SPECIFIED AFTER IMPLEMENTATION]"),
]

tbl_fr = doc.add_table(rows=len(fr_table_data)+1, cols=3)
tbl_fr.alignment = WD_TABLE_ALIGNMENT.CENTER
# Header Row
hdr_cells = tbl_fr.rows[0].cells
hdr_cells[0].width = Inches(1.1)
hdr_cells[1].width = Inches(1.8)
hdr_cells[2].width = Inches(3.3)
hdr_titles = ["Req ID", "Feature Module", "Functional Requirement Description"]
for i, t in enumerate(hdr_titles):
    p = hdr_cells[i].paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    r = p.add_run(t)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = RED_COLOR

for idx, (rid, rname, rdesc) in enumerate(fr_table_data):
    row_cells = tbl_fr.rows[idx+1].cells
    row_cells[0].width = Inches(1.1)
    row_cells[1].width = Inches(1.8)
    row_cells[2].width = Inches(3.3)
    for c_i, val in enumerate([rid, rname, rdesc]):
        p = row_cells[c_i].paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(1)
        r = p.add_run(val)
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        if c_i == 0:
            r.font.bold = True
        if "PLACEHOLDER" in val:
            r.font.italic = True
            r.font.color.rgb = RGBColor(180, 83, 9)

add_sec_heading(doc, "4.2 Hardware Requirements")
p_srs_hw = (
    "The hardware configuration necessary to develop, deploy, and operate the Huddle platform is partitioned into client-side "
    "workstations and server deployment environments:\n\n"
    "1. Client Workstation Requirements:\n"
    "   • Processor: Intel Core i3 / i5 (8th Gen or higher) or AMD Ryzen 3 / 5 equivalent.\n"
    "   • Primary Memory (RAM): Minimum 8 GB (16 GB recommended for concurrent Next.js dev server).\n"
    "   • Storage: 256 GB Solid State Drive (SSD) with at least 10 GB free space.\n"
    "   • Display: 1366x768 resolution minimum (1920x1080 full HD recommended).\n"
    "   • Network: Standard 10/100 Mbps Ethernet or 802.11ac Wi-Fi connection.\n\n"
    "2. Server Deployment Infrastructure Requirements:\n"
    "   • Compute Architecture: x86_64 Dual-Core Server CPU (2.4 GHz minimum) or Cloud vCPU.\n"
    "   • System Memory (RAM): Minimum 4 GB RAM (8 GB recommended for combined Spring Boot + ClamAV + PostgreSQL).\n"
    "   • Disk Storage: 50 GB NVMe / SSD dedicated storage for PostgreSQL database tables and local file repository.\n"
    "   • Network Bandwidth: Dedicated 1 Gbps NIC with low-latency uplink."
)
add_styled_para(doc, p_srs_hw)

add_sec_heading(doc, "4.3 Software Requirements")
p_srs_sw = (
    "The complete software environment and library ecosystem utilized across Huddle is summarized below:\n\n"
    "1. Operating Systems: Microsoft Windows 11 / Linux (Ubuntu 22.04 LTS / Debian 12) / macOS Sonoma.\n"
    "2. Backend Runtime & Framework: Java Development Kit (JDK 17 LTS / JDK 21 LTS), Spring Boot 3.3.x, Spring Data JPA, Spring Security 6, Spring WebSocket (STOMP).\n"
    "3. Frontend Framework: Node.js 22.x, Next.js 16.3.3 (App Router, Turbopack), React 19.2.8, TypeScript 5.x, Tailwind CSS 4, Lucide Icons.\n"
    "4. Database & ORM: PostgreSQL 18 Relational Database Server, Hibernate 6 ORM, Flyway Database Migration Engine.\n"
    "5. Security & Antivirus: JJWT (io.jsonwebtoken 0.12.x), BCrypt Password Encoder, ClamAV Antivirus Daemon (TCP Socket Server).\n"
    "6. Build Tools & Package Managers: Apache Maven 3.9+, Node Package Manager (npm 11+)."
)
add_styled_para(doc, p_srs_sw)

add_sec_heading(doc, "4.4 Non-Functional Requirements")
p_srs_nfr = (
    "1. Security & Privacy: All passwords are irreversibly salted and hashed via BCrypt (10 rounds). API interactions require Bearer JWT "
    "tokens validated against user active state and password_changed_at timestamps. Cross-Site Scripting (XSS) and SQL injection are mitigated "
    "via parameterized JPA queries and React DOM escaping.\n\n"
    "2. Availability & Fault Tolerance: The system architecture guarantees fail-closed behavior for all security-critical operations. If the "
    "malware scanning engine or email delivery service fails, files and user accounts default to a safe, quarantined state.\n\n"
    "3. Performance & Latency: REST API endpoints maintain an average response latency of under 100 milliseconds for read operations. "
    "Real-time WebSocket chat messages achieve sub-50ms message propagation across active channel subscribers.\n\n"
    "4. Modularity & Maintainability: The separation of concerns between presentation, service, security, and persistence tiers allows "
    "independent scaling and rapid future integration of advanced modules like Video Conferencing."
)
add_styled_para(doc, p_srs_nfr)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 5: SYSTEM ANALYSIS AND DESIGN
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 5", "SYSTEM ANALYSIS AND DESIGN")

p_des_intro = (
    "System analysis and design form the structural foundation of the Huddle engineering architecture. This chapter provides "
    "in-depth visual representations and structural descriptions of the platform's multi-tier topology, data flows, and Unified "
    "Modeling Language (UML) behavioral and structural models. All diagrams strictly represent the verified implementation up to "
    "File Sharing integration, with designated placeholders for future Video Conferencing components."
)
add_styled_para(doc, p_des_intro)

add_sec_heading(doc, "5.1 System Architecture")
p_arch = (
    "The Huddle platform is architected according to the classical 3-Tier Enterprise Architecture model:\n"
    "1. Presentation Tier (Client): Powered by Next.js 16 and React 19, this tier provides responsive user interfaces rendered via "
    "Tailwind CSS. It manages client-side authentication states (JWT storage in browser localStorage), dynamic route handling, and "
    "bidirectional WebSocket communication via the @stomp/stompjs client.\n"
    "2. Application Tier (Backend): Implemented in Spring Boot 3 with Java 17, this tier hosts the core business logic. It encompasses "
    "the Spring Security filter chain, REST controllers, the deterministic matchmaking engine, collaboration lifecycle managers, "
    "and the ClamAV file scanner integration.\n"
    "3. Data & Storage Tier: Encapsulates the PostgreSQL 18 relational database (27 version-controlled tables), the local physical file "
    "repository, and the ClamAV daemon socket service."
)
add_styled_para(doc, p_arch)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_1_System_Architecture.png",
                        "Figure 5.1: System Architecture of Huddle Platform")

doc.add_page_break()

add_sec_heading(doc, "5.2 Data Flow Diagram")
p_dfd = (
    "The Data Flow Diagram (DFD Level 1) traces the movement and transformation of data across external entities, processing centers, "
    "and persistent data repositories. As illustrated in Figure 5.2:\n"
    "• Entity 'Student User' initiates registration data, which Process 1.0 (Registration & Domain Auth) validates against external "
    "domain rules before writing to Data Store D1 (Users & Tokens).\n"
    "• Process 2.0 (Profile Management) routes skill and schedule vectors into D1.\n"
    "• Process 3.0 (Project Post & Discovery) records project pitches in D2 (Projects & Posts).\n"
    "• Process 4.0 (Matchmaking Engine) retrieves data from D1 and D2, computes the 70/30 composite score, and outputs ranked recommendations.\n"
    "• Process 5.0 (Collaboration & Teams) processes join requests, creating team records in D3 (Collabs & Messages).\n"
    "• Process 6.0 (Real-Time Messaging) logs messages to D3 and broadcasts STOMP frames.\n"
    "• Process 7.0 (File Sharing & Scanning) streams file bytes to the ClamAV daemon, updating metadata in D4 (Files & Quarantine)."
)
add_styled_para(doc, p_dfd)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_2_Data_Flow_Diagram.png",
                        "Figure 5.2: Data Flow Diagram (Level 1 DFD) of Huddle Platform")

doc.add_page_break()

add_sec_heading(doc, "5.3 UML Diagrams")
add_styled_para(doc, "Unified Modeling Language (UML) diagrams provide standard structural and behavioral perspectives of the system.")

add_subsec_heading(doc, "5.3.1 Use Case Diagram")
p_uc = (
    "The Use Case Diagram depicted in Figure 5.3.1 formalizes the functional boundaries between platform actors and system capabilities. "
    "The primary actor, 'Verified Student', interacts with use cases such as registering with an institutional email, configuring "
    "competency profiles, publishing tiered project pitches, discovering peer projects, executing matchmaking queries, submitting "
    "collaboration requests, participating in real-time chat, and uploading scanned project files. The secondary actor, 'System Admin', "
    "interacts with governance use cases including reviewing quarantined files, auditing membership events, and enforcing moderation reports. "
    "A dashed future use case is reserved for Video Conferencing."
)
add_styled_para(doc, p_uc)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_1_Use_Case_Diagram.png",
                        "Figure 5.3.1: Use Case Diagram of Huddle Platform")

add_subsec_heading(doc, "5.3.2 Sequence Diagram")
p_seq = (
    "The Sequence Diagram in Figure 5.3.2 models the chronological object interactions during collaboration request submission and team "
    "workspace provisioning. The requester (Student A) triggers a join request with a pitch message via the Next.js frontend. The API "
    "persists a pending record in collab_requests and dispatches a WebSocket notification to the post owner (Student B). Upon review, "
    "Student B invokes the acceptance endpoint. The backend executes a database transaction that updates the request to ACCEPTED, "
    "creates a collaboration record, registers membership roles, and broadcasts a workspace creation event, immediately unlocking "
    "the full technical pitch and live chat channel."
)
add_styled_para(doc, p_seq)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_2_Sequence_Diagram.png",
                        "Figure 5.3.2: Sequence Diagram: Collaboration Request & Team Formation")

doc.add_page_break()

add_subsec_heading(doc, "5.3.3 Activity Diagram")
p_act = (
    "Figure 5.3.3 delineates the control flow logic across the matchmaking and file sharing lifecycles. The activity sequence begins "
    "with user query parameters, extracts candidate pools from the database, executes set intersection for skills, evaluates schedule "
    "overlap, and calculates the 70/30 composite score. Zero-score items are pruned. Following team formation, when a user uploads a "
    "project document, the system computes a SHA-256 hash and initiates a TCP INSTREAM socket connection to the ClamAV daemon. "
    "A decision fork evaluates the scanner response: clean files transition to the APPROVED state and are persisted to disk; infected "
    "or unverified files transition to QUARANTINED, alerting platform administrators."
)
add_styled_para(doc, p_act)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_3_Activity_Diagram.png",
                        "Figure 5.3.3: Activity Diagram: Matchmaking & File Sharing Lifecycle")

add_subsec_heading(doc, "5.3.4 Class Diagram")
p_cls = (
    "The Class Diagram in Figure 5.3.4 illustrates the structural relationships between domain entity models. The User entity maintains "
    "one-to-many associations with UserSkill, UserAvailability, ProjectPost, and CollabRequest. The ProjectPost entity defines the core "
    "pitch attributes, while Collaboration governs multi-member workspace state. File entities (ProjectFile, FileVersion) maintain foreign "
    "key relationships with Collaboration, recording cryptographic checksums and safety statuses."
)
add_styled_para(doc, p_cls)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_4_Class_Diagram.png",
                        "Figure 5.3.4: Class Diagram (Entity Domain Models)")

doc.add_page_break()

add_subsec_heading(doc, "5.3.5 Component Diagram")
p_cmp = (
    "The Component Diagram in Figure 5.3.5 portrays the high-level physical software modules and their execution boundaries. The client "
    "package includes AuthContext, ProjectExplorer, MessagingClient, and FileManager. The backend Spring Boot package encapsulates "
    "SecurityFilter, WebSocketInterceptor, MatchmakerService, CollaborationLifecycle, FileService, and ClamAVScanner, interfacing with "
    "Spring Data JPA repositories. Infrastructure components encompass the PostgreSQL RDBMS and local file disk. A reserved placeholder "
    "indicates the future WebRTC Gateway component."
)
add_styled_para(doc, p_cmp)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_3_5_Component_Diagram.png",
                        "Figure 5.3.5: Component Diagram of Huddle Architecture")

add_sec_heading(doc, "5.4 Database & Entity-Relationship (ER) Schema")
p_er = (
    "The relational database schema is managed via PostgreSQL 18 and Flyway migrations V1 through V6, spanning 27 normalized tables. "
    "Figure 5.4 details primary key / foreign key relationships between primary entities (users, project_posts, collab_requests, "
    "collaborations, collaboration_members, chat_messages, project_files) and child collection tables (user_skills, user_availability, "
    "post_desired_skills). Referential integrity is strictly maintained through ON DELETE CASCADE and foreign key constraints."
)
add_styled_para(doc, p_er)

add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_4_Database_ER_Diagram.png",
                        "Figure 5.4: Entity-Relationship (ER) Schema of Huddle Relational Store")

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 6: IMPLEMENTATION
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 6", "IMPLEMENTATION")

p_imp_intro = (
    "This chapter examines the practical implementation details of Huddle's full-stack architecture. In accordance with technical "
    "documentation standards, this analysis avoids raw code dumps and instead focuses on concrete class responsibilities, algorithmic "
    "implementations, database migration strategies, and security filter mechanics verified directly within the codebase."
)
add_styled_para(doc, p_imp_intro)

add_sec_heading(doc, "6.1 Module Description")

add_subsec_heading(doc, "6.1.1 Frontend Presentation Tier")
p_i_fe = (
    "The frontend is implemented with Next.js 16.3.3 leveraging the React 19 App Router and Turbopack bundler. The application is written "
    "in TypeScript 5, enforcing strict type safety across all API responses, component props, and custom hooks. The user interface utilizes "
    "Tailwind CSS 4 with custom glassmorphism visual styling, dynamic theme variables, and Lucide React icons. Custom React hooks "
    "(such as useAuth, useWebSocket, useFiles, useProjects) encapsulate asynchronous state management, local storage synchronization, and "
    "REST communications via the native Fetch API."
)
add_styled_para(doc, p_i_fe)

add_subsec_heading(doc, "6.1.2 Backend Application Tier & Security Filter Chain")
p_i_be = (
    "The backend is developed as a Spring Boot 3.3.x application running on Java 17 LTS. Application security is governed by "
    "SecurityConfig.java, which configures a stateless SecurityFilterChain. All incoming HTTP requests pass through JwtAuthFilter.java, "
    "which intercepts the Authorization: Bearer <token> header, extracts the subject UUID, validates signature integrity against "
    "app.jwt.secret, and confirms that token issuance timestamp (iat) post-dates the user's password_changed_at record. Unauthenticated "
    "requests to protected endpoints are rejected with HTTP 401 Unauthorized."
)
add_styled_para(doc, p_i_be)

add_subsec_heading(doc, "6.1.3 Database & Relational Persistence Layer")
p_i_db = (
    "Relational persistence is orchestrated by Spring Data JPA and Hibernate 6 over PostgreSQL 18. Database evolution is governed by "
    "Flyway migrations divided across six structured versions:\n"
    "• V1__baseline.sql: Provisions core entity tables (users, project_posts, collab_requests, collaborations, chat_messages, tokens).\n"
    "• V2__commitment_membership_messaging.sql: Introduces commitment offers, membership audit logging, ownership transfers, and read states.\n"
    "• V3__add_file_integration.sql: Constructs project_files and file_versions tables with SHA-256 checksum and MIME metadata.\n"
    "• V4__add_file_safety.sql: Adds file quarantine statuses, review timestamps, and reviewer audit trails.\n"
    "• V5__add_file_references_to_chat.sql: Links project files directly into chat message frames via file_reference_id.\n"
    "• V6__add_archive_tracking.sql: Implements collaboration archival metadata and soft-deletion tracking."
)
add_styled_para(doc, p_i_db)

add_subsec_heading(doc, "6.1.4 Two-Tier Authentication & Institutional Domain Gate")
p_i_auth = (
    "Authentication enforces a two-tier verification model implemented in AuthService.java:\n"
    "1. Mailbox Ownership: Handled via EmailVerificationToken.java using cryptographically random SHA-256 tokens. Accounts remain "
    "email_verified = false until the student confirms the email link.\n"
    "2. Institutional Eligibility: The domain parser extracts the domain segment from the email string. If the domain is present in "
    "ALLOWED_EMAIL_DOMAINS (cityengineeringcollege.ac.in), the institution_status is assigned VERIFIED; otherwise, it is flagged PENDING. "
    "Both password login and Google OAuth (via GoogleTokenVerifierService.java) respect this domain gate."
)
add_styled_para(doc, p_i_auth)

add_subsec_heading(doc, "6.1.5 Matchmaking Algorithm & Explainability Scoring")
p_i_match = (
    "The matchmaking engine implemented in MatchingService.java evaluates compatibility using a 70/30 linear model. "
    "The service queries candidates and project posts, normalizing skill strings by lowercasing and trimming whitespace. "
    "The algorithm computes:\n"
    "• matchedSkills = desiredSkills ∩ candidateSkills\n"
    "• skillScore = |matchedSkills| / |desiredSkills|\n"
    "• matchedSlots = desiredAvailability ∩ candidateAvailability\n"
    "• availScore = |matchedSlots| / |desiredAvailability|\n"
    "• compositeScore = (0.7 * skillScore) + (0.3 * availScore)\n"
    "Crucially, the code enforces an explicit hard cutoff: if (skillScore == 0.0) compositeScore = 0.0;. "
    "The response payload returns the exact matched skills, missing skills, and availability overlap, ensuring full explainability."
)
add_styled_para(doc, p_i_match)

add_subsec_heading(doc, "6.1.6 Persistent WebSocket Messaging Subsystem")
p_i_msg = (
    "Real-time communication is configured in WebSocketConfig.java using Spring WebSocket with STOMP message brokering. "
    "Clients connect to the /ws endpoint over SockJS fallback. Channel access is restricted by WebSocketAuthInterceptor.java, which "
    "authenticates JWT tokens during the initial CONNECT handshake and verifies collaboration membership before granting subscriptions "
    "to /topic/collaborations.{id}. Messages sent to /app/chat.{id} are captured by ChatController.java, persisted to PostgreSQL via "
    "ChatMessageRepository, and subsequently fanned out to channel subscribers."
)
add_styled_para(doc, p_i_msg)

add_subsec_heading(doc, "6.1.7 File Sharing, ClamAV Scanning & Safety Reviews")
p_i_file = (
    "The file sharing subsystem combines ClamAVFileScanner.java, FileService.java, and FileSafetyReviewService.java:\n"
    "• ClamAVFileScanner: Establishes a direct TCP socket connection to the ClamAV daemon. It implements the INSTREAM protocol, "
    "transmitting files in chunk-framed byte buffers. Responses containing FOUND trigger an immediate INFECTED status. Connection failures "
    "or timeouts trigger fail-closed exception handling, marking the file QUARANTINED.\n"
    "• Storage Quotas: FileService.java computes aggregate user storage against a 100MB ceiling, triggering automated notification warnings "
    "at 80%, 95%, and 100% capacity thresholds.\n"
    "• Safety Reviews: FileSafetyReviewService.java executes a scheduled task (@Scheduled(cron = ...)) that queries quarantined files "
    "exceeding safety review deadlines and dispatches reminders to administrators."
)
add_styled_para(doc, p_i_file)

add_subsec_heading(doc, "6.1.8 Idea Protection & Security Hardening")
p_i_sec = (
    "Intellectual property is protected by separating project briefs from detailed specifications in the ProjectPost JPA entity. "
    "In ProjectPostService.java, public queries project only the brief_description field. The full_description field is masked with null "
    "unless the requesting user is the post author or possesses an active collaboration membership. Cross-Origin Resource Sharing (CORS) "
    "is strictly restricted to configured origins (http://localhost:3000 in dev; production domain in prod)."
)
add_styled_para(doc, p_i_sec)

add_subsec_heading(doc, "6.1.9 Video Conferencing Integration [PLACEHOLDER]")
add_callout_box(doc, "[ PLACEHOLDER — VIDEO CONFERENCING MODULE: TO BE UPDATED AFTER IMPLEMENTATION ]",
                "Implementation Details Reserved: Peer-to-peer WebRTC signaling, media gateway configurations, TURN/STUN server integration, and in-call collaborative screen sharing are currently under active research. This subsection will be updated with verified implementation classes and architectural flows upon formal milestone deployment.",
                border_color="D97706", bg_color="FFFBEB")

add_subsec_heading(doc, "6.1.10 Deployment & Infrastructure Configuration")
p_i_dep = (
    "The application is structured for containerized and cloud-native deployment. The backend reads environment overrides via application.yml, "
    "supporting automated port binding (PORT), external PostgreSQL JDBC strings (SPRING_DATASOURCE_URL), and SMTP mail delivery. "
    "Frontend assets compile into optimized production builds via next build, ready for edge hosting platforms (Vercel, AWS Amplify) "
    "or local production runners."
)
add_styled_para(doc, p_i_dep)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 7: RESULTS AND DISCUSSION
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 7", "RESULTS AND DISCUSSION")

p_res_intro = (
    "This chapter presents the empirical results, functional demonstrations, and technical verification of the completed Huddle platform. "
    "All visual results displayed herein represent genuine, unmanipulated application screenshots captured from the live running "
    "Next.js frontend and Spring Boot backend connected to the local development PostgreSQL database. Features are documented up to and "
    "including the File Sharing integration milestone."
)
add_styled_para(doc, p_res_intro)

add_sec_heading(doc, "7.1 Demonstration of Implemented Features")

# Fig 7.1
p_f71 = (
    "Figure 7.1 demonstrates the Huddle Landing Page, serving as the primary public entry point. The page highlights the core campus "
    "collaboration value proposition, showcasing platform capabilities such as skill-based matchmaking, trusted collegiate access, and "
    "project discovery. The interface incorporates responsive call-to-action buttons directing students to authentication and registration."
)
add_styled_para(doc, p_f71)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_1_Landing_Page.png",
                        "Figure 7.1: Landing Page & Institutional Collaboration Portal")

# Fig 7.2
p_f72 = (
    "Figure 7.2 illustrates the User Authentication & Login Interface. The form supports credential-based authentication (email and password) "
    "as well as one-tap Google Identity Services integration. The system enforces client-side validation and communicates with the backend "
    "auth endpoint, displaying informative error messages if an account lacks email verification or fails credential validation."
)
add_styled_para(doc, p_f72)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_2_Registration_Login.png",
                        "Figure 7.2: User Registration & Institutional Authentication Interface")

doc.add_page_break()

# Fig 7.3
p_f73 = (
    "Figure 7.3 displays the Authenticated Student Dashboard. Upon successful authentication, the student is greeted with an overview "
    "of their active projects, recent collaboration notifications, recommended teammate matches, and quick-action shortcuts to post new ideas "
    "or explore open departmental projects."
)
add_styled_para(doc, p_f73)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_3_Dashboard.png",
                        "Figure 7.3: Student Dashboard & Project Workspace Overview")

# Fig 7.4
p_f74 = (
    "Figure 7.4 depicts the Student Profile & Competency Management Interface. Students can update their display name, bio, collegiate course, "
    "and graduation year. Crucially, students manage their categorized technical skills (with proficiency levels) and declare weekly availability "
    "slots, which directly feed into the matchmaking algorithm."
)
add_styled_para(doc, p_f74)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_4_Student_Profiles.png",
                        "Figure 7.4: Student Profile & Competency Management Interface")

doc.add_page_break()

# Fig 7.5
p_f75 = (
    "Figure 7.5 showcases the Project Discovery & Exploration Interface. Students can browse open collaborative opportunities published across "
    "the campus. The interface provides real-time search filtering by technology tags, open collaboration status, and project title. "
    "Each post displays the public brief description and required skill tags."
)
add_styled_para(doc, p_f75)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_4_Project_Discovery.png",
                        "Figure 7.5: Project Discovery & Filtering Interface")

# Fig 7.6
p_f76 = (
    "Figure 7.6 illustrates the Student Directory (People Page). Students can discover peer collaborators across campus, inspecting their "
    "verified institution status badge, listed engineering skills, weekly availability bands, and public portfolio links."
)
add_styled_para(doc, p_f76)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_6_Student_Profiles.png",
                        "Figure 7.6: Student Directory & Campus Peer Discovery")

doc.add_page_break()

# Fig 7.7
p_f77 = (
    "Figure 7.7 displays the Create Project Post Interface. Project authors input the project title, the public brief description, and "
    "the confidential full technical specification. The author selects desired technical skills and availability requirements, enforcing "
    "the tiered disclosure model from the moment of creation."
)
add_styled_para(doc, p_f77)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_7_Create_Project_Post.png",
                        "Figure 7.7: Create Project Post & Tiered Pitch Definition Interface")

# Fig 7.8
p_f78 = (
    "Figure 7.8 presents the Skill-Based Matchmaking Recommendation Results. The page displays candidate projects and peers ranked by the "
    "composite score formula. Crucially, the interface exposes full explainability, detailing which specific skills matched, which are "
    "missing, and the exact availability overlap percentage."
)
add_styled_para(doc, p_f78)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_8_Matching_Interface.png",
                        "Figure 7.8: Skill-Based Matchmaking Engine Recommendation Results")

doc.add_page_break()

# Fig 7.9
p_f79 = (
    "Figure 7.9 depicts the Collaboration Requests Management Interface. Post authors review incoming applications, inspecting the "
    "applicant's custom pitch message, compatibility score, and profile credentials. Authors can formally Accept or Reject requests, "
    "triggering automatic workspace creation upon acceptance."
)
add_styled_para(doc, p_f79)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_9_Collaboration_Requests.png",
                        "Figure 7.9: Collaboration Requests & Peer Pitch Review Interface")

# Fig 7.10
p_f710 = (
    "Figure 7.10 illustrates an Active Collaboration Workspace. Once a team is formed, members gain shared access to the workspace hub, "
    "displaying the unlocked full technical specification, member rosters with assigned roles, and quick navigation tabs for live chat and files."
)
add_styled_para(doc, p_f710)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_10_Collaborations_Workspace.png",
                        "Figure 7.10: Active Team Collaboration Workspace & Project Hub")

doc.add_page_break()

# Fig 7.11
p_f711 = (
    "Figure 7.11 shows the Persistent Real-Time Messaging Interface. Operating over WebSocket STOMP protocol, team members communicate "
    "instantly within the workspace channel. Messages display sender attribution, timestamps, and read receipts, with complete persistence "
    "guaranteed across browser refreshes."
)
add_styled_para(doc, p_f711)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_11_Real_Time_Messaging.png",
                        "Figure 7.11: Persistent Real-Time Messaging & Workspace Chat Interface")

# Fig 7.12
p_f712 = (
    "Figure 7.12 showcases the File Sharing & Management Interface. Team members can upload project documents, source archives, and design assets. "
    "The interface displays file sizes, upload timestamps, SHA-256 verification status, and ClamAV malware scan badges (APPROVED / QUARANTINED), "
    "alongside the user's active storage quota bar."
)
add_styled_para(doc, p_f712)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_12_File_Sharing_Interface.png",
                        "Figure 7.12: Secure File Sharing, ClamAV Scanning & Version Management")

doc.add_page_break()

# Fig 7.13
p_f713 = (
    "Figure 7.13 displays the dedicated placeholder graphic reserved for the future Video Conferencing module. In accordance with scope "
    "restrictions, live video calls and WebRTC screen sharing will be documented in this section after completion of development."
)
add_styled_para(doc, p_f713)
add_figure_with_caption(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots\Fig_7_13_Video_Conferencing_Placeholder.png",
                        "Figure 7.13: Video Conferencing Module [PLACEHOLDER FIGURE]")

add_sec_heading(doc, "7.2 Technical Verification & Test Results")
p_test = (
    "The stability, performance, and security of the Huddle platform have been rigorously validated across multiple testing vectors:\n\n"
    "1. Automated Backend Test Suite: The backend maintains 269 automated JUnit 5 / Spring Boot test cases spanning unit, repository, and "
    "mocked MVC layers. All 269 tests pass with zero errors, validating token validation, matching engine calculations, collaboration "
    "state machine transitions, and database referential integrity.\n\n"
    "2. ClamAV Malware Scanner Validation: The ClamAVFileScanner was evaluated against both clean streams and the EICAR standard antivirus "
    "test signature. Inoculated test buffers were instantaneously flagged as FOUND and transitioned into QUARANTINE. Socket timeout "
    "simulations verified that the system maintains strict fail-closed security behavior.\n\n"
    "3. Storage Quota Enforcement Testing: Boundary testing verified that uploads exceeding 100MB are blocked with HTTP 413 Payload Too Large. "
    "Notification events were confirmed to fire reliably when aggregate usage crossed 80% and 95% thresholds.\n\n"
    "4. Frontend TypeScript & Production Build Verification: The Next.js frontend compiles cleanly under Turbopack with zero TypeScript "
    "type errors (tsc --noEmit passed) and clean linting scores."
)
add_styled_para(doc, p_test)

doc.add_page_break()

# -------------------------------------------------------------
# CHAPTER 8: CONCLUSION AND FUTURE SCOPE
# -------------------------------------------------------------
add_chapter_heading(doc, "Chapter 8", "CONCLUSION AND FUTURE SCOPE")

add_sec_heading(doc, "8.1 Conclusion")
p_conc = (
    "The successful design, engineering, and implementation of HUDDLE establishes an academically rigorous and production-viable "
    "collaboration platform engineered specifically for collegiate engineering ecosystems. By directly confronting the fragmented, "
    "unverified, and insecure nature of traditional student collaboration avenues, Huddle delivers a transformative solution that bridges "
    "the gap between student conceptual ideas and synergistic team execution.\n\n"
    "Through the execution of this project, several key technical achievements have been demonstrated:\n"
    "• Robust Institutional Authentication: The two-tier verification pipeline successfully isolates the campus network, ensuring that "
    "every platform participant is an authenticated collegiate scholar while eliminating spam and unauthorized access.\n"
    "• Transparent Matchmaking: The deterministic 70/30 matching engine provides students with mathematical clarity regarding skill "
    "complementarity and schedule overlap, replacing guesswork with data-driven team formation.\n"
    "• Privacy-Preserving Pitch Disclosure: The two-tiered disclosure pattern successfully shields student intellectual property while "
    "maintaining open discoverability.\n"
    "• Fortified Digital Collaboration: The persistent WebSocket messaging infrastructure paired with ClamAV-backed fail-closed file sharing "
    "provides teams with a secure, centralized digital workshop.\n\n"
    "In summary, Huddle fulfills all functional, architectural, and security requirements defined for the project up to the File Sharing "
    "milestone, laying an enduring foundation for collegiate collaborative innovation."
)
add_styled_para(doc, p_conc)

add_sec_heading(doc, "8.2 Future Scope")
p_fut = (
    "While Huddle delivers a mature, feature-complete collaborative foundation, several high-value technological extensions are planned "
    "for subsequent development cycles:\n\n"
    "1. Video Conferencing & Interactive Audio/Video Huddles:\n"
    "The most immediate enhancement is the completion of the Video Conferencing module currently under active development. "
    "This module will incorporate peer-to-peer WebRTC mesh streaming for low-latency team calls, interactive screen sharing for live "
    "code reviews, and in-call whiteboard sketching, allowing students to conduct synchronous development meetings directly within Huddle.\n\n"
    "2. Semantic Vector Embeddings for Matchmaking:\n"
    "While the current 70/30 string matching engine is deterministic and explainable, future iterations will augment string intersection "
    "with dense semantic embeddings (e.g., Sentence-BERT). This will enable fuzzy skill matching (e.g., recognizing that 'React' and 'Next.js' "
    "or 'PostgreSQL' and 'Relational Databases' share conceptual proximity).\n\n"
    "3. Native Kanban Task Boards & Sprint Management:\n"
    "Integrating an agile Kanban board directly into active collaboration workspaces will allow teams to manage user stories, assign sprint "
    "tasks, and track project burn-down charts natively without requiring external tools like Trello or Jira.\n\n"
    "4. Automated GitHub / GitLab Repository Integration:\n"
    "Enabling OAuth linking with GitHub to automatically synchronize repository commit feeds, pull request statuses, and issue trackers "
    "into the workspace activity stream.\n\n"
    "5. Cross-Campus Inter-Institutional Federation:\n"
    "Extending domain verification to support federated academic networks, allowing students from affiliated engineering institutions "
    "to form cross-college teams for regional hackathons and inter-collegiate technical symposiums."
)
add_styled_para(doc, p_fut)

doc.add_page_break()

# -------------------------------------------------------------
# BIBLIOGRAPHY
# -------------------------------------------------------------
add_styled_para(doc, "BIBLIOGRAPHY", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18, color=RED_COLOR)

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
    c_desc.width = Inches(5.2)

    pn = c_num.paragraphs[0]
    pn.paragraph_format.space_after = Pt(4)
    rn = pn.add_run(bnum)
    rn.font.name = "Times New Roman"
    rn.font.size = Pt(10.5)
    rn.font.bold = True
    rn.font.color.rgb = RED_COLOR

    pd = c_desc.paragraphs[0]
    pd.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pd.paragraph_format.space_after = Pt(4)
    rd = pd.add_run(bdesc)
    rd.font.name = "Times New Roman"
    rd.font.size = Pt(10)

# Save Document
out_docx = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Report.docx"
doc.save(out_docx)
print(f"HUDDLE Mini Project Report DOCX saved successfully at: {out_docx}")
