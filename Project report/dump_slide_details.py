from pptx import Presentation
import os

prs = Presentation(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")

for i, slide in enumerate(prs.slides):
    print(f"\n=================== SLIDE {i+1} ===================")
    for j, shape in enumerate(slide.shapes):
        txt = ""
        font_info = []
        if shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                p_fonts = []
                for r in p.runs:
                    fn = r.font.name
                    fs = r.font.size.pt if r.font.size else "None"
                    fb = r.font.bold
                    fc = r.font.color.rgb if r.font.color and r.font.color.type == 1 else "None"
                    p_fonts.append(f"{fn}/{fs}pt/bold={fb}/color={fc}")
                txt += p.text + " // "
                if p_fonts:
                    font_info.append("; ".join(p_fonts))
        print(f"Shape {j}: '{shape.name}' ({shape.shape_type}) pos=({shape.left.inches:.2f}, {shape.top.inches:.2f}, {shape.width.inches:.2f}, {shape.height.inches:.2f})")
        if txt.strip():
            print(f"   Text: {txt[:100]}")
            if font_info:
                print(f"   Fonts: {font_info[:2]}")
