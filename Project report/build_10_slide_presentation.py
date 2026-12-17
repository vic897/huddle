"""
build_10_slide_presentation.py
Revises the Huddle project presentation into EXACTLY 10 SLIDES, strictly following:
- City Engineering College Mini Project PPT Template visual conventions
- Required 10-slide structure from the user request
- Native Microsoft PowerPoint COM automation to ensure 100% visual fidelity and pristine PDF export.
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
C_BLUE_BG = rgb(239, 246, 255)    # Blue 50
C_BLUE_BORDER = rgb(59, 130, 246) # Blue 500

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
                        "research papers", "books", "online resources", "ieee format",
                        "contents", "introduction", "problem statement"
                    ]
                    if any(k in t for k in placeholder_keywords):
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

def add_card(slide, left_in, top_in, width_in, height_in, title, items, bg_color=C_CARD_BG, border_color=C_CARD_BORDER, title_color=C_DARK_BLUE, font_size=13, title_size=16):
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
    tf.MarginTop = pt(0.18)
    tf.MarginBottom = pt(0.18)
    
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
    tr.Font.Size = font_size
    tr.Font.Color.RGB = C_TEXT_DARK
    
    # Format Header
    header = tr.Lines(1, 1)
    header.Font.Name = "Arial"
    header.Font.Size = title_size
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
    
    top_offset = pt(top_in + 0.08)
    img_h = pt(height_in - 0.16)
    
    if title:
        tb = slide.Shapes.AddTextbox(1, pt(left_in + 0.12), pt(top_in + 0.06), pt(width_in - 0.24), pt(0.32))
        tb.TextFrame.MarginLeft = 0
        tb.TextFrame.MarginTop = 0
        p = tb.TextFrame.TextRange
        p.Text = title
        p.Font.Name = "Arial"
        p.Font.Size = 13
        p.Font.Bold = -1
        p.Font.Color.RGB = C_NAVY
        top_offset = pt(top_in + 0.40)
        img_h = pt(height_in - 0.48)
        
    if caption:
        img_h -= pt(0.32)
        
    if os.path.exists(image_path):
        slide.Shapes.AddPicture(
            image_path,
            0, # LinkToFile = False
            -1, # SaveWithDocument = True
            pt(left_in + 0.12),
            top_offset,
            pt(width_in - 0.24),
            img_h
        )
        
    if caption:
        cap_tb = slide.Shapes.AddTextbox(1, pt(left_in + 0.12), pt(top_in + height_in - 0.35), pt(width_in - 0.24), pt(0.30))
        cap_tb.TextFrame.MarginLeft = 0
        cap_tb.TextFrame.MarginTop = 0
        p = cap_tb.TextFrame.TextRange
        p.Text = caption
        p.Font.Name = "Calibri"
        p.Font.Size = 11
        p.Font.Italic = -1
        p.Font.Color.RGB = C_TEXT_MUTED

def add_callout_banner(slide, left_in, top_in, width_in, height_in, text, bg_color=C_AMBER_BG, border_color=C_AMBER_BORDER, text_color=C_AMBER_TEXT, font_size=13):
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
    tf.MarginTop = pt(0.08)
    tf.MarginBottom = pt(0.08)
    
    tr = tf.TextRange
    tr.Text = text
    tr.ParagraphFormat.Alignment = 2 # ppAlignCenter
    tr.Font.Name = "Arial"
    tr.Font.Size = font_size
    tr.Font.Bold = -1
    tr.Font.Color.RGB = text_color

def main():
    print("="*70)
    print("HUDDLE 10-SLIDE MINI PROJECT PRESENTATION GENERATION")
    print("Using Microsoft PowerPoint COM Automation")
    print("="*70)
    
    ppt = win32com.client.Dispatch("PowerPoint.Application")
    try:
        print(f"Opening template: {TEMPLATE_PATH}")
        deck = ppt.Presentations.Open(TEMPLATE_PATH)
        print(f"Template slides count: {deck.Slides.Count} (Must be exactly 10)")
        assert deck.Slides.Count == 10, f"Expected 10 slides in template, got {deck.Slides.Count}"

        # -------------------------------------------------------------
        # SLIDE 1: TITLE SLIDE
        # -------------------------------------------------------------
        print("Building Slide 1: TITLE SLIDE...")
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
                    sh.TextFrame.TextRange.Text = "TEAM MEMBERS:\r\n1. Vinaykumar S Mathpati — USN: 1CE24CS183\r\n2. Vijay L — USN: 1CE24CS180"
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
        # SLIDE 2: PROBLEM STATEMENT
        # -------------------------------------------------------------
        print("Building Slide 2: PROBLEM STATEMENT...")
        s2 = deck.Slides(2)
        clean_and_prepare_slide(s2, 2, "PROBLEM STATEMENT: ACADEMIC COLLABORATION CHALLENGES", "Critical friction in student team formation, skill alignment, and project execution")
        
        w_p2 = 8.9
        h_p2 = 3.6
        
        add_card(s2, 0.75, 2.55, w_p2, h_p2,
            "1. Fragmented Collaboration Platforms", [
                ("Splintered Communication", "Student project teamwork is scattered across WhatsApp, Discord, Telegram, and personal email threads."),
                ("Severe Context Loss", "Disjointed tools cause lost project documents, scattered design decisions, and zero centralized accountability."),
                ("Disorganized Coordination", "Lack of a unified environment leads to confusion over deliverables, meeting schedules, and project milestones.")
            ]
        )
        
        add_card(s2, 10.15, 2.55, w_p2, h_p2,
            "2. Inefficient Teammate Discovery", [
                ("Social Circle Proximity", "Students predominantly form teams within immediate friend circles or single classroom sections."),
                ("Unbalanced Skill Sets", "Proximity pairing produces homogeneous teams lacking complementary competencies (e.g., UI/UX, Backend, Cloud)."),
                ("High Outreach Reluctance", "Social friction and awkwardness prevent students from approaching unfamiliar seniors or cross-department peers.")
            ]
        )
        
        add_card(s2, 0.75, 6.45, w_p2, h_p2,
            "3. Difficulty Identifying Compatible Skills", [
                ("Absence of Central Directory", "Colleges have no centralized platform displaying students' verified technical proficiencies, tools, or past projects."),
                ("Unverified Competency Claims", "Skill self-reporting on informal chat groups is unstandardized, leading to asymmetric team contributions."),
                ("Manual Polling Latency", "Project leaders spend weeks conducting manual inquiries to find peers with required technical capabilities.")
            ]
        )
        
        add_card(s2, 10.15, 6.45, w_p2, h_p2,
            "4. Lack of Centralized Environment & Idea Security", [
                ("Unverified Account Risks", "General-purpose platforms lack institutional trust boundaries, exposing student groups to anonymous spam and unverified peers."),
                ("Idea Theft & Plagiarism Hesitancy", "Students conceal novel project concepts due to fears of idea theft when posted on public social forums."),
                ("Disorganized File Distribution", "Reliance on external third-party cloud links risks broken download links, expired files, and malware exposure.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 3: PROPOSED SOLUTION
        # -------------------------------------------------------------
        print("Building Slide 3: PROPOSED SOLUTION...")
        s3 = deck.Slides(3)
        clean_and_prepare_slide(s3, 3, "PROPOSED SOLUTION: THE HUDDLE PLATFORM", "A centralized, campus-bounded collaboration ecosystem uniting discovery, matching, and execution")
        
        # Top banner
        add_callout_banner(s3, 0.75, 2.55, 18.5, 0.65,
            "Traditional Ad-Hoc Channels (Fragmented, Unverified, Chaotic)  ──►  HUDDLE (Centralized, Verified, Algorithmic, Secure)",
            bg_color=C_CARD_BG_ALT, border_color=C_CARD_BORDER, text_color=C_NAVY, font_size=14
        )
        
        # 5 Columns for 5 Centralized Capabilities
        w_c5 = 3.45
        gap_c5 = 0.31
        top_c5 = 3.40
        h_c5 = 6.00
        
        add_card(s3, 0.75, top_c5, w_c5, h_c5,
            "1. Project Discovery", [
                ("Campus Feed", "Centralized, searchable project repository."),
                ("Tech Tag Filters", "Filter by tech stack, department, and duration."),
                ("Capacity Badges", "Dynamic open/full status indicators."),
                ("Verified Creators", "Authentic student creator metadata.")
            ],
            font_size=12, title_size=15
        )
        
        add_card(s3, 0.75 + (w_c5 + gap_c5), top_c5, w_c5, h_c5,
            "2. Teammate Matching", [
                ("Algorithmic Pairing", "Automated candidate recommendations."),
                ("Dual Weighting", "70% Skill + 30% Availability compatibility."),
                ("Similarity Scoring", "Set intersection matching of skills."),
                ("Ranked Results", "Top-compatible peers surfaced instantly.")
            ],
            font_size=12, title_size=15
        )
        
        add_card(s3, 0.75 + (w_c5 + gap_c5)*2, top_c5, w_c5, h_c5,
            "3. Collaboration", [
                ("Formal Requests", "Application lifecycle with pitch notes."),
                ("Approval Controls", "Creator Accept/Reject authorization."),
                ("Team Workspaces", "Private hubs auto-spawned on acceptance."),
                ("Idea Protection", "Detailed briefs locked to team members.")
            ],
            font_size=12, title_size=15, bg_color=C_BLUE_BG, border_color=C_BLUE_BORDER
        )
        
        add_card(s3, 0.75 + (w_c5 + gap_c5)*3, top_c5, w_c5, h_c5,
            "4. Communication", [
                ("Real-Time Chat", "Low-latency WebSocket bi-directional messaging."),
                ("STOMP Protocol", "Room-partitioned event channels."),
                ("Audit Trail", "PostgreSQL persistent message history."),
                ("Typing & Presence", "Real-time active member indicators.")
            ],
            font_size=12, title_size=15
        )
        
        add_card(s3, 0.75 + (w_c5 + gap_c5)*4, top_c5, w_c5, h_c5,
            "5. File Sharing", [
                ("Multipart Uploads", "Integrated asset & document storage."),
                ("MIME Validation", "Strict validation for PDF, DOCX, ZIP."),
                ("ClamAV Defense", "Real-time stream malware scanning."),
                ("Role Downloads", "Authorized delivery to workspace peers.")
            ],
            font_size=12, title_size=15
        )
        
        # Bottom callout
        add_callout_banner(s3, 0.75, 9.60, 18.5, 0.50,
            "Core Impact: Reduces team formation time from weeks to minutes while enforcing academic trust and protecting student intellectual property.",
            bg_color=C_GREEN_BG, border_color=C_GREEN_BORDER, text_color=C_GREEN_TEXT, font_size=12
        )

        # -------------------------------------------------------------
        # SLIDE 4: CORE FEATURES
        # -------------------------------------------------------------
        print("Building Slide 4: CORE FEATURES...")
        s4 = deck.Slides(4)
        clean_and_prepare_slide(s4, 4, "CORE FEATURES & SYSTEM CAPABILITIES", "Six modular functional pillars engineered for student project collaboration")
        
        w_f6 = 5.8
        gap_f6 = 0.55
        h_f6 = 3.3
        
        # Row 1
        add_card(s4, 0.75, 2.55, w_f6, h_f6,
            "Educational-Domain Authentication", [
                ("Domain Gating", "Mandatory @cityengineeringcollege.ac.in regex filter barring unauthorized public signups."),
                ("Cryptographic Security", "Passwords hashed via BCrypt (10 salt rounds) defending against rainbow tables."),
                ("Stateless Sessions", "HMAC-SHA256 signed JWT tokens verifying student identity on protected API endpoints.")
            ]
        )
        
        add_card(s4, 0.75 + w_f6 + gap_f6, 2.55, w_f6, h_f6,
            "Student Profiles & Skill Taxonomy", [
                ("Categorized Skills", "Standardized technical taxonomy spanning Frontend, Backend, Database, AI/ML, and DevOps."),
                ("Academic Portfolio", "Maintains University Seat Number (USN), department, semester, bio, and external GitHub/LinkedIn links."),
                ("Dynamic Sync", "Profile updates immediately propagate to the matchmaking scoring engine.")
            ]
        )
        
        add_card(s4, 0.75 + (w_f6 + gap_f6)*2, 2.55, w_f6, h_f6,
            "Project Creation & Discovery Hub", [
                ("Structured Briefs", "Creators publish project proposals specifying required skills, target team capacity, and duration."),
                ("Multi-Tag Filters", "Students search open projects by technology tags, department, and vacancy availability."),
                ("Dynamic Badges", "Real-time indicators display open slots and automatically flag full teams.")
            ]
        )
        
        # Row 2
        add_card(s4, 0.75, 6.15, w_f6, h_f6,
            "Tiered Idea Protection", [
                ("Dual Exposure Model", "Public executive summaries enable broad project discovery across campus."),
                ("Granular RBAC", "In-depth technical architecture, milestone deliverables, and code repositories locked to approved members."),
                ("Creator Governance", "Project creator retains exclusive administrative authority over member admissions.")
            ]
        )
        
        add_card(s4, 0.75 + w_f6 + gap_f6, 6.15, w_f6, h_f6,
            "Collaboration Requests & Teams", [
                ("Application Workflow", "Students apply with one click, providing tailored pitch notes and availability commitments."),
                ("Structured Lifecycle", "Requests transition through PENDING, ACCEPTED, and REJECTED states."),
                ("Private Workspaces", "Accepting a candidate automatically provisions an isolated collaboration workspace.")
            ]
        )
        
        add_card(s4, 0.75 + (w_f6 + gap_f6)*2, 6.15, w_f6, h_f6,
            "Messaging & Secure File Sharing", [
                ("Real-Time Channels", "Room-partitioned WebSocket team chat powered by STOMP/SockJS with sub-50ms latency."),
                ("Persistent Archives", "Chat messages securely saved in PostgreSQL with timestamps and user attribution."),
                ("Secure File Transfers", "Multipart file upload with disk storage, strict MIME verification, and ClamAV malware defense.")
            ]
        )
        
        add_callout_banner(s4, 0.75, 9.60, 18.5, 0.50,
            "Integrated System: All six core functional modules operate seamlessly within a single unified web platform.",
            bg_color=C_CARD_BG_ALT, border_color=C_CARD_BORDER, text_color=C_NAVY, font_size=12
        )

        # -------------------------------------------------------------
        # SLIDE 5: MATCHING ALGORITHM
        # -------------------------------------------------------------
        print("Building Slide 5: MATCHING ALGORITHM...")
        s5 = deck.Slides(5)
        clean_and_prepare_slide(s5, 5, "ALGORITHMIC MATCHMAKING ENGINE", "Multi-factor mathematical compatibility scoring connecting project requirements with student competencies")
        
        # Top Formula Banner
        add_callout_banner(s5, 0.75, 2.55, 18.5, 1.15,
            "MATCHING FORMULA:\r\nMatching Score = (0.70 × Skill Score) + (0.30 × Availability Score)\r\n[ Weighting: Skill Compatibility = 70% | Availability Compatibility = 30% ]",
            bg_color=C_BLUE_BG, border_color=C_BLUE_BORDER, text_color=C_NAVY, font_size=15
        )
        
        # Left: Mathematical Formulation
        add_card(s5, 0.75, 3.95, 8.9, 5.5,
            "Mathematical Formulation & Weights", [
                ("1. Skill Score (70% Weight)", "Evaluates the normalized set intersection of candidate technical skills (S_cand) against project required skills (S_req):\r\nSkill Score = (|S_cand ∩ S_req| / |S_req|) × 100"),
                ("Skill Tag Normalization", "Case-insensitive tokenization ensures exact matching between technology tags (e.g., 'React' vs 'react.js' mapped to unified tokens)."),
                ("2. Availability Score (30% Weight)", "Evaluates candidate weekly available hours (H_cand) against project required commitment (H_req):\r\nAvailability Score = min(H_cand / H_req, 1.0) × 100"),
                ("Composite Weighted Score", "Combines both dimensions into a unified 0–100% score: Matching Score = (0.70 × Skill Score) + (0.30 × Availability Score)"),
                ("Real-Time Ranking", "Match scores are computed dynamically upon search, instantly surfacing top-compatible candidates for project creators.")
            ],
            font_size=12, title_size=16
        )
        
        # Right: Concrete Step-by-Step Example
        add_card(s5, 10.15, 3.95, 9.1, 5.5,
            "Concrete Calculation Example", [
                ("Project Requirements", "Target: Mini Project Collaboration\r\nRequired Skills: [Next.js, Spring Boot, PostgreSQL, Docker] (4 skills)\r\nRequired Commitment: 10 hours / week"),
                ("Candidate Profile (Student X)", "Department: CSE (6th Semester)\r\nStudent Skills: [Next.js, Spring Boot, PostgreSQL, Python] (3 matching skills)\r\nStudent Commitment: 10 hours / week available"),
                ("Step 1: Skill Score Computation", "Skill Intersection: {Next.js, Spring Boot, PostgreSQL} = 3 matches\r\nSkill Score = (3 / 4) × 100 = 75.0%"),
                ("Step 2: Availability Score Computation", "Availability Score = (10 / 10) × 100 = 100.0%"),
                ("Step 3: Final Composite Score", "Matching Score = (0.70 × 75.0%) + (0.30 × 100.0%)\r\nMatching Score = 52.5% + 30.0% = 82.5%"),
                ("Evaluator Outcome", "Candidate card prominently renders an 82.5% Compatibility Match Badge, enabling data-driven team formation.")
            ],
            font_size=12, title_size=16, bg_color=C_CARD_BG_ALT
        )
        
        add_callout_banner(s5, 0.75, 9.60, 18.5, 0.50,
            "Algorithmic Advantage: Eliminates guesswork and proximity bias by evaluating actual technical alignment and schedule feasibility.",
            bg_color=C_GREEN_BG, border_color=C_GREEN_BORDER, text_color=C_GREEN_TEXT, font_size=12
        )

        # -------------------------------------------------------------
        # SLIDE 6: SYSTEM ARCHITECTURE & TECHNOLOGY STACK
        # -------------------------------------------------------------
        print("Building Slide 6: SYSTEM ARCHITECTURE & TECH STACK...")
        s6 = deck.Slides(6)
        clean_and_prepare_slide(s6, 6, "SYSTEM ARCHITECTURE & TECHNOLOGY STACK", "Three-tier decoupled client-server architecture with real-time WebSocket and persistence engines")
        
        # Left: Embed Diagram
        arch_img = os.path.join(DIAGRAMS_DIR, "Fig_5_1_System_Architecture.png")
        add_image_panel(s6, 0.75, 2.55, 9.5, 7.3, arch_img,
            title="Three-Tier System Architecture Diagram",
            caption="Fig 6.1: Presentation Tier (Next.js/React), Application Tier (Spring Boot), Data Tier (PostgreSQL), and ClamAV"
        )
        
        # Right: Technology Stack Details
        add_card(s6, 10.65, 2.55, 8.6, 7.3,
            "Technology Stack Specifications", [
                ("Frontend Presentation Tier", "• Next.js 16 & React 19: Server-Side Rendering (SSR) and reactive SPA client.\r\n• Tailwind CSS: Utility-first responsive styling framework.\r\n• SockJS & STOMP Client: WebSocket client with auto-reconnect fallback."),
                ("Backend Application Tier", "• Java & Spring Boot 3: Enterprise asynchronous REST micro-service engine.\r\n• Spring Security: Stateless JWT token validation & domain gating.\r\n• WebSocket Broker: High-concurrency STOMP messaging (/ws, /topic, /app)."),
                ("Database & Persistence Tier", "• PostgreSQL 18: ACID-compliant relational database (27 normalized tables).\r\n• Flyway Migrations: Automated, version-controlled schema evolution (V1–V6).\r\n• Local Sanitized Storage: Collision-proof UUID file naming & SHA-256 hashes."),
                ("File Security & Antivirus", "• ClamAV Daemon: Real-time INSTREAM protocol antivirus inspection.\r\n• MIME Verification: Strict extension & binary header validation blocking .exe/.bat."),
                ("Scope Boundary Status", "• [VIDEO CONFERENCING — PENDING IMPLEMENTATION]: WebRTC signaling hooks architected for Phase 2 integration; strictly excluded from current operational scope.")
            ],
            font_size=11.5, title_size=16
        )

        # -------------------------------------------------------------
        # SLIDE 7: KEY TECHNICAL IMPLEMENTATIONS
        # -------------------------------------------------------------
        print("Building Slide 7: KEY TECHNICAL IMPLEMENTATIONS...")
        s7 = deck.Slides(7)
        clean_and_prepare_slide(s7, 7, "KEY TECHNICAL IMPLEMENTATIONS", "In-depth engineering of security, idea protection, real-time messaging, and malware defense")
        
        w_t4 = 8.9
        h_t4 = 3.6
        
        add_card(s7, 0.75, 2.55, w_t4, h_t4,
            "1. Educational-Domain Authentication & Security", [
                ("Academic Domain Regex Barrier", "Registration enforces pattern matching requiring emails to end with @cityengineeringcollege.ac.in. Commercial domains (Gmail, Yahoo) are blocked at the controller gateway."),
                ("BCrypt Cryptographic Hashing", "Passwords pass through BCrypt with 10 salt rounds, generating unique 60-character salted hashes that resist dictionary and rainbow-table attacks."),
                ("Stateless JWT Authorization", "Upon authentication, issues HMAC-SHA256 signed JSON Web Tokens containing user ID, role, and expiration; validated on every request via Spring Security filter.")
            ]
        )
        
        add_card(s7, 10.15, 2.55, w_t4, h_t4,
            "2. Tiered Project Idea Protection", [
                ("Dual-Level Exposure Architecture", "Public executive summaries ensure broad project discoverability across campus without exposing core implementation IP."),
                ("Granular Role-Based Access (RBAC)", "In-depth technical architecture, milestone deliverables, internal discussions, and code repositories are locked exclusively to approved team members."),
                ("Creator Administrative Governance", "Project creator retains absolute authority to approve/reject collaboration requests, revoke access, and manage project lifecycle states.")
            ]
        )
        
        add_card(s7, 0.75, 6.45, w_t4, h_t4,
            "3. Real-Time Messaging Infrastructure", [
                ("Event-Driven WebSocket Broker", "Full-duplex bi-directional communication engineered with STOMP protocol over SockJS fallback transport, ensuring cross-browser reliability."),
                ("Room-Partitioned Destinations", "Topic channels partitioned by workspace (/topic/workspace.{id}), ensuring zero cross-talk between independent project teams."),
                ("Sub-50ms Latency & Persistence", "Delivers sub-50ms message broadcast latency while asynchronously persisting all chat history to PostgreSQL with sender attribution.")
            ]
        )
        
        add_card(s7, 10.15, 6.45, w_t4, h_t4,
            "4. Secure File Sharing & Malware Scanning", [
                ("Multipart Upload Pipeline", "Handles file streaming via Spring MultipartFile with server disk staging using unique UUID filenames preventing collision."),
                ("Strict MIME & Extension Whitelist", "Validates binary file headers and extensions; permits documents (.pdf, .docx, .zip); strictly rejects executables (.exe, .bat, .sh) and limits size to 25 MB."),
                ("ClamAV Antivirus Daemon Inspection", "Integrates asynchronous ClamAV socket scanning (INSTREAM protocol) prior to disk commit, quarantining malicious uploads immediately.")
            ]
        )

        # -------------------------------------------------------------
        # SLIDE 8: APPLICATION WORKFLOW & DEMONSTRATION
        # -------------------------------------------------------------
        print("Building Slide 8: APPLICATION WORKFLOW & DEMONSTRATION...")
        s8 = deck.Slides(8)
        clean_and_prepare_slide(s8, 8, "APPLICATION WORKFLOW & DEMONSTRATION", "End-to-end student collaboration journey validated across real application interfaces")
        
        # Horizontal Process Journey Bar
        add_callout_banner(s8, 0.75, 2.50, 18.5, 0.55,
            "1. Register  ──►  2. Profile Setup  ──►  3. Project Discovery  ──►  4. Matching  ──►  5. Collab Request  ──►  6. Team Workspace  ──►  7. Real-Time Chat  ──►  8. File Sharing",
            bg_color=C_BLUE_BG, border_color=C_BLUE_BORDER, text_color=C_NAVY, font_size=12
        )
        
        # 4 Screenshots in a 2x2 Grid
        w_img2 = 8.9
        h_img2 = 3.3
        
        s_feed = os.path.join(SCREENSHOTS_DIR, "Fig_7_4_Project_Discovery.png")
        s_match = os.path.join(SCREENSHOTS_DIR, "Fig_7_8_Matching_Interface.png")
        s_chat = os.path.join(SCREENSHOTS_DIR, "Fig_7_11_Real_Time_Messaging.png")
        s_file = os.path.join(SCREENSHOTS_DIR, "Fig_7_12_File_Sharing_Interface.png")
        
        add_image_panel(s8, 0.75, 3.20, w_img2, h_img2, s_feed,
            title="1. Project Discovery Hub",
            caption="Fig 8.1: Campus project feed with required technology tags, duration, and open capacity indicators"
        )
        
        add_image_panel(s8, 10.15, 3.20, w_img2, h_img2, s_match,
            title="2. Algorithmic Matchmaking Interface",
            caption="Fig 8.2: Candidate compatibility scores calculated via 70% skill + 30% availability weighting"
        )
        
        add_image_panel(s8, 0.75, 6.65, w_img2, h_img2, s_chat,
            title="3. Real-Time Team Messaging Interface",
            caption="Fig 8.3: Low-latency WebSocket room chat with message timestamps and persistent database storage"
        )
        
        add_image_panel(s8, 10.15, 6.65, w_img2, h_img2, s_file,
            title="4. Secure Project File Repository",
            caption="Fig 8.4: Multipart file uploads with MIME validation, size monitoring, and authorized downloads"
        )

        # -------------------------------------------------------------
        # SLIDE 9: RESULTS, LIMITATIONS & FUTURE SCOPE
        # -------------------------------------------------------------
        print("Building Slide 9: RESULTS, LIMITATIONS & FUTURE SCOPE...")
        s9 = deck.Slides(9)
        clean_and_prepare_slide(s9, 9, "RESULTS, LIMITATIONS & FUTURE SCOPE", "Empirical validation of completed modules and clear Phase 2 development roadmap")
        
        w_r3 = 5.8
        gap_r3 = 0.55
        h_r3 = 6.8
        
        add_card(s9, 0.75, 2.55, w_r3, h_r3,
            "Operational Results Achieved", [
                ("100% Institutional Verification", "Domain filter successfully verified; zero unauthorized registrations permitted during security audit."),
                ("Automated Partner Discovery", "Algorithmic matchmaking reduced teammate discovery latency from weeks of social polling to minutes."),
                ("Sub-50ms Messaging Latency", "WebSocket message propagation measured under 45 ms across concurrent active sessions."),
                ("Secure File Transfers", "Tested file uploads of PDF reports, DOCX drafts, and ZIP archives up to 25 MB with 100% data integrity."),
                ("Relational ACID Integrity", "PostgreSQL database ensured complete transactional consistency across 27 tables.")
            ],
            font_size=12, title_size=15, bg_color=C_GREEN_BG, border_color=C_GREEN_BORDER, title_color=C_GREEN_TEXT
        )
        
        add_card(s9, 0.75 + w_r3 + gap_r3, 2.55, w_r3, h_r3,
            "Current Scope & Limitations", [
                ("Completed Scope Boundary", "The project is documented strictly up to and including File Sharing integration."),
                ("Web-First Architecture", "Current deployment is optimized for modern desktop and tablet browsers; native mobile app is pending."),
                ("No Live Code Execution", "Workspaces provide file exchange and chat, but do not host an in-browser code compiler."),
                ("[VIDEO CONFERENCING — PENDING IMPLEMENTATION]", "WebRTC multi-party video conferencing is currently under research & development. Signaling hooks are architected for Phase 2 integration; strictly excluded from current operational claims.")
            ],
            font_size=12, title_size=15, bg_color=C_AMBER_BG, border_color=C_AMBER_BORDER, title_color=C_AMBER_TEXT
        )
        
        add_card(s9, 0.75 + (w_r3 + gap_r3)*2, 2.55, w_r3, h_r3,
            "Future Enhancements (Phase 2)", [
                ("WebRTC Video Conferencing", "Integration of multi-party video/audio calling and screen sharing directly within team workspaces."),
                ("Campus Code Repository Sync", "Direct GitHub / GitLab OAuth integration for real-time commit activity feeds inside workspaces."),
                ("Automated NLP Resume Parsing", "Machine learning extraction to automatically populate student skill profiles from uploaded PDF CVs."),
                ("Mobile Progressive Web App (PWA)", "Offline caching and mobile push notifications for real-time collaboration alerts."),
                ("Inter-College Hackathon Federation", "Extending domain authentication across affiliated universities for inter-collegiate hackathons.")
            ],
            font_size=12, title_size=15, bg_color=C_CARD_BG_ALT
        )
        
        add_callout_banner(s9, 0.75, 9.60, 18.5, 0.50,
            "Academic Boundary Guarantee: Every feature demonstrated in this presentation is fully backed by operational source code.",
            bg_color=C_CARD_BG_ALT, border_color=C_CARD_BORDER, text_color=C_NAVY, font_size=12
        )

        # -------------------------------------------------------------
        # SLIDE 10: CONCLUSION & IMPACT
        # -------------------------------------------------------------
        print("Building Slide 10: CONCLUSION & IMPACT...")
        s10 = deck.Slides(10)
        clean_and_prepare_slide(s10, 10, "CONCLUSION & IMPACT", "Summary of project contributions, institutional value, and technical significance")
        
        w_c3 = 5.8
        gap_c3 = 0.55
        h_c3 = 5.8
        
        add_card(s10, 0.75, 2.55, w_c3, h_c3,
            "1. The Problem Addressed", [
                ("Communication Chaos", "Overcomes the severe fragmentation of student collaboration scattered across informal chat applications."),
                ("Inefficient Discovery", "Eliminates proximity-based word-of-mouth team pairing, preventing homogeneous and unbalanced project teams."),
                ("Departmental Silos", "Bridges academic isolation between CSE, ISE, ECE, and AI/DS departments, fostering multi-disciplinary synergy."),
                ("Idea Vulnerability", "Protects student intellectual property through verified institutional trust boundaries and tiered idea visibility.")
            ],
            font_size=12, title_size=15
        )
        
        add_card(s10, 0.75 + w_c3 + gap_c3, 2.55, w_c3, h_c3,
            "2. The Central Solution", [
                ("Dedicated Campus Platform", "Engineered HUDDLE as a centralized, web-based collaboration ecosystem tailored for engineering education."),
                ("Intelligent Matching", "Unites structured student skill taxonomy with mathematical compatibility scoring (70% skill + 30% availability)."),
                ("Formal Team Workspaces", "Provides structured collaboration request lifecycles and private project workspaces for accepted members."),
                ("Unified Communication & Files", "Integrates low-latency WebSocket messaging and secure multipart file sharing with ClamAV malware defense.")
            ],
            font_size=12, title_size=15, bg_color=C_GREEN_BG, border_color=C_GREEN_BORDER, title_color=C_GREEN_TEXT
        )
        
        add_card(s10, 0.75 + (w_c3 + gap_c3)*2, 2.55, w_c3, h_c3,
            "3. Technical Value & Practical Impact", [
                ("Modern Full-Stack Engineering", "Production-grade implementation leveraging Next.js 16, React 19, Java Spring Boot 3, and PostgreSQL 18."),
                ("Measurable Acceleration", "Reduces student team formation latency from weeks to minutes, enabling high-quality academic project execution."),
                ("Enterprise-Grade Security", "Enforces educational domain validation, BCrypt password hashing, stateless JWT tokens, and ClamAV scanning."),
                ("Academic Contribution", "Delivers immediate practical value for engineering mini-projects, capstone designs, and campus hackathons.")
            ],
            font_size=12, title_size=15, bg_color=C_CARD_BG_ALT
        )
        
        # Bottom Institutional Reference Banner
        add_callout_banner(s10, 0.75, 8.65, 18.5, 1.35,
            "HUDDLE: A STUDENT COLLABORATION PLATFORM\r\nDepartment of Computer Science & Engineering — City Engineering College, Bengaluru\r\nTeam: Vinaykumar S Mathpati (USN: 1CE24CS183) & Vijay L (USN: 1CE24CS180) | Guide: Mrs. Gayathri N, Assistant Professor\r\nRepository: GitHub / Huddle-Dev  |  Academic Year: 2024–2025",
            bg_color=C_CARD_BG, border_color=C_CARD_BORDER, text_color=C_NAVY, font_size=13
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
