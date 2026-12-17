import win32com.client
import os

try:
    ppt_app = win32com.client.Dispatch("PowerPoint.Application")
    print("PowerPoint COM version:", ppt_app.Version)
    # Open template read-only
    template_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
    prs = ppt_app.Presentations.Open(template_path, WithWindow=False)
    print("Opened template successfully! Slides count:", prs.Slides.Count)
    prs.Close()
    ppt_app.Quit()
    print("PowerPoint COM test PASSED!")
except Exception as e:
    print("PowerPoint COM test FAILED:", e)
