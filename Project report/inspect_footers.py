from pptx import Presentation

prs = Presentation(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")
for i, slide in enumerate(prs.slides):
    footer_shapes = []
    for j, s in enumerate(slide.shapes):
        if s.top.inches > 10.0 and s.has_text_frame:
            t = s.text_frame.text.strip().replace('\n', ' ')
            footer_shapes.append(f"[{j}] L={s.left.inches:.2f} text='{t}'")
    print(f"Slide {i+1:2d}: " + " | ".join(footer_shapes))
