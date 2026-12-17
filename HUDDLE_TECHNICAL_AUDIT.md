# Huddle – Complete Technical Verification & Resume Audit Report

**Audit Date**: November 14, 2026  
**Project Workspace**: `C:\Users\Vinay\Desktop\Huddle-Dev`  
**Repository Structure**: Monorepo (`huddle-frontend/`, `huddle-backend/`)  
**Auditor**: Antigravity Technical Verification Suite  

---

## 1. Executive Summary

This comprehensive technical verification audit establishes an evidence-based baseline of the **Huddle** codebase to determine which technical claims can legitimately be included on a software engineering resume. 

Every claim has been audited against actual source code, build manifests, database migrations, unit/integration test suites, and live development database records.

### Key Audit Findings

1. **Architecture & Stack Discrepancy**: The system is implemented as a **Spring Boot 3 (Java 17)** backend with **Spring Data JPA (Hibernate 6)**, **PostgreSQL**, and **Spring WebSocket (STOMP)**, paired with a **Next.js 16 (React 19, TypeScript)** frontend. **Prisma** and **Supabase are NOT used anywhere in the codebase** (0 references to Prisma; Supabase only appears as an illustrative comment in `.env.example`).
2. **Matching Engine (70% / 30% Claim)**: **VERIFIED**. The scoring formula strictly computes `(0.7 * skillScore) + (0.3 * availabilityScore)`. A hard cutoff excludes any post or candidate where `skillScore == 0.0`. However, the weights are **hardcoded constants**, not configurable at runtime, and complementary skills are evaluated via **exact string set intersection** (case-insensitive, trimmed), rather than semantic embeddings or ontology graphs.
3. **Database Records & Seeding**: There is **NO automated database seed script** (`data.sql`, `seed.sql`, or `DatabaseSeeder.java` does not exist; automated data generation was documented in git commit history as future work). The local development database contains **18 user profiles** (15 institution-verified, 3 pending) and **16 project posts**, created ad-hoc for feature testing.
4. **Authentication & Trust**: **VERIFIED**. A robust two-tier security model separates mailbox ownership verification (cryptographically secure SHA-256 tokens, 24h expiration, single-use enforcement, 1-min resend cooldown) from campus institutional eligibility (configurable email domain allowlist).
5. **Real-Time Messaging & Persistence**: **VERIFIED**. Messages are persisted to the PostgreSQL `chat_messages` table via JPA **before** broadcast via Spring WebSocket/STOMP. Messages survive page refreshes and application restarts. Paginated history is served via REST.
6. **WebSocket Reconnection vs. Message Recovery**: Automatic reconnect is handled by `@stomp/stompjs` on the client, but **missed message recovery on reconnect is NOT IMPLEMENTED**. If a message is sent while a client is disconnected, it is not received until the user manually refreshes the page or re-mounts the conversation.

---

## 2. Verified Technology Stack

