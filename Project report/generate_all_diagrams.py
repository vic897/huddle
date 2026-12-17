import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

diag_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams"
os.makedirs(diag_dir, exist_ok=True)

# Common styling helpers
BG_COLOR = "#FFFFFF"
TEXT_COLOR = "#1F2937"
PRIMARY_COLOR = "#1E40AF"     # Royal Blue
SECONDARY_COLOR = "#0D9488"   # Teal
ACCENT_COLOR = "#C00000"      # College Red
LIGHT_BLUE = "#EFF6FF"
LIGHT_TEAL = "#F0FDFA"
LIGHT_GRAY = "#F9FAFB"
BORDER_GRAY = "#9CA3AF"
PLACEHOLDER_COLOR = "#F59E0B" # Amber/Gold
PLACEHOLDER_BG = "#FFFBEB"

# -------------------------------------------------------------
# Fig 5.1: System Architecture
# -------------------------------------------------------------
def make_fig_5_1():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    # Title
    ax.text(5.5, 7.15, "Figure 5.1: System Architecture of Huddle Platform", 
            fontsize=13, fontweight='bold', ha='center', color=TEXT_COLOR, fontfamily='serif')

    # 1. Presentation Tier (Client)
    rect_client = patches.FancyBboxPatch((0.5, 5.0), 10.0, 1.8, boxstyle="round,pad=0.1", 
                                         ec=PRIMARY_COLOR, fc=LIGHT_BLUE, lw=1.5)
    ax.add_patch(rect_client)
    ax.text(0.7, 6.55, "PRESENTATION TIER (Next.js 16 / React 19 Frontend Client)", 
            fontsize=10, fontweight='bold', color=PRIMARY_COLOR, fontfamily='serif')

    client_boxes = [
        ("Tailwind Glass UI\n(Responsive Pages)", 0.8, 5.2, 2.1, 1.1),
        ("Client Auth & State\n(JWT & Institution Status)", 3.2, 5.2, 2.3, 1.1),
        ("REST API Client\n(Service Layer / Fetch)", 5.8, 5.2, 2.1, 1.1),
        ("STOMP / SockJS\n(Real-Time WebSocket)", 8.2, 5.2, 2.1, 1.1),
    ]
    for text, x, y, w, h in client_boxes:
        r = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", ec=PRIMARY_COLOR, fc="#FFFFFF", lw=1)
        ax.add_patch(r)
        ax.text(x + w/2, y + h/2, text, fontsize=8.5, ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    # Arrow Down
    ax.annotate('', xy=(5.5, 4.3), xytext=(5.5, 5.0),
                arrowprops=dict(arrowstyle="<->", color=ACCENT_COLOR, lw=2))
    ax.text(5.6, 4.65, "HTTPS REST & WSS Protocols", fontsize=8.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    # 2. Application Tier (Backend)
    rect_app = patches.FancyBboxPatch((0.5, 1.8), 10.0, 2.5, boxstyle="round,pad=0.1", 
                                      ec=SECONDARY_COLOR, fc=LIGHT_TEAL, lw=1.5)
    ax.add_patch(rect_app)
    ax.text(0.7, 4.05, "APPLICATION TIER (Spring Boot 3 / Java 17 Backend Engine)", 
            fontsize=10, fontweight='bold', color=SECONDARY_COLOR, fontfamily='serif')

    app_boxes = [
        ("Security Filter Chain\n(JWT Auth & Domain Gate)", 0.8, 2.8, 2.8, 1.0),
        ("WebSocket STOMP Broker\n(/ws, /topic, /app)", 3.8, 2.8, 2.8, 1.0),
        ("REST Controllers Layer\n(Auth, Users, Posts, Collab)", 6.8, 2.8, 3.5, 1.0),
        ("Matchmaking Engine\n(0.7 Skill + 0.3 Avail)", 0.8, 1.95, 2.8, 0.75),
        ("Collab Lifecycle Engine\n(Requests, Teams, Roles)", 3.8, 1.95, 2.8, 0.75),
        ("File Service & Quarantine\n(Safety Review & Quotas)", 6.8, 1.95, 3.5, 0.75),
    ]
    for text, x, y, w, h in app_boxes:
        r = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", ec=SECONDARY_COLOR, fc="#FFFFFF", lw=1)
        ax.add_patch(r)
        ax.text(x + w/2, y + h/2, text, fontsize=8, ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    # Arrow Down
    ax.annotate('', xy=(3.0, 1.2), xytext=(3.0, 1.8),
                arrowprops=dict(arrowstyle="<->", color=ACCENT_COLOR, lw=1.5))
    ax.annotate('', xy=(6.5, 1.2), xytext=(6.5, 1.8),
                arrowprops=dict(arrowstyle="<->", color=ACCENT_COLOR, lw=1.5))
    ax.annotate('', xy=(9.5, 1.2), xytext=(9.5, 1.8),
                arrowprops=dict(arrowstyle="<->", color=ACCENT_COLOR, lw=1.5))

    # 3. Data & Storage Tier
    rect_db = patches.FancyBboxPatch((0.5, 0.1), 4.8, 1.1, boxstyle="round,pad=0.05", ec=BORDER_GRAY, fc=LIGHT_GRAY, lw=1.5)
    ax.add_patch(rect_db)
    ax.text(2.9, 0.65, "PostgreSQL 18 Database\n(27 Tables, Flyway Migrations V1-V6)", 
            fontsize=8.5, fontweight='bold', ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    rect_storage = patches.FancyBboxPatch((5.5, 0.1), 2.5, 1.1, boxstyle="round,pad=0.05", ec=BORDER_GRAY, fc=LIGHT_GRAY, lw=1.5)
    ax.add_patch(rect_storage)
    ax.text(6.75, 0.65, "Local File Storage\n(SHA-256 Checksums)", 
            fontsize=8.5, fontweight='bold', ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    rect_clam = patches.FancyBboxPatch((8.2, 0.1), 2.3, 1.1, boxstyle="round,pad=0.05", ec=BORDER_GRAY, fc=LIGHT_GRAY, lw=1.5)
    ax.add_patch(rect_clam)
    ax.text(9.35, 0.65, "ClamAV Daemon\n(INSTREAM Protocol)", 
            fontsize=8.5, fontweight='bold', ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    # Video conferencing placeholder watermark banner at top right
    rect_ph = patches.FancyBboxPatch((4.5, 4.3), 5.8, 0.55, boxstyle="round,pad=0.05", 
                                     ec=PLACEHOLDER_COLOR, fc=PLACEHOLDER_BG, lw=1.5, ls="--")
    ax.add_patch(rect_ph)
    ax.text(7.4, 4.58, "[PLACEHOLDER — VIDEO CONFERENCING MODULE: TO BE UPDATED AFTER IMPLEMENTATION]", 
            fontsize=7, fontweight='bold', ha='center', va='center', color=PLACEHOLDER_COLOR, fontfamily='serif')

    plt.tight_layout()
    plt.savefig(os.path.join(diag_dir, "Fig_5_1_System_Architecture.png"), dpi=300)
    plt.close()

# -------------------------------------------------------------
# Fig 5.2: Data Flow Diagram
# -------------------------------------------------------------
def make_fig_5_2():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    ax.text(5.5, 7.15, "Figure 5.2: Data Flow Diagram (DFD Level 1) of Huddle Platform", 
            fontsize=13, fontweight='bold', ha='center', color=TEXT_COLOR, fontfamily='serif')

    # External Entity: Student User
    rect_user = patches.Rectangle((0.5, 3.0), 1.8, 2.0, ec=PRIMARY_COLOR, fc=LIGHT_BLUE, lw=1.5)
    ax.add_patch(rect_user)
    ax.text(1.4, 4.0, "External Entity\nSTUDENT\nUSER", fontsize=9.5, fontweight='bold', ha='center', va='center', color=PRIMARY_COLOR, fontfamily='serif')

    # Processes (Circles/Round Bboxes)
    procs = [
        ("1.0\nRegistration &\nDomain Auth", 3.2, 5.5),
        ("2.0\nProfile & Skills\nManagement", 3.2, 3.8),
        ("3.0\nProject Post &\nDiscovery", 3.2, 2.1),
        ("4.0\nMatchmaking\n(0.7S + 0.3A)", 6.0, 5.5),
        ("5.0\nCollaboration\n& Teams", 6.0, 3.8),
        ("6.0\nReal-Time\nMessaging", 6.0, 2.1),
        ("7.0\nFile Sharing &\nClamAV Scan", 8.8, 3.8)
    ]
    for text, x, y in procs:
        c = patches.Circle((x, y), 0.75, ec=SECONDARY_COLOR, fc=LIGHT_TEAL, lw=1.5)
        ax.add_patch(c)
        ax.text(x, y, text, fontsize=7.5, ha='center', va='center', fontweight='bold', color=TEXT_COLOR, fontfamily='serif')

    # Data Stores (Open Rectangles)
    stores = [
        ("D1: Users & Tokens", 3.2, 0.7, 2.2, 0.5),
        ("D2: Projects & Posts", 6.0, 0.7, 2.2, 0.5),
        ("D3: Collabs & Messages", 8.8, 0.7, 2.4, 0.5),
        ("D4: Files & Quarantine", 8.8, 5.5, 2.2, 0.5),
    ]
    for name, x, y, w, h in stores:
        r = patches.Rectangle((x - w/2, y - h/2), w, h, ec=BORDER_GRAY, fc=LIGHT_GRAY, lw=1.2)
        ax.add_patch(r)
        ax.text(x, y, name, fontsize=8, fontweight='bold', ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    # Connecting Flow Lines
    flows = [
        ((2.3, 4.5), (2.45, 5.5), "Signup/Login"),
        ((2.3, 4.0), (2.45, 3.8), "Profile Data"),
        ((2.3, 3.5), (2.45, 2.1), "Project Pitch"),
        ((3.95, 5.5), (5.25, 5.5), "Skill & Avail"),
        ((3.95, 3.8), (5.25, 3.8), "Collab Request"),
        ((6.75, 3.8), (8.05, 3.8), "Shared Files"),
        ((6.75, 2.1), (8.8, 1.0), "Save Chat"),
    ]
    for p1, p2, lbl in flows:
        ax.annotate('', xy=p2, xytext=p1, arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR, lw=1.2))

    # Placeholder note
    rect_ph = patches.FancyBboxPatch((0.5, 0.3), 2.2, 1.0, boxstyle="round,pad=0.05", ec=PLACEHOLDER_COLOR, fc=PLACEHOLDER_BG, lw=1, ls="--")
    ax.add_patch(rect_ph)
    ax.text(1.6, 0.8, "[PLACEHOLDER:\nVideo Conferencing\nStream Data Flow]", fontsize=7, fontweight='bold', ha='center', va='center', color=PLACEHOLDER_COLOR, fontfamily='serif')

    plt.tight_layout()
    plt.savefig(os.path.join(diag_dir, "Fig_5_2_Data_Flow_Diagram.png"), dpi=300)
    plt.close()

# -------------------------------------------------------------
# Fig 5.3.1: Use Case Diagram
# -------------------------------------------------------------
def make_fig_5_3_1():
    fig, ax = plt.subplots(figsize=(10.5, 7.5), dpi=300)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    ax.text(5.25, 7.15, "Figure 5.3.1: Use Case Diagram of Huddle Platform", 
            fontsize=13, fontweight='bold', ha='center', color=TEXT_COLOR, fontfamily='serif')

    # System Boundary Box
    rect_sys = patches.Rectangle((2.4, 0.4), 6.0, 6.4, ec=BORDER_GRAY, fc="#FAFAFA", lw=1.5)
    ax.add_patch(rect_sys)
    ax.text(2.6, 6.55, "Huddle Platform System Boundary", fontsize=9.5, fontweight='bold', color=PRIMARY_COLOR, fontfamily='serif')

    # Actors: Left (Student), Right (Admin)
    # Actor Student
    ax.scatter([1.0], [5.0], s=350, ec=PRIMARY_COLOR, fc=LIGHT_BLUE, lw=1.5) # Head
    ax.plot([1.0, 1.0], [4.7, 3.8], color=PRIMARY_COLOR, lw=2) # Torso
    ax.plot([0.5, 1.5], [4.4, 4.4], color=PRIMARY_COLOR, lw=2) # Arms
    ax.plot([1.0, 0.6], [3.8, 3.0], color=PRIMARY_COLOR, lw=2) # Leg 1
    ax.plot([1.0, 1.4], [3.8, 3.0], color=PRIMARY_COLOR, lw=2) # Leg 2
    ax.text(1.0, 2.65, "Verified Student", fontsize=9.5, fontweight='bold', ha='center', color=PRIMARY_COLOR, fontfamily='serif')

    # Actor Admin
    ax.scatter([9.5], [4.5], s=350, ec=ACCENT_COLOR, fc="#FFF1F2", lw=1.5)
    ax.plot([9.5, 9.5], [4.2, 3.3], color=ACCENT_COLOR, lw=2)
    ax.plot([9.0, 10.0], [3.9, 3.9], color=ACCENT_COLOR, lw=2)
    ax.plot([9.5, 9.1], [3.3, 2.5], color=ACCENT_COLOR, lw=2)
    ax.plot([9.5, 9.9], [3.3, 2.5], color=ACCENT_COLOR, lw=2)
    ax.text(9.5, 2.15, "System Admin", fontsize=9.5, fontweight='bold', ha='center', color=ACCENT_COLOR, fontfamily='serif')

    # Use Cases (Ellipses)
    ucs = [
        ("Register with Institutional Email", 5.4, 6.0),
        ("Manage Skills & Availability Profile", 5.4, 5.3),
        ("Publish Project (Brief + Full Spec)", 5.4, 4.6),
        ("Discover Projects & View Match Score", 5.4, 3.9),
        ("Send / Accept Collaboration Request", 5.4, 3.2),
        ("Collaborate via Real-Time Chat Channel", 5.4, 2.5),
        ("Upload, Scan (ClamAV) & Share Files", 5.4, 1.8),
        ("Review Overdue Files & Moderate Content", 5.4, 1.1),
    ]

    for label, x, y in ucs:
        el = patches.Ellipse((x, y), 3.8, 0.55, ec=SECONDARY_COLOR, fc="#FFFFFF", lw=1.2)
        ax.add_patch(el)
        ax.text(x, y, label, fontsize=8, ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')
        # Line from student
        if y > 1.5:
            ax.plot([1.4, x - 1.9], [4.0, y], color=PRIMARY_COLOR, lw=0.9, ls="-")
        # Line from admin
        if y < 2.0 or y > 5.5:
            ax.plot([9.0, x + 1.9], [3.5, y], color=ACCENT_COLOR, lw=0.9, ls="-")

    # Placeholder use case
    el_ph = patches.Ellipse((5.4, 0.55), 4.2, 0.45, ec=PLACEHOLDER_COLOR, fc=PLACEHOLDER_BG, lw=1.2, ls="--")
    ax.add_patch(el_ph)
    ax.text(5.4, 0.55, "<<Future>> Join Video Conference [PLACEHOLDER]", fontsize=7, fontweight='bold', ha='center', va='center', color=PLACEHOLDER_COLOR, fontfamily='serif')

    plt.tight_layout()
    plt.savefig(os.path.join(diag_dir, "Fig_5_3_1_Use_Case_Diagram.png"), dpi=300)
    plt.close()

# -------------------------------------------------------------
# Fig 5.3.2: Sequence Diagram
# -------------------------------------------------------------
def make_fig_5_3_2():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    ax.text(5.5, 7.15, "Figure 5.3.2: Sequence Diagram: Collaboration Request & Team Formation", 
            fontsize=13, fontweight='bold', ha='center', color=TEXT_COLOR, fontfamily='serif')

    lifelines = [
        ("Student A\n(Requester)", 1.2),
        ("Next.js Client\n(Frontend UI)", 3.4),
        ("Spring Boot API\n(CollabService)", 5.6),
        ("PostgreSQL\nDatabase", 7.8),
        ("Student B\n(Post Owner)", 9.8)
    ]

    for label, x in lifelines:
        r = patches.Rectangle((x - 0.9, 6.2), 1.8, 0.65, ec=PRIMARY_COLOR, fc=LIGHT_BLUE, lw=1.2)
        ax.add_patch(r)
        ax.text(x, 6.52, label, fontsize=8, fontweight='bold', ha='center', va='center', color=PRIMARY_COLOR, fontfamily='serif')
        ax.plot([x, x], [6.2, 0.8], color=BORDER_GRAY, lw=1, ls="--")

    steps = [
        (1.2, 3.4, 5.8, "1. Click 'Request to Join' (with Pitch)"),
        (3.4, 5.6, 5.4, "2. POST /api/collab-requests (Bearer Token)"),
        (5.6, 7.8, 5.0, "3. INSERT collab_requests (status=PENDING)"),
        (7.8, 5.6, 4.6, "4. Return CollabRequest Record"),
        (5.6, 9.8, 4.2, "5. WS Notification: 'New Collaboration Request'"),
        (9.8, 3.4, 3.8, "6. Owner reviews pitch on Requests Page"),
        (9.8, 5.6, 3.4, "7. POST /api/collab-requests/{id}/accept"),
        (5.6, 7.8, 3.0, "8. UPDATE status=ACCEPTED; INSERT collaborations"),
        (5.6, 7.8, 2.6, "9. INSERT collaboration_members (MEMBER role)"),
        (5.6, 3.4, 2.2, "10. WS Broadcast: Team Workspace Created"),
        (3.4, 1.2, 1.8, "11. Redirect to /collaborations/{id} (Channel Live)"),
        (1.2, 9.8, 1.4, "12. Real-Time Chat & File Sharing Enabled"),
    ]

    for x1, x2, y, txt in steps:
        direction = "->" if x2 > x1 else "<-"
        ax.annotate('', xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR if "INSERT" in txt or "UPDATE" in txt else TEXT_COLOR, lw=1.2))
        mid_x = (x1 + x2) / 2
        ax.text(mid_x, y + 0.12, txt, fontsize=7.2, ha='center', va='bottom', color=TEXT_COLOR, fontfamily='serif')

    # Placeholder note
    rect_ph = patches.FancyBboxPatch((1.2, 0.4), 8.6, 0.35, boxstyle="round,pad=0.05", ec=PLACEHOLDER_COLOR, fc=PLACEHOLDER_BG, lw=1, ls="--")
    ax.add_patch(rect_ph)
    ax.text(5.5, 0.57, "[PLACEHOLDER — VIDEO CONFERENCING SIGNALING CALL FLOW: TO BE ADDED IN FUTURE]", 
            fontsize=7, fontweight='bold', ha='center', va='center', color=PLACEHOLDER_COLOR, fontfamily='serif')

    plt.tight_layout()
    plt.savefig(os.path.join(diag_dir, "Fig_5_3_2_Sequence_Diagram.png"), dpi=300)
    plt.close()

# -------------------------------------------------------------
# Fig 5.3.3: Activity Diagram
# -------------------------------------------------------------
def make_fig_5_3_3():
    fig, ax = plt.subplots(figsize=(10.5, 7.5), dpi=300)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    ax.text(5.25, 7.15, "Figure 5.3.3: Activity Diagram: Matchmaking & File Sharing Lifecycle", 
            fontsize=13, fontweight='bold', ha='center', color=TEXT_COLOR, fontfamily='serif')

    # Start Node
    ax.scatter([1.0], [6.4], s=250, ec=TEXT_COLOR, fc=TEXT_COLOR)

    nodes = [
        ("User logs in & accesses\nMatching Engine", 1.0, 5.3, 1.8, 0.7),
        ("Extract candidate pool\n(skills, availability)", 1.0, 4.0, 1.8, 0.7),
        ("Compute Skill Score\n(Exact String Intersection)", 1.0, 2.7, 1.8, 0.7),
        ("Compute Availability Score\n(Time slot overlap)", 3.4, 2.7, 1.8, 0.7),
        ("Score = 0.7*Skill + 0.3*Avail\nFilter Score == 0.0", 3.4, 4.0, 1.8, 0.7),
        ("Rank candidates/projects\nDescending by composite score", 3.4, 5.3, 1.8, 0.7),
        ("User sends Collab Request\nwith pitch message", 5.8, 5.3, 1.8, 0.7),
        ("Project owner accepts\nrequest & creates team", 5.8, 4.0, 1.8, 0.7),
        ("Team member uploads file\n(SHA-256 + MIME check)", 5.8, 2.7, 1.8, 0.7),
        ("ClamAV INSTREAM scan\nMalware Check", 8.2, 2.7, 1.8, 0.7),
        ("File APPROVED\nSaved to disk & DB", 8.2, 4.2, 1.8, 0.6),
        ("File QUARANTINED\nAlert Admin", 8.2, 1.3, 1.8, 0.6),
    ]

    for txt, x, y, w, h in nodes:
        r = patches.FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.08", 
                                   ec=PRIMARY_COLOR if "ClamAV" not in txt else SECONDARY_COLOR, 
                                   fc=LIGHT_BLUE if "ClamAV" not in txt else LIGHT_TEAL, lw=1.2)
        ax.add_patch(r)
        ax.text(x, y, txt, fontsize=7.2, ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    # Decision Diamond for ClamAV
    d_x, d_y = 8.2, 2.7
    # connectors
    ax.annotate('', xy=(1.0, 5.65), xytext=(1.0, 6.25), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(1.0, 4.35), xytext=(1.0, 4.95), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(1.0, 3.05), xytext=(1.0, 3.65), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(2.5, 2.7), xytext=(1.9, 2.7), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(3.4, 3.65), xytext=(3.4, 3.05), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(3.4, 4.95), xytext=(3.4, 4.35), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(4.9, 5.3), xytext=(4.3, 5.3), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(5.8, 4.35), xytext=(5.8, 4.95), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(5.8, 3.05), xytext=(5.8, 3.65), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(7.3, 2.7), xytext=(6.7, 2.7), arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate('', xy=(8.2, 3.9), xytext=(8.2, 3.05), arrowprops=dict(arrowstyle="->", color="green", lw=1.2))
    ax.text(8.3, 3.5, "Clean", fontsize=7.5, color="green", fontweight='bold', fontfamily='serif')
    ax.annotate('', xy=(8.2, 1.6), xytext=(8.2, 2.35), arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR, lw=1.2))
    ax.text(8.3, 1.9, "Infected", fontsize=7.5, color=ACCENT_COLOR, fontweight='bold', fontfamily='serif')

    # End Node
    ax.scatter([8.2], [5.5], s=250, ec=TEXT_COLOR, fc="#FFFFFF", lw=1.5)
    ax.scatter([8.2], [5.5], s=120, ec=TEXT_COLOR, fc=TEXT_COLOR)
    ax.annotate('', xy=(8.2, 5.35), xytext=(8.2, 4.5), arrowprops=dict(arrowstyle="->", lw=1.2))

    plt.tight_layout()
    plt.savefig(os.path.join(diag_dir, "Fig_5_3_3_Activity_Diagram.png"), dpi=300)
    plt.close()

# -------------------------------------------------------------
# Fig 5.3.4: Class Diagram
# -------------------------------------------------------------
def make_fig_5_3_4():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    ax.text(5.5, 7.15, "Figure 5.3.4: Class Diagram (Entity Domain Models)", 
            fontsize=13, fontweight='bold', ha='center', color=TEXT_COLOR, fontfamily='serif')

    classes = [
        ("User", 0.5, 4.2, 2.8, 2.4, [
            "- id: UUID",
            "- email: String",
            "- passwordHash: String",
            "- displayName: String",
            "- institutionStatus: Enum",
            "- emailVerified: Boolean",
            "+ verifyEmail()",
            "+ getSkills(): Set<String>"
        ]),
        ("ProjectPost", 4.1, 4.2, 3.0, 2.4, [
            "- id: UUID",
            "- title: String",
            "- briefDescription: String",
            "- fullDescription: String",
            "- posterId: UUID",
            "- openToCollab: Boolean",
            "+ getDesiredSkills()",
            "+ matchesCriteria()"
        ]),
        ("CollabRequest", 7.7, 4.2, 2.8, 2.4, [
            "- id: UUID",
            "- senderId: UUID",
            "- receiverId: UUID",
            "- postId: UUID",
            "- status: RequestStatus",
            "- pitchMessage: String",
            "+ accept()",
            "+ reject()"
        ]),
        ("Collaboration", 2.2, 1.0, 3.0, 2.2, [
            "- id: UUID",
            "- projectPostId: UUID",
            "- status: CollabStatus",
            "- createdAt: Timestamp",
            "- archivedAt: Timestamp",
            "+ addMember()",
            "+ archive()"
        ]),
        ("ProjectFile", 6.0, 1.0, 3.0, 2.2, [
            "- id: UUID",
            "- collaborationId: UUID",
            "- uploaderId: UUID",
            "- filename: String",
            "- sizeBytes: Long",
            "- checksumSha256: String",
            "- safetyStatus: FileSafetyStatus",
            "+ scanFile(ClamAV)"
        ]),
    ]

    for name, x, y, w, h, members in classes:
        # Header box
        r_hdr = patches.Rectangle((x, y + h - 0.45), w, 0.45, ec=PRIMARY_COLOR, fc=LIGHT_BLUE, lw=1.2)
        ax.add_patch(r_hdr)
        ax.text(x + w/2, y + h - 0.22, name, fontsize=8.5, fontweight='bold', ha='center', va='center', color=PRIMARY_COLOR, fontfamily='serif')

        # Body box
        r_body = patches.Rectangle((x, y), w, h - 0.45, ec=PRIMARY_COLOR, fc="#FFFFFF", lw=1.2)
        ax.add_patch(r_body)

        curr_y = y + h - 0.65
        for m in members:
            ax.text(x + 0.1, curr_y, m, fontsize=7.2, va='top', color=TEXT_COLOR, fontfamily='serif')
            curr_y -= 0.22

    # Associations
    ax.annotate('', xy=(4.1, 5.4), xytext=(3.3, 5.4), arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR, lw=1.2))
    ax.text(3.7, 5.5, "1..*", fontsize=7.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    ax.annotate('', xy=(7.7, 5.4), xytext=(7.1, 5.4), arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR, lw=1.2))
    ax.text(7.4, 5.5, "0..*", fontsize=7.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    ax.annotate('', xy=(3.7, 3.2), xytext=(5.6, 4.2), arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR, lw=1.2))
    ax.text(4.8, 3.6, "creates 1", fontsize=7.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    ax.annotate('', xy=(6.0, 2.1), xytext=(5.2, 2.1), arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR, lw=1.2))
    ax.text(5.6, 2.2, "1..*", fontsize=7.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    plt.tight_layout()
    plt.savefig(os.path.join(diag_dir, "Fig_5_3_4_Class_Diagram.png"), dpi=300)
    plt.close()

# -------------------------------------------------------------
# Fig 5.3.5: Component Diagram
# -------------------------------------------------------------
def make_fig_5_3_5():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    ax.text(5.5, 7.15, "Figure 5.3.5: Component Diagram of Huddle Architecture", 
            fontsize=13, fontweight='bold', ha='center', color=TEXT_COLOR, fontfamily='serif')

    # Frontend Package
    rf = patches.Rectangle((0.6, 3.8), 4.4, 2.8, ec=PRIMARY_COLOR, fc=LIGHT_BLUE, lw=1.5, ls="--")
    ax.add_patch(rf)
    ax.text(0.8, 6.35, "Frontend Components (Next.js 16)", fontsize=9.5, fontweight='bold', color=PRIMARY_COLOR, fontfamily='serif')

    fe_cmps = [
        ("Auth Context & Gate\n(JWT Guard)", 0.8, 5.0, 1.8, 0.9),
        ("Project Explorer\n(Filter & Pitch)", 2.9, 5.0, 1.9, 0.9),
        ("Messaging Client\n(STOMP / SockJS)", 0.8, 4.0, 1.8, 0.8),
        ("File Manager UI\n(Upload & Quotas)", 2.9, 4.0, 1.9, 0.8),
    ]
    for txt, x, y, w, h in fe_cmps:
        r = patches.Rectangle((x, y), w, h, ec=PRIMARY_COLOR, fc="#FFFFFF", lw=1.2)
        ax.add_patch(r)
        ax.text(x + w/2, y + h/2, txt, fontsize=7.5, ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    # Backend Package
    rb = patches.Rectangle((5.8, 2.0), 4.6, 4.6, ec=SECONDARY_COLOR, fc=LIGHT_TEAL, lw=1.5, ls="--")
    ax.add_patch(rb)
    ax.text(6.0, 6.35, "Backend Components (Spring Boot 3)", fontsize=9.5, fontweight='bold', color=SECONDARY_COLOR, fontfamily='serif')

    be_cmps = [
        ("Security Filter\n(JwtAuthFilter)", 6.0, 5.2, 2.0, 0.8),
        ("WebSocket Interceptor\n(Channel Guard)", 8.2, 5.2, 2.0, 0.8),
        ("Matchmaker Service\n(70/30 Engine)", 6.0, 4.2, 2.0, 0.8),
        ("Collab Lifecycle\n(Requests/Teams)", 8.2, 4.2, 2.0, 0.8),
        ("File Storage Service\n(Local Disk)", 6.0, 3.2, 2.0, 0.8),
        ("ClamAV Scanner\n(TCP INSTREAM)", 8.2, 3.2, 2.0, 0.8),
        ("JPA Repositories\n(Hibernate 6)", 6.0, 2.2, 4.2, 0.7),
    ]
    for txt, x, y, w, h in be_cmps:
        r = patches.Rectangle((x, y), w, h, ec=SECONDARY_COLOR, fc="#FFFFFF", lw=1.2)
        ax.add_patch(r)
        ax.text(x + w/2, y + h/2, txt, fontsize=7.5, ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    # Connecting arrows
    ax.annotate('', xy=(5.8, 5.2), xytext=(5.0, 5.2), arrowprops=dict(arrowstyle="<->", color=ACCENT_COLOR, lw=2))
    ax.text(5.4, 5.35, "REST / WS", fontsize=8, ha='center', fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    # Database & Storage
    r_db = patches.Rectangle((0.6, 0.5), 4.4, 1.2, ec=BORDER_GRAY, fc=LIGHT_GRAY, lw=1.2)
    ax.add_patch(r_db)
    ax.text(2.8, 1.1, "PostgreSQL 18 RDBMS\n(Flyway Migrations V1-V6, 27 Relational Tables)", 
            fontsize=8.5, fontweight='bold', ha='center', va='center', color=TEXT_COLOR, fontfamily='serif')

    ax.annotate('', xy=(6.0, 2.2), xytext=(3.5, 1.7), arrowprops=dict(arrowstyle="<->", color=BORDER_GRAY, lw=1.5))

    # Placeholder
    r_ph = patches.Rectangle((5.8, 0.5), 4.6, 1.2, ec=PLACEHOLDER_COLOR, fc=PLACEHOLDER_BG, lw=1.2, ls="--")
    ax.add_patch(r_ph)
    ax.text(8.1, 1.1, "[PLACEHOLDER — VIDEO CONFERENCING\nWEBRTC GATEWAY COMPONENT:\nTO BE ADDED IN FUTURE]", 
            fontsize=7.5, fontweight='bold', ha='center', va='center', color=PLACEHOLDER_COLOR, fontfamily='serif')

    plt.tight_layout()
    plt.savefig(os.path.join(diag_dir, "Fig_5_3_5_Component_Diagram.png"), dpi=300)
    plt.close()

# -------------------------------------------------------------
# Fig 5.4: Database ER Diagram
# -------------------------------------------------------------
def make_fig_5_4():
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.5)
    ax.axis('off')

    ax.text(5.5, 7.15, "Figure 5.4: Entity-Relationship (ER) Schema of Huddle Relational Store", 
            fontsize=13, fontweight='bold', ha='center', color=TEXT_COLOR, fontfamily='serif')

    tables = [
        ("users", 0.5, 4.3, 2.5, 2.3, ["PK id: uuid", "email: varchar", "password_hash: varchar", "institution_status: varchar", "email_verified: boolean"]),
        ("user_skills", 0.5, 1.5, 2.5, 1.8, ["PK id: uuid", "FK user_id: uuid", "skill_name: varchar", "category: varchar"]),
        ("project_posts", 4.0, 4.3, 2.8, 2.3, ["PK id: uuid", "title: varchar", "brief_description: text", "full_description: text", "FK poster_id: uuid", "open_to_collab: boolean"]),
        ("collab_requests", 4.0, 1.5, 2.8, 2.0, ["PK id: uuid", "FK sender_id: uuid", "FK receiver_id: uuid", "FK post_id: uuid", "status: varchar", "pitch_message: text"]),
        ("collaborations", 7.8, 4.3, 2.7, 2.1, ["PK id: uuid", "FK project_post_id: uuid", "status: varchar", "created_at: timestamp", "archived_at: timestamp"]),
        ("project_files", 7.8, 1.5, 2.7, 2.0, ["PK id: uuid", "FK collaboration_id: uuid", "FK uploader_id: uuid", "filename: varchar", "checksum_sha256: varchar", "safety_status: varchar"]),
    ]

    for name, x, y, w, h, cols in tables:
        # Table Header
        r_hdr = patches.Rectangle((x, y + h - 0.4), w, 0.4, ec=PRIMARY_COLOR, fc=LIGHT_BLUE, lw=1.2)
        ax.add_patch(r_hdr)
        ax.text(x + w/2, y + h - 0.2, name.upper(), fontsize=8.5, fontweight='bold', ha='center', va='center', color=PRIMARY_COLOR, fontfamily='serif')

        # Table Body
        r_bdy = patches.Rectangle((x, y), w, h - 0.4, ec=BORDER_GRAY, fc="#FFFFFF", lw=1)
        ax.add_patch(r_bdy)

        cy = y + h - 0.6
        for c in cols:
            is_pk = "PK" in c
            is_fk = "FK" in c
            col_color = ACCENT_COLOR if is_pk else (PRIMARY_COLOR if is_fk else TEXT_COLOR)
            ax.text(x + 0.1, cy, c, fontsize=7.2, va='top', color=col_color, fontfamily='serif', fontweight='bold' if (is_pk or is_fk) else 'normal')
            cy -= 0.24

    # ER Relationship lines
    ax.annotate('', xy=(0.5 + 2.5, 5.2), xytext=(4.0, 5.2), arrowprops=dict(arrowstyle="<-", color=ACCENT_COLOR, lw=1.2))
    ax.text(3.3, 5.3, "1 : N", fontsize=7.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    ax.annotate('', xy=(1.7, 3.3), xytext=(1.7, 4.3), arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR, lw=1.2))
    ax.text(1.8, 3.8, "1 : N", fontsize=7.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    ax.annotate('', xy=(5.4, 3.5), xytext=(5.4, 4.3), arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR, lw=1.2))
    ax.text(5.5, 3.9, "1 : N", fontsize=7.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    ax.annotate('', xy=(6.8, 5.2), xytext=(7.8, 5.2), arrowprops=dict(arrowstyle="<-", color=ACCENT_COLOR, lw=1.2))
    ax.text(7.3, 5.3, "1 : 1", fontsize=7.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    ax.annotate('', xy=(9.1, 3.5), xytext=(9.1, 4.3), arrowprops=dict(arrowstyle="->", color=ACCENT_COLOR, lw=1.2))
    ax.text(9.2, 3.9, "1 : N", fontsize=7.5, fontweight='bold', color=ACCENT_COLOR, fontfamily='serif')

    plt.tight_layout()
    plt.savefig(os.path.join(diag_dir, "Fig_5_4_Database_ER_Diagram.png"), dpi=300)
    plt.close()

print("Generating all 6 architectural and UML diagrams...")
make_fig_5_1()
make_fig_5_2()
make_fig_5_3_1()
make_fig_5_3_2()
make_fig_5_3_3()
make_fig_5_3_4()
make_fig_5_3_5()
make_fig_5_4()
print("All diagrams generated successfully at 300 DPI!")
