# HUDDLE MINI PROJECT REPORT — VERIFICATION & COMPLIANCE AUDIT

**Project:** HUDDLE: A STUDENT COLLABORATION PLATFORM  
**Institution:** City Engineering College, Bengaluru  
**Department:** Computer Science and Engineering  
**Academic Year:** 2024–2025  
**Project Guide:** Mrs. Gayathri N, Assistant Professor, Department of CSE  
**Team Members:**  
1. Vinaykumar S Mathpati (USN: 1CE24CS183)  
2. Vijay L (USN: 1CE24CS180)  
**Deliverables Directory:** `C:\Users\Vinay\Desktop\Huddle-Dev\Project report`  

---

## 1. Executive Summary

This verification report confirms the generation of the official college-ready Team Mini Project Report for **HUDDLE: A STUDENT COLLABORATION PLATFORM**. 

The generated deliverables adhere strictly to all formatting, structural, architectural, and visual presentation requirements specified by the department and Visvesvaraya Technological University (VTU) guidelines, faithfully reproducing the visual aesthetic and structural flow of the reference **Smart Voting System** report.

### Primary Deliverables Generated:
1. `HUDDLE_Mini_Project_Report.docx` (Complete, fully editable Microsoft Word document with updateable TOC/LOF, embedded figures, genuine screenshots, and custom double red page borders).
2. `HUDDLE_Mini_Project_Report.pdf` (High-fidelity vector-rendered PDF document generated directly via Microsoft Word COM automation, 47 pages total, matching academic typography and layout).
3. Supporting Architecture & UML Diagrams (`Project report/diagrams/`):
   - `Fig_5_1_System_Architecture.png`
   - `Fig_5_2_Data_Flow_Diagram.png` (DFD Level 1)
   - `Fig_5_3_1_Use_Case_Diagram.png`
   - `Fig_5_3_2_Sequence_Diagram.png`
   - `Fig_5_3_3_Activity_Diagram.png`
   - `Fig_5_3_4_Class_Diagram.png`
   - `Fig_5_3_5_Component_Diagram.png`
   - `Fig_5_4_Database_ER_Diagram.png`
4. Genuine Application Screenshots (`Project report/screenshots/`):
   - `Fig_7_1_Landing_Page.png`
   - `Fig_7_2_Registration_Login.png`
   - `Fig_7_3_Dashboard.png`
   - `Fig_7_4_Student_Profiles.png`
   - `Fig_7_5_Project_Details.png`
   - `Fig_7_6_Student_Profiles.png` (Student Directory)
   - `Fig_7_7_Create_Project_Post.png`
   - `Fig_7_8_Matching_Interface.png`
   - `Fig_7_9_Collaboration_Requests.png`
   - `Fig_7_10_Collaborations_Workspace.png`
   - `Fig_7_11_Real_Time_Messaging.png`
   - `Fig_7_12_File_Sharing_Interface.png`
   - `Fig_7_13_Video_Conferencing_Placeholder.png`

---

## 2. Codebase & Repository Inspection

The documentation was produced following an exhaustive audit of the actual Huddle repository:

| Repository Area | Inspected Files / Components | Verified Technical Baseline |
|---|---|---|
| **Frontend Tier** | `huddle-frontend/src/app/*`, `package.json`, `auth.ts`, `api.ts`, custom hooks | Next.js 16.3.3 (React 19, TypeScript 5, Turbopack, Tailwind CSS 4, Lucide Icons, `@stomp/stompjs`). Zero Prisma or Supabase dependencies. |
| **Backend Tier** | `huddle-backend/src/main/java/com/huddle/backend/*`, `pom.xml`, `application.yml` | Spring Boot 3.3.x on Java 17 LTS, Spring Data JPA, Spring Security 6 stateless JWT filter chain, BCrypt 10 rounds, WebSocket STOMP broker. |
| **Relational Database** | `huddle-backend/src/main/resources/db/migration/*` (V1–V6), live PostgreSQL | PostgreSQL 18 with 27 normalized relational tables managed via Flyway migrations. Live development data: 18 users, 16 project posts, 13 collab requests. |
| **Domain Authentication** | `AuthService.java`, `JwtAuthFilter.java`, `SecurityConfig.java` | Two-tier verification: SHA-256 mailbox confirmation tokens (24h expiry, 1-min cooldown) paired with institutional domain gate (`@cityengineeringcollege.ac.in`). |
| **Matchmaking Algorithm** | `MatchingService.java` | Deterministic linear combination: `(0.7 * skillScore) + (0.3 * availScore)`. Exact string set intersection; strict hard cutoff when `skillScore == 0.0`. |
| **Collaboration Lifecycle** | `CollabRequestService.java`, `CollaborationService.java` | State machine (`PENDING`, `ACCEPTED`, `REJECTED`, `WITHDRAWN`), automatic workspace provisioning, ownership transfer governance, member audit trails. |
| **Real-Time Messaging** | `ChatController.java`, `WebSocketConfig.java`, `WebSocketAuthInterceptor.java` | STOMP over SockJS fallback (`/ws`, `/topic`, `/app`). Persistence-first architecture: messages committed to PostgreSQL before relay. |
| **File Sharing Subsystem** | `ClamAVFileScanner.java`, `FileService.java`, `FileSafetyReviewService.java` | Multi-part uploads, SHA-256 cryptographic digests, ClamAV antivirus daemon integration via TCP socket INSTREAM protocol, fail-closed quarantine, 100MB user quota. |

