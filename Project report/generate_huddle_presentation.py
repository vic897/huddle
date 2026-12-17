"""
generate_huddle_presentation.py
Builds the complete 21-slide Huddle presentation in HUDDLE_Mini_Project_Presentation.pptx
Adheres strictly to the City Engineering College template layout, visual style, and constraints.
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

# Color Palette
NAVY = RGBColor(16, 52, 96)          # Primary Titles (Deep Navy Blue)
DARK_BLUE = RGBColor(24, 76, 140)     # Card Headers
TEXT_DARK = RGBColor(30, 41, 59)      # Body Text (Slate 800)
TEXT_MUTED = RGBColor(71, 85, 105)    # Subtitles & Captions (Slate 600)
CARD_BG = RGBColor(248, 250, 252)     # Slate 50
CARD_BG_ALT = RGBColor(241, 245, 249) # Slate 100
CARD_BORDER = RGBColor(203, 213, 225)# Slate 300
HIGHLIGHT_BLUE = RGBColor(37, 99, 235)# Blue 600
AMBER_BG = RGBColor(254, 243, 199)    # Amber 100
AMBER_BORDER = RGBColor(245, 158, 11) # Amber 500
AMBER_TEXT = RGBColor(180, 83, 9)     # Amber 800
GREEN_BG = RGBColor(240, 253, 244)    # Emerald 50
GREEN_BORDER = RGBColor(34, 197, 94)  # Emerald 500
GREEN_TEXT = RGBColor(21, 128, 61)    # Emerald 700
WHITE = RGBColor(255, 255, 255)

def clean_and_prepare_slide(slide, slide_num, title_text, subtitle_text=None):
    """Removes placeholder text and stray elements; updates title and footer slide number."""
    shapes_to_remove = []
    
    for shape in list(slide.shapes):
        # 1. Floating stray numbers around (top ~7.03, left ~9.2-9.4)
        if 6.8 < shape.top.inches < 7.3 and 9.0 < shape.left.inches < 9.6 and shape.width.inches < 0.5:
            shapes_to_remove.append(shape)
            continue
            
        # 2. Template placeholder shapes in the body area (top 2.2 to 10.2)
        # Note: Shape type 13 is PICTURE (e.g., college watermark on Slide 2). Never remove pictures!
        if 2.2 <= shape.top.inches < 10.2 and shape.shape_type != 13:
            if shape.has_text_frame:
                t = shape.text_frame.text.strip().lower()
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
                    shapes_to_remove.append(shape)
                elif slide_num == 2 and ("introduction" in t and "problem statement" in t):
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

    for shape in shapes_to_remove:
        sp = shape._element
        sp.getparent().remove(sp)

    # Update Title
    title_updated = False
    for shape in slide.shapes:
        if shape.top.inches < 2.0 and shape.left.inches < 1.2 and shape.has_text_frame:
            shape.text_frame.text = title_text
            p = shape.text_frame.paragraphs[0]
            p.font.name = "Arial"
            p.font.size = Pt(28)
            p.font.bold = True
            p.font.color.rgb = NAVY
            shape.width = Inches(18.5)
            shape.height = Inches(0.7)
            title_updated = True
            break
            
    if not title_updated:
        tb = slide.shapes.add_textbox(Inches(0.75), Inches(1.30), Inches(18.5), Inches(0.7))
        p = tb.text_frame.paragraphs[0]
        p.text = title_text
        p.font.name = "Arial"
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = NAVY

    # Subtitle
    if subtitle_text:
        sub_tb = slide.shapes.add_textbox(Inches(0.75), Inches(2.02), Inches(18.5), Inches(0.35))
        sub_tf = sub_tb.text_frame
        sub_tf.word_wrap = True
        p_sub = sub_tf.paragraphs[0]
        p_sub.text = subtitle_text
        p_sub.font.name = "Calibri"
        p_sub.font.size = Pt(15)
        p_sub.font.italic = True
        p_sub.font.color.rgb = TEXT_MUTED

def add_card(slide, left, top, width, height, title, items, bg_color=CARD_BG, border_color=CARD_BORDER, title_color=DARK_BLUE, header_bg=None):
    """Creates a card box with title and bullet items."""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1.5)
    
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.25)
    tf.margin_right = Inches(0.25)
    tf.margin_top = Inches(0.20)
    tf.margin_bottom = Inches(0.20)
    
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Arial"
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = title_color
    p0.space_after = Pt(8)
    
    for item in items:
        p = tf.add_paragraph()
        p.space_after = Pt(5)
        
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
    """Embeds an image inside a neat white panel with border."""
    panel = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    panel.fill.solid()
    panel.fill.fore_color.rgb = WHITE
    panel.line.color.rgb = CARD_BORDER
    panel.line.width = Pt(1.5)
    
    offset_top = top + Inches(0.1)
    img_height = height - Inches(0.2)
    
    if title:
        tb = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.08), width - Inches(0.3), Inches(0.35))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.font.name = "Arial"
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = NAVY
        offset_top = top + Inches(0.42)
        img_height = height - Inches(0.52)
        
    if caption:
        img_height -= Inches(0.35)
        
    if os.path.exists(image_path):
        slide.shapes.add_picture(
            image_path,
            left + Inches(0.15),
            offset_top,
            width - Inches(0.3),
            img_height
        )
        
    if caption:
        cap_tb = slide.shapes.add_textbox(left + Inches(0.15), top + height - Inches(0.38), width - Inches(0.3), Inches(0.32))
        p = cap_tb.text_frame.paragraphs[0]
        p.text = caption
        p.font.name = "Calibri"
        p.font.size = Pt(11)
        p.font.italic = True
        p.font.color.rgb = TEXT_MUTED

def add_callout_banner(slide, left, top, width, height, text, bg_color=AMBER_BG, border_color=AMBER_BORDER, text_color=AMBER_TEXT):
    """Draws a highlighted banner for scope boundaries or key callouts."""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1.5)
    
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = PP_ALIGN.CENTER
    p.font.name = "Arial"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = text_color

def build_all_slides():
    prs = Presentation(PPTX_PATH)
    print(f"Loaded presentation with {len(prs.slides)} slides.")

    # -------------------------------------------------------------
    # SLIDE 2: CONTENTS
    # -------------------------------------------------------------
    print("Building Slide 2: CONTENTS...")
    slide2 = prs.slides[1]
    clean_and_prepare_slide(slide2, 2, "CONTENTS", "Agenda of the Mini Project Presentation")
    
    # 2 columns of 4 cards
    contents = [
        ("01", "Introduction", "Project background, academic collaboration challenges, objectives, and scope boundary."),
        ("02", "Problem Statement", "Existing system limitations (16 critical pain points) and the proposed Huddle solution."),
        ("03", "System Requirements & Specifications", "Hardware, software, functional capabilities, and non-functional requirements (SRS)."),
        ("04", "System Analysis and Design", "Three-tier architecture, DFD Levels 0 & 1, and UML behavioral modeling."),
        ("05", "Implementation (Progress Steps)", "Technology stack, domain-restricted auth, matching algorithm, chat & file sharing."),
        ("06", "Results and Discussions", "Live application walkthrough: auth, student profiles, matchmaker, chat, and file repository."),
        ("07", "Conclusion & Future Enhancements", "Summary of completed deliverables, limitations, and future roadmap (Video Conferencing)."),
        ("08", "References", "Scholarly literature, architectural publications, and web standards in IEEE citation format.")
    ]
    
    col_w = Inches(8.8)
    col_gap = Inches(0.6)
    left_start = Inches(0.75)
    top_start = Inches(2.55)
    card_h = Inches(1.65)
    card_gap = Inches(0.25)
    
    for idx, (num, title, desc) in enumerate(contents):
        col = idx // 4
        row = idx % 4
        c_left = left_start + col * (col_w + col_gap)
        c_top = top_start + row * (card_h + card_gap)
        
        card = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, c_left, c_top, col_w, card_h)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1.5)
        
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.25)
        tf.margin_top = Inches(0.2)
        
        p0 = tf.paragraphs[0]
        p0.text = f"{num}.  {title}"
        p0.font.name = "Arial"
        p0.font.size = Pt(16)
        p0.font.bold = True
        p0.font.color.rgb = DARK_BLUE
        p0.space_after = Pt(4)
        
        p1 = tf.add_paragraph()
        p1.text = desc
        p1.font.name = "Calibri"
        p1.font.size = Pt(12)
        p1.font.color.rgb = TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 3: INTRODUCTION (Overview & Context)
    # -------------------------------------------------------------
    print("Building Slide 3: INTRODUCTION (Overview)...")
    slide3 = prs.slides[2]
    clean_and_prepare_slide(slide3, 3, "INTRODUCTION: THE STUDENT COLLABORATION CHALLENGE", "Addressing academic friction in team formation, talent discovery, and interdisciplinary collaboration")
    
    add_card(slide3, Inches(0.75), Inches(2.55), Inches(8.9), Inches(7.5),
        "The Academic Collaboration Gap", [
            ("Project-Based Curricula", "Engineering education relies heavily on mini-projects, capstone designs, hackathons, and research initiatives that require synergistic multi-person teams."),
            ("Social Silos & Departmental Barriers", "Students predominantly form teams within immediate peer circles or single classrooms, failing to engage talent across departments (e.g., CSE, ISE, ECE, AI/DS)."),
            ("Asymmetric Skill Sets", "A software developer may lack UI/UX design or cloud deployment expertise, but has no campus-wide mechanism to find qualified peers with complementary skills."),
            ("Ad-Hoc Tool Fragmentation", "Team coordination is currently scattered across WhatsApp, Telegram, personal emails, and Discord, causing disconnected workflows, lost context, and low accountability."),
            ("Idea Hesitancy", "Students often conceal novel ideas due to fears of plagiarism on public social platforms without verified institutional boundaries.")
        ]
    )
    
    add_card(slide3, Inches(10.15), Inches(2.55), Inches(9.1), Inches(7.5),
        "What is Huddle?", [
            ("Dedicated Campus Ecosystem", "Huddle is a centralized, web-based student collaboration platform designed specifically for college environments to streamline academic teamwork."),
            ("Institutional Trust Gating", "Exclusively accessible to verified students possessing official college email credentials (@cityengineeringcollege.ac.in), eliminating anonymous external spam."),
            ("Structured Profile Portfolios", "Maintains standardized student technical profiles detailing programming languages, frameworks, developer tools, and past project links."),
            ("Algorithmic Partner Discovery", "Automates candidate discovery by mathematically matching student skill vectors against open project requirements."),
            ("Integrated Collaboration Hub", "Provides private team workspaces equipped with real-time Socket.IO chat and multipart file sharing for end-to-end project execution.")
        ],
        bg_color=CARD_BG_ALT
    )

    # -------------------------------------------------------------
    # SLIDE 4: INTRODUCTION (Objectives & Vision)
    # -------------------------------------------------------------
    print("Building Slide 4: INTRODUCTION (Objectives)...")
    slide4 = prs.slides[3]
    clean_and_prepare_slide(slide4, 4, "INTRODUCTION: PROJECT OBJECTIVES & CORE GOALS", "Four primary architectural pillars governing the design and implementation of Huddle")
    
    # 4 distinct pillars (2x2 grid)
    w_p = Inches(8.9)
    h_p = Inches(3.6)
    
    add_card(slide4, Inches(0.75), Inches(2.55), w_p, h_p,
        "1. Institutional Security & Identity", [
            ("Restricted Domain Access", "Enforce institutional email validation (@cityengineeringcollege.ac.in) during registration to ensure verified campus-only participants."),
            ("Stateless Cryptographic Auth", "Implement BCrypt password hashing (10 salt rounds) and HMAC-SHA256 JSON Web Tokens (JWT) for secure, stateless API session authorization."),
            ("Accountability & Safety", "Establish verifiable academic identities, eliminating fraud and unauthorized access.")
        ]
    )
    
    add_card(slide4, Inches(10.15), Inches(2.55), w_p, h_p,
        "2. Algorithmic Skill-Based Matching", [
            ("Standardized Tech Taxonomy", "Structure student proficiencies into categorized tags (Frontend, Backend, Database, AI/ML, DevOps)."),
            ("Mathematical Compatibility Scoring", "Compute Jaccard similarity and weighted intersection scores between project requirements and student competencies."),
            ("Optimized Team Formation", "Replace inefficient word-of-mouth inquiries with instant ranking of top-matched campus candidates.")
        ]
    )
    
    add_card(slide4, Inches(0.75), Inches(6.45), w_p, h_p,
        "3. Formal Collaboration Workspaces", [
            ("Structured Request Lifecycle", "Provide candidate application workflows with customizable pitch notes and creator approval controls (Pending, Accepted, Rejected)."),
            ("Private Project Workspaces", "Automatically spawn isolated workspaces for accepted members to protect project deliverables."),
            ("Role-Governed Access", "Differentiate between Project Creator and Team Member privileges for administrative integrity.")
        ]
    )
    
    add_card(slide4, Inches(10.15), Inches(6.45), w_p, h_p,
        "4. Real-Time Chat & File Sharing", [
            ("Low-Latency Messaging", "Deploy WebSocket-driven bi-directional communication via Socket.IO for instant team interactions."),
            ("Persistent Message Archives", "Store message history in PostgreSQL with user attribution and ISO timestamps for auditability."),
            ("Secure Multipart File Exchange", "Enable drag-and-drop document sharing with server-side MIME-type validation and isolated download pipelines.")
        ]
    )

    # -------------------------------------------------------------
    # SLIDE 5: INTRODUCTION (Scope & Scope Boundaries)
    # -------------------------------------------------------------
    print("Building Slide 5: INTRODUCTION (Scope)...")
    slide5 = prs.slides[4]
    clean_and_prepare_slide(slide5, 5, "INTRODUCTION: SCOPE & CAPABILITIES", "Boundary of completed implementation versus Phase 2 roadmap")
    
    add_card(slide5, Inches(0.75), Inches(2.55), Inches(10.5), Inches(6.6),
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
        bg_color=GREEN_BG, border_color=GREEN_BORDER, title_color=GREEN_TEXT
    )
    
    add_card(slide5, Inches(11.65), Inches(2.55), Inches(7.6), Inches(6.6),
        "Scope Boundary & Pending Module", [
            ("Implementation Boundary", "The project report and current deliverable strictly represent Huddle up to the completed File Sharing feature."),
            ("Academic Integrity Guarantee", "Every feature, API route, and screenshot presented in this report is fully functional and backed by source code in the repository."),
            ("Pending Feature Status", "Video Conferencing is currently under active research and development. It is NOT documented as an operational capability.")
        ],
        bg_color=CARD_BG, border_color=CARD_BORDER
    )
    
    add_callout_banner(slide5, Inches(0.75), Inches(9.35), Inches(18.5), Inches(0.75),
        "[VIDEO CONFERENCING — PENDING IMPLEMENTATION]: WebRTC signaling & multi-party audio/video channels are reserved for Phase 2 integration.",
        bg_color=AMBER_BG, border_color=AMBER_BORDER, text_color=AMBER_TEXT
    )

    # -------------------------------------------------------------
    # SLIDE 6: PROBLEM STATEMENT (Part 1/2) - 8 Points
    # -------------------------------------------------------------
    print("Building Slide 6: PROBLEM STATEMENT (Part 1)...")
    slide6 = prs.slides[5]
    clean_and_prepare_slide(slide6, 6, "PROBLEM STATEMENT: EXISTING SYSTEM LIMITATIONS (1/2)", "Analysis of traditional student team formation and communication bottlenecks (Points 1 to 8 of 16)")
    
    add_card(slide6, Inches(0.75), Inches(2.55), Inches(8.9), Inches(7.5),
        "Communication & Discovery Challenges", [
            ("1. Fragmented Communication Channels", "Academic interactions are scattered across WhatsApp, Telegram, Discord, and personal emails, causing critical context loss and missed project updates."),
            ("2. Absence of Institutional Verification", "Commercial social platforms permit anonymous external accounts, exposing student groups to unverified individuals, spam, and non-serious contributors."),
            ("3. Lack of Centralized Skill Repositories", "Colleges have no centralized platform displaying students' verified technical proficiencies, specialized toolsets, or portfolio repositories."),
            ("4. Inefficient Word-of-Mouth Discovery", "Project leaders rely on immediate friend circles to form teams, resulting in unbalanced skill distributions and suboptimal project outcomes.")
        ]
    )
    
    add_card(slide6, Inches(10.15), Inches(2.55), Inches(9.1), Inches(7.5),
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
    print("Building Slide 7: PROBLEM STATEMENT (Part 2)...")
    slide7 = prs.slides[6]
    clean_and_prepare_slide(slide7, 7, "PROBLEM STATEMENT: EXISTING SYSTEM LIMITATIONS (2/2)", "Data security, coordination, and asset management deficiencies in traditional workflows (Points 9 to 16 of 16)")
    
    add_card(slide7, Inches(0.75), Inches(2.55), Inches(8.9), Inches(7.5),
        "Security & Asset Disorganization", [
            ("9. Idea Theft & Premature Exposure", "Posting project proposals on public forums risks intellectual property theft without attribution, provenance, or institutional safeguards."),
            ("10. Lack of Dedicated Project Workspaces", "Informal chat groups lack dedicated workspaces, member permission hierarchies, milestone tracking, and shared administrative controls."),
            ("11. Disorganized File Distribution", "Project documents, research papers, diagrams, and source code become lost under thousands of unrelated casual chat messages."),
            ("12. File Version Confusion & Overwrite Risk", "Absence of a centralized asset repository leads to severe confusion over final report drafts, design files, and presentation revisions.")
        ]
    )
    
    add_card(slide7, Inches(10.15), Inches(2.55), Inches(9.1), Inches(7.5),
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
    print("Building Slide 8: PROBLEM STATEMENT (Proposed Solution)...")
    slide8 = prs.slides[7]
    clean_and_prepare_slide(slide8, 8, "PROPOSED SOLUTION: THE HUDDLE PLATFORM", "A unified, secure, campus-bounded collaboration platform replacing ad-hoc tools")
    
    # 3-column comparison / solution layout
    w_col3 = Inches(5.8)
    gap3 = Inches(0.55)
    
    add_card(slide8, Inches(0.75), Inches(2.55), w_col3, Inches(7.5),
        "Ad-Hoc / Traditional Methods", [
            ("Identity", "Unverified, anonymous accounts on commercial social media; frequent spam."),
            ("Discovery", "Word-of-mouth friend pairing; restricted to immediate classroom peers."),
            ("Matching", "Manual, haphazard polling without skill compatibility assessment."),
            ("Coordination", "Chaotic WhatsApp group chats mixed with personal social chatter."),
            ("File Sharing", "Ephemeral links on third-party cloud drives with no version or access controls."),
            ("Security", "Zero idea protection; anyone can screenshot and steal project concepts.")
        ],
        bg_color=CARD_BG, border_color=CARD_BORDER
    )
    
    add_card(slide8, Inches(0.75 + w_col3 + gap3), Inches(2.55), w_col3, Inches(7.5),
        "The Huddle Platform Solution", [
            ("Identity", "Mandatory institutional email gating (@cityengineeringcollege.ac.in)."),
            ("Discovery", "Campus-wide searchable project hub filtered by tech stack and tags."),
            ("Matching", "Algorithmic matchmaker calculating mathematical compatibility scores."),
            ("Coordination", "Private, role-governed project workspaces with formal member requests."),
            ("File Sharing", "Integrated multipart file repository with strict MIME-type validation."),
            ("Security", "Detailed project briefs and assets accessible only to accepted teammates.")
        ],
        bg_color=GREEN_BG, border_color=GREEN_BORDER, title_color=GREEN_TEXT
    )
    
    add_card(slide8, Inches(0.75 + (w_col3 + gap3)*2), Inches(2.55), w_col3, Inches(7.5),
        "Measurable Student Impact", [
            ("Accelerated Team Formation", "Reduces teammate discovery latency from weeks of social polling to minutes of algorithmic matching."),
            ("Interdisciplinary Synergy", "Enables seamless cross-branch collaboration between CSE, ECE, AI, and Design students."),
            ("Accountability & Trust", "100% verified campus identities eliminate ghosting, fake applicants, and bad actors."),
            ("Centralized Asset Integrity", "Single source of truth for all project documents, code archives, and team discussions."),
            ("Academic Portfolio Building", "Maintains a persistent record of student project contributions and verified technical skills.")
        ],
        bg_color=CARD_BG_ALT, border_color=CARD_BORDER
    )

    # -------------------------------------------------------------
    # SLIDE 9: SYSTEM REQUIREMENTS & SPECIFICATIONS (SRS)
    # -------------------------------------------------------------
    print("Building Slide 9: SRS...")
    slide9 = prs.slides[8]
    clean_and_prepare_slide(slide9, 9, "SYSTEM REQUIREMENTS & SPECIFICATIONS (SRS)", "Hardware, software, functional capabilities, and non-functional requirements")
    
    w_box = Inches(8.9)
    h_box = Inches(3.6)
    
    add_card(slide9, Inches(0.75), Inches(2.55), w_box, h_box,
        "Hardware Requirements", [
            ("Server Environment", "x86-64 Multi-Core CPU (Min 2.0 GHz), 4 GB RAM (8 GB recommended for concurrent sockets), 20 GB SSD storage, 100 Mbps network interface."),
            ("Client Environment", "Standard desktop PC, laptop, or tablet with minimum 2 GB RAM, modern multi-core processor, and broadband internet connectivity."),
            ("Display Resolution", "Optimized for 1024x768 minimum resolution; responsive layouts supporting standard 1080p and widescreen laptop displays.")
        ]
    )
    
    add_card(slide9, Inches(10.15), Inches(2.55), w_box, h_box,
        "Software Requirements", [
            ("Operating System", "Cross-platform server/client compatibility: Windows 10/11, Ubuntu 22.04 LTS, macOS."),
            ("Runtime & Backend", "Node.js v18+ LTS, Express.js v4.x REST API framework, Socket.IO v4.x."),
            ("Frontend Tier", "React.js 18.x, Vite build engine, Tailwind CSS, Axios, Lucide React."),
            ("Database & Storage", "PostgreSQL 15+ relational database, node-postgres (pg) connection pool, Multer multipart storage."),
            ("Web Browsers", "Google Chrome 90+, Mozilla Firefox 88+, Microsoft Edge 90+, Safari 14+.")
        ]
    )
    
    add_card(slide9, Inches(0.75), Inches(6.45), w_box, h_box,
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
    
    add_card(slide9, Inches(10.15), Inches(6.45), w_box, h_box,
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
    print("Building Slide 10: System Architecture...")
    slide10 = prs.slides[9]
    clean_and_prepare_slide(slide10, 10, "SYSTEM ANALYSIS & DESIGN: SYSTEM ARCHITECTURE", "Three-tier client-server architecture with decoupled real-time WebSocket and persistence engines")
    
    # Left side: Architecture Diagram
    arch_img = os.path.join(DIAGRAMS_DIR, "Fig_5_1_System_Architecture.png")
    add_image_panel(slide10, Inches(0.75), Inches(2.55), Inches(9.5), Inches(7.5), arch_img,
        title="Three-Tier System Architecture Diagram",
        caption="Fig 5.1: Client presentation, Node/Express server, Socket.IO gateway, and PostgreSQL database"
    )
    
    # Right side: Architecture Breakdown
    add_card(slide10, Inches(10.65), Inches(2.55), Inches(8.6), Inches(7.5),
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
    print("Building Slide 11: DFD...")
    slide11 = prs.slides[10]
    clean_and_prepare_slide(slide11, 11, "SYSTEM ANALYSIS & DESIGN: DATA FLOW ARCHITECTURE", "Multi-process data transformations across authentication, matching, chat, and file sharing")
    
    dfd_img = os.path.join(DIAGRAMS_DIR, "Fig_5_2_Data_Flow_Diagram.png")
    add_image_panel(slide11, Inches(0.75), Inches(2.55), Inches(9.5), Inches(7.5), dfd_img,
        title="Data Flow Diagram (DFD Levels 0 & 1)",
        caption="Fig 5.2: Transformation flows across Auth, Profiles, Projects, Matchmaker, Chat, and File Stores"
    )
    
    add_card(slide11, Inches(10.65), Inches(2.55), Inches(8.6), Inches(7.5),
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
    print("Building Slide 12: UML Modeling...")
    slide12 = prs.slides[11]
    clean_and_prepare_slide(slide12, 12, "SYSTEM ANALYSIS & DESIGN: UML BEHAVIORAL MODELS", "Use Case interaction boundaries and Sequence workflow for end-to-end collaboration")
    
    # 2 Image panels side by side
    uc_img = os.path.join(DIAGRAMS_DIR, "Fig_5_3_1_Use_Case_Diagram.png")
    seq_img = os.path.join(DIAGRAMS_DIR, "Fig_5_3_2_Sequence_Diagram.png")
    
    add_image_panel(slide12, Inches(0.75), Inches(2.55), Inches(8.9), Inches(6.6), uc_img,
        title="Use Case Diagram (Actors & Interactions)",
        caption="Fig 5.3.1: Student, Project Creator, and Collaborator use case boundaries"
    )
    
    add_image_panel(slide12, Inches(10.15), Inches(2.55), Inches(9.1), Inches(6.6), seq_img,
        title="Sequence Diagram (End-to-End Workflow)",
        caption="Fig 5.3.2: Interaction sequence: Auth -> Match -> Request -> Workspace -> Chat -> File Share"
    )
    
    add_callout_banner(slide12, Inches(0.75), Inches(9.35), Inches(18.5), Inches(0.75),
        "Formal UML Design: Behavioral models rigorously map system boundaries, actor permissions, and synchronous/asynchronous message sequences.",
        bg_color=CARD_BG_ALT, border_color=CARD_BORDER, text_color=NAVY
    )

    # -------------------------------------------------------------
    # SLIDE 13: IMPLEMENTATION — Technology Stack Overview
    # -------------------------------------------------------------
    print("Building Slide 13: Tech Stack...")
    slide13 = prs.slides[12]
    clean_and_prepare_slide(slide13, 13, "IMPLEMENTATION: TECHNOLOGY STACK OVERVIEW", "Full-stack modern engineering architecture enabling scalability, low latency, and relational integrity")
    
    # 4 columns for tech stack
    w_t = Inches(4.3)
    gap_t = Inches(0.43)
    
    add_card(slide13, Inches(0.75), Inches(2.55), w_t, Inches(7.5),
        "Frontend Tier", [
            ("React 18", "Component-driven declarative UI library enabling reusable widgets and single-page navigation."),
            ("Vite Build Engine", "Next-gen frontend tooling providing fast Hot Module Replacement (HMR) and optimized rollup bundling."),
            ("Tailwind CSS", "Utility-first responsive styling framework for professional, modern UI layouts."),
            ("Axios Client", "Promise-based HTTP client with automatic JSON parsing and JWT auth header interceptors."),
            ("Socket.IO Client", "Client-side WebSocket client with heartbeat health checks and automated reconnect logic.")
        ]
    )
    
    add_card(slide13, Inches(0.75 + (w_t + gap_t)), Inches(2.55), w_t, Inches(7.5),
        "Backend Tier", [
            ("Node.js Runtime", "Asynchronous, event-driven JavaScript runtime powering high-concurrency non-blocking I/O operations."),
            ("Express.js Framework", "Robust RESTful web framework providing modular routing, controllers, and middleware chaining."),
            ("Socket.IO Engine", "High-performance WebSocket server handling room partitioning, client presence, and broadcasting."),
            ("Multer Middleware", "Streaming multipart/form-data handler for secure, memory-efficient file uploads to disk storage."),
            ("CORS & Dotenv", "Strict origin access controls and secure environment variable isolation.")
        ]
    )
    
    add_card(slide13, Inches(0.75 + (w_t + gap_t)*2), Inches(2.55), w_t, Inches(7.5),
        "Database & Security", [
            ("PostgreSQL 15+", "Enterprise-grade relational database ensuring ACID transactional integrity for users, posts, and teams."),
            ("node-postgres (pg)", "Low-overhead native connection pooling client preventing connection exhaustion under load."),
            ("JSON Web Tokens (JWT)", "Stateless authentication tokens signed with HMAC-SHA256 containing user ID and role claims."),
            ("BCrypt Password Hashing", "Adaptive cryptographic hash function utilizing 10 salt rounds to defend against rainbow table attacks."),
            ("Input Validation", "Server-side sanitization preventing SQL injection and Cross-Site Scripting (XSS).")
        ]
    )
    
    add_card(slide13, Inches(0.75 + (w_t + gap_t)*3), Inches(2.55), w_t, Inches(7.5),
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
    print("Building Slide 14: Step 1 Auth & Profiles...")
    slide14 = prs.slides[13]
    clean_and_prepare_slide(slide14, 14, "IMPLEMENTATION STEP 1: INSTITUTIONAL AUTH & PROFILES", "Enforcing academic trust with educational domain validation and rich student skill profiling")
    
    add_card(slide14, Inches(0.75), Inches(2.55), Inches(8.9), Inches(7.5),
        "Institutional Domain Authentication", [
            ("Domain Regex Restriction", "Registration enforces strict pattern matching requiring emails to end with @cityengineeringcollege.ac.in. Public domains (Gmail, Yahoo, Outlook) are rejected at the API boundary."),
            ("BCrypt Password Security", "User passwords pass through bcrypt.hash(password, 10), generating a unique 60-character cryptographic hash with salt rounds to prevent dictionary attacks."),
            ("Stateless JWT Issuance", "Upon successful credentials verification, the server issues an HMAC-SHA256 signed JSON Web Token containing { id, email, role, exp } payload."),
            ("Authorization Middleware", "Protected API endpoints pass through verifyToken middleware which validates token authenticity, extracts user context, and blocks unauthenticated requests with HTTP 401/403."),
            ("Security Integrity", "Eliminates anonymous malicious actors, ensuring all platform participants correspond to verified college students.")
        ]
    )
    
    add_card(slide14, Inches(10.15), Inches(2.55), Inches(9.1), Inches(7.5),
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
    print("Building Slide 15: Step 2 Discovery & Matchmaking...")
    slide15 = prs.slides[14]
    clean_and_prepare_slide(slide15, 15, "IMPLEMENTATION STEP 2: PROJECT DISCOVERY & MATCHMAKING", "Algorithmic matchmaking pairing project requirements with student competencies")
    
    add_card(slide15, Inches(0.75), Inches(2.55), Inches(8.9), Inches(7.5),
        "Project Posting & Discovery Engine", [
            ("Structured Project Definition", "Project creators specify project title, problem statement, required technical skills, target team capacity, and estimated duration."),
            ("Idea Protection Mechanism", "Project proposals display public executive summaries for discovery, while detailed project documentation, chat rooms, and files remain private to approved team members."),
            ("Search & Tag Filtering", "Students can search the project feed by keyword, required technology tags, department, or project availability status."),
            ("Team Capacity Tracking", "Projects automatically track accepted member counts against target capacity, marking projects as 'Full' once target numbers are reached."),
            ("Creator Management Dashboard", "Creators can update project requirements, monitor applicant volume, and manage team member rosters.")
        ]
    )
    
    add_card(slide15, Inches(10.15), Inches(2.55), Inches(9.1), Inches(7.5),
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
    print("Building Slide 16: Step 3 Messaging & File Sharing...")
    slide16 = prs.slides[15]
    clean_and_prepare_slide(slide16, 16, "IMPLEMENTATION STEP 3: REAL-TIME CHAT & FILE SHARING", "Bi-directional WebSocket communication and secure multipart file transfer pipelines")
    
    add_card(slide16, Inches(0.75), Inches(2.55), Inches(8.9), Inches(6.6),
        "Real-Time Messaging System (Socket.IO)", [
            ("Persistent WebSocket Channels", "Maintains full-duplex, low-latency communication channels between authenticated client sessions and Node.js server."),
            ("Workspace Room Partitioning", "Socket events are partitioned by workspace rooms: socket.join(`workspace_${id}`). Messages are strictly routed only to verified team members."),
            ("Database Persistence", "All messages are asynchronously persisted to the PostgreSQL Messages table with user ID, message text, and ISO timestamps."),
            ("Active User Presence & Typing", "Broadcasts typing indicators and real-time member online/offline presence states to team members."),
            ("Sub-50ms Latency", "Eliminates polling delays, delivering instant message display across all connected project participants.")
        ]
    )
    
    add_card(slide16, Inches(10.15), Inches(2.55), Inches(9.1), Inches(6.6),
        "Integrated File Sharing System", [
            ("Multipart Upload Pipeline", "Handles file streaming via Multer middleware, storing files on server disk storage with collision-proof UUID filenames."),
            ("Strict MIME-Type Validation", "Validates uploaded file MIME types; allows documents (.pdf, .docx, .pptx, .txt, .zip, .png, .jpg); strictly rejects executables (.exe, .bat, .sh)."),
            ("File Size Governance", "Enforces strict file upload size boundaries (25 MB limit) to prevent server disk exhaustion and denial of service."),
            ("Authorized Download Pipeline", "Secure streaming endpoints verify user workspace membership prior to streaming file bytes to client."),
            ("Relational Metadata Tracking", "Stores original file name, MIME type, size, upload timestamp, and uploader attribution in PostgreSQL Files table.")
        ]
    )
    
    add_callout_banner(slide16, Inches(0.75), Inches(9.35), Inches(18.5), Inches(0.75),
        "[VIDEO CONFERENCING — PENDING IMPLEMENTATION]: Signaling hooks and WebRTC audio/video endpoints are reserved for future integration.",
        bg_color=AMBER_BG, border_color=AMBER_BORDER, text_color=AMBER_TEXT
    )

    # -------------------------------------------------------------
    # SLIDE 17: RESULTS & DISCUSSION — Auth, Profiles & Discovery
    # -------------------------------------------------------------
    print("Building Slide 17: Results 1...")
    slide17 = prs.slides[16]
    clean_and_prepare_slide(slide17, 17, "RESULTS AND DISCUSSION: AUTH, PROFILES & DISCOVERY", "Operational verification of institutional domain gating, student portfolios, and project feeds")
    
    # 3 Screenshots side by side
    w_s3 = Inches(5.8)
    gap_s3 = Inches(0.55)
    
    s_auth = os.path.join(SCREENSHOTS_DIR, "Fig_7_2_Registration_Login.png")
    s_prof = os.path.join(SCREENSHOTS_DIR, "Fig_7_6_Student_Profiles.png")
    s_feed = os.path.join(SCREENSHOTS_DIR, "Fig_7_4_Project_Discovery.png")
    
    add_image_panel(slide17, Inches(0.75), Inches(2.55), w_s3, Inches(5.3), s_auth,
        title="1. Registration & Domain Verification",
        caption="Fig 7.2: Institutional email validation (@cityengineeringcollege.ac.in)"
    )
    
    add_image_panel(slide17, Inches(0.75 + w_s3 + gap_s3), Inches(2.55), w_s3, Inches(5.3), s_prof,
        title="2. Student Skill Profile & Portfolio",
        caption="Fig 7.6: Student USN, semester, bio, and standardized skill tags"
    )
    
    add_image_panel(slide17, Inches(0.75 + (w_s3 + gap_s3)*2), Inches(2.55), w_s3, Inches(5.3), s_feed,
        title="3. Project Discovery & Search Feed",
        caption="Fig 7.4: Active campus projects with required tags and team capacity"
    )
    
    # Discussion summary card below
    add_card(slide17, Inches(0.75), Inches(8.05), Inches(18.5), Inches(2.05),
        "Technical Findings & Verification", [
            ("Domain Enforcement", "Registration tests confirmed 100% rejection of non-institutional emails; JWT session tokens persist securely across client page refreshes."),
            ("Profile Rendering", "Skills render as standardized badge elements; updating skills immediately syncs with the backend PostgreSQL database."),
            ("Discovery Performance", "Project feed loads under 180 ms, accurately filtering posts by skill tag and dynamically displaying remaining team slots.")
        ],
        bg_color=CARD_BG_ALT
    )

    # -------------------------------------------------------------
    # SLIDE 18: RESULTS & DISCUSSION — Matchmaker & Workspaces
    # -------------------------------------------------------------
    print("Building Slide 18: Results 2...")
    slide18 = prs.slides[17]
    clean_and_prepare_slide(slide18, 18, "RESULTS AND DISCUSSION: MATCHMAKING & WORKSPACES", "Operational verification of skill matching scores, request management, and private team hubs")
    
    s_match = os.path.join(SCREENSHOTS_DIR, "Fig_7_8_Matching_Interface.png")
    s_req = os.path.join(SCREENSHOTS_DIR, "Fig_7_9_Collaboration_Requests.png")
    s_work = os.path.join(SCREENSHOTS_DIR, "Fig_7_10_Collaborations_Workspace.png")
    
    add_image_panel(slide18, Inches(0.75), Inches(2.55), w_s3, Inches(5.3), s_match,
        title="1. Skill-Based Matching Interface",
        caption="Fig 7.8: Algorithmic compatibility scoring matching student to project"
    )
    
    add_image_panel(slide18, Inches(0.75 + w_s3 + gap_s3), Inches(2.55), w_s3, Inches(5.3), s_req,
        title="2. Collaboration Request Management",
        caption="Fig 7.9: Project creator Accept/Reject controls and applicant notes"
    )
    
    add_image_panel(slide18, Inches(0.75 + (w_s3 + gap_s3)*2), Inches(2.55), w_s3, Inches(5.3), s_work,
        title="3. Project Collaboration Workspace",
        caption="Fig 7.10: Private team hub unlocked upon collaboration acceptance"
    )
    
    add_card(slide18, Inches(0.75), Inches(8.05), Inches(18.5), Inches(2.05),
        "Technical Findings & Verification", [
            ("Matching Accuracy", "Intersection scoring accurately prioritized candidates holding all required tech tags (yielding 100% score for exact matches)."),
            ("Request Lifecycle", "Submitting a request transitions state from PENDING to ACCEPTED instantaneously; creator receives applicant note and qualifications."),
            ("Workspace Privacy", "Unapproved users attempting to access private workspace URLs receive 403 Forbidden, protecting project briefs and IP.")
        ],
        bg_color=CARD_BG_ALT
    )

    # -------------------------------------------------------------
    # SLIDE 19: RESULTS & DISCUSSION — Messaging & File Sharing
    # -------------------------------------------------------------
    print("Building Slide 19: Results 3...")
    slide19 = prs.slides[18]
    clean_and_prepare_slide(slide19, 19, "RESULTS AND DISCUSSION: MESSAGING & FILE SHARING", "Operational verification of real-time Socket.IO chat and integrated multipart file exchange")
    
    # 2 Large screenshots side by side
    w_s2 = Inches(8.9)
    gap_s2 = Inches(0.7)
    
    s_chat = os.path.join(SCREENSHOTS_DIR, "Fig_7_11_Real_Time_Messaging.png")
    s_file = os.path.join(SCREENSHOTS_DIR, "Fig_7_12_File_Sharing_Interface.png")
    
    add_image_panel(slide19, Inches(0.75), Inches(2.55), w_s2, Inches(5.3), s_chat,
        title="Real-Time Workspace Chat Interface",
        caption="Fig 7.11: Instant bi-directional messaging with user attribution and message timestamps"
    )
    
    add_image_panel(slide19, Inches(10.35), Inches(2.55), w_s2, Inches(5.3), s_file,
        title="Integrated Project File Sharing Repository",
        caption="Fig 7.12: Multipart file upload, MIME verification, file size indicator, and download pipeline"
    )
    
    add_card(slide19, Inches(0.75), Inches(8.05), Inches(18.5), Inches(2.05),
        "Performance Metrics & Discussion of Findings", [
            ("Real-Time Latency", "Socket.IO message propagation across concurrent client sessions measured < 45 ms; message order strictly preserved."),
            ("File Transfer Reliability", "File uploads of PDF reports, DOCX drafts, and ZIP archives (tested up to 25 MB) succeeded with 100% data integrity."),
            ("Security Verification", "Attempts to upload executable .bat and .exe files were immediately trapped and rejected by server-side MIME filters.")
        ],
        bg_color=CARD_BG_ALT
    )

    # -------------------------------------------------------------
    # SLIDE 20: CONCLUSION & FUTURE ENHANCEMENTS
    # -------------------------------------------------------------
    print("Building Slide 20: CONCLUSION...")
    slide20 = prs.slides[19]
    clean_and_prepare_slide(slide20, 20, "CONCLUSION AND FUTURE ENHANCEMENTS", "Summary of completed deliverables and the Phase 2 engineering roadmap")
    
    add_card(slide20, Inches(0.75), Inches(2.55), Inches(8.9), Inches(6.6),
        "Summary of Completed Work Done", [
            ("Successful Platform Delivery", "Successfully conceptualized, engineered, and validated HUDDLE: A Student Collaboration Platform tailored for academic engineering institutions."),
            ("Institutional Trust Enforced", "Eliminated external spam and fraud by implementing mandatory @cityengineeringcollege.ac.in domain validation with BCrypt and JWT security."),
            ("Automated Talent Matching", "Replaced haphazard word-of-mouth friend pairing with mathematical skill compatibility scoring, accelerating team formation."),
            ("Private Project Workspaces", "Protected student ideas through role-governed workspaces with structured collaboration request lifecycles."),
            ("Unified Communication & Files", "Integrated real-time Socket.IO chat and multipart file sharing into a single cohesive web application."),
            ("Production-Ready Full Stack", "Engineered on modern React 18, Node.js, Express, and PostgreSQL with robust REST APIs and WebSocket infrastructure.")
        ],
        bg_color=GREEN_BG, border_color=GREEN_BORDER, title_color=GREEN_TEXT
    )
    
    add_card(slide20, Inches(10.15), Inches(2.55), Inches(9.1), Inches(6.6),
        "Limitations & Future Roadmap", [
            ("Priority 1: Video Conferencing Integration", "[VIDEO CONFERENCING — PENDING IMPLEMENTATION]: Implement multi-party WebRTC video/audio calling and screen sharing directly within project workspaces for remote collaboration."),
            ("Campus Code Repository Linking", "Integrate GitHub and GitLab OAuth APIs to display real-time commit activity, pull requests, and repository statistics inside team workspaces."),
            ("Automated Resume & Skill Extraction", "Deploy NLP-based resume parsing to automatically ingest and tag student competencies from uploaded PDF resumes."),
            ("Mobile Progressive Web App (PWA)", "Develop offline-capable PWA capabilities and mobile push notifications for instant project alerts."),
            ("Inter-College Hackathon Federations", "Expand domain gating to support federated authentication across affiliated engineering universities for hackathons.")
        ]
    )
    
    add_callout_banner(slide20, Inches(0.75), Inches(9.35), Inches(18.5), Inches(0.75),
        "Phase 1 Complete: All modules up to and including File Sharing are 100% operational. Video Conferencing is reserved for Phase 2.",
        bg_color=CARD_BG_ALT, border_color=CARD_BORDER, text_color=NAVY
    )

    # -------------------------------------------------------------
    # SLIDE 21: REFERENCES
    # -------------------------------------------------------------
    print("Building Slide 21: REFERENCES...")
    slide21 = prs.slides[20]
    clean_and_prepare_slide(slide21, 21, "REFERENCES", "Scholarly literature, authoritative architectural standards, and technical references (IEEE Format)")
    
    references = [
        ("[1]", "E. Gamma, R. Helm, R. Johnson, and J. Vlissides, Design Patterns: Elements of Reusable Object-Oriented Software. Reading, MA: Addison-Wesley, 1994."),
        ("[2]", "A. Banks and E. Porcello, Learning React: Modern Patterns for Developing React Apps, 2nd ed. Sebastopol, CA: O'Reilly Media, 2020."),
        ("[3]", "M. Cantelon, M. Harter, T. J. Holowaychuk, and N. Rajlich, Node.js in Action, 2nd ed. Shelter Island, NY: Manning Publications, 2017."),
        ("[4]", "R. Elmasri and S. B. Navathe, Fundamentals of Database Systems, 7th ed. Boston, MA: Pearson, 2016."),
        ("[5]", "I. Fette and A. Melnikov, 'The WebSocket Protocol,' Internet Engineering Task Force (IETF), RFC 6455, Dec. 2011."),
        ("[6]", "M. Jones, J. Bradley, and N. Sakimura, 'JSON Web Token (JWT),' Internet Engineering Task Force (IETF), RFC 7519, May 2015."),
        ("[7]", "Socket.IO Project, 'Real-time bidirectional event-based communication,' Socket.IO v4.x Documentation, 2024. [Online]. Available: https://socket.io/docs/v4/"),
        ("[8]", "PostgreSQL Global Development Group, 'PostgreSQL 15.0 Documentation: The World's Most Advanced Open Source Relational Database,' 2024. [Online]. Available: https://www.postgresql.org/docs/15/")
    ]
    
    ref_card = slide21.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(2.55), Inches(18.5), Inches(7.5))
    ref_card.fill.solid()
    ref_card.fill.fore_color.rgb = CARD_BG
    ref_card.line.color.rgb = CARD_BORDER
    ref_card.line.width = Pt(1.5)
    
    tf = ref_card.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.4)
    tf.margin_right = Inches(0.4)
    tf.margin_top = Inches(0.3)
    
    p0 = tf.paragraphs[0]
    p0.text = "Authoritative Standards, Textbooks & Technical Documentation"
    p0.font.name = "Arial"
    p0.font.size = Pt(17)
    p0.font.bold = True
    p0.font.color.rgb = DARK_BLUE
    p0.space_after = Pt(14)
    
    for tag, ref_text in references:
        p = tf.add_paragraph()
        p.space_after = Pt(10)
        
        r1 = p.add_run()
        r1.text = tag + "  "
        r1.font.name = "Calibri"
        r1.font.size = Pt(14)
        r1.font.bold = True
        r1.font.color.rgb = NAVY
        
        r2 = p.add_run()
        r2.text = ref_text
        r2.font.name = "Calibri"
        r2.font.size = Pt(14)
        r2.font.color.rgb = TEXT_DARK

    print("Saving presentation...")
    prs.save(PPTX_PATH)
    print("SUCCESS: Presentation successfully generated and saved to:", PPTX_PATH)

if __name__ == "__main__":
    build_all_slides()
