import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

PPTX_PATH = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx"
DIAGRAMS_DIR = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams"
SCREENSHOTS_DIR = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots"

print("Starting slide generation test...")
prs = Presentation(PPTX_PATH)
print(f"Loaded presentation with {len(prs.slides)} slides.")
