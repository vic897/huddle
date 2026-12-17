import fitz
import os

pdf_path = r'C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Huddle_Main_Report_Final.pdf'
doc = fitz.open(pdf_path)

print(f"Total pages: {len(doc)}")
print(f"Page 2 blank: {len(doc[1].get_text().strip()) == 0}")

# 1. Search for any remaining video conferencing / placeholder / old principal references
forbidden = ['video', 'conferencing', 'webrtc', 'placeholder', 'scope note', 'scope restriction', 'thipeswamy']
for term in forbidden:
    hits = []
    for i, page in enumerate(doc):
        if term in page.get_text().lower():
            hits.append(i + 1)
    print(f"Term '{term}': found on pages {hits}")

# 2. Verify Principal name
srikanth_pages = [i + 1 for i, p in enumerate(doc) if 'Dr. P C Srikanth' in p.get_text()]
print(f"Principal 'Dr. P C Srikanth' found on pages: {srikanth_pages}")

# 3. Verify red text spans ONLY on Page 1
red_by_page = {}
for p_idx, page in enumerate(doc):
    d = page.get_text("dict")
    for b in d.get("blocks", []):
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                c = s.get("color", 0)
                r, g, b_col = (c >> 16) & 255, (c >> 8) & 255, c & 255
                if r > 100 and g < 60 and b_col < 60 and s.get("text", "").strip():
                    red_by_page.setdefault(p_idx + 1, []).append(s["text"])

print(f"Pages with red text: {list(red_by_page.keys())}")
for p, texts in red_by_page.items():
    print(f"  Page {p}: {texts}")

# 4. Verify TOC & LOF page numbers against actual pages
toc_queries = [
    ("1. INTRODUCTION", "Chapter 1"),
    ("2. PROBLEM STATEMENT", "Chapter 2"),
    ("3. METHODOLOGY", "Chapter 3"),
    ("4. SYSTEM ANALYSIS AND DESIGN", "Chapter 4"),
    ("5. IMPLEMENTATION", "Chapter 5"),
    ("    Deployment & Infrastructure", "Deployment & Infrastructure"),
    ("6. RESULTS AND DISCUSSION", "Chapter 6"),
    ("    Technical Verification & Test Results", "Technical Verification & Test Results"),
    ("7. CONCLUSION AND FUTURE SCOPE", "Chapter 7"),
    ("BIBLIOGRAPHY", "BIBLIOGRAPHY"),
]
print("\n=== KEY SECTION PAGE CHECK ===")
for label, q in toc_queries:
    found = None
    for p_idx in range(8, len(doc)):
        if q in doc[p_idx].get_text():
            found = (p_idx + 1, p_idx + 1 - 8)
            break
    print(f"  {label:40s} -> Phys P{found[0]:02d} (Report Page {found[1]})" if found else f"  {label:40s} -> NOT FOUND")

# Render Page 1 and Page 34 for visual check
out_dir = r'C:\Users\Vinay\Desktop\Huddle-Dev\Project report\rendered_final_pages'
os.makedirs(out_dir, exist_ok=True)
for p in [1, 34, 35]:
    doc[p-1].get_pixmap(dpi=150).save(os.path.join(out_dir, f'final_page_{p:02d}.png'))
print("Rendered final_page_01.png, final_page_34.png, final_page_35.png")