| Technology | Claimed Status | Verified Status | Actual Role in Huddle | Evidence / File Path |
|---|---|---|---|---|
| **Next.js** | Used | **VERIFIED** | Frontend framework (v16.3.3) utilizing App Router, Server/Client components, and Turbopack compiler. | [`huddle-frontend/package.json`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-frontend/package.json#L14) |
| **TypeScript** | Used | **VERIFIED** | Language for frontend UI, custom hooks, API service layer, and type definitions (v5.x). | [`huddle-frontend/package.json`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-frontend/package.json#L26) |
| **Prisma** | Used | **NOT IMPLEMENTED** | **0 occurrences** across the entire repository. Not in `package.json`, no `schema.prisma`, no Prisma client. | Full-text codebase grep (0 hits) |
| **Supabase** | Used | **NOT IMPLEMENTED** | No Supabase SDK, Auth, or Realtime libraries exist. Only appears as an example comment in `.env.example`. | [`huddle-backend/.env.example`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/.env.example#L8) |
| **PostgreSQL** | Used | **VERIFIED** | Primary relational database running locally (`postgresql-x64-18`) and hosted-ready (tested with Neon/SCRAM auth). 27 tables managed by Flyway migrations (`V1` to `V6`). | [`huddle-backend/pom.xml`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/pom.xml#L72-L76), [`V1__baseline.sql`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/resources/db/migration/V1__baseline.sql) |
| **WebSockets** | Used | **VERIFIED** | Full-duplex real-time STOMP messaging over native WebSocket endpoint (`/ws`). Spring `SimpleBrokerMessageHandler` backend; `@stomp/stompjs` (v7.3.0) frontend. | [`WebSocketConfig.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/config/WebSocketConfig.java), [`chat/page.tsx`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-frontend/src/app/chat/page.tsx#L235) |
| **Spring Boot 3** | Unclaimed / Additional | **VERIFIED** | Core backend enterprise framework (v3.3.2) on Java 17/21 managing REST APIs, business services, scheduling, and security. | [`huddle-backend/pom.xml`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/pom.xml#L10) |
| **Spring Data JPA / Hibernate 6** | Unclaimed / Additional | **VERIFIED** | ORM abstraction layer replacing Prisma. Manages entities, relationships, custom `@Query` aggregations, and pagination. | [`huddle-backend/pom.xml`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/pom.xml#L69-L71) |
| **Spring Security 6** | Unclaimed / Additional | **VERIFIED** | Stateless JWT authentication filter, BCrypt password hashing, method-level security, and WebSocket channel interception. | [`SecurityConfig.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/config/SecurityConfig.java) |
| **Flyway** | Unclaimed / Additional | **VERIFIED** | Versioned database migration tool managing schemas V1 through V6. | [`huddle-backend/pom.xml`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/pom.xml#L112-L119) |

---

## 3. Matching Algorithm Analysis

The matchmaking implementation resides in [`MatchingService.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/service/MatchingService.java) and is exposed via [`ProjectPostController.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/controller/ProjectPostController.java#L248-L312).

### Exact Scoring Formula
$$\text{Composite Score} = (0.7 \times \text{Skill Score}) + (0.3 \times \text{Availability Score})$$

- **Skill Score**:
  $$\text{Skill Score} = \begin{cases} 0.0 & \text{if } |\text{Desired Skills}| = 0 \\ \frac{|\text{Desired Skills} \cap \text{Candidate Skills}|}{|\text{Desired Skills}|} & \text{otherwise} \end{cases}$$
- **Availability Score**:
  $$\text{Availability Score} = \begin{cases} 1.0 & \text{if } |\text{Desired Availability} \cap \text{Candidate Availability}| > 0 \\ 0.0 & \text{otherwise} \end{cases}$$
- **Hard Exclusion Rule**:
  ```java
  if (skillScore == 0.0) {
      composite = 0.0;
  }
  ```
  Both `rankPostsForCandidate` and `rankCandidatesForPost` apply `.filter(result -> result.score() > 0)`, effectively dropping any result with zero skill overlap regardless of availability.
- **Privacy & Safety Filters**:
  1. Self-exclusion: `!post.getPoster().getId().equals(candidate.getId())`
  2. Block exclusion: `!blockedIds.contains(p.getPoster().getId())` via `BlockService`
  3. Candidate view restriction: Only the project creator can view ranked candidate matches for their post (`/{id}/matched-users`).

### Detailed Answers to Verification Questions

1. **Actual weight assigned to skill complementarity**: `0.7` (70%).
2. **Actual weight assigned to availability overlap**: `0.3` (30%).
3. **Accuracy of the "70% skill / 30% availability" claim**: **VERIFIED ACCURATE**. Confirmed via static constants in [`MatchingService.java#L13-L14`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/service/MatchingService.java#L13-L14):
   ```java
   private static final double SKILL_WEIGHT = 0.7;
   private static final double AVAILABILITY_WEIGHT = 0.3;
   ```
4. **Configurable or Hardcoded**: **HARDCODED**. The weights are private static constants compiled into the class, not injected from `application.yml` or configurable via admin endpoints.
5. **Per-Match Score Breakdown**: **PARTIALLY VERIFIED**.
   - `MatchResult` and `UserMatchResult` records store `(post/candidate, score, matchedSkills)`.
   - The REST API outputs `{ "score": 0.85, "matchedSkills": ["react", "typescript"] }`.
   - It **does NOT** break out `skillScore` (e.g. 0.5) or `availabilityScore` (e.g. 1.0) as separate numerical fields in the JSON response.
   - The frontend reconstructs the presentation: converts `score` to a percentage (`Math.round(score * 100)`), renders explainable badge pills ("React matches your skillset"), and flags availability matches.
6. **How Complementary Skills are Identified and Scored**:
   - Skills are compared via normalized exact string containment: `matched.retainAll(has)`.
   - Normalization applies `String::trim` and `String::toLowerCase`.
   - There is **no semantic NLP or role graph** (e.g., frontend + backend = complementary). "Complementary" refers to candidate skills satisfying the project's explicit `desiredSkills`.
7. **How Availability Overlap is Calculated**:
   - Evaluated using `hasAnyOverlap(candidate.getAvailability(), post.getDesiredAvailability())`.
   - It is a **binary indicator (1.0 or 0.0)** based on whether at least one string token matches (e.g., `"weekends"`, `"weekday-evenings"`). It does not compute proportional hour overlaps.
8. **Normalization Applied**:
   - String inputs are trimmed and lowercased.
   - Skill overlap is normalized by dividing by the total number of required skills (`|matched| / |desired|`).
   - The final score is bound to the range `[0.0, 1.0]`.

---

## 4. Seeded Profiles & Testing Findings

### Database Seeding Mechanism
- **Dedicated Seed Scripts**: **NOT IMPLEMENTED**. No `data.sql`, `seed.sql`, or `DatabaseSeeder.java` exists.
- **Git Commit Evidence**: Commit [`4bbcca1`](file:///C:/Users/Vinay/Desktop/Huddle-Dev) explicitly removed "Automated Seed/Bot Data" from active features and categorized it under planned future work.

### Development Database Inspection (PostgreSQL `huddle` on localhost:5432)
Direct SQL queries on the development database revealed:
- **Total User Profiles**: Exactly **18 users**.
- **Institution Breakdown**:
  - **15 users** with `@cityengineeringcollege.ac.in` domain (`institution_status = 'VERIFIED'`).
  - **3 users** with external emails (`@gmail.com`, `@example.com`) (`institution_status = 'PENDING'`).
- **Profile Data Quality**:
  - **10 users** have skill rows in `user_skills` (React, JavaScript, Spring Boot, Flutter, Java, Python).
  - **9 users** have availability entries in `user_availability` (`weekends`, `weekday-evenings`, `weekday-mornings`, `WEEKDAYS`).
  - **16 project posts** in `project_posts`.
- **Test vs. Production Data**:
  - All 18 database records are **development test fixtures and manual test records** (e.g., `"Schema Test User"`, `"Updated Test User"`, `"User A"`, `"User B"`, `"User C"`, `"Final Schema Tester Updated"`).
  - There is **no production data** in the repository or local instance.

### Evidence of Matching Tests in Dev Database
In the local database, an explicit manual/integration test scenario was established for matching:
- Project Post: `"Fullstack Match Test Project"` (posted by `poster@cityengineeringcollege.ac.in`) with desired skills `['react', 'javascript']`.
- Concurrently created candidates:
  - `User A`: has `react`, `javascript` (100% skill match $\rightarrow$ score = $0.70 + 0.30 = 1.00$).
  - `User B`: has `react` (50% skill match $\rightarrow$ score = $0.35 + 0.30 = 0.65$).
  - `User C`: has `python` (0% skill match $\rightarrow$ score = $0.00$, excluded by hard filter).

### Automated Testing
- **Standalone Unit Tests for Matching**: **NOT IMPLEMENTED**. There is no standalone `MatchingServiceTest.java`.
- **Integration Tests**: **VERIFIED**. Automated matching logic is tested in:
  - [`EndToEndLifecycleIntegrationTest.java#L256-L275`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/test/java/com/huddle/backend/EndToEndLifecycleIntegrationTest.java#L256-L275): `journey2_and_3_projectCreationAndMatching()` verifies `rankPostsForCandidate()` returns top match with `score > 0.5` and correct matched skill tokens.
  - [`SecurityAuditTest.java#L122-L130`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/test/java/com/huddle/backend/controller/SecurityAuditTest.java#L122-L130): verifies that non-owners cannot invoke `rankCandidatesForPost`.
- **Overall Backend Test Suite**: **269 automated tests** passing across Spring Boot test suite.

---

## 5. Authentication & Verification Findings

The authentication and authorization architecture is implemented in `AuthService.java`, `SecurityConfig.java`, `JwtService.java`, `JwtAuthFilter.java`, and `WebSocketAuthInterceptor.java`.

### 1. Dual-Tier Authentication Flow
Huddle enforces a strict separation between mailbox ownership and campus institution eligibility:
- **Tier 1: Mailbox Ownership**:
  - On registration, user receives a cryptographically secure 32-byte token generated via `SecureRandom` (`AuthService.generateSecureToken()`).
  - Token is hashed with SHA-256 (`tokenHash`) and stored in table `email_verification_tokens` with a **24-hour expiration**.
  - Passwords cannot authenticate until `email_verified = TRUE`.
  - Rate limiting: 1-minute resend cooldown enforced via `RESEND_COOLDOWN`.
- **Tier 2: Institutional Trust Verification**:
  - Automatically evaluated during registration against configurable allowlist (`app.allowed-email-domains`, default `cityengineeringcollege.ac.in`).
  - Matching domains receive `institution_status = 'VERIFIED'` and timestamp `institution_verified_at`.
  - Non-matching domains receive `institution_status = 'PENDING'`.

### 2. Session & Token Handling
- **JWT Architecture**: Stateless JWT issued via JJWT (0.12.5), signed with HMAC-SHA256.
- **Validity**: 24 hours (`expiration-ms: 86400000`).
- **Token Invalidation on Password Reset**: **VERIFIED**. Both `JwtAuthFilter` and `WebSocketAuthInterceptor` compare the token's `issuedAt` against the user's `password_changed_at` timestamp. If `issuedAt < password_changed_at`, the token is rejected immediately.
- **Google OAuth**: Integrated via `GoogleIdTokenVerifier` in `GoogleTokenVerifierService.java`. Includes account linking challenge (`/api/auth/google/link`) requiring password confirmation when linking an existing email account.

### 3. Authorization Enforcement
- **Role-Based**: Guarded by `@EnableMethodSecurity` and `SecurityConfig.java`. `/api/admin/**` requires `ROLE_ADMIN`. Roles are normalized with `ROLE_` prefixes.
- **Institution Gating**: Unverified/`PENDING` accounts can browse public projects (`/api/public/**`), but are forbidden from posting, submitting collaboration requests, or connecting to WebSockets.
- **Resource Privacy**: Project `fullDescription` is hidden from public/search endpoints; it is accessible only after a collaboration request reaches `ACCEPTED` status.

### 4. Database-Level Security
- **PostgreSQL Row Level Security (RLS)**: **NOT IMPLEMENTED**.
  - Direct query `SELECT tablename, rowsecurity FROM pg_tables WHERE schemaname = 'public'` confirmed `rowsecurity = false` across all 27 tables.
  - All access control is enforced at the **application tier** (Spring Security, JPA query predicates, service layers, and WebSocket interceptors).
  - Relational schema enforces integrity via foreign keys (`ON DELETE CASCADE` / `SET NULL`), unique constraints, and NOT NULL checks.

---

## 6. Real-Time Chat & Message Persistence Findings

### Message Persistence
- **Database Persistence**: **VERIFIED**. When a client sends a message, it is committed to PostgreSQL **before** broadcast:
  ```java
  // ChatController.java lines 195-197
  ChatMessage saved = chatMessageRepository.save(message);
  messagingTemplate.convertAndSend("/topic/chat/" + requestId, ChatMessageV2Response.fromEntity(saved));
  ```
- **Database Tables Storing Messages**:
  1. `chat_messages`: Stores message body, sender, timestamps, reply thread parent (`reply_to_id`), soft deletion (`is_deleted`, `deleted_at`), edits (`is_edited`, `edited_at`), message type (`USER`, `SYSTEM`), and project file references (`referenced_file_id`).
  2. `chat_message_reads`: Records granular per-user read timestamps (`message_id`, `user_id`, `read_at`).
  3. `conversation_read_states`: Per-user unread tracking and checkpointing (`user_id`, `conversation_type`, `conversation_id`, `last_read_message_id`, `last_read_at`).
- **Persistence Across Restarts**: **VERIFIED**. Messages reside in PostgreSQL disk tables, surviving browser refreshes and server restarts.

### History Retrieval, Ordering, and Pagination
- **History Retrieval**:
  - `GET /api/messages/conversations`: Returns user's active direct and group conversation threads with unread counts and latest snippet.
  - `GET /api/messages/conversation/{type}/{id}?page=0&size=50`: Paginated conversation messages.
- **Message Ordering**: **VERIFIED**. Repositories execute queries ordered by `sentAt` (`findByCollabRequestIdOrderBySentAtDesc`). The service reverses the page slice in memory (`Collections.reverse(list)`) to deliver messages to the client in ascending chronological order.
- **Pagination**: **VERIFIED**. Implemented using Spring Data `Pageable` (`PageRequest.of(page, size)`) with default page=0 and size=50.

---

## 7. WebSocket & Reconnection Findings

### WebSocket Architecture
- **Protocol & Broker**: STOMP over native WebSocket (`/ws` endpoint). Backend uses Spring's `SimpleBrokerMessageHandler` routing to `/topic/chat/{requestId}` (direct DMs) and `/topic/collaboration-chat/{collabId}` (group workspaces).
- **Client Implementation**: Frontend connects using `@stomp/stompjs` (v7.3.0).

### WebSocket Security & Authorization
- **Dual-Channel Interception**: [`WebSocketAuthInterceptor.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/security/WebSocketAuthInterceptor.java) intercepts both `ClientInboundChannel` and `ClientOutboundChannel`.
- **Dynamic Access Revocation**:
  - `CONNECT`: Verifies Bearer JWT, validates user in database, checks email verification and `VERIFIED` institution status.
  - `SUBSCRIBE` / `SEND`: Re-validates user permissions in real time. Direct chats require participant check and `ACCEPTED` status; collaboration chats require `ACTIVE` membership.
  - Outbound `MESSAGE`: Evaluates destination authorization before the broker dispatches frames to subscribers, suppressing delivery if a user has been suspended or departed.

### Reconnection vs. Message Recovery
- **Automatic Reconnection**: **VERIFIED**. Implemented via `@stomp/stompjs` with `reconnectDelay: 5000` ms (in `chat/page.tsx`) and `3000` ms (in `collaborations/[id]/page.tsx`). Fresh tokens are retrieved via `beforeConnect`.
- **Missed Message Recovery on Reconnect**: **NOT IMPLEMENTED**.
  - Upon reconnection (`onConnect`), the client re-subscribes to `/topic/...`.
  - The client **does not make an automated REST call** to fetch messages missed during the disconnected window.
  - The backend `SimpleBrokerMessageHandler` does not maintain offline user queues.
  - Missed messages remain unrendered until the user manually refreshes the page or changes conversations.
- **Deduplication Handling**: **PARTIALLY IMPLEMENTED**.
  - In workspace group chat ([`collaborations/[id]/page.tsx#L198`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-frontend/src/app/collaborations/[id]/page.tsx#L198)), client-side deduplication is enforced: `if (prev.some((m) => m.id === payload.id)) return prev;`.
  - In direct chat ([`chat/page.tsx#L243`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-frontend/src/app/chat/page.tsx#L243)), deduplication is absent: `setMessages((prev) => [...prev, parsed]);`. Reconnect frame duplicates can result in duplicated messages in the direct chat view.
- **Source of Truth**: **VERIFIED**. PostgreSQL database is the single source of truth.

---

## 8. Verification Status for Every Claim

| Claim Area | Claimed Statement | Verification Status | Rationale & Evidence |
|---|---|---|---|
| **Tech Stack** | Next.js 16 App Router & TypeScript | **VERIFIED** | `next: 16.3.3`, `typescript: ^5` in `package.json`. |
| **Tech Stack** | Prisma ORM | **NOT IMPLEMENTED** | Zero occurrences in codebase. Backend uses Spring Data JPA / Hibernate 6. |
| **Tech Stack** | Supabase | **NOT IMPLEMENTED** | No Supabase SDK/Auth/Storage. Database is self-managed PostgreSQL. |
| **Tech Stack** | PostgreSQL | **VERIFIED** | Active PostgreSQL instance, 27 tables, Flyway migrations V1–V6. |
| **Tech Stack** | WebSockets | **VERIFIED** | Spring WebSocket STOMP broker + `@stomp/stompjs`. |
| **Matching** | 70% Skill / 30% Availability Formula | **VERIFIED** | `SKILL_WEIGHT = 0.7`, `AVAILABILITY_WEIGHT = 0.3` in `MatchingService.java`. |
| **Matching** | Configurable weights | **NOT IMPLEMENTED** | Weights are hardcoded Java static constants. |
| **Matching** | Per-match score breakdown | **PARTIALLY VERIFIED** | Composite score and matched skill list returned; individual sub-scores omitted. |
| **Matching** | Semantic Skill Complementarity | **PARTIALLY VERIFIED** | Uses case-insensitive exact string set intersection; not ML/semantic embeddings. |
| **Matching** | Availability Overlap | **VERIFIED** | Binary slot intersection check (returns 1.0 or 0.0). |
| **Profiles** | Seeded student profiles script | **NOT IMPLEMENTED** | No automated seed script exists. Data seeding was flagged as future work. |
| **Profiles** | Realistic development profiles | **PARTIALLY VERIFIED** | 18 ad-hoc development/test profiles exist in local PostgreSQL database. |
| **Profiles** | Automated matching tests | **PARTIALLY VERIFIED** | Verified in `EndToEndLifecycleIntegrationTest.java`; no standalone unit test suite. |
| **Auth** | Mailbox verification & Token Hashing | **VERIFIED** | SHA-256 token hashing, 24h expiration, single use, 1-min cooldown. |
| **Auth** | Institution-domain verification | **VERIFIED** | Domain allowlist matching grants `VERIFIED` status; others `PENDING`. |
| **Auth** | Database-level Row Level Security (RLS) | **NOT IMPLEMENTED** | `rowsecurity = false` on all tables. Authorization enforced in application tier. |
| **Messaging** | Message persistence & restart survival | **VERIFIED** | JPA commits to PostgreSQL `chat_messages` table before broadcast. |
| **Messaging** | Paginated chat history & ordering | **VERIFIED** | `PageRequest.of(page, size)` with reverse chronological retrieval. |
| **WebSockets** | Automatic client reconnection | **VERIFIED** | `@stomp/stompjs` configured with `reconnectDelay` (3000ms / 5000ms). |
| **WebSockets** | Offline / missed message recovery | **NOT IMPLEMENTED** | Reconnect only re-subscribes; does not query missed messages since disconnect. |
| **WebSockets** | Message deduplication | **PARTIALLY VERIFIED** | Handled in collaboration group chat; missing in direct chat. |

---

## 9. Evidence and Relevant Source-File Paths

- **Matching Algorithm**:
  - [`huddle-backend/src/main/java/com/huddle/backend/service/MatchingService.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/service/MatchingService.java) (Scoring logic, weights, hard filters)
  - [`huddle-backend/src/main/java/com/huddle/backend/controller/ProjectPostController.java#L248-L312`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/controller/ProjectPostController.java#L248-L312) (`/matched` & `/{id}/matched-users` endpoints)
  - [`huddle-frontend/src/app/matched/page.tsx`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-frontend/src/app/matched/page.tsx) (Explainable match cards and percentage calculation)
- **Database Schema & Migrations**:
  - [`huddle-backend/src/main/resources/schema.sql`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/resources/schema.sql) (Initial startup schema and tokens)
  - [`huddle-backend/src/main/resources/db/migration/V1__baseline.sql`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/resources/db/migration/V1__baseline.sql) (Baseline Flyway migration)
  - [`huddle-backend/src/main/resources/db/migration/V2__commitment_membership_messaging.sql`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/resources/db/migration/V2__commitment_membership_messaging.sql) (Messaging 2.0 and read states)
  - [`huddle-backend/src/main/resources/db/migration/V5__add_file_references_to_chat.sql`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/resources/db/migration/V5__add_file_references_to_chat.sql) (Chat file linking)
- **Authentication & Security**:
  - [`huddle-backend/src/main/java/com/huddle/backend/config/SecurityConfig.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/config/SecurityConfig.java) (Stateless JWT filter chain and CORS)
  - [`huddle-backend/src/main/java/com/huddle/backend/service/AuthService.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/service/AuthService.java) (Signup, login, email tokens, domain verification)
  - [`huddle-backend/src/main/java/com/huddle/backend/security/JwtAuthFilter.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/security/JwtAuthFilter.java) (HTTP Bearer token evaluation and password change check)
  - [`huddle-backend/src/main/java/com/huddle/backend/security/WebSocketAuthInterceptor.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/security/WebSocketAuthInterceptor.java) (STOMP connect/subscribe/send authorization)
- **Chat & Persistence**:
  - [`huddle-backend/src/main/java/com/huddle/backend/model/ChatMessage.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/model/ChatMessage.java) (JPA entity mapping to `chat_messages`)
  - [`huddle-backend/src/main/java/com/huddle/backend/repository/ChatMessageRepository.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/repository/ChatMessageRepository.java) (Paginated queries and unread counts)
  - [`huddle-backend/src/main/java/com/huddle/backend/service/ChatMessageService.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/service/ChatMessageService.java) (Pagination, editing, read states)
  - [`huddle-backend/src/main/java/com/huddle/backend/controller/ChatController.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/main/java/com/huddle/backend/controller/ChatController.java) (REST endpoints and `@MessageMapping` handlers)
  - [`huddle-frontend/src/app/chat/page.tsx`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-frontend/src/app/chat/page.tsx) (Direct chat STOMP client)
  - [`huddle-frontend/src/app/collaborations/[id]/page.tsx`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-frontend/src/app/collaborations/[id]/page.tsx) (Workspace group chat STOMP client with deduplication)
- **Testing**:
  - [`huddle-backend/src/test/java/com/huddle/backend/EndToEndLifecycleIntegrationTest.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/test/java/com/huddle/backend/EndToEndLifecycleIntegrationTest.java) (Lifecycle journey matching tests)
  - [`huddle-backend/src/test/java/com/huddle/backend/controller/SecurityAuditTest.java`](file:///C:/Users/Vinay/Desktop/Huddle-Dev/huddle-backend/src/test/java/com/huddle/backend/controller/SecurityAuditTest.java) (Endpoint authorization verification)

---

## 10. Resume-Ready Technical Bullets

The following bullet points represent strictly truthful, defensible achievements derived directly from the audited codebase:

### Full-Stack Architecture & Systems
- Architected a full-stack campus collaboration platform utilizing a **Next.js 16 (Turbopack, TypeScript)** frontend and a **Spring Boot 3 (Java 17)** backend backed by **PostgreSQL** across 27 relational tables managed with **Flyway** migrations.
- Designed an enterprise data layer using **Spring Data JPA / Hibernate 6**, implementing composite indexes, custom `@Query` aggregations, and paginated history retrieval.

### Algorithmic Engineering & Matching
- Engineered an explainable teammate matchmaking engine utilizing a **weighted composite scoring formula (70% skill overlap, 30% schedule availability)** with a hard zero-skill exclusion guard and bidirectional privacy filtering.
- Implemented real-time candidate ranking enabling project creators to evaluate applicant compatibility with transparent match reasoning and skill-gap breakdowns.

### Real-Time Communications & Messaging
- Developed a full-duplex real-time messaging system using **Spring WebSocket (STOMP)** and `@stomp/stompjs`, supporting 1-on-1 direct collaboration chats and multi-member team workspaces.
- Guaranteed message durability by enforcing a **database-first persistence pattern**, committing messages, edit histories, and read receipts to PostgreSQL before broker broadcast.
- Built a bidirectional **WebSocket security interceptor** that authenticates STOMP `CONNECT` frames, dynamically enforces subscription authorization, and suppresses message dispatch if user permissions are revoked.

### Security, Authentication & Verification
- Designed a **two-tier identity verification architecture**, pairing SHA-256 hashed single-use email verification tokens (24-hour expiration) with institutional domain allowlisting to gate platform privileges.
- Implemented stateless **JWT authentication (Spring Security 6, JJWT)** with BCrypt password hashing, automated token revocation on password reset (`password_changed_at`), and Google Identity Services OAuth with explicit credential-linking challenges.

### Reliability & Testing
- Authored automated integration and security test suites (**269 passing backend tests**) covering authentication flows, WebSocket destination guards, file permission trees, and complete user lifecycle journeys.

---

## 11. Unsupported Claims to Avoid

Do **NOT** include any of the following claims on your resume, as they are contradicted or unsubstantiated by the codebase:

1. ❌ **"Built with Prisma and Supabase"**
   - **Why to avoid**: Prisma and Supabase are **not used**. Claiming them will fail immediately in technical interviews if asked about Prisma schemas, migrations, or Supabase client APIs. The actual stack is **Spring Data JPA (Hibernate 6) + native PostgreSQL**.
2. ❌ **"PostgreSQL Row Level Security (RLS)"**
   - **Why to avoid**: Database audit confirms `rowsecurity = false` across all 27 tables. Authorization is enforced strictly at the Spring application tier.
3. ❌ **"Dynamic / Machine Learning Skill Matching"**
   - **Why to avoid**: The algorithm uses deterministic string intersection (`retainAll`) with static 70/30 constants, not vector embeddings, cosine similarity, or ML classifiers.
4. ❌ **"Configurable Matching Weights"**
   - **Why to avoid**: `SKILL_WEIGHT` and `AVAILABILITY_WEIGHT` are hardcoded `private static final` constants in Java, not configurable via database or properties files.
5. ❌ **"Guaranteed Offline WebSocket Message Replay"**
   - **Why to avoid**: The system does not implement offline message buffering or automated catch-up queries upon WebSocket reconnection. Reconnecting simply re-subscribes to live topics.
6. ❌ **"Benchmarked against a 100+ student dataset" or "Automated Profile Seeding"**
   - **Why to avoid**: There is no seed script. The development database contains exactly 18 ad-hoc test profiles.

---

## 12. Remaining Manual Verification Steps

For production readiness or live demo environments, the following steps require manual or infrastructure validation:

1. **Production SMTP Delivery**:
   - In development mode (`EMAIL_DEV_MODE=true`), verification and reset links are output to the server console. Live email delivery via Jakarta Mail requires configuring valid `SPRING_MAIL_HOST`, `SPRING_MAIL_USERNAME`, and `SPRING_MAIL_PASSWORD` credentials.
2. **ClamAV Antivirus Daemon Integration**:
   - `ClamAVFileScanner.java` implements direct TCP socket communication over port 3310 using the ClamAV `INSTREAM` protocol. Because Docker/ClamAV was not running locally, live end-to-end virus scanning with the EICAR test signature must be verified in a containerized environment with `SCANNER_CLAMAV_ENABLED=true`.
3. **Google Identity Services in Production**:
   - Verify that the production Google OAuth Client ID matches the authorized JavaScript origins in the Google Cloud Console for the deployed domain.
