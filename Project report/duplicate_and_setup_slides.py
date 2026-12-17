import win32com.client
import os

template_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
out_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")

ppt_app = win32com.client.Dispatch("PowerPoint.Application")
try:
    prs = ppt_app.Presentations.Open(template_path, WithWindow=False)
    print("Initial slide count:", prs.Slides.Count)
    
    # We want 21 slides in total.
    # Initially:
    # 1: Title
    # 2: Contents
    # 3: Introduction
    # 4: Problem Statement
    # 5: System Requirements
    # 6: System Analysis and Design
    # 7: Implementation
    # 8: Results and Discussion
    # 9: Conclusion
    # 10: References
    
    # Let's duplicate carefully:
    # After slide 3 (Introduction), duplicate it twice -> slides 4, 5 become Intro 2, Intro 3
    s3 = prs.Slides(3)
    s3.Duplicate() # creates at index 4
    s3.Duplicate() # creates at index 4 (now indices 3, 4, 5 are Intro)
    
    # Now Problem Statement is at index 6. Duplicate it twice -> 7, 8 become Problem Statement 2, 3
    s6 = prs.Slides(6)
    s6.Duplicate()
    s6.Duplicate()
    
    # Now System Requirements is at index 9 (single slide).
    # System Analysis and Design is at index 10. Duplicate it twice -> 11, 12 become Design 2, 3
    s10 = prs.Slides(10)
    s10.Duplicate()
    s10.Duplicate()
    
    # Now Implementation is at index 13. Duplicate it 3 times -> 14, 15, 16 become Implementation 2, 3, 4
    s13 = prs.Slides(13)
    s13.Duplicate()
    s13.Duplicate()
    s13.Duplicate()
    
    # Now Results and Discussion is at index 17. Duplicate it twice -> 18, 19 become Results 2, 3
    s17 = prs.Slides(17)
    s17.Duplicate()
    s17.Duplicate()
    
    # Now Conclusion is at index 20 (single slide).
    # References is at index 21 (single slide).
    
    print("Final slide count after duplication:", prs.Slides.Count)
    prs.SaveAs(out_path)
    prs.Close()
    print("Saved duplicated presentation successfully!")
finally:
    ppt_app.Quit()
