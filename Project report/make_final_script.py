with open(r'C:\Users\Vinay\Desktop\Huddle-Dev\Project report\build_revised_huddle_report.py', encoding='utf-8') as f:
    src = f.read()

# 1. Add RED_COLOR and PAGE_BORDER_RED_XML for Section 1 (Original Cover Page only)
src = src.replace(
    'BLACK_COLOR = RGBColor(0, 0, 0)\nTEXT_DARK = RGBColor(20, 20, 20)',
    'BLACK_COLOR = RGBColor(0, 0, 0)\nRED_COLOR = RGBColor(192, 0, 0)\nTEXT_DARK = RGBColor(20, 20, 20)'
)

page_border_red = '''PAGE_BORDER_RED_XML = """
<w:pgBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:offsetFrom="page">
    <w:top w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
    <w:left w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
    <w:bottom w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
    <w:right w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
</w:pgBorders>
"""
'''
src = src.replace('PAGE_BORDER_XML = """', page_border_red + '\nPAGE_BORDER_XML = """')

# 2. Restore original Section 1 (Cover Page) exact layout & styling from original build_huddle_report.py
old_sec1_start = '# =============================================================\n# SECTION 1: TITLE PAGE (Physical Page 1)'
old_sec2_start = '# =============================================================\n# SECTION 2: CERTIFICATE PAGE'
i1 = src.index(old_sec1_start)
i2 = src.index(old_sec2_start)

restored_sec1 = '''# =============================================================
# SECTION 1: TITLE PAGE (Physical Page 1 - Restored Original Design)
# =============================================================
sec1 = doc.sections[0]
sec1.page_width = Inches(8.27)
sec1.page_height = Inches(11.69)
sec1.top_margin = Inches(0.8)
sec1.bottom_margin = Inches(0.8)
sec1.left_margin = Inches(1.2)
sec1.right_margin = Inches(1.0)
sec1._sectPr.append(parse_xml(PAGE_BORDER_RED_XML))

p_vtu1 = doc.add_paragraph()
p_vtu1.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_vtu1.paragraph_format.space_after = Pt(1)
r_vtu1 = p_vtu1.add_run("VISVESVARAYA TECHNOLOGICAL UNIVERSITY")
r_vtu1.font.name = "Times New Roman"
r_vtu1.font.size = Pt(13)
r_vtu1.font.bold = True
r_vtu1.font.color.rgb = BLACK_COLOR

p_vtu2 = doc.add_paragraph()
p_vtu2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_vtu2.paragraph_format.space_after = Pt(8)
r_vtu2 = p_vtu2.add_run("Jnana Sangama, Belgaum - 590014")
r_vtu2.font.name = "Times New Roman"
r_vtu2.font.size = Pt(11)
r_vtu2.font.bold = True
r_vtu2.font.color.rgb = BLACK_COLOR

vtu_logo = r"C:\\Users\\Vinay\\Desktop\\Huddle-Dev\\Project report\\extracted_logos\\cover_image_1.jpeg"
if os.path.exists(vtu_logo):
    p_vlogo = doc.add_paragraph()
    p_vlogo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_vlogo.paragraph_format.space_after = Pt(6)
    p_vlogo.add_run().add_picture(vtu_logo, width=Inches(1.2))

p_sub = doc.add_paragraph()
p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_sub.paragraph_format.space_after = Pt(4)
p_sub.paragraph_format.space_before = Pt(2)
r_sub = p_sub.add_run("A Mini Project Report On")
r_sub.font.name = "Times New Roman"
r_sub.font.size = Pt(11)
r_sub.font.italic = True

p_tit = doc.add_paragraph()
p_tit.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_tit.paragraph_format.space_after = Pt(6)
p_tit.paragraph_format.space_before = Pt(2)
r_tit = p_tit.add_run("HUDDLE: A STUDENT COLLABORATION PLATFORM")
r_tit.font.name = "Times New Roman"
r_tit.font.size = Pt(15)
r_tit.font.bold = True
r_tit.font.color.rgb = RED_COLOR

p_req = doc.add_paragraph()
p_req.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_req.paragraph_format.space_after = Pt(2)
r_req = p_req.add_run("Submitted in partial fulfillment of the requirements for the V Semester of the degree of")
r_req.font.name = "Times New Roman"
r_req.font.size = Pt(10)
r_req.font.italic = True

p_deg = doc.add_paragraph()
p_deg.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_deg.paragraph_format.space_after = Pt(10)
p_deg.paragraph_format.space_before = Pt(2)
r_deg = p_deg.add_run("Bachelor of Engineering\\nin\\nComputer Science and Engineering")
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
r_sub_h = cp_sub.add_run("Submitted by:\\n")
r_sub_h.font.bold = True
r_sub_h.font.size = Pt(10.5)
r_names = cp_sub.add_run("1. Vinaykumar S Mathpati\\n    (USN: 1CE24CS183)\\n2. Vijay L\\n    (USN: 1CE24CS180)")
r_names.font.size = Pt(10)
r_names.font.bold = True

cp_gui = c_right.paragraphs[0]
cp_gui.alignment = WD_ALIGN_PARAGRAPH.RIGHT
cp_gui.paragraph_format.space_after = Pt(2)
r_gui = cp_gui.add_run("Under the Guidance of:\\n")
r_gui.font.bold = True
r_gui.font.size = Pt(10.5)
r_gname = cp_gui.add_run("Mrs. Gayathri N\\nAssistant Professor\\nDept. of CSE, CEC")
r_gname.font.size = Pt(10)
r_gname.font.bold = True

doc.add_paragraph().paragraph_format.space_after = Pt(8)

cec_logo = r"C:\\Users\\Vinay\\Desktop\\Huddle-Dev\\Project report\\extracted_logos\\cover_image_2.jpeg"
if os.path.exists(cec_logo):
    p_clogo = doc.add_paragraph()
    p_clogo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_clogo.paragraph_format.space_after = Pt(6)
    p_clogo.add_run().add_picture(cec_logo, width=Inches(1.8))

p_dept = doc.add_paragraph()
p_dept.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_dept.paragraph_format.space_after = Pt(2)
r_dept = p_dept.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING")
r_dept.font.name = "Times New Roman"
r_dept.font.size = Pt(11.5)
r_dept.font.bold = True
r_dept.font.color.rgb = RED_COLOR

p_col = doc.add_paragraph()
p_col.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_col.paragraph_format.space_after = Pt(2)
r_col = p_col.add_run("CITY ENGINEERING COLLEGE")
r_col.font.name = "Times New Roman"
r_col.font.size = Pt(13)
r_col.font.bold = True

p_add = doc.add_paragraph()
p_add.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_add.paragraph_format.space_after = Pt(4)
r_add = p_add.add_run("Doddakallasandra, Kanakapura Road, Bengaluru - 560061")
r_add.font.name = "Times New Roman"
r_add.font.size = Pt(10)

p_ay = doc.add_paragraph()
p_ay.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_ay.paragraph_format.space_after = Pt(0)
p_ay.paragraph_format.space_before = Pt(2)
r_ay = p_ay.add_run("ACADEMIC YEAR 2024-2025")
r_ay.font.name = "Times New Roman"
r_ay.font.size = Pt(11)
r_ay.font.bold = True

'''

