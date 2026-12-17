import os
import pymupdf

doc = pymupdf.open(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pdf")
print("=== CHECKING ALL PAGES IN PDF ===")
for i, page in enumerate(doc):
    lines = [l.strip() for l in page.get_text().split("\n") if l.strip()]
    title = lines[0] if lines else "NO TEXT"
    print(f"Slide {i+1:02d}: lines={len(lines):2d}, title='{title[:50]}'")
