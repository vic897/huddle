import os
import win32com.client

template_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
test_out_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\test_com_manipulate.pptx")
test_pdf_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\test_com_manipulate.pdf")

ppt = win32com.client.Dispatch("PowerPoint.Application")
try:
    deck = ppt.Presentations.Open(template_path)
    print("Opened template. Slide count:", deck.Slides.Count)
    
    # Test adding a shape and deleting a shape on slide 2
    slide2 = deck.Slides(2)
    print("Slide 2 shape count before:", slide2.Shapes.Count)
    
    # Duplicate slide 3 to make a new slide
    new_slide = deck.Slides(3).Duplicate()
    print("Duplicated slide 3. New total slides:", deck.Slides.Count)
    
    deck.SaveAs(test_out_path)
    deck.SaveAs(test_pdf_path, 32)
    deck.Close()
    print("SUCCESS: COM manipulation and PDF export succeeded!")
    print("PDF size:", os.path.getsize(test_pdf_path))
except Exception as e:
    print("Error:", e)
finally:
    ppt.Quit()
