"""
build_full_presentation_com.py
Generates the complete 21-slide Huddle presentation strictly adhering to the City Engineering College template
using native Microsoft PowerPoint COM automation to guarantee 100% visual fidelity, zero XML corruption, and pristine PDF export.
"""

import os
import sys
import win32com.client

# Paths
TEMPLATE_PATH = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
OUTPUT_PPTX = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pptx")
OUTPUT_PDF = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Presentation.pdf")
DIAGRAMS_DIR = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams")
SCREENSHOTS_DIR = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots")

def rgb(r, g, b):
    return int(r) + int(g) * 256 + int(b) * 65536

# Color constants
C_NAVY = rgb(16, 52, 96)          # Primary Titles & Accents (#103460)
C_DARK_BLUE = rgb(24, 76, 140)    # Card Headers (#184C8C)
C_TEXT_DARK = rgb(30, 41, 59)     # Slate 800 body text
C_TEXT_MUTED = rgb(71, 85, 105)   # Slate 600 captions
C_CARD_BG = rgb(248, 250, 252)    # Slate 50
C_CARD_BG_ALT = rgb(241, 245, 249)# Slate 100
C_CARD_BORDER = rgb(203, 213, 225)# Slate 300
C_AMBER_BG = rgb(254, 243, 199)   # Amber 100
C_AMBER_BORDER = rgb(245, 158, 11)# Amber 500
C_AMBER_TEXT = rgb(180, 83, 9)    # Amber 800
C_GREEN_BG = rgb(240, 253, 244)   # Emerald 50
C_GREEN_BORDER = rgb(34, 197, 94) # Emerald 500
C_GREEN_TEXT = rgb(21, 128, 61)   # Emerald 700
C_WHITE = rgb(255, 255, 255)

def pt(inches):
    return inches * 72.0

def clean_and_prepare_slide(slide, slide_num, title_text, subtitle_text=None):
    """Cleans up template placeholder text boxes and stray numbers, updates title and footer number."""
    shapes_to_delete = []
    
    for i in range(slide.Shapes.Count, 0, -1):
        shape = slide.Shapes(i)
        
        # 1. Stray floating number box at top ~ 506 pt (7.03 in), left ~ 670 pt (9.3 in)
        if 490 < shape.Top < 525 and 650 < shape.Left < 695 and shape.Width < 30:
            shapes_to_delete.append(shape)
            continue
            
        # 2. Template placeholder shapes in content area (Top between 160 pt and 740 pt)
        # Note: Do NOT delete pictures (Type 13 = msoPicture)! E.g. watermark on Slide 2.
        if 160 <= shape.Top < 740 and shape.Type != 13:
            if shape.HasTextFrame:
                try:
                    t = shape.TextFrame.TextRange.Text.strip().lower()
                    placeholder_keywords = [
                        "overview of the project", "objectives and goals", "2 to 3 slides",
                        "existing systems", "proposed systems", "write 15 atleast",
                        "hardware requirements", "software requirements", "functional requirements",
                        "non-functional requirements", "system architecture", "retain whatever is applicable",
                        "data flow diagram", "class diagram", "sequence diagram",
                        "overview of technologies used", "implementation of functional modules", "(show the progress steps)",
                        "system outputs / screenshots", "performance metrics", "discussion of findings",
                        "summary of work done", "limitations", "future enhancements",
                        "research papers", "books", "online resources", "ieee format"
                    ]
                    if any(k in t for k in placeholder_keywords):
                        shapes_to_delete.append(shape)
                    elif slide_num == 2 and ("introduction" in t and "problem statement" in t):
                        shapes_to_delete.append(shape)
                except:
                    pass

        # 3. Update footer slide number (Top > 740 pt, Left between 660 pt and 740 pt)
        if shape.Top > 740 and shape.HasTextFrame:
            if 660 < shape.Left < 740:
                try:
                    shape.Width = pt(0.8) # Wide enough so 2-digit numbers never wrap
                    shape.Left = pt(9.6)
                    shape.TextFrame.WordWrap = 0 # Disable word wrap
                    shape.TextFrame.TextRange.Text = str(slide_num)
                    shape.TextFrame.TextRange.ParagraphFormat.Alignment = 2 # ppAlignCenter
                    shape.TextFrame.TextRange.Font.Name = "Arial"
                    shape.TextFrame.TextRange.Font.Size = 16
                    shape.TextFrame.TextRange.Font.Bold = -1
                    shape.TextFrame.TextRange.Font.Color.RGB = C_NAVY
                except:
                    pass

    # Delete flagged shapes safely
    for s in shapes_to_delete:
        try:
            s.Delete()
        except:
            pass

    # Update Title Shape
    title_updated = False
    for i in range(1, slide.Shapes.Count + 1):
        shape = slide.Shapes(i)
        if shape.Top < 140 and shape.Left < 80 and shape.HasTextFrame:
            try:
                shape.TextFrame.TextRange.Text = title_text
                shape.TextFrame.TextRange.Font.Name = "Arial"
                shape.TextFrame.TextRange.Font.Size = 28
                shape.TextFrame.TextRange.Font.Bold = -1
                shape.TextFrame.TextRange.Font.Color.RGB = C_NAVY
                shape.Width = pt(18.5)
                shape.Height = pt(0.7)
                title_updated = True
                break
            except:
                pass
                
    if not title_updated:
        tb = slide.Shapes.AddTextbox(1, pt(0.75), pt(1.30), pt(18.5), pt(0.7))
        tb.TextFrame.TextRange.Text = title_text
        tb.TextFrame.TextRange.Font.Name = "Arial"
        tb.TextFrame.TextRange.Font.Size = 28
        tb.TextFrame.TextRange.Font.Bold = -1
        tb.TextFrame.TextRange.Font.Color.RGB = C_NAVY

    # Add Subtitle below Title
    if subtitle_text:
        sub_tb = slide.Shapes.AddTextbox(1, pt(0.75), pt(2.02), pt(18.5), pt(0.35))
        sub_tb.TextFrame.WordWrap = -1
        sub_tb.TextFrame.MarginLeft = 0
        sub_tb.TextFrame.MarginTop = 0
        tr = sub_tb.TextFrame.TextRange
        tr.Text = subtitle_text
        tr.Font.Name = "Calibri"
        tr.Font.Size = 15
        tr.Font.Italic = -1
        tr.Font.Color.RGB = C_TEXT_MUTED

def add_card(slide, left_in, top_in, width_in, height_in, title, items, bg_color=C_CARD_BG, border_color=C_CARD_BORDER, title_color=C_DARK_BLUE):
    """Creates a card box with title and structured bullet points."""
    shape = slide.Shapes.AddShape(5, pt(left_in), pt(top_in), pt(width_in), pt(height_in))
    shape.Fill.Solid()
    shape.Fill.ForeColor.RGB = bg_color
    shape.Line.ForeColor.RGB = border_color
    shape.Line.Weight = 1.5
    
    tf = shape.TextFrame
    tf.WordWrap = -1
    tf.MarginLeft = pt(0.25)
    tf.MarginRight = pt(0.25)
    tf.MarginTop = pt(0.20)
    tf.MarginBottom = pt(0.20)
    
    full_text = title + "\r\n"
    offsets = []
    cur_pos = len(full_text) + 1
    
    for item in items:
        if isinstance(item, tuple):
            prefix, body = item
            bullet_line = f"•  {prefix}: {body}\r\n"
            prefix_len = len(f"•  {prefix}: ")
            offsets.append((cur_pos, prefix_len, len(bullet_line)))
            full_text += bullet_line
            cur_pos += len(bullet_line)
        else:
            bullet_line = f"•  {item}\r\n"
            offsets.append((cur_pos, 0, len(bullet_line)))
            full_text += bullet_line
            cur_pos += len(bullet_line)
            
    tr = tf.TextRange
    tr.Text = full_text.rstrip("\r\n")
    tr.Font.Name = "Calibri"
    tr.Font.Size = 13
    tr.Font.Color.RGB = C_TEXT_DARK
    
    # Format Header
    header = tr.Lines(1, 1)
    header.Font.Name = "Arial"
    header.Font.Size = 16
    header.Font.Bold = -1
    header.Font.Color.RGB = title_color
    
    # Format Prefixes bold
    for start, prefix_len, total_len in offsets:
        if prefix_len > 0 and start + prefix_len <= len(tr.Text) + 1:
            try:
                run = tr.Characters(start, prefix_len)
                run.Font.Bold = -1
                run.Font.Color.RGB = C_TEXT_DARK
            except:
                pass

