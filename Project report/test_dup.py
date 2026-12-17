import win32com.client
import os

template_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
test_out_pptx = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\test_ppt_dup.pptx")

ppt_app = win32com.client.Dispatch("PowerPoint.Application")
try:
    prs = ppt_app.Presentations.Open(template_path, WithWindow=False)
    print("Initial slide count:", prs.Slides.Count)
    
    # Test duplicate slide 3 (Introduction)
    s3 = prs.Slides(3)
    s3_dup = s3.Duplicate()
    print("After duplicating slide 3, count:", prs.Slides.Count)
    
    prs.SaveAs(test_out_pptx)
    prs.Close()
    print("Saved test duplicated pptx successfully!")
finally:
    ppt_app.Quit()

if os.path.exists(test_out_pptx):
    os.remove(test_out_pptx)
    print("Cleaned up test file.")