src = src[:i1] + restored_sec1 + src[i2:]

# 3. Point diagrams to diagrams_clean
src = src.replace(r'Project report\diagrams\Fig_', r'Project report\diagrams_clean\Fig_')

# 4. Remove all Video Conferencing references & placeholders
replacements = [
    ('''add_callout_box(doc, "[ SCOPE NOTE — VIDEO CONFERENCING MODULE ]",
                "Notice on Video Conferencing Scope: Real-time peer-to-peer Video Conferencing is currently under active development and is intentionally reserved as a future milestone. Appropriate structural placeholders have been reserved throughout this report for subsequent integration.",
                border_color="000000", bg_color="F3F4F6")''', ''),
    ('    ("        Video Conferencing Integration [PLACEHOLDER]", "19", False),\n', ''),
    ('    ("Fig 6.13", "Video Conferencing Module [PLACEHOLDER FIGURE]", "26"),\n', ''),
    ('''add_callout_box(doc, "[ SCOPE RESTRICTION — VIDEO CONFERENCING MODULE ]",
                "Notice on Video Conferencing Scope: Real-time peer-to-peer Video Conferencing is currently under active development and is intentionally reserved as a future milestone. In accordance with strict academic guidelines, Video Conferencing is NOT documented as an operational feature of the current release. Appropriate structural placeholders have been reserved throughout this report for subsequent integration.",
                border_color="000000", bg_color="F3F4F6")''', ''),
    (' "A dashed future use case is reserved for Video Conferencing."', ''),
    ('A dashed future use case is reserved for Video Conferencing.', ''),
    ('A reserved placeholder "\n    "indicates the future WebRTC Gateway component.', ''),
    ('''add_subsec_heading(doc, "Video Conferencing Integration [PLACEHOLDER]")
add_callout_box(doc, "[ PLACEHOLDER — VIDEO CONFERENCING MODULE: TO BE UPDATED AFTER IMPLEMENTATION ]",
                "Implementation Details Reserved: Peer-to-peer WebRTC signaling, media gateway configurations, TURN/STUN server integration, and in-call collaborative screen sharing are currently under active research. This subsection will be updated with verified implementation classes and architectural flows upon formal milestone deployment.",
                border_color="000000", bg_color="F3F4F6")''', ''),
    ('''p_f613 = (
    "Figure 6.13 displays the dedicated placeholder graphic reserved for the future Video Conferencing module. In accordance with scope "
    "restrictions, live video calls and WebRTC screen sharing will be documented in this section after completion of development."
)
add_body_p(doc, p_f613, size=10, space_after=2)
add_figure_with_caption(doc, r"C:\\Users\\Vinay\\Desktop\\Huddle-Dev\\Project report\\screenshots\\Fig_7_13_Video_Conferencing_Placeholder.png",
                        "Figure 6.13: Video Conferencing Module [PLACEHOLDER FIGURE]", width=Inches(5.2), space_before=2, space_after=6)''', ''),
    ('''add_bullet_p(doc, "Video Conferencing & Interactive Audio/Video Huddles:",
             "The most immediate enhancement is the completion of the Video Conferencing module currently under active development. "
             "This module will incorporate peer-to-peer WebRTC mesh streaming for low-latency team calls, interactive screen sharing for live "
             "code reviews, and in-call whiteboard sketching, allowing students to conduct synchronous meetings directly within Huddle.", bullet="•", size=10)''', ''),
]

for idx, (old, new) in enumerate(replacements):
    if old not in src:
        print(f'WARNING: target {idx} not found ->', repr(old[:60]))
    src = src.replace(old, new)

# 5. Output to Huddle_Main_Report_Final.docx
src = src.replace(
    r'out_docx = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Report_Revised.docx"',
    r'out_docx = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Huddle_Main_Report_Final.docx"'
)

with open(r'C:\Users\Vinay\Desktop\Huddle-Dev\Project report\build_final_huddle_report.py', 'w', encoding='utf-8') as f:
    f.write(src)
print('Wrote build_final_huddle_report.py successfully.')
