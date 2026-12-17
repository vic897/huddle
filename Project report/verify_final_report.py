import fitz
import os

pdf_path = r'C:\Users\Vinay\Desktop\Huddle-Dev\Project report\HUDDLE_Mini_Project_Report_Final.pdf'
doc = fitz.open(pdf_path)

print(f"Total pages: {len(doc)}")

# 1. Check Page 2 blank
p2_text = doc[1].get_text().strip()
print(f"Page 2 strictly blank: {len(p2_text) == 0} (len={len(p2_text)})")

# 2. Check Principal name & System Requirements removal
full_text = "\n".join(page.get_text() for page in doc)
print(f"Contains 'Thipeswamy': {'Thipeswamy' in full_text}")
print(f"Contains 'Dr. P C Srikanth': {'Dr. P C Srikanth' in full_text}")
print(f"Contains 'SYSTEM REQUIREMENTS': {'SYSTEM REQUIREMENTS' in full_text}")
print(f"Contains 'Hardware Requirements': {'Hardware Requirements' in full_text}")
print(f"Contains 'Software Requirements': {'Software Requirements' in full_text}")

# 3. Check red text in PDF (color != 0 where red channel is high and green/blue low)
red_spans = []
for p_idx, page in enumerate(doc):
    d = page.get_text("dict")
    for b in d.get("blocks", []):
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                c = s.get("color", 0)
                r = (c >> 16) & 255
                g = (c >> 8) & 255
                b_col = c & 255
                if r > 100 and g < 60 and b_col < 60 and s.get("text", "").strip():
                    red_spans.append((p_idx + 1, s["text"], (r, g, b_col)))

print(f"Red-colored text spans found: {len(red_spans)}")
for item in red_spans[:10]:
    print(" ", item)

# 4. Check actual page numbers of all chapters, sections, and figures
toc_queries = [
    ("1. INTRODUCTION", "Chapter 1"),
    ("Background", "Background"),
    ("Objectives and Goals", "Objectives and Goals"),
    ("Purpose and Scope", "Purpose and Scope"),
    ("2. PROBLEM STATEMENT", "Chapter 2"),
    ("Existing System", "Existing System"),
    ("Limitations of Existing System", "Limitations of Existing System"),
    ("Proposed System", "Proposed System"),
    ("3. METHODOLOGY", "Chapter 3"),
    ("User Registration and Two-Tier", "User Registration and Two-Tier"),
    ("Student Profile & Competency", "Student Profile & Competency"),
    ("Tiered Project Pitch Publication", "Tiered Project Pitch Publication"),
    ("Deterministic Skill & Availability", "Deterministic Skill & Availability"),
    ("Structured Collaboration Request", "Structured Collaboration Request"),
    ("Real-Time Team Communication", "Real-Time Team Communication"),
    ("Secure File Sharing, Malware", "Secure File Sharing, Malware"),
    ("4. SYSTEM ANALYSIS AND DESIGN", "Chapter 4"),
    ("System Architecture", "System Architecture"),
    ("Data Flow Diagram (DFD Level 1)", "Data Flow Diagram (DFD Level 1)"),
    ("UML Diagrams", "UML Diagrams"),
    ("Use Case Diagram", "Use Case Diagram"),
    ("Sequence Diagram", "Sequence Diagram"),
    ("Activity Diagram", "Activity Diagram"),
    ("Class Diagram", "Class Diagram"),
    ("Component Diagram", "Component Diagram"),
    ("Database & Entity-Relationship", "Database & Entity-Relationship"),
    ("5. IMPLEMENTATION", "Chapter 5"),
    ("Module Description", "Module Description"),
    ("Frontend Presentation Tier", "Frontend Presentation Tier"),
    ("Backend Application Tier", "Backend Application Tier"),
    ("Database & Relational Persistence", "Database & Relational Persistence"),
    ("Two-Tier Authentication", "Two-Tier Authentication"),
    ("Matchmaking Algorithm", "Matchmaking Algorithm"),
    ("Persistent WebSocket Messaging", "Persistent WebSocket Messaging"),
    ("File Sharing, ClamAV Scanning", "File Sharing, ClamAV Scanning"),
    ("Idea Protection & Security", "Idea Protection & Security"),
    ("Video Conferencing Integration", "Video Conferencing Integration"),
    ("Deployment & Infrastructure", "Deployment & Infrastructure"),
    ("6. RESULTS AND DISCUSSION", "Chapter 6"),
    ("Demonstration of Implemented Features", "Demonstration of Implemented Features"),
    ("Technical Verification & Test Results", "Technical Verification & Test Results"),
    ("7. CONCLUSION AND FUTURE SCOPE", "Chapter 7"),
    ("Conclusion", "Conclusion"),
    ("Future Scope", "Future Scope"),
    ("BIBLIOGRAPHY", "BIBLIOGRAPHY"),
]

print("\n=== SECTION PAGE AUDIT ===")
for label, q in toc_queries:
    found = None
    for p_idx in range(8, len(doc)):  # body starts at physical page 9 (index 8)
        t = doc[p_idx].get_text()
        if q in t:
            phys = p_idx + 1
            arabic = phys - 8
            found = (phys, arabic)
            break
    print(f"  {label:38s} -> Phys P{found[0]:02d} (Report Page {found[1]})" if found else f"  {label:38s} -> NOT FOUND")

fig_queries = [
    ("Fig 4.1", "Figure 4.1:"),
    ("Fig 4.2", "Figure 4.2:"),
    ("Fig 4.3.1", "Figure 4.3.1:"),
    ("Fig 4.3.2", "Figure 4.3.2:"),
    ("Fig 4.3.3", "Figure 4.3.3:"),
    ("Fig 4.3.4", "Figure 4.3.4:"),
    ("Fig 4.3.5", "Figure 4.3.5:"),
    ("Fig 4.4", "Figure 4.4:"),
    ("Fig 6.1", "Figure 6.1:"),
    ("Fig 6.2", "Figure 6.2:"),
    ("Fig 6.3", "Figure 6.3:"),
    ("Fig 6.4", "Figure 6.4:"),
    ("Fig 6.5", "Figure 6.5:"),
    ("Fig 6.6", "Figure 6.6:"),
    ("Fig 6.7", "Figure 6.7:"),
    ("Fig 6.8", "Figure 6.8:"),
    ("Fig 6.9", "Figure 6.9:"),
    ("Fig 6.10", "Figure 6.10:"),
    ("Fig 6.11", "Figure 6.11:"),
    ("Fig 6.12", "Figure 6.12:"),
    ("Fig 6.13", "Figure 6.13:"),
]

print("\n=== FIGURE PAGE AUDIT ===")
for fnum, q in fig_queries:
    found = None
    for p_idx in range(8, len(doc)):
        if q in doc[p_idx].get_text():
            phys = p_idx + 1
            arabic = phys - 8
            found = (phys, arabic)
            break
    print(f"  {fnum:10s} -> Phys P{found[0]:02d} (Report Page {found[1]})" if found else f"  {fnum:10s} -> NOT FOUND")
