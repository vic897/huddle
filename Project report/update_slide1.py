from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

prs = Presentation(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")
s1 = prs.slides[0]

# Update shape 4 (object 24)
s4 = s1.shapes[4]
s4.left = Inches(1.5)
s4.top = Inches(4.2)
s4.width = Inches(17.0)
s4.height = Inches(2.2)

tf4 = s4.text_frame
tf4.clear()
p1 = tf4.paragraphs[0]
p1.alignment = PP_ALIGN.CENTER
r1 = p1.add_run()
r1.text = "ON"
r1.font.name = "Times New Roman"
r1.font.size = Pt(28)
r1.font.bold = True
r1.font.color.rgb = RGBColor(0, 112, 192)

p2 = tf4.add_paragraph()
p2.alignment = PP_ALIGN.CENTER
p2.space_before = Pt(8)
r2 = p2.add_run()
r2.text = "HUDDLE: A STUDENT COLLABORATION PLATFORM"
r2.font.name = "Times New Roman"
r2.font.size = Pt(38)
r2.font.bold = True
r2.font.color.rgb = RGBColor(0, 112, 192)

# Update shape 7 (object 29) - Team members
s7 = s1.shapes[7]
s7.width = Inches(6.0)
tf7 = s7.text_frame
tf7.clear()
p = tf7.paragraphs[0]
r = p.add_run()
r.text = "TEAM MEMBERS:"
r.font.name = "Calibri"
r.font.size = Pt(24)
r.font.bold = True
r.font.color.rgb = RGBColor(31, 73, 125)

members = [
    "1. Vinaykumar S Mathpati — 1CE24CS183",
    "2. Vijay L — 1CE24CS180"
]
for m in members:
    p = tf7.add_paragraph()
    p.space_before = Pt(6)
    r = p.add_run()
    r.text = m
    r.font.name = "Calibri"
    r.font.size = Pt(22)
    r.font.bold = True
    r.font.color.rgb = RGBColor(31, 73, 125)

# Update shape 9 (object 31) - Guide
s9 = s1.shapes[9]
s9.left = Inches(12.0)
s9.width = Inches(7.5)
tf9 = s9.text_frame
tf9.clear()
p = tf9.paragraphs[0]
r = p.add_run()
r.text = "UNDER THE GUIDANCE OF :"
r.font.name = "Calibri"
r.font.size = Pt(24)
r.font.bold = True
r.font.color.rgb = RGBColor(31, 73, 125)

guide_lines = [
    "Mrs. Gayathri N",
    "Assistant Professor, Dept. of CSE"
]
for gl in guide_lines:
    p = tf9.add_paragraph()
    p.space_before = Pt(6)
    r = p.add_run()
    r.text = gl
    r.font.name = "Calibri"
    r.font.size = Pt(22)
    r.font.bold = True
    r.font.color.rgb = RGBColor(31, 73, 125)

prs.save(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")
print("Slide 1 updated successfully!")
