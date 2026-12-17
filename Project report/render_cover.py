import pymupdf

# let's render cover page 1 and cover page 2 of miniproject cover page and certificate.pdf to images to see exactly what they look like!
doc = pymupdf.open(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\miniproject cover page and certificate.pdf")
p1 = doc[0].get_pixmap(dpi=150)
p1.save(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\extracted_logos\cover_page_1_rendered.png")
p2 = doc[1].get_pixmap(dpi=150)
p2.save(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\extracted_logos\cover_page_2_rendered.png")
print("Rendered cover pages 1 and 2 to PNG successfully!")
