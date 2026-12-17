"""
build_huddle_presentation.py
Generates the complete 21-slide Huddle presentation strictly adhering to the City Engineering College template.
"""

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

# Palette
NAVY = RGBColor(16, 52, 96)       # Primary headings
DARK_BLUE = RGBColor(24, 76, 140)  # Subtitles / Secondary
TEXT_DARK = RGBColor(30, 41, 59)   # Body text (Slate 800)
TEXT_MUTED = RGBColor(71, 85, 105) # Muted text (Slate 600)
CARD_BG = RGBColor(248, 250, 252)  # Very light card background (Slate 50)
CARD_BORDER = RGBColor(203, 213, 225) # Slate 300
HIGHLIGHT_BLUE = RGBColor(37, 99, 235) # Blue 600
AMBER_BG = RGBColor(254, 243, 199) # Amber 100
AMBER_BORDER = RGBColor(245, 158, 11) # Amber 500
AMBER_TEXT = RGBColor(180, 83, 9)   # Amber 800
WHITE = RGBColor(255, 255, 255)

def clean_and_prepare_slide(slide, slide_num, title_text, subtitle_text=None):
    """Cleans placeholder shapes, updates title and footer slide number."""
    shapes_to_remove = []
    
    # Identify shapes
    for shape in list(slide.shapes):
        # 1. Floating stray template numbers near center (top ~7.03)
        if 6.8 < shape.top.inches < 7.3 and 9.0 < shape.left.inches < 9.6 and shape.width.inches < 0.5:
            shapes_to_remove.append(shape)
            continue
            
        # 2. Template placeholder bullet texts or instructions in content area (top between 2.2 and 10.0)
        # Note: Do not remove watermark pictures! Only remove text boxes that are template placeholders
        if 2.2 <= shape.top.inches < 10.2:
            if shape.shape_type != 13: # 13 is PICTURE
                # Check if it's not a master element
                if shape.has_text_frame:
                    t = shape.text_frame.text.strip().lower()
                    if any(ph in t for ph in [
                        "overview of the project", "objectives and goals", "2 to 3 slides",
                        "existing systems", "proposed systems", "write 15 atleast",
                        "hardware requirements", "software requirements", "functional requirements",
                        "system architecture", "retain whatever is applicable",
                        "overview of technologies used", "(show the progress steps)",
                        "system outputs / screenshots", "performance metrics", "discussion of findings",
                        "summary of work done", "limitations", "future enhancements",
                        "research papers", "books", "online resources", "ieee format"
                    ]):
                        shapes_to_remove.append(shape)
                    elif slide_num == 2 and "introduction" in t and "problem statement" in t:
                        # Slide 2 template contents list
                        shapes_to_remove.append(shape)
                        
        # 3. Update footer slide number
        if shape.top.inches > 10.2 and shape.has_text_frame:
            if 9.4 < shape.left.inches < 10.2:
                shape.text_frame.text = str(slide_num)
                p = shape.text_frame.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER
                p.font.name = "Arial"
                p.font.size = Pt(16)
                p.font.bold = True
                p.font.color.rgb = NAVY

    # Remove identified placeholder elements
    for shape in shapes_to_remove:
        sp = shape._element
        sp.getparent().remove(sp)

    # Find and update the slide title
    title_updated = False
    for shape in slide.shapes:
        if shape.top.inches < 2.0 and shape.left.inches < 1.0 and shape.has_text_frame:
            # This is the title shape
            shape.text_frame.text = title_text
            p = shape.text_frame.paragraphs[0]
            p.font.name = "Arial"
            p.font.size = Pt(32)
            p.font.bold = True
            p.font.color.rgb = NAVY
            shape.width = Inches(18.5)
            shape.height = Inches(0.7)
            title_updated = True
            break
            
    if not title_updated:
        # Fallback: create title box if missing
        tb = slide.shapes.add_textbox(Inches(0.75), Inches(1.30), Inches(18.5), Inches(0.7))
        p = tb.text_frame.paragraphs[0]
        p.text = title_text
        p.font.name = "Arial"
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = NAVY

    # Add subtitle if provided
    if subtitle_text:
        sub_tb = slide.shapes.add_textbox(Inches(0.75), Inches(2.05), Inches(18.5), Inches(0.35))
        sub_tf = sub_tb.text_frame
        sub_tf.word_wrap = True
        p_sub = sub_tf.paragraphs[0]
        p_sub.text = subtitle_text
        p_sub.font.name = "Calibri"
        p_sub.font.size = Pt(15)
        p_sub.font.italic = True
        p_sub.font.color.rgb = TEXT_MUTED

def add_card(slide, left, top, width, height, title, bullets, bg_color=CARD_BG, border_color=CARD_BORDER, title_color=NAVY):
    """Draws a card with a background, border, title, and bullet items."""
    # Background shape
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1.5)
    
    # Text inside card
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.25)
    tf.margin_right = Inches(0.25)
    tf.margin_top = Inches(0.20)
    tf.margin_bottom = Inches(0.20)
    
    # Card Header
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Arial"
    p0.font.size = Pt(17)
    p0.font.bold = True
    p0.font.color.rgb = title_color
    p0.space_after = Pt(10)
    
    # Bullet points
    for item in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        p.level = 0
        
        if isinstance(item, tuple):
            prefix, body = item
            run1 = p.add_run()
            run1.text = "•  " + prefix + ": "
            run1.font.name = "Calibri"
            run1.font.size = Pt(13)
            run1.font.bold = True
            run1.font.color.rgb = TEXT_DARK
            
            run2 = p.add_run()
            run2.text = body
            run2.font.name = "Calibri"
            run2.font.size = Pt(13)
            run2.font.bold = False
            run2.font.color.rgb = TEXT_DARK
        else:
            run = p.add_run()
            run.text = "•  " + item
            run.font.name = "Calibri"
            run.font.size = Pt(13)
            run.font.color.rgb = TEXT_DARK

def add_image_panel(slide, left, top, width, height, image_path, title=None, caption=None):
    """Draws a neatly bordered container and places an image with title and caption inside."""
    container = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    container.fill.solid()
    container.fill.fore_color.rgb = WHITE
    container.line.color.rgb = CARD_BORDER
    container.line.width = Pt(1.5)
    
    offset_top = top + Inches(0.1)
    img_height = height - Inches(0.2)
    
    if title:
        tb = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.1), width - Inches(0.3), Inches(0.35))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.font.name = "Arial"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY
        offset_top = top + Inches(0.45)
        img_height = height - Inches(0.55)
        
    if caption:
        img_height -= Inches(0.4)
        
    # Add picture centered
    if os.path.exists(image_path):
        slide.shapes.add_picture(
            image_path,
            left + Inches(0.15),
            offset_top,
            width - Inches(0.3),
            img_height
        )
        
    if caption:
        cap_tb = slide.shapes.add_textbox(left + Inches(0.15), top + height - Inches(0.45), width - Inches(0.3), Inches(0.35))
        p = cap_tb.text_frame.paragraphs[0]
        p.text = caption
        p.font.name = "Calibri"
        p.font.size = Pt(11)
        p.font.italic = True
        p.font.color.rgb = TEXT_MUTED

print("Helper definitions loaded successfully.")
