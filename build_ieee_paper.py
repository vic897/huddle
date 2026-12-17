import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import os
import sys

print("Configuring IEEE Conference Paper Generator for Huddle...")

doc = docx.Document()

# =============================================================
# IEEE DOCUMENT FORMATTING CONSTANTS
# =============================================================
COLOR_BLACK = RGBColor(0, 0, 0)

normal_style = doc.styles['Normal']
normal_style.font.name = 'Times New Roman'
normal_style.font.size = Pt(10)
normal_style.font.color.rgb = COLOR_BLACK

def clean_text(raw_text):
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    return ' '.join(lines)

def add_body_p(doc, text, size=10, bold=False, italic=False, space_after=2.5, space_before=0, line_spacing=1.02, indent=0.14):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = line_spacing
    if indent > 0:
        p.paragraph_format.first_line_indent = Inches(indent)
    
    run = p.add_run(clean_text(text))
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = COLOR_BLACK
    return p

def add_sec_heading(doc, roman_num_str, title_str):
    """IEEE Level 1 Heading: Roman numeral, Centered, Bold, 10pt."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    
    heading_text = f"{roman_num_str}.  {title_str.upper()}" if roman_num_str else title_str.upper()
    run = p.add_run(heading_text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(10)
    run.font.bold = True
    run.font.color.rgb = COLOR_BLACK
    return p

def add_subsec_heading(doc, letter_str, title_str):
    """IEEE Level 2 Heading: Capital letter, Left-aligned, Italic, 10pt."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.keep_with_next = True
    
    heading_text = f"{letter_str}.  {title_str}"
    run = p.add_run(heading_text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(10)
    run.font.italic = True
    run.font.color.rgb = COLOR_BLACK
    return p

def add_ieee_table_title(doc, table_num_str, title_str):
    """IEEE Table Title: TABLE I centered, followed by Title centered."""
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(6)
    p1.paragraph_format.space_after = Pt(1)
    p1.paragraph_format.keep_with_next = True
    r1 = p1.add_run(f"TABLE {table_num_str.upper()}")
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(8.5)
    r1.font.bold = True
    
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(3)
    p2.paragraph_format.keep_with_next = True
    r2 = p2.add_run(title_str.upper())
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(8)
    r2.font.bold = True

def add_ieee_figure(doc, img_path, fig_num_str, caption_str, width=Inches(3.3)):
    """IEEE Figure: Centered image with Fig. X caption below."""
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(1.5)
        p_img.paragraph_format.keep_with_next = True
        r_img = p_img.add_run()
        r_img.add_picture(img_path, width=width)
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(1)
        p_cap.paragraph_format.space_after = Pt(6)
        
        r_num = p_cap.add_run(f"Fig. {fig_num_str}.  ")
        r_num.font.name = 'Times New Roman'
        r_num.font.size = Pt(8.5)
        r_num.font.bold = True
        
        r_cap = p_cap.add_run(caption_str)
        r_cap.font.name = 'Times New Roman'
        r_cap.font.size = Pt(8.5)
    else:
        print(f"Warning: Image {img_path} not found!")

def set_ieee_table_styling(table):
    """Applies clean IEEE booktabs borders and prevents row splitting."""
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    num_rows = len(table.rows)
    for r_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(r'<w:cantSplit xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            top_val = "single" if r_idx == 0 else "none"
            top_sz = "8" if r_idx == 0 else "0"
            bottom_val = "single" if (r_idx == num_rows - 1 or r_idx == 0) else "none"
            bottom_sz = "8" if r_idx == num_rows - 1 else ("6" if r_idx == 0 else "0")
            bdr_xml = f"""
            <w:tcBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
                <w:top w:val="{top_val}" w:sz="{top_sz}" w:space="0" w:color="000000"/>
                <w:left w:val="none"/>
                <w:bottom w:val="{bottom_val}" w:sz="{bottom_sz}" w:space="0" w:color="000000"/>
                <w:right w:val="none"/>
            </w:tcBorders>
            """
            tcPr.append(parse_xml(bdr_xml))

# =============================================================
# SECTION 1: HEADER & TITLE BLOCK (Full Width, 1 Column)
# =============================================================
sec1 = doc.sections[0]
sec1.page_width = Inches(8.5)
sec1.page_height = Inches(11.0)
sec1.top_margin = Inches(0.75)
sec1.bottom_margin = Inches(0.85)
sec1.left_margin = Inches(0.75)
sec1.right_margin = Inches(0.75)

# Conference Header
p_conf = doc.add_paragraph()
p_conf.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_conf.paragraph_format.space_after = Pt(8)
r_conf = p_conf.add_run("Proceedings of the Academic Mini Project Technical Review Conference, Bengaluru, India, 2024–2025")
r_conf.font.name = 'Times New Roman'
r_conf.font.size = Pt(8.5)
r_conf.font.italic = True
r_conf.font.color.rgb = RGBColor(90, 90, 90)

# Paper Title
p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.space_before = Pt(2)
p_title.paragraph_format.space_after = Pt(8)
r_title = p_title.add_run("Huddle: An Intelligent Student Collaboration Platform for Skill-Based Team Formation and Project Coordination")
r_title.font.name = 'Times New Roman'
r_title.font.size = Pt(18)
r_title.font.bold = True
r_title.font.color.rgb = COLOR_BLACK

# Author Names Table (Side by Side in Author Block)
tbl_auth = doc.add_table(rows=1, cols=2)
tbl_auth.alignment = WD_TABLE_ALIGNMENT.CENTER
c1, c2 = tbl_auth.cell(0, 0), tbl_auth.cell(0, 1)
c1.width = Inches(3.5)
c2.width = Inches(3.5)

p_a1 = c1.paragraphs[0]
p_a1.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_a1.paragraph_format.space_after = Pt(1)
ra1_name = p_a1.add_run("Vinaykumar S. Mathpati\n")
ra1_name.font.name = 'Times New Roman'
ra1_name.font.size = Pt(10.5)
ra1_name.font.bold = True
ra1_aff = p_a1.add_run("Department of Computer Science and Engineering\nCity Engineering College\nBengaluru, India")
ra1_aff.font.name = 'Times New Roman'
ra1_aff.font.size = Pt(9)
ra1_aff.font.italic = True

p_a2 = c2.paragraphs[0]
p_a2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_a2.paragraph_format.space_after = Pt(1)
ra2_name = p_a2.add_run("Vijay L\n")
ra2_name.font.name = 'Times New Roman'
ra2_name.font.size = Pt(10.5)
ra2_name.font.bold = True
ra2_aff = p_a2.add_run("Department of Computer Science and Engineering\nCity Engineering College\nBengaluru, India")
ra2_aff.font.name = 'Times New Roman'
ra2_aff.font.size = Pt(9)
ra2_aff.font.italic = True

for row in tbl_auth.rows:
    for cell in row.cells:
        tcPr = cell._tc.get_or_add_tcPr()
        bdr = parse_xml(r'<w:tcBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                        r'<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/>'
                        r'</w:tcBorders>')
        tcPr.append(bdr)

p_sp = doc.add_paragraph()
p_sp.paragraph_format.space_before = Pt(0)
p_sp.paragraph_format.space_after = Pt(4)

# =============================================================
# SECTION 2: TWO-COLUMN BODY (Abstract, Sections I to VII, Refs)
# =============================================================
sec2 = doc.add_section()
sectPr2 = sec2._sectPr
sectPr2.append(parse_xml(r'<w:type xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="continuous"/>'))
sectPr2.append(parse_xml(r'<w:cols xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:num="2" w:space="360"/>'))

# ----------------- ABSTRACT -----------------
p_abs = doc.add_paragraph()
p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p_abs.paragraph_format.space_after = Pt(3.5)
p_abs.paragraph_format.line_spacing = 1.02

r_absh = p_abs.add_run("Abstract—")
r_absh.font.name = 'Times New Roman'
r_absh.font.size = Pt(9)
r_absh.font.bold = True
r_absh.font.italic = True

abstract_text = (
    "In higher engineering education, collaborative project-based learning is critical for developing practical software "
    "engineering competence. However, collegiate institutions face severe organizational frictions during student team formation. "
    "Scholars routinely rely on informal, unvetted communication channels—such as WhatsApp groups, Discord servers, and static "
    "notice boards—which suffer from identity spoofing, non-standardized competency representations, schedule misalignment, zero "
    "intellectual property protection for novel project concepts, and fragmented digital toolchains. This paper presents Huddle, a "
    "specialized web-based student collaboration platform engineered to overcome these barriers through an integrated, trust-verified, "
    "and privacy-preserving architectural framework. Huddle incorporates an educational-domain-gated authentication mechanism "
    "(@cityengineeringcollege.ac.in) with cryptographic email verification, a structured competency and availability taxonomy, and a "
    "two-tiered project pitch disclosure model that shields proprietary technical specifications until collaboration terms are approved. "
    "Central to the platform is a deterministic, explainable matchmaking engine that evaluates peer and project compatibility using a "
    "70:30 weighted linear combination: M = 0.70S + 0.30A, assessing skill complementarity (70%) and schedule overlap (30%), paired "
    "with an explicit hard cutoff pruning candidates with zero technical skill alignment. Formed teams operate in dedicated workspaces "
    "featuring persistent WebSocket STOMP messaging and an authenticated file-sharing subsystem integrated with the ClamAV antivirus "
    "daemon via TCP socket streaming, SHA-256 integrity validation, fail-closed quarantine policies, and per-user storage quotas. "
    "Synchronous Video Conferencing capabilities are currently under active development and are intentionally reserved as a future milestone. "
    "We present the system architecture, mathematical matching formulation, implementation across a Next.js 16 frontend and Spring "
    "Boot 3 backend, and a preliminary functional validation establishing operational feasibility across core collaboration workflows."
)
r_absb = p_abs.add_run(abstract_text)
r_absb.font.name = 'Times New Roman'
r_absb.font.size = Pt(9)
r_absb.font.bold = True

# ----------------- INDEX TERMS -----------------
p_idx = doc.add_paragraph()
p_idx.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p_idx.paragraph_format.space_after = Pt(6)
p_idx.paragraph_format.line_spacing = 1.02

r_idxh = p_idx.add_run("Index Terms—")
r_idxh.font.name = 'Times New Roman'
r_idxh.font.size = Pt(9)
r_idxh.font.bold = True
r_idxh.font.italic = True

r_idxb = p_idx.add_run("Student Collaboration, Team Formation, Skill Matching, Availability Matching, Web Application, Collaborative Systems, Project Coordination, Information Security.")
r_idxb.font.name = 'Times New Roman'
r_idxb.font.size = Pt(9)

# -------------------------------------------------------------
# I. INTRODUCTION
# -------------------------------------------------------------
add_sec_heading(doc, "I", "Introduction")

intro_p1 = (
    "In modern higher engineering education, practical software engineering competence is cultivated primarily through "
    "collaborative project-based curricula [4]. Capstone projects, mini-projects, and hackathons mirror industry settings, "
    "requiring students to assemble cross-functional teams spanning frontend engineering, backend services, database administration, "
    "and system architecture. Successfully delivering complex engineering systems demands not merely individual technical aptitude, "
    "but synergistic team collaboration and complementary skill sets."
)
add_body_p(doc, intro_p1)

intro_p2 = (
    "Despite its pedagogical importance, universities persistently encounter coordination breakdowns during team formation [6]. "
    "Students operate in departmental and semester silos without systematic visibility into peer competencies or working schedules. "
    "Consequently, students rely on ad-hoc, informal communication channels—such as WhatsApp group chats, Discord servers, and batch "
    "Telegram channels. These informal mediums suffer from five critical vulnerabilities: (1) Identity Spoofing: lack of institutional "
    "verification allows unauthorized third parties and commercial brokers to access student groups; (2) Unstandardized Competencies: "
    "informal bios lack standardized taxonomies, conflating basic syntax awareness with production proficiency; (3) Schedule Misalignment: "
    "uncoordinated working hours represent the primary driver of student team abandonment; (4) Intellectual Property Exposure: broadcasting "
    "novel concepts in large chat channels exposes innovations to unauthorized plagiarism; and (5) Disconnected Toolchains: social messaging "
    "lacks structured workspaces, tracking tools, and malware-scanned file exchange."
)
add_body_p(doc, intro_p2)

intro_p3 = (
    "To resolve this systemic challenge, we present HUDDLE, a campus-contained student collaboration platform. Restricting access "
    "to verified collegiate email domains (@cityengineeringcollege.ac.in), Huddle establishes a walled garden where engineering "
    "scholars discover complementary collaborators via an explainable matchmaking engine, negotiate team membership through formal "
    "collaboration lifecycles, and coordinate project execution within fortified workspaces."
)
add_body_p(doc, intro_p3)

intro_p4 = (
    "The primary technical contributions of this paper include:\n"
    "• An integrated architectural framework combining collegiate domain allowlisting with a two-tiered project pitch disclosure "
    "model that safeguards intellectual property while preserving public discoverability.\n"
    "• A deterministic, explainable 70:30 skill- and availability-based matchmaking methodology with an explicit technical cutoff rule "
    "eliminating false-positive candidate recommendations.\n"
    "• A full-stack engineering realization utilizing Next.js 16, Spring Boot 3, PostgreSQL 18, WebSocket STOMP messaging, and ClamAV "
    "daemon TCP socket stream scanning with fail-closed security guarantees.\n"
    "• A preliminary functional validation matrix verifying the operational correctness of all implemented modules without fabricated "
    "empirical performance claims."
)
add_body_p(doc, intro_p4)

# -------------------------------------------------------------
# II. RELATED WORK
# -------------------------------------------------------------
add_sec_heading(doc, "II", "Related Work")

rel_p1 = (
    "Research into automated collaboration and team formation spans educational psychology, social network optimization, and recommender "
    "systems. Dillenbourg [4] established that effective collaborative learning requires cognitive diversity and complementary skills. "
    "Roberts and McInnerney [6] demonstrated that student selection mechanisms, communication friction, and unequal workload distribution "
    "represent the primary determinants of collegiate team failure."
)
add_body_p(doc, rel_p1)

add_subsec_heading(doc, "A", "Algorithmic Team Formation in Social Networks")
rel_p2 = (
    "Lappas et al. [1] formalized team formation in social networks as an optimization problem: given a set of required skills and an "
    "underlying social graph, identify an expert subset that covers all skills while minimizing communication cost. Anagnostopoulos et al. [2] "
    "extended this formulation to online settings with personnel workload constraints, avoiding expert burnout. Wi et al. [3] proposed "
    "a fuzzy mathematical model incorporating tacit knowledge and collaboration history. While computationally rigorous, these approaches "
    "assume a pre-existing social graph and static skill sets, limiting their utility in collegiate environments where peer connections "
    "must form across disparate departments and semesters."
)
add_body_p(doc, rel_p2)

add_subsec_heading(doc, "B", "Educational Group Formation and Compatibility Systems")
rel_p3 = (
    "Within educational technologies, Ohland et al. [5] introduced CATME (Comprehensive Assessment of Team-Member Effectiveness), a web "
    "tool forming student groups based on instructor-configured surveys, schedules, and prerequisite grades. Graf and Bekele [7] explored "
    "ant colony optimization to form heterogeneous student teams based on cognitive styles. Adomavicius and Tuzhilin [8] and Burke [9] "
    "analyzed multi-criteria recommender systems, demonstrating that combining content-based filtering with contextual constraints (such "
    "as temporal availability) significantly enhances recommendation utility."
)
add_body_p(doc, rel_p3)

add_subsec_heading(doc, "C", "Comparative Synthesis")
rel_p4 = (
    "Existing collaboration environments exhibit distinct limitations when applied to engineering student projects. Learning Management "
    "Systems (LMS) such as Moodle provide course administration but lack student-driven project discovery or matching. Professional "
    "platforms such as LinkedIn host resumes but offer zero schedule matching, campus verification, or private workspaces. Instructor "
    "tools like CATME are instructor-controlled and lack real-time messaging or secure file exchange. Table I summarizes the comparison "
    "between existing collaboration paradigms and Huddle."
)
add_body_p(doc, rel_p4)

# Table I: Compact Comparison Table (Fits Column Width Perfectly)
add_ieee_table_title(doc, "I", "Comparison of Student Collaboration Paradigms")

tbl_comp = doc.add_table(rows=6, cols=5)
tbl_comp.alignment = WD_TABLE_ALIGNMENT.CENTER

headers = ["Paradigm", "Domain Trust", "Competency Model", "Matching Engine", "Idea Protection"]
for i, h in enumerate(headers):
    c = tbl_comp.cell(0, i)
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(1.5)
    r = p.add_run(h)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(7.5)
    r.font.bold = True

comp_data = [
    ("Informal (WhatsApp)", "None", "Unstructured", "None", "None"),
    ("LMS (Moodle)", "Institutional", "Course Roster", "None", "Course-Only"),
    ("Professional (LinkedIn)", "Public", "Unverified Bios", "Commercial", "None"),
    ("Team Tools (CATME)", "Institutional", "Survey Ratings", "Rule-Based", "N/A"),
    ("Huddle (Proposed)", "Two-Tier Domain", "Categorized Matrix", "70:30 Linear", "Two-Tier Gated"),
]

for row_idx, row_values in enumerate(comp_data):
    for col_idx, val in enumerate(row_values):
        c = tbl_comp.cell(row_idx + 1, col_idx)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(val)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(7.5)
        if "Two-Tier" in val or "70:30" in val or "Categorized" in val:
            r.font.bold = True

set_ieee_table_styling(tbl_comp)
doc.add_paragraph().paragraph_format.space_after = Pt(3)

# -------------------------------------------------------------
# III. PROPOSED SYSTEM
# -------------------------------------------------------------
add_sec_heading(doc, "III", "Proposed System Architecture")

prop_p1 = (
    "Huddle is designed according to the classical 3-Tier Enterprise Architecture model, decoupling responsibilities across a Next.js 16 "
    "presentation tier, a Spring Boot 3 application services tier, and a PostgreSQL 18 persistence tier, as shown in Fig. 1."
)
add_body_p(doc, prop_p1)

add_ieee_figure(doc, r"C:\Users\Vinay\Desktop\Huddle-Dev\Huddle Conference Paper\fig_architecture.png",
                "1", "Overall multi-tier system architecture of the Huddle student collaboration platform.", width=Inches(3.3))

add_subsec_heading(doc, "A", "Modular Subsystem Organization")
prop_p2 = (
    "The platform decomposes into eight functional subsystems:\n"
    "1) Institutional Authentication Gate: Enforces campus domain verification (@cityengineeringcollege.ac.in) via SHA-256 tokens.\n"
    "2) Profile & Competency Matrix: Indexes technical skills across categorized domains alongside weekly availability bands.\n"
    "3) Tiered Pitch Publication: Separates discoverable project briefs from confidential architectural specifications.\n"
    "4) Matchmaking Engine: Computes bidirectional compatibility scores between project requirements and student profiles.\n"
    "5) Collaboration Request State Machine: Governs join requests across PENDING, ACCEPTED, and REJECTED states, provisioning workspaces upon approval.\n"
    "6) Persistent Real-Time Messaging: Facilitates low-latency team messaging over WebSocket STOMP with database persistence.\n"
    "7) Secure File Sharing & Antivirus Inspection: Streams file uploads to ClamAV via TCP socket INSTREAM, enforcing 100MB user quotas.\n"
    "8) Video Conferencing Interface [Pending Milestone]: Reserved architectural boundary for future peer-to-peer WebRTC media streaming."
)
add_body_p(doc, prop_p2)

add_subsec_heading(doc, "B", "Operational Workflow")
prop_p3 = (
    "A student registers with their academic email and verifies their mailbox token. Once onboarded, the student declares their skills "
    "and weekly availability. Project owners post concepts, defining desired technical competencies and scheduling requirements. "
    "The matching engine evaluates compatibility, ranking open opportunities. Students submit join requests with custom pitch messages. "
    "Upon owner approval, the system transitions the request to ACCEPTED, provisions a shared workspace row, unlocks the complete technical "
    "specification, and activates WebSocket messaging and antivirus-scanned file sharing channels."
)
add_body_p(doc, prop_p3)

# -------------------------------------------------------------
# IV. SKILL AND AVAILABILITY-BASED MATCHING METHODOLOGY
# -------------------------------------------------------------
add_sec_heading(doc, "IV", "Skill- and Availability-Based Matching Methodology")

match_p1 = (
    "Huddle implements a deterministic, mathematically transparent matchmaking algorithm in MatchingService.java, avoiding opaque "
    "black-box heuristics to ensure full explainability."
)
add_body_p(doc, match_p1)

add_subsec_heading(doc, "A", "Mathematical Formulation")
match_p2 = (
    "Let P represent an open project post and C represent a prospective student candidate. Project P defines required technical skills "
    "S_P and required availability slots A_P. Candidate C defines possessed skills S_C and declared availability A_C. String tokens "
    "are normalized by lowercasing and trimming: η(X) = { lower(trim(x)) | x ∈ X }.\n\n"
    "1) Skill Compatibility Score S(C, P): Evaluates normalized set intersection cardinality against total project requirements:\n"
    "S(C, P) = |η(S_P) ∩ η(S_C)| / |η(S_P)|,  if |η(S_P)| > 0;  else 0.0   (1)\n\n"
    "2) Availability Compatibility Score A(C, P): Evaluates whether candidate C shares at least one synchronous working slot with P:\n"
    "A(C, P) = 1.0,  if |η(A_P) ∩ η(A_C)| > 0;  else 0.0   (2)\n\n"
    "3) Composite Compatibility Score M(C, P): Combines skill and schedule scores using fixed empirical weights:\n"
    "M(C, P) = (0.70 * S(C, P)) + (0.30 * A(C, P))   (3)"
)
add_body_p(doc, match_p2)

add_subsec_heading(doc, "B", "The Strict Technical Cutoff Rule")
match_p3 = (
    "Crucially, the matching engine enforces an explicit hard cutoff condition:\n"
    "If S(C, P) == 0.0, then M(C, P) = 0.0.   (4)\n\n"
    "In software engineering capstones, technical skill is an absolute prerequisite. A student who matches 100% of schedule slots but "
    "possesses 0% of required technical skills cannot contribute to specialized implementation. Without this cutoff, zero-skill candidates "
    "would receive a misleading 30% compatibility score (0.7*0 + 0.3*1.0 = 0.30), ranking ahead of skilled peers. Enforcing (4) strictly "
    "prunes zero-skill candidates from recommendation streams."
)
add_body_p(doc, match_p3)

add_subsec_heading(doc, "C", "Illustrative Scenario (Hypothetical Values)")
match_p4 = (
    "Consider a hypothetical project P_demo requiring skills S_P = {React, Spring Boot, PostgreSQL, Docker} (|S_P| = 4) and availability "
    "A_P = {weekend-mornings, weekday-evenings} (|A_P| = 2). Table II evaluates four hypothetical candidate profiles. These values "
    "represent an illustrative demonstration of algorithmic logic and do not represent empirical user trials."
)
add_body_p(doc, match_p4)

# Table II: Illustrative Matching Scenario Table
add_ieee_table_title(doc, "II", "Illustrative Matching Computation (Hypothetical Values)")

tbl_scen = doc.add_table(rows=5, cols=6)
tbl_scen.alignment = WD_TABLE_ALIGNMENT.CENTER

scen_headers = ["Cand.", "Matched Skills (S_C ∩ S_P)", "S", "A", "Score (M)", "Outcome"]
for i, h in enumerate(scen_headers):
    c = tbl_scen.cell(0, i)
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(1.5)
    r = p.add_run(h)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(7.5)
    r.font.bold = True

scen_data = [
    ("C_1", "React, Spring Boot, Postgres", "0.75", "1.0", "0.825 (82.5%)", "Rank #1"),
    ("C_2", "Spring Boot", "0.25", "1.0", "0.475 (47.5%)", "Rank #2"),
    ("C_3", "React, Docker", "0.50", "0.0", "0.350 (35.0%)", "Rank #3"),
    ("C_4", "None (Python, ML)", "0.00", "1.0", "0.000 (0.0%)", "Pruned (Cutoff)"),
]

for row_idx, row_values in enumerate(scen_data):
    for col_idx, val in enumerate(row_values):
        c = tbl_scen.cell(row_idx + 1, col_idx)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx in [0, 2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(val)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(7.5)
        if "Pruned" in val or "Rank #1" in val:
            r.font.bold = True

set_ieee_table_styling(tbl_scen)
doc.add_paragraph().paragraph_format.space_after = Pt(3)

match_p5 = (
    "In Table II, C_1 achieves Rank #1 (82.5%) through high skill overlap and schedule synchronization. Candidate C_4 has perfect "
    "schedule overlap but zero required skills; the cutoff zeroes the score, pruning C_4 from recommendation."
)
add_body_p(doc, match_p5)

# -------------------------------------------------------------
# V. SYSTEM ARCHITECTURE AND IMPLEMENTATION
# -------------------------------------------------------------
add_sec_heading(doc, "V", "System Architecture and Implementation")

impl_p1 = (
    "Huddle is implemented as a full-stack mono-repository engineered to production standards. This section details the key technical "
    "components verified directly within the codebase."
)
add_body_p(doc, impl_p1)

add_subsec_heading(doc, "A", "Frontend Presentation Tier")
impl_p2 = (
    "The client interface is built with Next.js 16.3.3 leveraging React 19 App Router and Turbopack. Written in TypeScript 5, the "
    "codebase enforces type safety across API contracts and component props. Styling utilizes Tailwind CSS 4 with custom responsive "
    "glassmorphism classes and Lucide React icons. Asynchronous client state and REST communications are encapsulated in custom React "
    "hooks (useAuth, useWebSocket, useFiles)."
)
add_body_p(doc, impl_p2)

add_subsec_heading(doc, "B", "Backend Architecture & Security Filter Chain")
impl_p3 = (
    "The application services tier is implemented in Spring Boot 3.3.x on Java 17 LTS [13]. SecurityConfig.java configures a stateless "
    "SecurityFilterChain. JwtAuthFilter intercepts Bearer tokens, validates HMAC-SHA256 signatures against app.jwt.secret, and ensures "
    "token issuance (iat) post-dates the user's password_changed_at record. Passwords are irreversibly salted and hashed via BCrypt (10 rounds)."
)
add_body_p(doc, impl_p3)

add_subsec_heading(doc, "C", "Relational Database Design & Schema Evolution")
impl_p4 = (
    "Relational persistence is orchestrated by Spring Data JPA and Hibernate 6 over PostgreSQL 18. Database evolution is managed "
    "through Flyway migrations across six structured versions (V1 baseline tables, V2 commitments/messaging, V3 file integration, "
    "V4 file safety audits, V5 chat file references, V6 archive tracking), encompassing 27 normalized tables with cascade constraints."
)
add_body_p(doc, impl_p4)

add_subsec_heading(doc, "D", "Two-Tier Institutional Authentication & Idea Protection")
impl_p5 = (
    "AuthService.java enforces a two-tier verification pipeline: (1) Mailbox Verification via SHA-256 tokens with a 24-hour expiration "
    "and 60-second resend cooldown; (2) Domain Allowlisting against @cityengineeringcollege.ac.in. Accounts matching the domain receive "
    "VERIFIED status; non-matching domains remain PENDING, restricting access to project discovery.\n\n"
    "Intellectual property is shielded in ProjectPostService.java: public queries return only brief_description. The full_description "
    "field is masked as null unless the requesting user is the post author or an accepted workspace member."
)
add_body_p(doc, impl_p5)

add_subsec_heading(doc, "E", "Persistent Real-Time Messaging Subsystem")
impl_p6 = (
    "Real-time communication is configured in WebSocketConfig.java using Spring WebSocket with STOMP message brokering [11]. "
    "WebSocketAuthInterceptor validates JWT tokens during CONNECT and verifies workspace membership before allowing subscriptions "
    "to /topic/collaborations.{id}. Messages sent to /app/chat.{id} are captured by ChatController, persisted to PostgreSQL chat_messages, "
    "and then broadcast to channel subscribers, guaranteeing persistence-first delivery."
)
add_body_p(doc, impl_p6)

add_subsec_heading(doc, "F", "Secure File Management & Antivirus Daemon Integration")
impl_p7 = (
    "The File Sharing subsystem incorporates multi-stage security validation [12]: uploads are checked for permitted MIME types, "
    "and a SHA-256 checksum is computed. ClamAVFileScanner establishes a TCP socket connection to the ClamAV daemon, implementing the "
    "INSTREAM protocol. Buffers flagged as FOUND trigger an immediate QUARANTINED status. Connection failures trigger fail-closed "
    "quarantine. FileService enforces a 100MB cumulative per-user quota, returning HTTP 413 when exceeded and dispatching alerts at 80% and 95%."
)
add_body_p(doc, impl_p7)

# -------------------------------------------------------------
# VI. PRELIMINARY EVALUATION AND DISCUSSION
# -------------------------------------------------------------
add_sec_heading(doc, "VI", "Preliminary Evaluation and Discussion")

eval_p1 = (
    "This evaluation presents verified functional validation results established through automated test suite execution and multi-tier "
    "staging verification. We explicitly do not report fabricated user counts, artificial survey ratings, or simulated benchmark numbers."
)
add_body_p(doc, eval_p1)

add_subsec_heading(doc, "A", "Functional Validation Matrix")
eval_p2 = (
    "The backend system maintains 269 automated JUnit 5 / Spring Boot test cases spanning unit, repository, and mocked MVC integration "
    "layers. All 269 tests pass with zero failures. Table III details functional validation results across eight core modules."
)
add_body_p(doc, eval_p2)

# Table III: Functional Validation Matrix Table
add_ieee_table_title(doc, "III", "Functional Validation Results of Implemented Modules")

tbl_val = doc.add_table(rows=9, cols=4)
tbl_val.alignment = WD_TABLE_ALIGNMENT.CENTER

val_headers = ["Feature Module", "Evaluation Scenario", "Observed Behavior", "Verification Status"]
for i, h in enumerate(val_headers):
    c = tbl_val.cell(0, i)
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(1.5)
    r = p.add_run(h)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(7.5)
    r.font.bold = True

val_data = [
    ("Two-Tier Auth", "Registration with non-campus vs campus domain", 
     "Campus domain verified via SHA-256 token; non-campus remains pending.", "OBSERVED"),
    ("Pitch Disclosure", "Unapproved peer querying project spec", 
     "Brief description returned; full spec masked as null by JPA service.", "OBSERVED"),
    ("Matchmaking Engine", "Candidate with 0% vs partial skill match", 
     "Candidate with 0% skill pruned (M=0.0); partial evaluated via 70:30.", "OBSERVED"),
    ("Collab State Machine", "Author accepts pending student join request", 
     "Status updates to ACCEPTED; workspace created and member registered.", "OBSERVED"),
    ("WebSocket Chat", "Publishing chat frame to active channel", 
     "Frame persisted in PostgreSQL before broadcast to STOMP channel.", "OBSERVED"),
    ("ClamAV Scanning", "Clean upload vs simulated EICAR signature", 
     "Clean files approved; infected/timed-out streams quarantined (fail-closed).", "OBSERVED"),
    ("Storage Quotas", "Upload attempting to exceed 100MB limit", 
     "Rejected with HTTP 413 Payload Too Large; warnings fired at 80/95%.", "OBSERVED"),
    ("Video Conferencing", "Initiating peer-to-peer WebRTC video call", 
     "Architecture reserved; signaling gateway and media server pending.", "NOT IMPLEMENTED (PENDING)"),
]

for row_idx, row_values in enumerate(val_data):
    for col_idx, val in enumerate(row_values):
        c = tbl_val.cell(row_idx + 1, col_idx)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx in [0, 3] else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(val)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(7.5)
        if val == "OBSERVED":
            r.font.bold = True
        elif "PENDING" in val:
            r.font.italic = True
            r.font.color.rgb = RGBColor(180, 83, 9)

set_ieee_table_styling(tbl_val)
doc.add_paragraph().paragraph_format.space_after = Pt(3)

add_subsec_heading(doc, "B", "Architectural Trade-Off Analysis")
eval_p3 = (
    "Three architectural trade-offs guided system development: (1) Deterministic vs. Semantic Matchmaking: String set intersection "
    "guarantees complete explainability and sub-millisecond execution, though it cannot inherently recognize semantic synonyms. "
    "(2) Fail-Closed Antivirus Policies: Prioritizing academic security, scanner connection failures default to quarantine, accepting "
    "occasional review delays to prevent malware propagation. (3) Local File Repository: Eliminates cloud storage dependencies, though "
    "requiring strict per-user quota governance (100MB ceiling) to safeguard server resources."
)
add_body_p(doc, eval_p3)

add_subsec_heading(doc, "C", "Threats to Validity & Limitations")
eval_p4 = (
    "Functional correctness has been verified across 269 backend tests and live multi-tier staging. However, the platform has not yet "
    "undergone longitudinal, multi-semester empirical user trials across large student cohorts. User satisfaction, team longevity, and "
    "project success rates remain to be evaluated in longitudinal deployments."
)
add_body_p(doc, eval_p4)

# -------------------------------------------------------------
# VII. CONCLUSION AND FUTURE WORK
# -------------------------------------------------------------
add_sec_heading(doc, "VII", "Conclusion and Future Work")

conc_p1 = (
    "This paper presented Huddle, an integrated student collaboration platform designed to resolve collegiate team formation frictions. "
    "By coupling educational domain verification with a two-tiered pitch disclosure model and an explainable 70:30 skill- and availability-based "
    "matchmaking methodology with strict cutoff pruning, Huddle provides an objective, transparent framework for student team formation. "
    "Integrated workspaces featuring persistent WebSocket messaging and ClamAV-scanned file sharing bridge formation with execution."
)
add_body_p(doc, conc_p1)

add_subsec_heading(doc, "A", "Notice on Video Conferencing Scope")
conc_p2 = (
    "Real-time peer-to-peer Video Conferencing is currently under active research and development. In accordance with academic reporting "
    "integrity, Video Conferencing is NOT documented as an operational capability of the current release. WebRTC signaling gateways, "
    "TURN/STUN relay infrastructure, and screen sharing represent ongoing development."
)
add_body_p(doc, conc_p2)

add_subsec_heading(doc, "B", "Future Research Directions")
conc_p3 = (
    "Future work will focus on: (1) Semantic Vector Embeddings: augmenting set intersection with dense Sentence-BERT embeddings for fuzzy "
    "skill matching; (2) Agile Kanban Boards: integrating sprint task boards natively into workspaces; (3) Version Control Synchronization: "
    "linking GitHub/GitLab commit streams into activity feeds; and (4) Inter-Institutional Academic Federation: extending domain verification "
    "across affiliated VTU engineering colleges."
)
add_body_p(doc, conc_p3)

# -------------------------------------------------------------
# ACKNOWLEDGMENT
# -------------------------------------------------------------
add_sec_heading(doc, "", "Acknowledgment")

ack_p = (
    "The authors express their sincere gratitude to Mrs. Gayathri N, Assistant Professor, Department of Computer Science and Engineering, "
    "City Engineering College, Bengaluru, for her continuous academic guidance, architectural critique, and scholarly mentorship. "
    "The authors also thank the Department of CSE and City Engineering College for providing the computing infrastructure supporting this work."
)
add_body_p(doc, ack_p)

# -------------------------------------------------------------
# REFERENCES
# -------------------------------------------------------------
add_sec_heading(doc, "", "References")

references_list = [
    "[1] T. Lappas, K. Liu, and E. Terzi, \"Finding a team of experts in social networks,\" in Proc. 15th ACM SIGKDD Int. Conf. Knowl. Discov. Data Min. (KDD '09), Paris, France, 2009, pp. 467–476. DOI: 10.1145/1557019.1557074.",
    "[2] A. Anagnostopoulos, L. Becchetti, C. Castillo, A. Gionis, and S. Leonardi, \"Online team formation in social networks,\" in Proc. 21st Int. Conf. World Wide Web (WWW '12), Lyon, France, 2012, pp. 839–848. DOI: 10.1145/2187836.2187950.",
    "[3] H. Wi, S. Oh, J. Mun, and M. Jung, \"A team formation model based on knowledge and collaboration,\" Expert Syst. Appl., vol. 36, no. 5, pp. 9121–9134, 2009. DOI: 10.1016/j.eswa.2008.12.031.",
    "[4] P. Dillenbourg, \"What do you mean by collaborative learning?,\" in Collaborative-learning: Cognitive and Computational Approaches, P. Dillenbourg, Ed., Oxford: Elsevier, 1999, pp. 1–19.",
    "[5] M. W. Ohland, M. L. Loughry, D. J. Woehr, C. J. Finelli, R. M. Felder, et al., \"The comprehensive assessment of team-member effectiveness: A new tool for evaluating web-based teamwork,\" Decis. Sci. J. Innov. Educ., vol. 10, no. 4, pp. 609–646, 2012.",
    "[6] T. S. Roberts and J. M. McInnerney, \"Seven problems of online group learning,\" Int. J. Educ. Telecommun., vol. 13, no. 3, pp. 257–268, 2007.",
    "[7] S. Graf and R. Bekele, \"Forming heterogeneous groups for intelligent collaborative learning systems with ant colony technology,\" in Intelligent Tutoring Systems, M. Ikeda, K. D. Ashley, and T.-W. Chan, Eds., Berlin: Springer, 2006, pp. 217–226.",
    "[8] G. Adomavicius and A. Tuzhilin, \"Toward the next generation of recommender systems: A survey of the state-of-the-art and possible extensions,\" IEEE Trans. Knowl. Data Eng., vol. 17, no. 6, pp. 734–749, Jun. 2005. DOI: 10.1109/TKDE.2005.99.",
    "[9] R. Burke, \"Hybrid web recommender systems,\" in The Adaptive Web, P. Brusilovsky, A. Kobsa, and W. Nejdl, Eds., Berlin: Springer, 2007, pp. 377–408.",
    "[10] M. Jones, J. Bradley, and N. Sakimura, \"JSON Web Token (JWT),\" RFC 7519, Internet Engineering Task Force (IETF), May 2015. DOI: 10.17487/RFC7519.",
    "[11] I. Fette and A. Melnikov, \"The WebSocket Protocol,\" RFC 6455, Internet Engineering Task Force (IETF), Dec. 2011. DOI: 10.17487/RFC6455.",
    "[12] T. Kojm, \"ClamAV: A open source antivirus engine,\" in Proc. 1st Linux Conf., Melbourne, Australia, 2004.",
    "[13] C. Walls, Spring in Action, 6th ed., Shelter Island, NY, USA: Manning Publications, 2022.",
    "[14] R. C. Martin, Clean Architecture: A Craftsman's Guide to Software Structure and Design, Boston, MA, USA: Prentice Hall, 2017.",
    "[15] E. Rescorla, \"The Transport Layer Security (TLS) Protocol Version 1.3,\" RFC 8446, Internet Engineering Task Force (IETF), Aug. 2018. DOI: 10.17487/RFC8446.",
]

for ref_str in references_list:
    p_ref = doc.add_paragraph()
    p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_ref.paragraph_format.left_indent = Inches(0.22)
    p_ref.paragraph_format.first_line_indent = Inches(-0.22)
    p_ref.paragraph_format.space_before = Pt(0)
    p_ref.paragraph_format.space_after = Pt(2.0)
    p_ref.paragraph_format.line_spacing = 1.0
    
    r_ref = p_ref.add_run(ref_str)
    r_ref.font.name = 'Times New Roman'
    r_ref.font.size = Pt(8.5)
    r_ref.font.color.rgb = COLOR_BLACK

# =============================================================
# SAVE OUTPUT DOCX
# =============================================================
out_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Huddle Conference Paper"
os.makedirs(out_dir, exist_ok=True)
out_docx = os.path.join(out_dir, "Huddle_IEEE_Conference_Paper_Draft.docx")
doc.save(out_docx)
print(f"IEEE Conference Paper DOCX successfully saved at: {out_docx}")
