from pptx import Presentation
import os

pptx_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx"
prs = Presentation(pptx_path)

print(f"Total slides in template: {len(prs.slides)}")
print(f"Slide width: {prs.slide_width.inches} in, height: {prs.slide_height.inches} in")

for i, slide in enumerate(prs.slides):
    print(f"\n=================== SLIDE {i+1} ===================")
    print(f"Layout: {slide.slide_layout.name}")
    print(f"Shapes count: {len(slide.shapes)}")
    for j, shape in enumerate(slide.shapes):
        shape_type = shape.shape_type
        text = ""
        if shape.has_text_frame:
            text = " | ".join([p.text.strip() for p in shape.text_frame.paragraphs if p.text.strip()])
        print(f"  Shape {j}: name='{shape.name}', type={shape_type}, left={shape.left.inches:.2f}, top={shape.top.inches:.2f}, width={shape.width.inches:.2f}, height={shape.height.inches:.2f}, text='{text[:80]}'")
