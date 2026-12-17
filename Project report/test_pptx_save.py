import os
from pptx import Presentation

# Test duplicating slides in python or test what python-pptx did
prs = Presentation(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
prs.save(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\test_just_save.pptx")
print("Saved test_just_save.pptx")
