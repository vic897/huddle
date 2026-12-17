import pymupdf
import os

pdf_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Report.pdf"
out_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\rendered_pdf_pages"
os.makedirs(out_dir, exist_ok=True)

doc = pymupdf.open(pdf_path)
print(f"Total pages in PDF: {len(doc)}")

# Render key inspection pages: Title(1), Blank cert(2), Decl(3), TOC(6), Arch(21), Class(26), FileSharing(43)
inspect_pages = [0, 1, 2, 4, 5, 7, 8, 20, 21, 27, 31, 34, 42, 44, 46]

for pno in inspect_pages:
    if pno < len(doc):
        page = doc[pno]
        pix = page.get_pixmap(dpi=150)
        out_name = f"page_{pno+1:02d}.png"
        out_path = os.path.join(out_dir, out_name)
        pix.save(out_path)
        print(f"Rendered Page {pno+1:02d} to {out_name} (size: {pix.width}x{pix.height}, {os.path.getsize(out_path)} bytes)")

print("PDF inspection rendering complete!")
