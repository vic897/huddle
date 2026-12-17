from pptx import Presentation

pptx_path = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx"
prs = Presentation(pptx_path)

print("Slide master count:", len(prs.slide_masters))
for sm_idx, sm in enumerate(prs.slide_masters):
    print(f"Master {sm_idx}: shapes={len(sm.shapes)}, layouts={len(sm.slide_layouts)}")
    for l_idx, layout in enumerate(sm.slide_layouts):
        print(f"  Layout {l_idx}: name='{layout.name}', shapes={len(layout.shapes)}")

# Check slide background / master shapes on slide 2
s2 = prs.slides[1]
print("\nSlide 2 shapes details:")
for s in s2.shapes:
    print(f"  Shape: {s.name}, type={s.shape_type}")
