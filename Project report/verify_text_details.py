import pymupdf

pdf_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pdf"
doc = pymupdf.open(pdf_path)

print("=== PROBLEM STATEMENT (PAGE 6 & 7) ===")
print("--- PAGE 6 ---")
print(doc[5].get_text()[:600])
print("\n--- PAGE 7 ---")
print(doc[6].get_text()[:600])

print("\n=== VIDEO CONFERENCING MENTIONS ===")
for i, page in enumerate(doc):
    t = page.get_text()
    if "video conferencing" in t.lower() or "video call" in t.lower():
        print(f"Page {i+1}:")
        for line in t.split("\n"):
            if "video" in line.lower() or "pending" in line.lower():
                print("  ->", line.strip())

print("\n=== FOOTER SLIDE NUMBERS CHECK ===")
for i, page in enumerate(doc):
    t = page.get_text()
    # Check if str(i+1) is in text
    has_num = str(i+1) in t.split() or f"\n{i+1}\n" in t or str(i+1) in t
    print(f"Page {i+1:2d}: has footer number {i+1} -> {has_num}")
