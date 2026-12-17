from pptx import Presentation

prs = Presentation(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")
print(f"Total slides: {len(prs.slides)}")

for i, slide in enumerate(prs.slides):
    title = "[No Title]"
    for s in slide.shapes:
        if s.has_text_frame and s.text_frame.text.strip():
            # check if title-like
            txt = s.text_frame.text.strip().replace("\n", " ")
            if any(k in txt.upper() for k in ["MINI PROJECT", "CONTENTS", "INTRODUCTION", "PROBLEM", "REQUIREMENT", "DESIGN", "IMPLEMENTATION", "RESULTS", "CONCLUSION", "REFERENCES"]):
                title = txt[:45]
                break
    print(f"Slide {i+1:02d}: {title} | Shapes: {len(slide.shapes)}")
