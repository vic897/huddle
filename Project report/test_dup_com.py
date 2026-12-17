import os
import win32com.client

ppt = win32com.client.Dispatch("PowerPoint.Application")
try:
    template_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
    deck = ppt.Presentations.Open(template_path)
    print("Initial slide count:", deck.Slides.Count) # 10
    
    # We want:
    # 1: Title (1)
    # 2: Contents (1)
    # 3: Intro 1
    # Duplicate slide 3 twice -> becomes 3, 4, 5
    s3 = deck.Slides(3)
    s3.Duplicate() # inserted at 4
    s3.Duplicate() # inserted at 5
    
    # Now Problem Statement was at 4, but with 2 inserted, it's at 6.
    # We want 3 slides of Problem Statement -> duplicate twice
    s6 = deck.Slides(6)
    s6.Duplicate()
    s6.Duplicate()
    
    # Now SRS was at 5, now at 9. Keep 1 slide.
    # System Analysis & Design is at 10. We want 3 slides -> duplicate twice
    s10 = deck.Slides(10)
    s10.Duplicate()
    s10.Duplicate()
    
    # Now Implementation was at 7, now at 13. We want 4 slides -> duplicate 3 times
    s13 = deck.Slides(13)
    s13.Duplicate()
    s13.Duplicate()
    s13.Duplicate()
    
    # Now Results was at 8, now at 17. We want 3 slides -> duplicate twice
    s17 = deck.Slides(17)
    s17.Duplicate()
    s17.Duplicate()
    
    # Conclusion is at 20. Keep 1 slide.
    # References is at 21. Keep 1 slide.
    
    print("Final slide count:", deck.Slides.Count)
    
    for i in range(1, deck.Slides.Count + 1):
        slide = deck.Slides(i)
        title = ""
        for shape in slide.Shapes:
            if shape.HasTextFrame and shape.Top < 150 and shape.Left < 100:
                title = shape.TextFrame.TextRange.Text.replace('\r', ' ').replace('\n', ' ').strip()
                break
        print(f"Slide {i:2d}: {title[:40]}")
        
    deck.Close()
except Exception as e:
    print("Error:", e)
finally:
    ppt.Quit()
