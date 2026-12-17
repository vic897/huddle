import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
# import win32com.client
import os

doc = docx.Document()

# Configure first section (Cover page & Blank certificate page)
sec1 = doc.sections[0]
sec1.page_width = Inches(8.27)
sec1.page_height = Inches(11.69)
sec1.top_margin = Inches(1.0)
sec1.bottom_margin = Inches(1.0)
sec1.left_margin = Inches(1.25)
sec1.right_margin = Inches(1.0)

# Add page borders to sec1
pgBrd_xml = """
<w:pgBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:offsetFrom="page">
    <w:top w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
    <w:left w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
    <w:bottom w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
    <w:right w:val="double" w:sz="12" w:space="24" w:color="C00000"/>
</w:pgBorders>
"""
sec1._sectPr.append(parse_xml(pgBrd_xml))

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("VISVESVARAYA TECHNOLOGICAL UNIVERSITY\nJnana Sangama, Belgaum-590014")
run.font.name = "Times New Roman"
run.font.size = Pt(14)
run.font.bold = True

doc.add_page_break()

# Page 2: Blank certificate page!
p_blank = doc.add_paragraph()
run_blank = p_blank.add_run("") # Completely blank page!

# Section 2: Body / Content
sec2 = doc.add_section()
sec2.page_width = Inches(8.27)
sec2.page_height = Inches(11.69)
sec2.top_margin = Inches(1.0)
sec2.bottom_margin = Inches(1.0)
sec2.left_margin = Inches(1.25)
sec2.right_margin = Inches(1.0)
sec2._sectPr.append(parse_xml(pgBrd_xml))

# Header in sec2
header = sec2.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
hrun = hp.add_run("HUDDLE: A STUDENT COLLABORATION PLATFORM")
hrun.font.name = "Times New Roman"
hrun.font.size = Pt(10)
hrun.font.bold = True
hrun.font.color.rgb = RGBColor(192, 0, 0)

# Add bottom border to header paragraph
header_border_xml = """
<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
    <w:bottom w:val="double" w:sz="12" w:space="4" w:color="C00000"/>
</w:pBdr>
"""
hp._p.get_or_add_pPr().append(parse_xml(header_border_xml))

# Footer in sec2
footer = sec2.footer
fp = footer.paragraphs[0]
frun1 = fp.add_run("Dept of CSE , CEC\t\t")
frun1.font.name = "Times New Roman"
frun1.font.size = Pt(10)
frun1.font.bold = True
frun1.font.color.rgb = RGBColor(192, 0, 0)

# Page number field in footer
fld_xml = """
<w:fldSimple xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:instr="PAGE"/>
"""
fp._p.append(parse_xml(fld_xml))

# Add top border to footer paragraph
footer_border_xml = """
<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
    <w:top w:val="double" w:sz="12" w:space="4" w:color="C00000"/>
</w:pBdr>
"""
fp._p.get_or_add_pPr().append(parse_xml(footer_border_xml))

p2 = doc.add_paragraph()
r2 = p2.add_run("Chapter 1\nINTRODUCTION")
r2.font.name = "Times New Roman"
r2.font.size = Pt(16)
r2.font.bold = True

test_docx = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\test_output.docx"
test_pdf = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\test_output.pdf"
doc.save(test_docx)
print("Saved test_docx")

# Convert to PDF via Word COM
print("Done generating test docx.")
