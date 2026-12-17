import pymupdf

doc = pymupdf.open(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\miniproject cover page and certificate.pdf")
page = doc[0]
for img_info in page.get_images():
    xref = img_info[0]
    base_image = doc.extract_image(xref)
    print("Page 1 image:", xref, base_image["ext"], base_image["width"], base_image["height"])
