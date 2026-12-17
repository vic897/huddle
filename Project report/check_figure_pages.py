import pymupdf

pdf_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Report.pdf"
doc = pymupdf.open(pdf_path)

print("Figure locations:")
for i in range(len(doc)):
    page = doc[i]
    text = page.get_text()
    for line in text.splitlines():
        if line.strip().startswith("Figure "):
            # get page footer number
            footer_num = [l.strip() for l in text.splitlines() if l.strip().isdigit()][-1] if any(l.strip().isdigit() for l in text.splitlines()) else str(i+1)
            print(f"  {line.strip()} -> Body Page {footer_num} (Physical P{i+1})")
