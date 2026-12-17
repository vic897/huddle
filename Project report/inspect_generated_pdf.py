import pymupdf
import os

pdf_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Report.pdf"
doc = pymupdf.open(pdf_path)

print(f"Total Pages in HUDDLE_Mini_Project_Report.pdf: {len(doc)}")

for i in range(len(doc)):
    page = doc[i]
    text = page.get_text().strip()
    first_line = text.splitlines()[0] if text else "[BLANK PAGE]"
    last_line = text.splitlines()[-1] if text else "[BLANK PAGE]"
    img_count = len(page.get_images())
    drawings = len(page.get_drawings())
    print(f"Page {i+1:02d}: text_len={len(text):4d} | imgs={img_count} | draws={drawings:2d} | Start: {repr(first_line[:40])} | End: {repr(last_line[:30])}")
