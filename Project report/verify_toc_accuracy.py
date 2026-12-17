import fitz

doc = fitz.open('C:/Users/Vinay/Desktop/Huddle-Dev/Project report/HUDDLE_Mini_Project_Report_Revised.pdf')

# Check where each section actually starts (in Arabic numerals)
# Note: Physical page 9 is Arabic page 1.
# So Arabic Page = Physical Page - 8.

sections_to_check = [
    ("1. INTRODUCTION", "Chapter 1"),
    ("1.1 Background", "1.1 Background"),
    ("1.2 Objectives and Goals", "1.2 Objectives and Goals"),
    ("1.3 Purpose and Scope", "1.3 Purpose and Scope"),
    ("2. PROBLEM STATEMENT", "Chapter 2"),
    ("2.1 Existing System", "2.1 Existing System"),
    ("2.2 Proposed System", "2.2 Proposed System"),
    ("3. METHODOLOGY", "Chapter 3"),
    ("3.1 User Registration", "3.1 User Registration"),
    ("3.2 Student Profile", "3.2 Student Profile"),
    ("3.3 Tiered Project Pitch", "3.3 Tiered Project Pitch"),
    ("3.4 Deterministic Skill", "3.4 Deterministic Skill"),
    ("3.5 Structured Collaboration Request", "3.5 Structured Collaboration Request"),
    ("3.6 Real-Time Team Communication", "3.6 Real-Time Team Communication"),
    ("3.7 Secure File Sharing", "3.7 Secure File Sharing"),
    ("4. SYSTEM REQUIREMENTS SPECIFICATION", "Chapter 4"),
    ("4.1 Functional Requirements", "4.1 Functional Requirements"),
    ("4.2 Hardware Requirements", "4.2 Hardware Requirements"),
    ("4.3 Software Requirements", "4.3 Software Requirements"),
    ("4.4 Non-Functional Requirements", "4.4 Non-Functional Requirements"),
    ("5. SYSTEM ANALYSIS AND DESIGN", "Chapter 5"),
    ("5.1 System Architecture", "5.1 System Architecture"),
    ("5.2 Data Flow Diagram", "5.2 Data Flow Diagram"),
    ("5.3 UML Diagrams", "5.3 UML Diagrams"),
    ("5.3.1 Use Case Diagram", "5.3.1 Use Case Diagram"),
    ("5.3.2 Sequence Diagram", "5.3.2 Sequence Diagram"),
    ("5.3.3 Activity Diagram", "5.3.3 Activity Diagram"),
    ("5.3.4 Class Diagram", "5.3.4 Class Diagram"),
    ("5.3.5 Component Diagram", "5.3.5 Component Diagram"),
    ("5.4 Database & Entity-Relationship", "5.4 Database & Entity-Relationship"),
    ("6. IMPLEMENTATION", "Chapter 6"),
    ("6.1 Module Description", "6.1 Module Description"),
    ("6.1.1 Frontend Presentation", "6.1.1 Frontend Presentation"),
    ("6.1.2 Backend Application", "6.1.2 Backend Application"),
    ("6.1.3 Database & Relational", "6.1.3 Database & Relational"),
    ("6.1.4 Two-Tier Authentication", "6.1.4 Two-Tier Authentication"),
    ("6.1.5 Matchmaking Algorithm", "6.1.5 Matchmaking Algorithm"),
    ("6.1.6 Persistent WebSocket", "6.1.6 Persistent WebSocket"),
    ("6.1.7 File Sharing, ClamAV", "6.1.7 File Sharing, ClamAV"),
    ("6.1.8 Idea Protection", "6.1.8 Idea Protection"),
    ("6.1.9 Video Conferencing Integration", "6.1.9 Video Conferencing Integration"),
    ("6.1.10 Deployment & Infrastructure", "6.1.10 Deployment & Infrastructure"),
    ("7. RESULTS AND DISCUSSION", "Chapter 7"),
    ("7.1 Demonstration of Implemented Features", "7.1 Demonstration"),
    ("7.2 Technical Verification", "7.2 Technical Verification"),
    ("8. CONCLUSION AND FUTURE SCOPE", "Chapter 8"),
    ("8.1 Conclusion", "8.1 Conclusion"),
    ("8.2 Future Scope", "8.2 Future Scope"),
    ("BIBLIOGRAPHY", "BIBLIOGRAPHY"),
]

print("=== CHECKING ACTUAL PAGE NUMBERS OF SECTIONS ===")
for label, query in sections_to_check:
    found_page = None
    for p_idx in range(len(doc)):
        text = doc[p_idx].get_text()
        if query in text and "TABLE OF CONTENTS" not in text and "LIST OF FIGURES" not in text:
            # Physical page is p_idx + 1
            phys = p_idx + 1
            arabic = phys - 8 if phys >= 9 else f"Roman {phys-2}"
            found_page = (phys, arabic)
            break
    print(f"{label:45s} -> Found on Physical P{found_page[0]:02d} (Report Page: {found_page[1]})")

# Figures check
figures_to_check = [
    ("Fig 5.1", "Figure 5.1:"),
    ("Fig 5.2", "Figure 5.2:"),
    ("Fig 5.3.1", "Figure 5.3.1:"),
    ("Fig 5.3.2", "Figure 5.3.2:"),
    ("Fig 5.3.3", "Figure 5.3.3:"),
    ("Fig 5.3.4", "Figure 5.3.4:"),
    ("Fig 5.3.5", "Figure 5.3.5:"),
    ("Fig 5.4", "Figure 5.4:"),
    ("Fig 7.1", "Figure 7.1:"),
    ("Fig 7.2", "Figure 7.2:"),
    ("Fig 7.3", "Figure 7.3:"),
    ("Fig 7.4", "Figure 7.4:"),
    ("Fig 7.5", "Figure 7.5:"),
    ("Fig 7.6", "Figure 7.6:"),
    ("Fig 7.7", "Figure 7.7:"),
    ("Fig 7.8", "Figure 7.8:"),
    ("Fig 7.9", "Figure 7.9:"),
    ("Fig 7.10", "Figure 7.10:"),
    ("Fig 7.11", "Figure 7.11:"),
    ("Fig 7.12", "Figure 7.12:"),
    ("Fig 7.13", "Figure 7.13:"),
]

print("\n=== CHECKING ACTUAL PAGE NUMBERS OF FIGURES ===")
for fnum, query in figures_to_check:
    found_page = None
    for p_idx in range(len(doc)):
        text = doc[p_idx].get_text()
        if query in text and "LIST OF FIGURES" not in text:
            phys = p_idx + 1
            arabic = phys - 8
            found_page = (phys, arabic)
            break
    print(f"{fnum:12s} ({query:15s}) -> Physical P{found_page[0]:02d} (Report Page: {found_page[1]})")
