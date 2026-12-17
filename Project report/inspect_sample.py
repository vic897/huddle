import docx

doc = docx.Document(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini project sample report.docx")
for i, p in enumerate(doc.paragraphs):
    if "blip" in p._p.xml:
        prev_p = doc.paragraphs[i-1].text if i > 0 else ""
        next_p = doc.paragraphs[i+1].text if i+1 < len(doc.paragraphs) else ""
        print(f"P{i}: prev={repr(prev_p[:50])} | next={repr(next_p[:50])}")
