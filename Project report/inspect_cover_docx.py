import docx

doc = docx.Document(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\miniproject cover page and certificate.docx")
print("Number of paragraphs:", len(doc.paragraphs))
for i, p in enumerate(doc.paragraphs):
    if p.text.strip() or "blip" in p._p.xml:
        print(f"P{i}: {repr(p.text)}")
