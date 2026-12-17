import pymupdf

pdf_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Report.pdf"
doc = pymupdf.open(pdf_path)

print("Page number mapping:")
for i in range(len(doc)):
    page = doc[i]
    text = page.get_text()
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    footer_lines = [l for l in lines if "Dept of CSE" in l or l.isdigit() or l in ["I", "II", "III", "IV", "V", "VI", "VII"]]
    chapter_lines = [l for l in lines if "Chapter" in l or "BIBLIOGRAPHY" in l or "TABLE OF CONTENTS" in l or "LIST OF FIGURES" in l or "ABSTRACT" in l or "DECLARATION" in l or "ACKNOWLEDGEMENT" in l]
    print(f"Physical P{i+1:02d}: Footers={footer_lines} | Chap={chapter_lines[:1]}")
