from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import os

prs = Presentation(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")
slide3 = prs.slides[2]

print("Slide 3 before:")
for s in slide3.shapes:
    t = s.text_frame.text.strip().replace("\n", " ") if s.has_text_frame else ""
    print(f"  {s.name} ({s.shape_type}): {t[:40]}")

# Test finding and removing "2 to 3 slides"
to_remove = []
for s in slide3.shapes:
    if s.has_text_frame and "2 to 3 slides" in s.text_frame.text:
        to_remove.append(s)

for s in to_remove:
    sp = s._element
    sp.getparent().remove(sp)

print("Slide 3 after removing placeholder:")
for s in slide3.shapes:
    t = s.text_frame.text.strip().replace("\n", " ") if s.has_text_frame else ""
    print(f"  {s.name} ({s.shape_type}): {t[:40]}")
