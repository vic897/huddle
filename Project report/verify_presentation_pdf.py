import os
import pymupdf

pdf_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pdf"
doc = pymupdf.open(pdf_path)

print(f"Total pages in PDF: {len(doc)}")

for i in range(len(doc)):
    page = doc[i]
    text = page.get_text()
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    first_few = " | ".join(lines[:3]) if lines else "EMPTY"
    img_count = len(page.get_images())
    print(f"Page {i+1:2d}: {first_few[:80]} (Images: {img_count}, Text chars: {len(text)})")