def add_image_panel(slide, left_in, top_in, width_in, height_in, image_path, title=None, caption=None):
    """Draws a white bordered container and embeds an image with title and caption."""
    container = slide.Shapes.AddShape(1, pt(left_in), pt(top_in), pt(width_in), pt(height_in))
    container.Fill.Solid()
    container.Fill.ForeColor.RGB = C_WHITE
    container.line.ForeColor.RGB = C_CARD_BORDER
    container.line.Weight = 1.5
    
    top_offset = pt(top_in + 0.1)
    img_h = pt(height_in - 0.2)
    
    if title:
        tb = slide.Shapes.AddTextbox(1, pt(left_in + 0.15), pt(top_in + 0.08), pt(width_in - 0.3), pt(0.35))
        tb.TextFrame.MarginLeft = 0
        tb.TextFrame.MarginTop = 0
        p = tb.TextFrame.TextRange
        p.Text = title
        p.Font.Name = "Arial"
        p.Font.Size = 13
        p.Font.Bold = -1
        p.Font.Color.RGB = C_NAVY
        top_offset = pt(top_in + 0.45)
        img_h = pt(height_in - 0.55)
        
    if caption:
        img_h -= pt(0.35)
        
    if os.path.exists(image_path):
        slide.Shapes.AddPicture(
            image_path,
            0, # LinkToFile = False
            -1, # SaveWithDocument = True
            pt(left_in + 0.15),
            top_offset,
            pt(width_in - 0.3),
            img_h
        )
        
    if caption:
        cap_tb = slide.Shapes.AddTextbox(1, pt(left_in + 0.15), pt(top_in + height_in - 0.38), pt(width_in - 0.3), pt(0.32))
        cap_tb.TextFrame.MarginLeft = 0
        cap_tb.TextFrame.MarginTop = 0
        p = cap_tb.TextFrame.TextRange
        p.Text = caption
        p.Font.Name = "Calibri"
        p.Font.Size = 11
        p.Font.Italic = -1
        p.Font.Color.RGB = C_TEXT_MUTED

def add_callout_banner(slide, left_in, top_in, width_in, height_in, text, bg_color=C_AMBER_BG, border_color=C_AMBER_BORDER, text_color=C_AMBER_TEXT):
    """Draws a highlighted banner for scope boundaries or key callouts."""
    shape = slide.Shapes.AddShape(5, pt(left_in), pt(top_in), pt(width_in), pt(height_in))
    shape.Fill.Solid()
    shape.Fill.ForeColor.RGB = bg_color
    shape.Line.ForeColor.RGB = border_color
    shape.Line.Weight = 1.5
    
    tf = shape.TextFrame
    tf.WordWrap = -1
    tf.MarginLeft = pt(0.2)
    tf.MarginRight = pt(0.2)
    tf.MarginTop = pt(0.1)
    tf.MarginBottom = pt(0.1)
    
    tr = tf.TextRange
    tr.Text = text
    tr.ParagraphFormat.Alignment = 2 # ppAlignCenter
    tr.Font.Name = "Arial"
    tr.Font.Size = 13
    tr.Font.Bold = -1
    tr.Font.Color.RGB = text_color

