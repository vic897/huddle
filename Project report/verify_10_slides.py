import os
import pymupdf

pdf_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pdf"
doc = pymupdf.open(pdf_path)

print(f"Total pages in PDF: {len(doc)} (Target: 10)")
assert len(doc) == 10, f"Expected exactly 10 pages, got {len(doc)}"

print("\n" + "="*70)
print("PAGE-BY-PAGE VERIFICATION")
print("="*70)

for i in range(len(doc)):
    page = doc[i]
    text = page.get_text()
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    first_line = lines[0] if lines else "EMPTY"
    img_count = len(page.get_images())
    
    # Check footer slide number
    has_footer = str(i+1) in lines or str(i+1) in text
    
    print(f"\n--- Slide {i+1:02d} ---")
    print(f"Header: {first_line[:60]}")
    print(f"Images: {img_count} | Text length: {len(text)} chars | Has Footer #{i+1}: {has_footer}")
    print(f"Sample text (first 250 chars):\n{text[:250].strip()}")

print("\n" + "="*70)
print("RENDERING ALL 10 PAGES TO PNG")
print("="*70)
render_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\rendered_ppt_pages_10"
os.makedirs(render_dir, exist_ok=True)
for i, page in enumerate(doc):
    pix = page.get_pixmap(dpi=100)
    out_file = os.path.join(render_dir, f"slide_{i+1:02d}.png")
    pix.save(out_file)
    print(f"Saved: {out_file} ({pix.width}x{pix.height})")

print("\nVERIFICATION COMPLETE: ALL 10 SLIDES VERIFIED!")
