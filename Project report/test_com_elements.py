import os
import win32com.client

def rgb(r, g, b):
    return r + (g * 256) + (b * 65536)

ppt = win32com.client.Dispatch("PowerPoint.Application")
try:
    template_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
    deck = ppt.Presentations.Open(template_path)
    slide = deck.Slides(3)
    
    # Test adding rounded rectangle card
    # 5 = msoShapeRoundedRectangle
    # Left=54 (0.75 in), Top=180 (2.5 in), Width=640 (8.9 in), Height=540 (7.5 in)
    shape = slide.Shapes.AddShape(5, 54, 180, 640, 540)
    shape.Fill.Solid()
    shape.Fill.ForeColor.RGB = rgb(248, 250, 252)
    shape.Line.ForeColor.RGB = rgb(203, 213, 225)
    shape.Line.Weight = 1.5
    
    tf = shape.TextFrame
    tf.WordWrap = -1
    tf.MarginLeft = 18
    tf.MarginTop = 14
    
    tr = tf.TextRange
    tr.Text = "Test Card Header\r\n\r\n•  Point 1: This is a test point.\r\n•  Point 2: This is another point."
    tr.Font.Name = "Calibri"
    tr.Font.Size = 14
    tr.Font.Color.RGB = rgb(30, 41, 59)
    
    # Header format
    header = tr.Lines(1, 1)
    header.Font.Name = "Arial"
    header.Font.Size = 18
    header.Font.Bold = -1
    header.Font.Color.RGB = rgb(16, 52, 96)
    
    # Test adding an image
    img_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams\Fig_5_1_System_Architecture.png")
    slide.Shapes.AddPicture(img_path, 0, -1, 720, 180, 640, 540)
    
    test_out = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\test_com_elements.pdf")
    deck.SaveAs(test_out, 32)
    deck.Close()
    print("SUCCESS: Element test passed!")
    print("PDF size:", os.path.getsize(test_out))
except Exception as e:
    print("Error:", e)
finally:
    ppt.Quit()
