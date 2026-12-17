import os
import pymupdf

pdf_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pdf"
render_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\rendered_ppt_pages"
os.makedirs(render_dir, exist_ok=True)

doc = pymupdf.open(pdf_path)
print(f"Rendering {len(doc)} pages...")

for i, page in enumerate(doc):
    pix = page.get_pixmap(dpi=100)
    out_file = os.path.join(render_dir, f"page_{i+1:02d}.png")
    pix.save(out_file)
    print(f"Saved {out_file} ({pix.width}x{pix.height})")

print("Rendering complete!")
