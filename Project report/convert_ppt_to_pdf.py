import os
import sys
import win32com.client

pptx_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")
pdf_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pdf")

print(f"Converting:\n  PPTX: {pptx_path}\n  PDF:  {pdf_path}")

powerpoint = win32com.client.Dispatch("PowerPoint.Application")
# Ensure PowerPoint doesn't show GUI if possible, or run with false
try:
    deck = powerpoint.Presentations.Open(pptx_path, WithWindow=False)
    # 32 = ppSaveAsPDF
    deck.SaveAs(pdf_path, 32)
    deck.Close()
    print("SUCCESS: Converted to PDF successfully!")
    print(f"File size: {os.path.getsize(pdf_path)} bytes")
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
finally:
    try:
        powerpoint.Quit()
    except:
        pass