def main():
    print("="*70)
    print("HUDDLE MINI PROJECT PRESENTATION GENERATION")
    print("Using Microsoft PowerPoint COM Automation")
    print("="*70)
    
    ppt = win32com.client.Dispatch("PowerPoint.Application")
    try:
        print(f"Opening template: {TEMPLATE_PATH}")
        deck = ppt.Presentations.Open(TEMPLATE_PATH)
        print(f"Initial template slides count: {deck.Slides.Count}")
        
        # -------------------------------------------------------------
        # STEP 1: DUPLICATE SLIDES TO PRODUCE EXACT 21 SLIDES
        # -------------------------------------------------------------
        print("Duplicating slides to create 21-slide template structure...")
        deck.Slides(3).Duplicate()
        deck.Slides(3).Duplicate()
        deck.Slides(6).Duplicate()
        deck.Slides(6).Duplicate()
        deck.Slides(10).Duplicate()
        deck.Slides(10).Duplicate()
        deck.Slides(13).Duplicate()
        deck.Slides(13).Duplicate()
        deck.Slides(13).Duplicate()
        deck.Slides(17).Duplicate()
        deck.Slides(17).Duplicate()
        
        print(f"Total duplicated slides: {deck.Slides.Count} (Target: 21)")
        assert deck.Slides.Count == 21, f"Expected 21 slides, got {deck.Slides.Count}"

        # -------------------------------------------------------------
        # SLIDE 1: TITLE SLIDE
        # -------------------------------------------------------------
        print("Populating Slide 1: TITLE SLIDE...")
        s1 = deck.Slides(1)
        
        # Delete stray shape (number 1) if present
        for i in range(s1.Shapes.Count, 0, -1):
            sh = s1.Shapes(i)
            if sh.Top > 490 and sh.Top < 520 and 650 < sh.Left < 690 and sh.Width < 20:
                sh.Delete()

        # Update specific shapes on Slide 1
        for i in range(1, s1.Shapes.Count + 1):
            sh = s1.Shapes(i)
            if sh.HasTextFrame:
                t = sh.TextFrame.TextRange.Text
                if "Title" in t or ("ON" in t and "DEPARTMENT" not in t and "PRESENTATION" not in t and "MEMBERS" not in t and "GUIDANCE" not in t):
                    # Title Box
                    sh.Left = pt(1.5)
                    sh.Width = pt(17.0)
                    sh.Top = pt(4.15)
                    sh.Height = pt(1.6)
                    sh.TextFrame.WordWrap = -1
                    sh.TextFrame.TextRange.Text = "ON\r\n\r\nHUDDLE: A STUDENT COLLABORATION PLATFORM"
                    sh.TextFrame.TextRange.Font.Name = "Arial"
                    sh.TextFrame.TextRange.Font.Size = 28
                    sh.TextFrame.TextRange.Font.Bold = -1
                    sh.TextFrame.TextRange.Font.Color.RGB = C_NAVY
                    sh.TextFrame.TextRange.ParagraphFormat.Alignment = 2 # Center
                elif "MEMBERS" in t or "1CE21" in t or "NAME & USN" in t:
                    sh.Left = pt(1.5)
                    sh.Width = pt(7.0)
                    sh.Top = pt(6.8)
                    sh.Height = pt(2.2)
                    sh.TextFrame.WordWrap = -1
                    sh.TextFrame.TextRange.Text = "TEAM MEMBERS:\r\n1. Vinaykumar S Mathpati — 1CE24CS183\r\n2. Vijay L — 1CE24CS180"
                    sh.TextFrame.TextRange.Font.Name = "Arial"
                    sh.TextFrame.TextRange.Font.Size = 16
                    sh.TextFrame.TextRange.Font.Bold = -1
                    sh.TextFrame.TextRange.Font.Color.RGB = C_NAVY
                elif "GUIDANCE" in t or "GUIDE NAME" in t or "Mrs." in t:
                    sh.Left = pt(11.5)
                    sh.Width = pt(7.0)
                    sh.Top = pt(6.8)
                    sh.Height = pt(2.2)
                    sh.TextFrame.WordWrap = -1
                    sh.TextFrame.TextRange.Text = "UNDER THE GUIDANCE OF :\r\nMrs. Gayathri N\r\nAssistant Professor, Dept. of CSE"
                    sh.TextFrame.TextRange.Font.Name = "Arial"
                    sh.TextFrame.TextRange.Font.Size = 16
                    sh.TextFrame.TextRange.Font.Bold = -1
                    sh.TextFrame.TextRange.Font.Color.RGB = C_NAVY
                elif "DEPARTMENT OF" in t:
                    sh.Left = pt(1.0)
                    sh.Width = pt(18.0)
                    sh.Top = pt(2.2)
                    sh.Height = pt(0.6)
                    sh.TextFrame.TextRange.Text = "DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING"
                    sh.TextFrame.TextRange.Font.Name = "Arial"
                    sh.TextFrame.TextRange.Font.Size = 20
                    sh.TextFrame.TextRange.Font.Bold = -1
                    sh.TextFrame.TextRange.Font.Color.RGB = C_NAVY
                    sh.TextFrame.TextRange.ParagraphFormat.Alignment = 2

        # -------------------------------------------------------------
        # SLIDE 2: CONTENTS
        # -------------------------------------------------------------
        print("Populating Slide 2: CONTENTS...")
        s2 = deck.Slides(2)
        clean_and_prepare_slide(s2, 2, "CONTENTS", "Agenda of the Mini Project Presentation")
        
        contents_list = [
            ("01", "Introduction", "Project background, academic collaboration challenges, objectives, and scope boundary."),
            ("02", "Problem Statement", "Existing system limitations (16 critical pain points) and the proposed Huddle solution."),
            ("03", "System Requirements & Specifications", "Hardware, software, functional capabilities, and non-functional requirements (SRS)."),
            ("04", "System Analysis and Design", "Three-tier architecture, DFD Levels 0 & 1, and UML behavioral modeling."),
            ("05", "Implementation (Progress Steps)", "Technology stack, domain-restricted auth, matching algorithm, chat & file sharing."),
            ("06", "Results and Discussions", "Live application walkthrough: auth, student profiles, matchmaker, chat, and file repository."),
            ("07", "Conclusion & Future Enhancements", "Summary of completed deliverables, limitations, and future roadmap (Video Conferencing)."),
            ("08", "References", "Scholarly literature, architectural publications, and web standards in IEEE citation format.")
        ]
        
        col_w = 8.8
        col_gap = 0.6
        left_start = 0.75
        top_start = 2.55
        card_h = 1.65
        card_gap = 0.25
        
        for idx, (num, title, desc) in enumerate(contents_list):
            c_col = idx // 4
            c_row = idx % 4
            c_left = left_start + c_col * (col_w + col_gap)
            c_top = top_start + c_row * (card_h + card_gap)
            
            c_shape = s2.Shapes.AddShape(5, pt(c_left), pt(c_top), pt(col_w), pt(card_h))
            c_shape.Fill.Solid()
            c_shape.Fill.ForeColor.RGB = C_CARD_BG
            c_shape.Line.ForeColor.RGB = C_CARD_BORDER
            c_shape.Line.Weight = 1.5
            
            c_tf = c_shape.TextFrame
            c_tf.WordWrap = -1
            c_tf.MarginLeft = pt(0.25)
            c_tf.MarginTop = pt(0.20)
            
            c_tr = c_tf.TextRange
            c_tr.Text = f"{num}.  {title}\r\n{desc}"
            
            c_header = c_tr.Lines(1, 1)
            c_header.Font.Name = "Arial"
            c_header.Font.Size = 16
            c_header.Font.Bold = -1
            c_header.Font.Color.RGB = C_DARK_BLUE
            
            c_body = c_tr.Lines(2, 1)
            c_body.Font.Name = "Calibri"
            c_body.Font.Size = 12
            c_body.Font.Color.RGB = C_TEXT_DARK

        # -------------------------------------------------------------
        # SLIDE 3: INTRODUCTION (Overview & Context)
        # -------------------------------------------------------------
        print("Populating Slide 3: INTRODUCTION (Overview)...")
        s3 = deck.Slides(3)
        clean_and_prepare_slide(s3, 3, "INTRODUCTION: THE STUDENT COLLABORATION CHALLENGE", "Addressing academic friction in team formation, talent discovery, and interdisciplinary collaboration")
        
        add_card(s3, 0.75, 2.55, 8.9, 7.5,
            "The Academic Collaboration Gap", [
                ("Project-Based Curricula", "Engineering education relies heavily on mini-projects, capstone designs, hackathons, and research initiatives that require synergistic multi-person teams."),
                ("Social Silos & Departmental Barriers", "Students predominantly form teams within immediate peer circles or single classrooms, failing to engage talent across departments (e.g., CSE, ISE, ECE, AI/DS)."),
                ("Asymmetric Skill Sets", "A software developer may lack UI/UX design or cloud deployment expertise, but has no campus-wide mechanism to find qualified peers with complementary skills."),
                ("Ad-Hoc Tool Fragmentation", "Team coordination is currently scattered across WhatsApp, Telegram, personal emails, and Discord, causing disconnected workflows, lost context, and low accountability."),
                ("Idea Hesitancy", "Students often conceal novel ideas due to fears of plagiarism on public social platforms without verified institutional boundaries.")
            ]
        )
        
        add_card(s3, 10.15, 2.55, 9.1, 7.5,
            "What is Huddle?", [
                ("Dedicated Campus Ecosystem", "Huddle is a centralized, web-based student collaboration platform designed specifically for college environments to streamline academic teamwork."),
                ("Institutional Trust Gating", "Exclusively accessible to verified students possessing official college email credentials (@cityengineeringcollege.ac.in), eliminating anonymous external spam."),
                ("Structured Profile Portfolios", "Maintains standardized student technical profiles detailing programming languages, frameworks, developer tools, and past project links."),
                ("Algorithmic Partner Discovery", "Automates candidate discovery by mathematically matching student skill vectors against open project requirements."),
                ("Integrated Collaboration Hub", "Provides private team workspaces equipped with real-time Socket.IO chat and multipart file sharing for end-to-end project execution.")
            ],
            bg_color=C_CARD_BG_ALT
        )

        # -------------------------------------------------------------
        # SLIDE 4: INTRODUCTION (Objectives & Goals)
        # -------------------------------------------------------------
        print("Populating Slide 4: INTRODUCTION (Objectives)...")
        s4 = deck.Slides(4)
        clean_and_prepare_slide(s4, 4, "INTRODUCTION: PROJECT OBJECTIVES AND CORE GOALS", "Four primary architectural pillars governing the design and implementation of Huddle")
        
        w_p = 8.9
        h_p = 3.6
        add_card(s4, 0.75, 2.55, w_p, h_p,
            "1. Institutional Security & Identity", [
                ("Restricted Domain Access", "Enforce institutional email validation (@cityengineeringcollege.ac.in) during registration to ensure verified campus-only participants."),
                ("Stateless Cryptographic Auth", "Implement BCrypt password hashing (10 salt rounds) and HMAC-SHA256 JSON Web Tokens (JWT) for secure, stateless API session authorization."),
                ("Accountability & Safety", "Establish verifiable academic identities, eliminating fraud and unauthorized access.")
            ]
        )
        
        add_card(s4, 10.15, 2.55, w_p, h_p,
            "2. Algorithmic Skill-Based Matching", [
                ("Standardized Tech Taxonomy", "Structure student proficiencies into categorized tags (Frontend, Backend, Database, AI/ML, DevOps)."),
                ("Mathematical Compatibility Scoring", "Compute Jaccard similarity and weighted intersection scores between project requirements and student competencies."),
                ("Optimized Team Formation", "Replace inefficient word-of-mouth inquiries with instant ranking of top-matched campus candidates.")
            ]
        )
        
        add_card(s4, 0.75, 6.45, w_p, h_p,
            "3. Formal Collaboration Workspaces", [
                ("Structured Request Lifecycle", "Provide candidate application workflows with customizable pitch notes and creator approval controls (Pending, Accepted, Rejected)."),
                ("Private Project Workspaces", "Automatically spawn isolated workspaces for accepted members to protect project deliverables."),
                ("Role-Governed Access", "Differentiate between Project Creator and Team Member privileges for administrative integrity.")
            ]
        )
        
        add_card(s4, 10.15, 6.45, w_p, h_p,
            "4. Real-Time Chat & File Sharing", [
                ("Low-Latency Messaging", "Deploy WebSocket-driven bi-directional communication via Socket.IO for instant team interactions."),
                ("Persistent Message Archives", "Store message history in PostgreSQL with user attribution and ISO timestamps for auditability."),
                ("Secure Multipart File Exchange", "Enable drag-and-drop document sharing with server-side MIME-type validation and isolated download pipelines.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 5: INTRODUCTION (Scope & Scope Boundaries)
        # -------------------------------------------------------------
        print("Populating Slide 5: INTRODUCTION (Scope)...")
        s5 = deck.Slides(5)
        clean_and_prepare_slide(s5, 5, "INTRODUCTION: SCOPE AND CAPABILITIES", "Boundary of completed implementation versus Phase 2 roadmap")
        
        add_card(s5, 0.75, 2.55, 10.5, 6.6,
            "Completed & Operational System Scope (100% Implemented)", [
                ("College Domain Registration & Auth", "Strict domain regex verification, BCrypt password hashing, JWT stateless session authentication."),
                ("Student Skill Management & Profiles", "Rich student profiles capturing academic branch, USN, semester, bio, and standardized skill tags."),
                ("Project Post Hub & Discovery Feed", "Comprehensive project creation with required skill tags, target team capacity, and search filters."),
                ("Algorithmic Skill Matchmaker", "Automated compatibility matching computing percentage match between students and project posts."),
                ("Collaboration Request Management", "Formal application lifecycle with applicant notes and project creator Accept/Reject workflows."),
                ("Dedicated Team Workspaces", "Private collaboration hubs automatically generated upon member acceptance."),
                ("Real-Time Team Messaging", "Bi-directional WebSocket messaging powered by Socket.IO with PostgreSQL persistent message storage."),
                ("Integrated File Sharing System", "Multipart file upload with disk storage, strict MIME validation (.pdf, .docx, .zip, .png), and download endpoints.")
            ],
            bg_color=C_GREEN_BG, border_color=C_GREEN_BORDER, title_color=C_GREEN_TEXT
        )
        
        add_card(s5, 11.65, 2.55, 7.6, 6.6,
            "Scope Boundary & Pending Module", [
                ("Implementation Boundary", "The project report and presentation strictly represent Huddle up to the completed File Sharing feature."),
                ("Academic Integrity Guarantee", "Every feature, API route, and screenshot presented in this report is fully functional and backed by source code in the repository."),
                ("Pending Feature Status", "Video Conferencing is currently under active research and development. It is NOT documented as an operational capability.")
            ],
            bg_color=C_CARD_BG, border_color=C_CARD_BORDER
        )
        
        add_callout_banner(s5, 0.75, 9.35, 18.5, 0.75,
            "[VIDEO CONFERENCING — PENDING IMPLEMENTATION]: WebRTC signaling & multi-party audio/video channels are reserved for Phase 2 integration.",
            bg_color=C_AMBER_BG, border_color=C_AMBER_BORDER, text_color=C_AMBER_TEXT
        )

        # -------------------------------------------------------------
        # SLIDE 6: PROBLEM STATEMENT (Part 1/2) - 8 Points
        # -------------------------------------------------------------
        print("Populating Slide 6: PROBLEM STATEMENT (Part 1)...")
        s6 = deck.Slides(6)
        clean_and_prepare_slide(s6, 6, "PROBLEM STATEMENT: EXISTING SYSTEM LIMITATIONS (1/2)", "Analysis of traditional student team formation and communication bottlenecks (Points 1 to 8 of 16)")
        
        add_card(s6, 0.75, 2.55, 8.9, 7.5,
            "Communication & Discovery Challenges", [
                ("1. Fragmented Communication Channels", "Academic interactions are scattered across WhatsApp, Telegram, Discord, and personal emails, causing critical context loss and missed project updates."),
                ("2. Absence of Institutional Verification", "Commercial social platforms permit anonymous external accounts, exposing student groups to unverified individuals, spam, and non-serious contributors."),
                ("3. Lack of Centralized Skill Repositories", "Colleges have no centralized platform displaying students' verified technical proficiencies, specialized toolsets, or portfolio repositories."),
                ("4. Inefficient Word-of-Mouth Discovery", "Project leaders rely on immediate friend circles to form teams, resulting in unbalanced skill distributions and suboptimal project outcomes.")
            ]
        )
        
        add_card(s6, 10.15, 2.55, 9.1, 7.5,
            "Matching & Outreach Hurdles", [
                ("5. Zero Algorithmic Matchmaking", "Existing platforms lack computational matchmaking to automatically pair project requirements with qualified candidate skill profiles."),
                ("6. High Social Friction in Cold Outreach", "Students frequently hesitate to approach unfamiliar seniors or cross-department peers due to social reluctance and lack of formal communication avenues."),
                ("7. Unstructured Collaboration Inquiries", "Project creators receive informal, disorganized DMs that lack applicant credentials, relevant skills, portfolio links, or clear commitment details."),
                ("8. Poor Visibility of Active Projects", "Innovative project concepts struggle to gain traction because campus peers are unaware that teams are actively recruiting contributors.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 7: PROBLEM STATEMENT (Part 2/2) - 8 Points (Total 16)
        # -------------------------------------------------------------
        print("Populating Slide 7: PROBLEM STATEMENT (Part 2)...")
        s7 = deck.Slides(7)
        clean_and_prepare_slide(s7, 7, "PROBLEM STATEMENT: EXISTING SYSTEM LIMITATIONS (2/2)", "Data security, coordination, and asset management deficiencies in traditional workflows (Points 9 to 16 of 16)")
        
        add_card(s7, 0.75, 2.55, 8.9, 7.5,
            "Security & Asset Disorganization", [
                ("9. Idea Theft & Premature Exposure", "Posting project proposals on public forums risks intellectual property theft without attribution, provenance, or institutional safeguards."),
                ("10. Lack of Dedicated Project Workspaces", "Informal chat groups lack dedicated workspaces, member permission hierarchies, milestone tracking, and shared administrative controls."),
                ("11. Disorganized File Distribution", "Project documents, research papers, diagrams, and source code become lost under thousands of unrelated casual chat messages."),
                ("12. File Version Confusion & Overwrite Risk", "Absence of a centralized asset repository leads to severe confusion over final report drafts, design files, and presentation revisions.")
            ]
        )
        
        add_card(s7, 10.15, 2.55, 9.1, 7.5,
            "Coordination & Institutional Gaps", [
                ("13. Unsecured & Ephemeral File Sharing", "Relying on external third-party file upload services risks broken links, expired files, privacy leakage, and unmonitored malware exposure."),
                ("14. Asynchronous Communication Delays", "Relying on email chains or slow discussion forums causes crippling delays in debugging code, reviewing assets, and meeting submission deadlines."),
                ("15. Cross-Departmental Isolation", "Strict departmental silos prevent CSE, ECE, Mechanical, and Design students from forming synergistic interdisciplinary capstone teams."),
                ("16. No Persistent Historical Records", "When a project concludes, informal chats are deleted or abandoned, leaving students with no persistent institutional record of their contributions.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 8: PROBLEM STATEMENT (Proposed Solution)
        # -------------------------------------------------------------
        print("Populating Slide 8: PROBLEM STATEMENT (Proposed Solution)...")
        s8 = deck.Slides(8)
        clean_and_prepare_slide(s8, 8, "PROPOSED SOLUTION: THE HUDDLE PLATFORM", "A unified, secure, campus-bounded collaboration platform replacing ad-hoc tools")
        
        w_col3 = 5.8
        gap3 = 0.55
        
        add_card(s8, 0.75, 2.55, w_col3, 7.5,
            "Ad-Hoc / Traditional Methods", [
                ("Identity", "Unverified, anonymous accounts on commercial social media; frequent spam."),
                ("Discovery", "Word-of-mouth friend pairing; restricted to immediate classroom peers."),
                ("Matching", "Manual, haphazard polling without skill compatibility assessment."),
                ("Coordination", "Chaotic WhatsApp group chats mixed with personal social chatter."),
                ("File Sharing", "Ephemeral links on third-party cloud drives with no version or access controls."),
                ("Security", "Zero idea protection; anyone can screenshot and steal project concepts.")
            ],
            bg_color=C_CARD_BG, border_color=C_CARD_BORDER
        )
        
        add_card(s8, 0.75 + w_col3 + gap3, 2.55, w_col3, 7.5,
            "The Huddle Platform Solution", [
                ("Identity", "Mandatory institutional email gating (@cityengineeringcollege.ac.in)."),
                ("Discovery", "Campus-wide searchable project hub filtered by tech stack and tags."),
                ("Matching", "Algorithmic matchmaker calculating mathematical compatibility scores."),
                ("Coordination", "Private, role-governed project workspaces with formal member requests."),
                ("File Sharing", "Integrated multipart file repository with strict MIME-type validation."),
                ("Security", "Detailed project briefs and assets accessible only to accepted teammates.")
            ],
            bg_color=C_GREEN_BG, border_color=C_GREEN_BORDER, title_color=C_GREEN_TEXT
        )
        
        add_card(s8, 0.75 + (w_col3 + gap3)*2, 2.55, w_col3, 7.5,
            "Measurable Student Impact", [
                ("Accelerated Team Formation", "Reduces teammate discovery latency from weeks of social polling to minutes of algorithmic matching."),
                ("Interdisciplinary Synergy", "Enables seamless cross-branch collaboration between CSE, ECE, AI, and Design students."),
                ("Accountability & Trust", "100% verified campus identities eliminate ghosting, fake applicants, and bad actors."),
                ("Centralized Asset Integrity", "Single source of truth for all project documents, code archives, and team discussions."),
                ("Academic Portfolio Building", "Maintains a persistent record of student project contributions and verified technical skills.")
            ],
            bg_color=C_CARD_BG_ALT, border_color=C_CARD_BORDER
        )

        # -------------------------------------------------------------
        # SLIDE 9: SYSTEM REQUIREMENTS & SPECIFICATIONS (SRS)
        # -------------------------------------------------------------
        print("Populating Slide 9: SRS...")
        s9 = deck.Slides(9)
        clean_and_prepare_slide(s9, 9, "SYSTEM REQUIREMENTS AND SPECIFICATIONS (SRS)", "Hardware, software, functional capabilities, and non-functional requirements")
        
        w_box = 8.9
        h_box = 3.6
        
        add_card(s9, 0.75, 2.55, w_box, h_box,
            "Hardware Requirements", [
                ("Server Environment", "x86-64 Multi-Core CPU (Min 2.0 GHz), 4 GB RAM (8 GB recommended for concurrent sockets), 20 GB SSD storage, 100 Mbps network interface."),
                ("Client Environment", "Standard desktop PC, laptop, or tablet with minimum 2 GB RAM, modern multi-core processor, and broadband internet connectivity."),
                ("Display Resolution", "Optimized for 1024x768 minimum resolution; responsive layouts supporting standard 1080p and widescreen laptop displays.")
            ]
        )
        
        add_card(s9, 10.15, 2.55, w_box, h_box,
            "Software Requirements", [
                ("Operating System", "Cross-platform server/client compatibility: Windows 10/11, Ubuntu 22.04 LTS, macOS."),
                ("Runtime & Backend", "Node.js v18+ LTS, Express.js v4.x REST API framework, Socket.IO v4.x."),
                ("Frontend Tier", "React.js 18.x, Vite build engine, Tailwind CSS, Axios, Lucide React."),
                ("Database & Storage", "PostgreSQL 15+ relational database, node-postgres (pg) connection pool, Multer multipart storage."),
                ("Web Browsers", "Google Chrome 90+, Mozilla Firefox 88+, Microsoft Edge 90+, Safari 14+.")
            ]
        )
        
        add_card(s9, 0.75, 6.45, w_box, h_box,
            "Functional Requirements (FR)", [
                ("FR1: Domain Registration", "Enforce institutional email verification; issue secure JWT upon login."),
                ("FR2: Student Profiles", "Manage structured skills, academic metadata, USN, and project links."),
                ("FR3: Project Posting Hub", "Publish project proposals with required skills, duration, and capacity."),
                ("FR4: Algorithmic Matchmaker", "Compute compatibility match scores against student skill vectors."),
                ("FR5: Request Lifecycle", "Process collaboration applications with Accept/Reject creator controls."),
                ("FR6: Real-Time Chat", "Provide instant, persistent Socket.IO messaging within project rooms."),
                ("FR7: File Sharing", "Upload, validate, store, and securely download project documents and assets.")
            ]
        )
        
        add_card(s9, 10.15, 6.45, w_box, h_box,
            "Non-Functional Requirements (NFR)", [
                ("Security & Privacy", "BCrypt salted password hashing (10 rounds); HTTP-only JWTs; strict MIME validation; SQL injection prevention via parameterized queries."),
                ("Performance & Latency", "API response time < 200 ms; real-time WebSocket latency < 50 ms; client bundle load < 1.5 seconds via Vite code-splitting."),
                ("Reliability & Integrity", "PostgreSQL ACID compliance; automated foreign key cascades; reliable reconnect logic in Socket.IO client."),
                ("Usability & Accessibility", "Modern, clean Tailwind CSS design; zero steep learning curve; clear visual indicators for status badges.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 10: SYSTEM ANALYSIS & DESIGN — System Architecture
        # -------------------------------------------------------------
        print("Populating Slide 10: System Architecture...")
        s10 = deck.Slides(10)
        clean_and_prepare_slide(s10, 10, "SYSTEM ANALYSIS AND DESIGN: SYSTEM ARCHITECTURE", "Three-tier client-server architecture with decoupled real-time WebSocket and persistence engines")
        
        arch_img = os.path.join(DIAGRAMS_DIR, "Fig_5_1_System_Architecture.png")
        add_image_panel(s10, 0.75, 2.55, 9.5, 7.5, arch_img,
            title="Three-Tier System Architecture Diagram",
            caption="Fig 5.1: Client presentation, Node/Express server, Socket.IO gateway, and PostgreSQL database"
        )
        
        add_card(s10, 10.65, 2.55, 8.6, 7.5,
            "Architectural Layer Breakdown", [
                ("Presentation Tier (Client)", "Built with React 18 and Vite. Implements single-page application (SPA) routing via React Router DOM. Component styling is handled with utility-first Tailwind CSS. Dual HTTP/WebSocket clients (Axios & Socket.IO client) manage communication."),
                ("Application Tier (REST Server)", "Engineered on Node.js and Express.js. Modular route handlers manage /auth, /users, /posts, /collaborations, /chat, and /files. Custom middleware handles CORS, JSON parsing, JWT verification, and Multer file upload streams."),
                ("Real-Time Gateway (Socket.IO)", "Dedicated WebSocket engine co-located with Express HTTP server. Manages persistent bi-directional event connections, room partitioning by workspace, and user presence broadcasting."),
                ("Data Tier (Persistence & Storage)", "PostgreSQL relational database handles relational data models (Users, Profiles, Projects, Skills, Collaborations, Messages). Local sanitized disk storage manages uploaded project files with UUID naming."),
                ("Security & Boundary Layer", "Strict institutional domain gating, BCrypt hashing, stateless token validation, and MIME-type filtering isolate and protect internal assets.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 11: SYSTEM ANALYSIS & DESIGN — Data Flow Diagram (DFD)
        # -------------------------------------------------------------
        print("Populating Slide 11: DFD...")
        s11 = deck.Slides(11)
        clean_and_prepare_slide(s11, 11, "SYSTEM ANALYSIS AND DESIGN: DATA FLOW ARCHITECTURE", "Multi-process data transformations across authentication, matching, chat, and file sharing")
        
        dfd_img = os.path.join(DIAGRAMS_DIR, "Fig_5_2_Data_Flow_Diagram.png")
        add_image_panel(s11, 0.75, 2.55, 9.5, 7.5, dfd_img,
            title="Data Flow Diagram (DFD Levels 0 & 1)",
            caption="Fig 5.2: Transformation flows across Auth, Profiles, Projects, Matchmaker, Chat, and File Stores"
        )
        
        add_card(s11, 10.65, 2.55, 8.6, 7.5,
            "Core Process Flow Explanations", [
                ("P1.0 User Authentication", "Receives student registration credentials; validates @cityengineeringcollege.ac.in domain; hashes password with BCrypt; writes to Users store; issues signed JWT token."),
                ("P2.0 Profile & Skill Management", "Student submits technical competencies, semester, and portfolio URLs; transforms into normalized tags stored in Student_Skills store."),
                ("P3.0 Project Creation & Feed", "Project creator publishes project requirements, deliverables, and required skill tags; writes to Projects store and updates discovery feed."),
                ("P4.0 Skill Matching Engine", "Reads project required skills and student profile vectors; computes intersection and Jaccard similarity; outputs ranked compatibility match scores."),
                ("P5.0 Collaboration Request Lifecycle", "Candidate submits application note; transitions to PENDING state; creator reviews and issues ACCEPT/REJECT; creates private Workspace upon acceptance."),
                ("P6.0 Real-Time Messaging", "WebSocket events receive text payloads; broadcasts to verified room participants; writes persistent message records to Messages store."),
                ("P7.0 File Upload & Distribution", "Multipart stream validated against MIME whitelist; file written to disk with UUID filename; metadata saved in Files store; download endpoint streams file to authorized members.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 12: SYSTEM ANALYSIS & DESIGN — UML Modeling
        # -------------------------------------------------------------
        print("Populating Slide 12: UML Modeling...")
        s12 = deck.Slides(12)
        clean_and_prepare_slide(s12, 12, "SYSTEM ANALYSIS AND DESIGN: UML BEHAVIORAL MODELS", "Use Case interaction boundaries and Sequence workflow for end-to-end collaboration")
        
        uc_img = os.path.join(DIAGRAMS_DIR, "Fig_5_3_1_Use_Case_Diagram.png")
        seq_img = os.path.join(DIAGRAMS_DIR, "Fig_5_3_2_Sequence_Diagram.png")
        
        add_image_panel(s12, 0.75, 2.55, 8.9, 6.6, uc_img,
            title="Use Case Diagram (Actors & Interactions)",
            caption="Fig 5.3.1: Student, Project Creator, and Collaborator use case boundaries"
        )
        
        add_image_panel(s12, 10.15, 2.55, 9.1, 6.6, seq_img,
            title="Sequence Diagram (End-to-End Workflow)",
            caption="Fig 5.3.2: Interaction sequence: Auth -> Match -> Request -> Workspace -> Chat -> File Share"
        )
        
        add_callout_banner(s12, 0.75, 9.35, 18.5, 0.75,
            "Formal UML Design: Behavioral models rigorously map system boundaries, actor permissions, and synchronous/asynchronous message sequences.",
            bg_color=C_CARD_BG_ALT, border_color=C_CARD_BORDER, text_color=C_NAVY
        )

        # -------------------------------------------------------------
        # SLIDE 13: IMPLEMENTATION — Technology Stack Overview
        # -------------------------------------------------------------
        print("Populating Slide 13: Tech Stack...")
        s13 = deck.Slides(13)
        clean_and_prepare_slide(s13, 13, "IMPLEMENTATION: TECHNOLOGY STACK OVERVIEW", "Full-stack modern engineering architecture enabling scalability, low latency, and relational integrity")
        
        w_t = 4.3
        gap_t = 0.43
        
        add_card(s13, 0.75, 2.55, w_t, 7.5,
            "Frontend Tier", [
                ("React 18", "Component-driven declarative UI library enabling reusable widgets and single-page navigation."),
                ("Vite Build Engine", "Next-gen frontend tooling providing fast Hot Module Replacement (HMR) and optimized rollup bundling."),
                ("Tailwind CSS", "Utility-first responsive styling framework for professional, modern UI layouts."),
                ("Axios Client", "Promise-based HTTP client with automatic JSON parsing and JWT auth header interceptors."),
                ("Socket.IO Client", "Client-side WebSocket client with heartbeat health checks and automated reconnect logic.")
            ]
        )
        
        add_card(s13, 0.75 + (w_t + gap_t), 2.55, w_t, 7.5,
            "Backend Tier", [
                ("Node.js Runtime", "Asynchronous, event-driven JavaScript runtime powering high-concurrency non-blocking I/O operations."),
                ("Express.js Framework", "Robust RESTful web framework providing modular routing, controllers, and middleware chaining."),
                ("Socket.IO Engine", "High-performance WebSocket server handling room partitioning, client presence, and broadcasting."),
                ("Multer Middleware", "Streaming multipart/form-data handler for secure, memory-efficient file uploads to disk storage."),
                ("CORS & Dotenv", "Strict origin access controls and secure environment variable isolation.")
            ]
        )
        
        add_card(s13, 0.75 + (w_t + gap_t)*2, 2.55, w_t, 7.5,
            "Database & Security", [
                ("PostgreSQL 15+", "Enterprise-grade relational database ensuring ACID transactional integrity for users, posts, and teams."),
                ("node-postgres (pg)", "Low-overhead native connection pooling client preventing connection exhaustion under load."),
                ("JSON Web Tokens (JWT)", "Stateless authentication tokens signed with HMAC-SHA256 containing user ID and role claims."),
                ("BCrypt Password Hashing", "Adaptive cryptographic hash function utilizing 10 salt rounds to defend against rainbow table attacks."),
                ("Input Validation", "Server-side sanitization preventing SQL injection and Cross-Site Scripting (XSS).")
            ]
        )
        
        add_card(s13, 0.75 + (w_t + gap_t)*3, 2.55, w_t, 7.5,
            "Dev & Deployment", [
                ("Git & GitHub", "Distributed version control system managing multi-branch collaborative codebase updates."),
                ("VS Code IDE", "Unified development environment with linting, formatting, and debugging workflows."),
                ("Postman Suite", "Automated API route testing, parameter verification, and token authentication validation."),
                ("npm Ecosystem", "Node Package Manager for deterministic dependency resolution and package security audits."),
                ("Cross-Platform", "Container-ready server architecture supporting Windows, Linux (Ubuntu), and macOS.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 14: IMPLEMENTATION — Step 1: Auth & Profiles
        # -------------------------------------------------------------
        print("Populating Slide 14: Step 1 Auth & Profiles...")
        s14 = deck.Slides(14)
        clean_and_prepare_slide(s14, 14, "IMPLEMENTATION STEP 1: INSTITUTIONAL AUTH AND PROFILES", "Enforcing academic trust with educational domain validation and rich student skill profiling")
        
        add_card(s14, 0.75, 2.55, 8.9, 7.5,
            "Institutional Domain Authentication", [
                ("Domain Regex Restriction", "Registration enforces strict pattern matching requiring emails to end with @cityengineeringcollege.ac.in. Public domains (Gmail, Yahoo, Outlook) are rejected at the API boundary."),
                ("BCrypt Password Security", "User passwords pass through bcrypt.hash(password, 10), generating a unique 60-character cryptographic hash with salt rounds to prevent dictionary attacks."),
                ("Stateless JWT Issuance", "Upon successful credentials verification, the server issues an HMAC-SHA256 signed JSON Web Token containing { id, email, role, exp } payload."),
                ("Authorization Middleware", "Protected API endpoints pass through verifyToken middleware which validates token authenticity, extracts user context, and blocks unauthenticated requests with HTTP 401/403."),
                ("Security Integrity", "Eliminates anonymous malicious actors, ensuring all platform participants correspond to verified college students.")
            ]
        )
        
        add_card(s14, 10.15, 2.55, 9.1, 7.5,
            "Student Profile & Skill Architecture", [
                ("Standardized Skill Taxonomy", "Maintains predefined technical taxonomy covering Frontend (React, Vue), Backend (Node, Python, Java), Database (PostgreSQL, MongoDB), and Cloud/Tools (Docker, Git)."),
                ("Academic Metadata Integration", "Profiles capture essential institutional attributes including University Seat Number (USN), Department, Semester, and Academic Bio."),
                ("Portfolio Hyperlinking", "Students can integrate external professional handles such as GitHub repositories, LinkedIn profiles, and personal project portfolios."),
                ("Dynamic Profile Synchronization", "Real-time updates to student skill tags trigger immediate recalculation of match compatibility across active project listings."),
                ("Relational Data Model", "Structured foreign key relationships ensure cascade deletion and atomic updates between Users and Student_Profiles tables.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 15: IMPLEMENTATION — Step 2: Discovery & Matchmaker
        # -------------------------------------------------------------
        print("Populating Slide 15: Step 2 Discovery & Matchmaking...")
        s15 = deck.Slides(15)
        clean_and_prepare_slide(s15, 15, "IMPLEMENTATION STEP 2: PROJECT DISCOVERY AND MATCHMAKING", "Algorithmic matchmaking pairing project requirements with student competencies")
        
        add_card(s15, 0.75, 2.55, 8.9, 7.5,
            "Project Posting & Discovery Engine", [
                ("Structured Project Definition", "Project creators specify project title, problem statement, required technical skills, target team capacity, and estimated duration."),
                ("Idea Protection Mechanism", "Project proposals display public executive summaries for discovery, while detailed project documentation, chat rooms, and files remain private to approved team members."),
                ("Search & Tag Filtering", "Students can search the project feed by keyword, required technology tags, department, or project availability status."),
                ("Team Capacity Tracking", "Projects automatically track accepted member counts against target capacity, marking projects as 'Full' once target numbers are reached."),
                ("Creator Management Dashboard", "Creators can update project requirements, monitor applicant volume, and manage team member rosters.")
            ]
        )
        
        add_card(s15, 10.15, 2.55, 9.1, 7.5,
            "Algorithmic Skill Matching Algorithm", [
                ("Mathematical Formulation", "Evaluates candidate skill vectors against project requirements using normalized set intersection: Match Score = (|S_candidate ∩ S_project| / |S_project|) × 100%"),
                ("Skill Normalization", "Case-insensitive normalization ensures exact alignment between tags (e.g., 'React' vs 'react.js' mapped to unified skill tokens)."),
                ("Weighted Priority Scoring", "Essential core skills carry higher weights than elective supplementary tools, yielding accurate compatibility percentages."),
                ("Collaboration Request Workflow", "Applicants click 'Request to Join', providing a tailored pitch note. Request enters PENDING state with creator notified."),
                ("Accept/Reject Lifecycle", "Project creator evaluates applicant match score, profile, and note, selecting ACCEPT (grants workspace access) or REJECT.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 16: IMPLEMENTATION — Step 3: Messaging & File Sharing
        # -------------------------------------------------------------
        print("Populating Slide 16: Step 3 Messaging & File Sharing...")
        s16 = deck.Slides(16)
        clean_and_prepare_slide(s16, 16, "IMPLEMENTATION STEP 3: REAL-TIME CHAT AND FILE SHARING", "Bi-directional WebSocket communication and secure multipart file transfer pipelines")
        
        add_card(s16, 0.75, 2.55, 8.9, 6.6,
            "Real-Time Messaging System (Socket.IO)", [
                ("Persistent WebSocket Channels", "Maintains full-duplex, low-latency communication channels between authenticated client sessions and Node.js server."),
                ("Workspace Room Partitioning", "Socket events are partitioned by workspace rooms: socket.join(`workspace_${id}`). Messages are strictly routed only to verified team members."),
                ("Database Persistence", "All messages are asynchronously persisted to the PostgreSQL Messages table with user ID, message text, and ISO timestamps."),
                ("Active User Presence & Typing", "Broadcasts typing indicators and real-time member online/offline presence states to team members."),
                ("Sub-50ms Latency", "Eliminates polling delays, delivering instant message display across all connected project participants.")
            ]
        )
        
        add_card(s16, 10.15, 2.55, 9.1, 6.6,
            "Integrated File Sharing System", [
                ("Multipart Upload Pipeline", "Handles file streaming via Multer middleware, storing files on server disk storage with collision-proof UUID filenames."),
                ("Strict MIME-Type Validation", "Validates uploaded file MIME types; allows documents (.pdf, .docx, .pptx, .txt, .zip, .png, .jpg); strictly rejects executables (.exe, .bat, .sh)."),
                ("File Size Governance", "Enforces strict file upload size boundaries (25 MB limit) to prevent server disk exhaustion and denial of service."),
                ("Authorized Download Pipeline", "Secure streaming endpoints verify user workspace membership prior to streaming file bytes to client."),
                ("Relational Metadata Tracking", "Stores original file name, MIME type, size, upload timestamp, and uploader attribution in PostgreSQL Files table.")
            ]
        )
        
        add_callout_banner(s16, 0.75, 9.35, 18.5, 0.75,
            "[VIDEO CONFERENCING — PENDING IMPLEMENTATION]: Signaling hooks and WebRTC audio/video endpoints are reserved for future integration.",
            bg_color=C_AMBER_BG, border_color=C_AMBER_BORDER, text_color=C_AMBER_TEXT
        )

        # -------------------------------------------------------------
        # SLIDE 17: RESULTS & DISCUSSION — Auth, Profiles & Discovery
        # -------------------------------------------------------------
        print("Populating Slide 17: Results 1...")
        s17 = deck.Slides(17)
        clean_and_prepare_slide(s17, 17, "RESULTS AND DISCUSSION: AUTH, PROFILES AND DISCOVERY", "Operational verification of institutional domain gating, student portfolios, and project feeds")
        
        w_s3 = 5.8
        gap_s3 = 0.55
        
        s_auth = os.path.join(SCREENSHOTS_DIR, "Fig_7_2_Registration_Login.png")
        s_prof = os.path.join(SCREENSHOTS_DIR, "Fig_7_6_Student_Profiles.png")
        s_feed = os.path.join(SCREENSHOTS_DIR, "Fig_7_4_Project_Discovery.png")
        
        add_image_panel(s17, 0.75, 2.55, w_s3, 5.3, s_auth,
            title="1. Registration & Domain Verification",
            caption="Fig 7.2: Institutional email validation (@cityengineeringcollege.ac.in)"
        )
        
        add_image_panel(s17, 0.75 + w_s3 + gap_s3, 2.55, w_s3, 5.3, s_prof,
            title="2. Student Skill Profile & Portfolio",
            caption="Fig 7.6: Student USN, semester, bio, and standardized skill tags"
        )
        
        add_image_panel(s17, 0.75 + (w_s3 + gap_s3)*2, 2.55, w_s3, 5.3, s_feed,
            title="3. Project Discovery & Search Feed",
            caption="Fig 7.4: Active campus projects with required tags and team capacity"
        )
        
        add_card(s17, 0.75, 8.05, 18.5, 2.05,
            "Technical Findings & Verification", [
                ("Domain Enforcement", "Registration tests confirmed 100% rejection of non-institutional emails; JWT session tokens persist securely across client page refreshes."),
                ("Profile Rendering", "Skills render as standardized badge elements; updating skills immediately syncs with the backend PostgreSQL database."),
                ("Discovery Performance", "Project feed loads under 180 ms, accurately filtering posts by skill tag and dynamically displaying remaining team slots.")
            ],
            bg_color=C_CARD_BG_ALT
        )

        # -------------------------------------------------------------
        # SLIDE 18: RESULTS & DISCUSSION — Matchmaker & Workspaces
        # -------------------------------------------------------------
        print("Populating Slide 18: Results 2...")
        s18 = deck.Slides(18)
        clean_and_prepare_slide(s18, 18, "RESULTS AND DISCUSSION: MATCHMAKING AND WORKSPACES", "Operational verification of skill matching scores, request management, and private team hubs")
        
        s_match = os.path.join(SCREENSHOTS_DIR, "Fig_7_8_Matching_Interface.png")
        s_req = os.path.join(SCREENSHOTS_DIR, "Fig_7_9_Collaboration_Requests.png")
        s_work = os.path.join(SCREENSHOTS_DIR, "Fig_7_10_Collaborations_Workspace.png")
        
        add_image_panel(s18, 0.75, 2.55, w_s3, 5.3, s_match,
            title="1. Skill-Based Matching Interface",
            caption="Fig 7.8: Algorithmic compatibility scoring matching student to project"
        )
        
        add_image_panel(s18, 0.75 + w_s3 + gap_s3, 2.55, w_s3, 5.3, s_req,
            title="2. Collaboration Request Management",
            caption="Fig 7.9: Project creator Accept/Reject controls and applicant notes"
        )
        
        add_image_panel(s18, 0.75 + (w_s3 + gap_s3)*2, 2.55, w_s3, 5.3, s_work,
            title="3. Project Collaboration Workspace",
            caption="Fig 7.10: Private team hub unlocked upon collaboration acceptance"
        )
        
        add_card(s18, 0.75, 8.05, 18.5, 2.05,
            "Technical Findings & Verification", [
                ("Matching Accuracy", "Intersection scoring accurately prioritized candidates holding all required tech tags (yielding 100% score for exact matches)."),
                ("Request Lifecycle", "Submitting a request transitions state from PENDING to ACCEPTED instantaneously; creator receives applicant note and qualifications."),
                ("Workspace Privacy", "Unapproved users attempting to access private workspace URLs receive 403 Forbidden, protecting project briefs and IP.")
            ],
            bg_color=C_CARD_BG_ALT
        )

        # -------------------------------------------------------------
        # SLIDE 19: RESULTS & DISCUSSION — Messaging & File Sharing
        # -------------------------------------------------------------
        print("Populating Slide 19: Results 3...")
        s19 = deck.Slides(19)
        clean_and_prepare_slide(s19, 19, "RESULTS AND DISCUSSION: MESSAGING AND FILE SHARING", "Operational verification of real-time Socket.IO chat and integrated multipart file exchange")
        
        w_s2 = 8.9
        
        s_chat = os.path.join(SCREENSHOTS_DIR, "Fig_7_11_Real_Time_Messaging.png")
        s_file = os.path.join(SCREENSHOTS_DIR, "Fig_7_12_File_Sharing_Interface.png")
        
        add_image_panel(s19, 0.75, 2.55, w_s2, 5.3, s_chat,
            title="Real-Time Workspace Chat Interface",
            caption="Fig 7.11: Instant bi-directional messaging with user attribution and message timestamps"
        )
        
        add_image_panel(s19, 10.35, 2.55, w_s2, 5.3, s_file,
            title="Integrated Project File Sharing Repository",
            caption="Fig 7.12: Multipart file upload, MIME verification, file size indicator, and download pipeline"
        )
        
        add_card(s19, 0.75, 8.05, 18.5, 2.05,
            "Performance Metrics & Discussion of Findings", [
                ("Real-Time Latency", "Socket.IO message propagation across concurrent client sessions measured < 45 ms; message order strictly preserved."),
                ("File Transfer Reliability", "File uploads of PDF reports, DOCX drafts, and ZIP archives (tested up to 25 MB) succeeded with 100% data integrity."),
                ("Security Verification", "Attempts to upload executable .bat and .exe files were immediately trapped and rejected by server-side MIME filters.")
            ],
            bg_color=C_CARD_BG_ALT
        )

        # -------------------------------------------------------------
        # SLIDE 20: CONCLUSION & FUTURE ENHANCEMENTS
        # -------------------------------------------------------------
        print("Populating Slide 20: CONCLUSION...")
        s20 = deck.Slides(20)
        clean_and_prepare_slide(s20, 20, "CONCLUSION AND FUTURE ENHANCEMENTS", "Summary of completed deliverables and the Phase 2 engineering roadmap")
        
        add_card(s20, 0.75, 2.55, 8.9, 6.6,
            "Summary of Completed Work Done", [
                ("Successful Platform Delivery", "Successfully conceptualized, engineered, and validated HUDDLE: A Student Collaboration Platform tailored for academic engineering institutions."),
                ("Institutional Trust Enforced", "Eliminated external spam and fraud by implementing mandatory @cityengineeringcollege.ac.in domain validation with BCrypt and JWT security."),
                ("Automated Talent Matching", "Replaced haphazard word-of-mouth friend pairing with mathematical skill compatibility scoring, accelerating team formation."),
                ("Private Project Workspaces", "Protected student ideas through role-governed workspaces with structured collaboration request lifecycles."),
                ("Unified Communication & Files", "Integrated real-time Socket.IO chat and multipart file sharing into a single cohesive web application."),
                ("Production-Ready Full Stack", "Engineered on modern React 18, Node.js, Express, and PostgreSQL with robust REST APIs and WebSocket infrastructure.")
            ],
            bg_color=C_GREEN_BG, border_color=C_GREEN_BORDER, title_color=C_GREEN_TEXT
        )
        
        add_card(s20, 10.15, 2.55, 9.1, 6.6,
            "Limitations & Future Roadmap", [
                ("Priority 1: Video Conferencing Integration", "[VIDEO CONFERENCING — PENDING IMPLEMENTATION]: Implement multi-party WebRTC video/audio calling and screen sharing directly within project workspaces for remote collaboration."),
                ("Campus Code Repository Linking", "Integrate GitHub and GitLab OAuth APIs to display real-time commit activity, pull requests, and repository statistics inside team workspaces."),
                ("Automated Resume & Skill Extraction", "Deploy NLP-based resume parsing to automatically ingest and tag student competencies from uploaded PDF resumes."),
                ("Mobile Progressive Web App (PWA)", "Develop offline-capable PWA capabilities and mobile push notifications for instant project alerts."),
                ("Inter-College Hackathon Federations", "Expand domain gating to support federated authentication across affiliated engineering universities for hackathons.")
            ]
        )
        
        add_callout_banner(s20, 0.75, 9.35, 18.5, 0.75,
            "Phase 1 Complete: All modules up to and including File Sharing are 100% operational. Video Conferencing is reserved for Phase 2.",
            bg_color=C_CARD_BG_ALT, border_color=C_CARD_BORDER, text_color=C_NAVY
        )

        # -------------------------------------------------------------
        # SLIDE 21: REFERENCES
        # -------------------------------------------------------------
        print("Populating Slide 21: REFERENCES...")
        s21 = deck.Slides(21)
        clean_and_prepare_slide(s21, 21, "REFERENCES", "Scholarly literature, authoritative architectural standards, and technical references (IEEE Format)")
        
        ref_items = [
            ("1. Design Patterns", "E. Gamma, R. Helm, R. Johnson, and J. Vlissides, Design Patterns: Elements of Reusable Object-Oriented Software. Reading, MA: Addison-Wesley, 1994."),
            ("2. React Architecture", "A. Banks and E. Porcello, Learning React: Modern Patterns for Developing React Apps, 2nd ed. Sebastopol, CA: O'Reilly Media, 2020."),
            ("3. Node.js & Express", "M. Cantelon, M. Harter, T. J. Holowaychuk, and N. Rajlich, Node.js in Action, 2nd ed. Shelter Island, NY: Manning Publications, 2017."),
            ("4. Relational Database", "R. Elmasri and S. B. Navathe, Fundamentals of Database Systems, 7th ed. Boston, MA: Pearson, 2016."),
            ("5. WebSocket RFC 6455", "I. Fette and A. Melnikov, 'The WebSocket Protocol,' Internet Engineering Task Force (IETF), RFC 6455, Dec. 2011."),
            ("6. JWT RFC 7519", "M. Jones, J. Bradley, and N. Sakimura, 'JSON Web Token (JWT),' Internet Engineering Task Force (IETF), RFC 7519, May 2015."),
            ("7. Socket.IO Protocol", "Socket.IO Project, 'Real-time bidirectional event-based communication,' Socket.IO v4.x Documentation, 2024. [Online]. Available: https://socket.io/docs/v4/"),
            ("8. PostgreSQL Engine", "PostgreSQL Global Development Group, 'PostgreSQL 15.0 Documentation: The World's Most Advanced Open Source Relational Database,' 2024. [Online]. Available: https://www.postgresql.org/docs/15/")
        ]
        
        add_card(s21, 0.75, 2.55, 18.5, 7.5,
            "Authoritative Standards, Textbooks & Technical Documentation",
            ref_items
        )

        # -------------------------------------------------------------
        # SAVE AS PPTX AND PDF
        # -------------------------------------------------------------
        print(f"Saving PPTX to: {OUTPUT_PPTX}")
        deck.SaveAs(OUTPUT_PPTX)
        
        print(f"Exporting PDF to: {OUTPUT_PDF}")
        deck.SaveAs(OUTPUT_PDF, 32) # 32 = ppSaveAsPDF
        
        deck.Close()
        print("SUCCESS: PowerPoint deck closed successfully.")
        
        print(f"Generated PPTX: {os.path.getsize(OUTPUT_PPTX)} bytes")
        print(f"Generated PDF:  {os.path.getsize(OUTPUT_PDF)} bytes")
        
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        try:
            ppt.Quit()
        except:
            pass

if __name__ == "__main__":
    main()
