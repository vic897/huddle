from pptx import Presentation

prs = Presentation(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")

for i, slide in enumerate(prs.slides):
    print(f"\n--- Slide {i+1} ---")
    for j, shape in enumerate(slide.shapes):
        st = shape.shape_type
        text = ""
        if shape.has_text_frame:
            text = " // ".join([p.text.strip() for p in shape.text_frame.paragraphs if p.text.strip()])
        print(f"  [{j}] name='{shape.name}', type={st}, pos=({shape.left.inches:.2f}, {shape.top.inches:.2f}, {shape.width.inches:.2f}, {shape.height.inches:.2f}), text='{text[:60]}'")
