import os
import win32com.client

pptx_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
powerpoint = win32com.client.Dispatch("PowerPoint.Application")
try:
    deck = powerpoint.Presentations.Open(pptx_path)
    print("Opened template successfully! Slide count:", deck.Slides.Count)
    deck.Close()
except Exception as e:
    print("Failed to open template:", e)
finally:
    powerpoint.Quit()
