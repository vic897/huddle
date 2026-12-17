from pptx import Presentation

prs = Presentation(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")

for s_idx in [0, 1, 2, 5, 8, 9, 12, 16, 19, 20]:
    slide = prs.slides[s_idx]
    print(f"\n--- Slide {s_idx+1} ---")
    for j, shape in enumerate(slide.shapes):
        t = ""
        if shape.has_text_frame:
            t = " | ".join([p.text.strip() for p in shape.text_frame.paragraphs if p.text.strip()])
        print(f"  Shape {j}: '{shape.name}' ({shape.shape_type}) pos=({shape.left.inches:.2f}, {shape.top.inches:.2f}, {shape.width.inches:.2f}, {shape.height.inches:.2f}) text='{t[:60]}'")
