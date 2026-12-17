import docx
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

docx_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Project_Report_2026_2027_Final.docx"
doc = docx.Document(docx_path)
BLACK = RGBColor(0, 0, 0)

chapters = {
    "INTRODUCTION": "Chapter 1",
    "PROBLEM STATEMENT": "Chapter 2",
    "METHODOLOGY": "Chapter 3",
    "SYSTEM ANALYSIS AND DESIGN": "Chapter 4",
    "IMPLEMENTATION": "Chapter 5",
    "RESULTS AND DISCUSSION": "Chapter 6",
    "CONCLUSION AND FUTURE SCOPE": "Chapter 7",
}

found = []
for i, p in enumerate(doc.paragraphs):
    txt = p.text.strip()
    if txt in chapters:
        # Check if previous paragraph already has "Chapter "
        prev_txt = doc.paragraphs[i-1].text.strip() if i > 0 else ""
        if not prev_txt.startswith("Chapter "):
            ch_p = p.insert_paragraph_before()
            ch_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            ch_p.paragraph_format.space_before = Pt(6)
            ch_p.paragraph_format.space_after = Pt(2)
            ch_p.paragraph_format.keep_with_next = True
            r = ch_p.add_run(chapters[txt])
            r.font.name = "Times New Roman"
            r.font.size = Pt(13)
            r.font.bold = False
            r.font.color.rgb = BLACK
            found.append((chapters[txt], txt))

print("Added chapter headings:", found)
doc.save(docx_path)
print("Saved HUDDLE_Project_Report_2026_2027_Final.docx")
