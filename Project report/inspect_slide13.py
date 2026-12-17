import pymupdf

doc = pymupdf.open(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pdf")
print("=== SLIDE 13 TEXT ===")
print(doc[12].get_text())