---

## 3. Strict Scope Compliance — Video Conferencing Restriction

In strict compliance with project guidelines, **Video Conferencing has NOT been documented as an implemented feature**. It is not depicted as an operational component in the current architecture, functional requirements, or demonstrable results.

Clearly labeled placeholders have been reserved across the following report sections:
1. **Abstract**: Explicit scope notice indicating active development status.
2. **Chapter 1 (Section 1.3 - Purpose and Scope)**: Dedicated alert box defining milestone boundaries.
3. **Chapter 4 (Section 4.1 - Functional Requirements)**: Explicit requirement entry `FR-25` marked as placeholder.
4. **Chapter 5 (System Architecture & UML Diagrams)**: Dashed placeholder components in Fig 5.1, Fig 5.2, Fig 5.3.1, Fig 5.3.2, and Fig 5.3.5.
5. **Chapter 6 (Section 6.1.9 - Implementation)**: Implementation placeholder callout reserved for WebRTC signaling and media servers.
6. **Chapter 7 (Section 7.1 & Fig 7.13)**: Dedicated callout figure `Fig 7.13` reserved for genuine video call screenshots post-integration.
7. **Chapter 8 (Section 8.2.1 - Future Scope)**: Detailed technical roadmap for WebRTC mesh topology, interactive screen sharing, and peer whiteboard tools.

---

## 4. Visual Formatting & Academic Presentation Audit

The report was visually verified against the reference `Mini project sample report.pdf`:

- **Red Double-Line Page Borders**: Rendered identically on all pages via OpenXML `<w:pgBorders w:val="double" w:sz="12" w:space="24" w:color="C00000"/>`.
- **Title Page Composition**: Complete VTU header, authentic VTU emblem (`cover_image_1.jpeg`), degree statement, student names with USNs, project guide designation, authentic CEC emblem (`cover_image_2.jpeg`), department heading, and academic year.
- **Certificate Page Guarantee**: **Page 2 of the report is completely BLANK**, with zero headings, text, or signatures, intentionally reserved for the official certificate.
- **Headers & Footers**: Running project title with red double horizontal separator line; footer with red double separator line, "Dept of CSE , CEC", and dynamic page numbering.
- **Pagination Structure**: Roman numerals (`I` to `VI`) for preliminary matter (Declaration, Acknowledgement, Abstract, TOC, LOF); Arabic numerals starting at `1` for Chapter 1 through Bibliography.
- **Typography**: Times New Roman, bold section titles, centered chapter banners, justified body paragraphs with 1.15 line spacing and 6pt paragraph separation.

---

## 5. Items for Manual Confirmation

Prior to physical binding and final submission, the team may confirm the following minor administrative items:
1. **Academic Year**: Pre-filled as `2024–2025` (standard for V semester mini projects). If required by the department coordinator, this can be updated to `2025–2026` or `2026–2027` directly in the DOCX file.
2. **Official Certificate**: The official signed certificate document from the department should be inserted into Page 2 (the reserved blank page) during final physical binding.

---

## 6. Conclusion

The generated report is complete, technically authentic, visually compliant with VTU and City Engineering College academic standards, and ready for immediate academic evaluation and archival.
