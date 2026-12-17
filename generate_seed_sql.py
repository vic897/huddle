#!/usr/bin/env python3
"""
HUDDLE DEMO ECOSYSTEM: SQL SEEDER & CLEANUP SCRIPT GENERATOR
Phase 3 Deliverable

Generates:
  1. seed_huddle_demo_ecosystem.sql
  2. cleanup_huddle_demo_ecosystem.sql
  3. Updates demo_ecosystem_data.json with 100% reconciled lifecycle records

Preserves strictly:
  - 100 fictional student users (including Presenter 1 and Presenter 2)
  - 100 realistic student projects across 10 categories
  - 8 educational institutions
  - Calibrated MatchingService scoring scenarios (100%, 82.5%, 76.7%, 70.0% no-avail, 53.3% weak, 0% excluded)
  - Deterministic UUID namespaces (d0000000-0000-0000-xxxx-xxxxxxxxxxxx)
  - Zero plaintext credentials exposed (BCrypt only)
  - Zero external emails or notifications triggered
"""

import json
import os
import sys
from datetime import datetime, timezone, timedelta

CATALOG_PATH = os.path.join(os.path.dirname(__file__), "demo_ecosystem_data.json")
SEED_SQL_PATH = os.path.join(os.path.dirname(__file__), "seed_huddle_demo_ecosystem.sql")
CLEANUP_SQL_PATH = os.path.join(os.path.dirname(__file__), "cleanup_huddle_demo_ecosystem.sql")


def sql_str(val):
    if val is None:
        return "NULL"
    # Escape single quotes
    escaped = str(val).replace("'", "''")
    return f"'{escaped}'"


def sql_bool(val):
    if val is None:
        return "NULL"
    return "TRUE" if val else "FALSE"


def sql_int(val):
    if val is None:
        return "NULL"
    return str(int(val))


def sql_ts(val):
    if val is None:
        return "NULL"
    # Format ISO timestamp for postgres
    ts_str = str(val).replace("'", "''")
    return f"'{ts_str}'::timestamptz"


def sql_ts_local(val):
    if val is None:
        return "NULL"
    # Format without timezone for notifications.created_at
    ts_str = str(val).replace("'", "''").split("+")[0].replace("Z", "")
    return f"'{ts_str}'::timestamp"


def reconcile_and_generate():
    print(f"Loading catalog from {CATALOG_PATH}...")
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)

    users = catalog["users"]
    projects = catalog["projects"]
    rel = catalog["relationshipsAndActivity"]

    collabs = rel["collaborations"]
    collab_members = rel["collaborationMembers"]
    collab_requests = rel["collabRequests"]
    commitment_offers = rel["commitmentOffers"]
    audit_events = rel["membershipAuditEvents"]
    chat_messages = rel["chatMessages"]
    chat_reads = rel["chatMessageReads"]
    read_states = rel["conversationReadStates"]
    notifications = rel["notifications"]

    user_by_id = {u["id"]: u for u in users}
    project_by_id = {p["id"]: p for p in projects}
    collab_by_id = {c["id"]: c for c in collabs}
    collab_by_post = {c["projectPostId"]: c for c in collabs}

    print(f"Loaded: {len(users)} users, {len(projects)} projects, {len(collabs)} collaborations, {len(collab_members)} members")

    # ─────────────────────────────────────────────────────────────────────────────
    # 1. RECONCILE COLLABORATION MEMBERS & ACCEPTED OFFERS / REQUESTS
    # ─────────────────────────────────────────────────────────────────────────────
    # In Huddle, every non-owner MEMBER in a collaboration must have:
    #   1. An accepted CollabRequest
    #   2. An accepted CommitmentOffer referencing that CollabRequest
    #   3. A JOINED MembershipAuditEvent
    # For ARCHIVED collaborations:
    #   - All members must have archive_eligible = True
    #   - An audit event COLLABORATION_ARCHIVED by owner with user_id = 'SYSTEM'

    # Map existing accepted offers by (projectPostId, recipientId)
    accepted_offers_map = {}
    for o in commitment_offers:
        if o["status"] == "ACCEPTED":
            key = (o["projectPostId"], o["recipientId"])
            accepted_offers_map[key] = o

    req_by_id = {r["id"]: r for r in collab_requests}
    offer_by_id = {o["id"]: o for o in commitment_offers}

    # Find highest request ID index and offer ID index
    req_ids = [int(r["id"].split("-")[-1]) for r in collab_requests if r["id"].startswith("d0000000-0000-0000-0003-")]
    next_req_idx = max(req_ids) + 1 if req_ids else 1

    offer_ids = [int(o["id"].split("-")[-1]) for o in commitment_offers if o["id"].startswith("d0000000-0000-0000-0004-")]
    next_offer_idx = max(offer_ids) + 1 if offer_ids else 1

    audit_ids = [int(a["id"].split("-")[-1]) for a in audit_events if a["id"].startswith("d0000000-0000-0000-0052-")]
    next_audit_idx = max(audit_ids) + 1 if audit_ids else 1

    # Map existing JOINED audit events by (collaborationId, userId)
    joined_audits = {}
    for a in audit_events:
        if a["eventType"] == "JOINED":
            joined_audits[(a["collaborationId"], a["userId"])] = a

    non_owner_members = [m for m in collab_members if m["role"] == "MEMBER"]
    print(f"Total non-owner members across all collaborations: {len(non_owner_members)}")

    new_requests_count = 0
    new_offers_count = 0
    new_audits_count = 0

    ROLE_SUGGESTIONS = [
        "Frontend Engineer", "Backend Developer", "ML Research Engineer",
        "Full-Stack Contributor", "DevOps & Cloud Specialist", "Mobile App Developer",
        "Systems & Security Lead", "Data Pipeline Architect", "Algorithm Engineer"
    ]

    for idx, member in enumerate(non_owner_members):
        collab = collab_by_id[member["collaborationId"]]
        post = project_by_id[collab["projectPostId"]]
        owner_id = post["posterId"]
        member_id = member["userId"]
        joined_at = member.get("joinedAt") or "2026-11-01T10:00:00+00:00"

        # Check if accepted offer exists for this post & member
        offer_key = (post["id"], member_id)
        offer = accepted_offers_map.get(offer_key)

        if not offer:
            # Need to create accepted CollabRequest + accepted CommitmentOffer
            req_id = f"d0000000-0000-0000-0003-{next_req_idx:012d}"
            next_req_idx += 1

            # Request created 5 days before joined_at, responded 3 days before joined_at
            try:
                jdt = datetime.fromisoformat(joined_at.replace("Z", "+00:00"))
            except Exception:
                jdt = datetime(2026, 11, 1, 10, 0, 0, tzinfo=timezone.utc)
            req_created = (jdt - timedelta(days=5)).isoformat()
            req_responded = (jdt - timedelta(days=3)).isoformat()
            offer_created = (jdt - timedelta(days=2)).isoformat()
            offer_responded = joined_at
            offer_expires = (jdt + timedelta(days=5)).isoformat()

            user_obj = user_by_id.get(member_id)
            user_skill = user_obj["skills"][0]["name"] if user_obj and user_obj.get("skills") else "software development"
            proposed_role = ROLE_SUGGESTIONS[idx % len(ROLE_SUGGESTIONS)]

            new_req = {
                "id": req_id,
                "requestorId": member_id,
                "posterId": owner_id,
                "postId": post["id"],
                "previewMessage": f"Hi! I have strong experience in {user_skill} and would love to contribute to {post['title']} as {proposed_role}.",
                "status": "ACCEPTED",
                "createdAt": req_created,
                "respondedAt": req_responded,
                "cooldownUntil": None
            }
            collab_requests.append(new_req)
            req_by_id[req_id] = new_req
            new_requests_count += 1

            offer_id = f"d0000000-0000-0000-0004-{next_offer_idx:012d}"
            next_offer_idx += 1

            new_offer = {
                "id": offer_id,
                "collabRequestId": req_id,
                "projectPostId": post["id"],
                "senderId": owner_id,
                "recipientId": member_id,
                "proposedRole": proposed_role,
                "terms": f"Commitment to deliver assigned milestones for {proposed_role} over the project duration with regular sprint check-ins.",
                "status": "ACCEPTED",
                "reissueRequired": False,
                "createdAt": offer_created,
                "respondedAt": offer_responded,
                "expiresAt": offer_expires
            }
            commitment_offers.append(new_offer)
            accepted_offers_map[offer_key] = new_offer
            offer_by_id[offer_id] = new_offer
            new_offers_count += 1
            offer = new_offer
        else:
            # Offer exists; verify that its collabRequestId points to an accepted request
            if offer.get("collabRequestId") and offer["collabRequestId"] in req_by_id:
                req = req_by_id[offer["collabRequestId"]]
                if req["status"] != "ACCEPTED":
                    req["status"] = "ACCEPTED"
            elif not offer.get("collabRequestId"):
                # Create a request for it
                req_id = f"d0000000-0000-0000-0003-{next_req_idx:012d}"
                next_req_idx += 1
                try:
                    jdt = datetime.fromisoformat(joined_at.replace("Z", "+00:00"))
                except Exception:
                    jdt = datetime(2026, 11, 1, 10, 0, 0, tzinfo=timezone.utc)
                new_req = {
                    "id": req_id,
                    "requestorId": member_id,
                    "posterId": owner_id,
                    "postId": post["id"],
                    "previewMessage": f"Hi! Excited to apply for {offer['proposedRole']} on {post['title']}.",
                    "status": "ACCEPTED",
                    "createdAt": (jdt - timedelta(days=5)).isoformat(),
                    "respondedAt": (jdt - timedelta(days=3)).isoformat(),
                    "cooldownUntil": None
                }
                collab_requests.append(new_req)
                req_by_id[req_id] = new_req
                offer["collabRequestId"] = req_id
                new_requests_count += 1

        # Check JOINED audit event
        audit_key = (collab["id"], member_id)
        if audit_key not in joined_audits:
            audit_id = f"d0000000-0000-0000-0052-{next_audit_idx:012d}"
            next_audit_idx += 1
            new_audit = {
                "id": audit_id,
                "collaborationId": collab["id"],
                "userId": member_id,
                "actorId": member_id,
                "eventType": "JOINED",
                "reason": f"Accepted commitment offer for role: {offer['proposedRole']}",
                "details": None,
                "createdAt": joined_at
            }
            audit_events.append(new_audit)
            joined_audits[audit_key] = new_audit
            new_audits_count += 1

    print(f"Reconciliation created: {new_requests_count} accepted requests, {new_offers_count} accepted offers, {new_audits_count} JOINED audits")

    # ─────────────────────────────────────────────────────────────────────────────
    # 2. VERIFY ARCHIVED COLLABORATIONS AND AUDIT RECORDS
    # ─────────────────────────────────────────────────────────────────────────────
    archived_collabs = [c for c in collabs if c["status"] == "ARCHIVED"]
    print(f"Archived collaborations count: {len(archived_collabs)}")

    archived_audits_map = {a["collaborationId"]: a for a in audit_events if a["eventType"] == "COLLABORATION_ARCHIVED"}

    for ac in archived_collabs:
        post = project_by_id[ac["projectPostId"]]
        owner_id = post["posterId"]
        archived_at = ac.get("archivedAt") or "2026-11-05T12:00:00+00:00"

        # Ensure all members of this collaboration are marked archive_eligible = True
        members_of_collab = [m for m in collab_members if m["collaborationId"] == ac["id"]]
        for m in members_of_collab:
            m["archiveEligible"] = True

        # Ensure COLLABORATION_ARCHIVED audit event exists
        if ac["id"] not in archived_audits_map:
            audit_id = f"d0000000-0000-0000-0052-{next_audit_idx:012d}"
            next_audit_idx += 1
            new_audit = {
                "id": audit_id,
                "collaborationId": ac["id"],
                "userId": "SYSTEM",
                "actorId": owner_id,
                "eventType": "COLLABORATION_ARCHIVED",
                "reason": "Collaboration archived by owner",
                "details": None,
                "createdAt": archived_at
            }
            audit_events.append(new_audit)
            archived_audits_map[ac["id"]] = new_audit

    # ─────────────────────────────────────────────────────────────────────────────
    # 3. MESSAGING 2.0 RECONCILIATION & CONVERSATION ENRICHMENT
    # ─────────────────────────────────────────────────────────────────────────────
    # Target: 20-30 direct conversations, sufficient sample messages, unread states
    msg_ids = [int(m["id"].split("-")[-1]) for m in chat_messages if m["id"].startswith("d0000000-0000-0000-0006-")]
    next_msg_idx = max(msg_ids) + 1 if msg_ids else 1

    read_ids = [int(r["id"].split("-")[-1]) for r in chat_reads if r["id"].startswith("d0000000-0000-0000-0061-")]
    next_read_idx = max(read_ids) + 1 if read_ids else 1

    conv_state_ids = [int(s["id"].split("-")[-1]) for s in read_states if s["id"].startswith("d0000000-0000-0000-0062-")]
    next_conv_state_idx = max(conv_state_ids) + 1 if conv_state_ids else 1

    direct_convs = {m["collabRequestId"] for m in chat_messages if m.get("collabRequestId")}
    print(f"Existing direct conversations with messages: {len(direct_convs)}")

    # Add messages for more collab requests to reach ~25 direct conversations
    eligible_requests = [r for r in collab_requests if r["id"] not in direct_convs and r["status"] in ("ACCEPTED", "PENDING")]
    needed_direct_convs = max(0, 25 - len(direct_convs))
    requests_to_enrich = eligible_requests[:needed_direct_convs]

    SAMPLE_DIALOGUES = [
        ("Hey! Thanks for accepting my request. Looking forward to discussing the milestones.",
         "Welcome aboard! Let's schedule a kickoff call this weekend to review the repo setup.",
         "Sounds great, I'll review the issue board in the meantime!"),
        ("Hi! Just wanted to follow up on the role requirements and tech stack details.",
         "Hey! We're primarily using FastAPI and Next.js. Have you worked with WebSockets before?",
         "Yes, built a real-time collaborative whiteboard last semester with socket.io!"),
        ("Hello, really excited about this project concept!",
         "Glad to have you! We are currently finalizing the database schema.",
         "Perfect, I can help optimize the indexing and query patterns.")
    ]

    for d_idx, req in enumerate(requests_to_enrich):
        req_id = req["id"]
        sender_a = req["requestorId"]
        sender_b = req["posterId"]
        dialogue = SAMPLE_DIALOGUES[d_idx % len(SAMPLE_DIALOGUES)]

        try:
            base_t = datetime.fromisoformat(req["createdAt"].replace("Z", "+00:00")) + timedelta(hours=2)
        except Exception:
            base_t = datetime(2026, 11, 2, 10, 0, 0, tzinfo=timezone.utc)

        # Message 1: from requestor
        m1_id = f"d0000000-0000-0000-0006-{next_msg_idx:012d}"
        next_msg_idx += 1
        m1_time = base_t.isoformat()
        chat_messages.append({
            "id": m1_id,
            "collabRequestId": req_id,
            "collaborationId": None,
            "senderId": sender_a,
            "content": dialogue[0],
            "isRead": True,
            "sentAt": m1_time,
            "replyToId": None,
            "isEdited": False,
            "isDeleted": False,
            "messageType": "USER"
        })
        # Read by poster
        chat_reads.append({
            "id": f"d0000000-0000-0000-0061-{next_read_idx:012d}",
            "messageId": m1_id,
            "userId": sender_b,
            "readAt": (base_t + timedelta(minutes=15)).isoformat()
        })
        next_read_idx += 1

        # Message 2: from poster
        m2_id = f"d0000000-0000-0000-0006-{next_msg_idx:012d}"
        next_msg_idx += 1
        m2_time = (base_t + timedelta(hours=1)).isoformat()
        chat_messages.append({
            "id": m2_id,
            "collabRequestId": req_id,
            "collaborationId": None,
            "senderId": sender_b,
            "content": dialogue[1],
            "isRead": True,
            "sentAt": m2_time,
            "replyToId": m1_id,
            "isEdited": False,
            "isDeleted": False,
            "messageType": "USER"
        })
        # Read by requestor
        chat_reads.append({
            "id": f"d0000000-0000-0000-0061-{next_read_idx:012d}",
            "messageId": m2_id,
            "userId": sender_a,
            "readAt": (base_t + timedelta(hours=1, minutes=10)).isoformat()
        })
        next_read_idx += 1

        # Message 3: from requestor (leave unread for ~half to demonstrate unread counter!)
        is_unread_turn = (d_idx % 2 == 1)
        m3_id = f"d0000000-0000-0000-0006-{next_msg_idx:012d}"
        next_msg_idx += 1
        m3_time = (base_t + timedelta(hours=3)).isoformat()
        chat_messages.append({
            "id": m3_id,
            "collabRequestId": req_id,
            "collaborationId": None,
            "senderId": sender_a,
            "content": dialogue[2],
            "isRead": not is_unread_turn,
            "sentAt": m3_time,
            "replyToId": m2_id,
            "isEdited": False,
            "isDeleted": False,
            "messageType": "USER"
        })

        if not is_unread_turn:
            chat_reads.append({
                "id": f"d0000000-0000-0000-0061-{next_read_idx:012d}",
                "messageId": m3_id,
                "userId": sender_b,
                "readAt": (base_t + timedelta(hours=3, minutes=20)).isoformat()
            })
            next_read_idx += 1

        # Conversation read states for both participants
        read_states.append({
            "id": f"d0000000-0000-0000-0062-{next_conv_state_idx:012d}",
            "userId": sender_a,
            "conversationType": "DIRECT",
            "conversationId": req_id,
            "lastReadMessageId": m3_id,
            "lastReadAt": m3_time
        })
        next_conv_state_idx += 1

        read_states.append({
            "id": f"d0000000-0000-0000-0062-{next_conv_state_idx:012d}",
            "userId": sender_b,
            "conversationType": "DIRECT",
            "conversationId": req_id,
            "lastReadMessageId": m2_id if is_unread_turn else m3_id,
            "lastReadAt": m2_time if is_unread_turn else (base_t + timedelta(hours=3, minutes=20)).isoformat()
        })
        next_conv_state_idx += 1

    direct_convs_after = {m["collabRequestId"] for m in chat_messages if m.get("collabRequestId")}
    print(f"Direct conversations after enrichment: {len(direct_convs_after)}")
    print(f"Total chat messages: {len(chat_messages)}")

    # ─────────────────────────────────────────────────────────────────────────────
    # 4. SAVE RECONCILED CATALOG TO JSON
    # ─────────────────────────────────────────────────────────────────────────────
    rel["collabRequests"] = collab_requests
    rel["commitmentOffers"] = commitment_offers
    rel["membershipAuditEvents"] = audit_events
    rel["chatMessages"] = chat_messages
    rel["chatMessageReads"] = chat_reads
    rel["conversationReadStates"] = read_states

    catalog["metadata"]["reconciledForPhase3"] = True
    catalog["metadata"]["phase3GeneratedAt"] = datetime.now(timezone.utc).isoformat()
    catalog["metadata"]["entityCounts"] = {
        "users": len(users),
        "institutions": len(catalog["institutions"]),
        "projects": len(projects),
        "collabRequests": len(collab_requests),
        "commitmentOffers": len(commitment_offers),
        "collaborations": len(collabs),
        "collaborationMembers": len(collab_members),
        "membershipAuditEvents": len(audit_events),
        "chatMessages": len(chat_messages),
        "chatMessageReads": len(chat_reads),
        "conversationReadStates": len(read_states),
        "notifications": len(notifications)
    }

    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2)
    print(f"Saved reconciled catalog to {CATALOG_PATH}")

    # Also mirror to backend resources folder if exists
    backend_res_path = os.path.join(os.path.dirname(__file__), "huddle-backend", "src", "main", "resources", "db", "seed", "demo_ecosystem_data.json")
    if os.path.exists(os.path.dirname(backend_res_path)):
        with open(backend_res_path, "w", encoding="utf-8") as f:
            json.dump(catalog, f, indent=2)
        print(f"Mirrored catalog to {backend_res_path}")

    # ─────────────────────────────────────────────────────────────────────────────
    # 5. GENERATE SQL SEED SCRIPT (seed_huddle_demo_ecosystem.sql)
    # ─────────────────────────────────────────────────────────────────────────────
    print(f"Generating SQL seed script: {SEED_SQL_PATH}...")
    lines = []
    lines.append("-- =============================================================================")
    lines.append("-- HUDDLE SYNTHETIC DEMO ECOSYSTEM SEED SCRIPT")
    lines.append("-- Generated deterministically from Phase 2/3 verified catalog")
    lines.append(f"-- Timestamp: {datetime.now(timezone.utc).isoformat()}")
    lines.append("-- Namespace: d0000000-0000-0000-xxxx-xxxxxxxxxxxx")
    lines.append("-- Strictly idempotent: Uses ON CONFLICT DO NOTHING")
    lines.append("-- Foreign Key Order: users -> roles -> skills -> availability -> looking_for ->")
    lines.append("--                   project_posts -> desired_skills -> desired_avail ->")
    lines.append("--                   collab_requests -> commitment_offers -> collaborations ->")
    lines.append("--                   collaboration_members -> membership_audit_events ->")
    lines.append("--                   chat_messages -> chat_message_reads -> conversation_read_states ->")
    lines.append("--                   notifications")
    lines.append("-- =============================================================================")
    lines.append("")
    lines.append("BEGIN;")
    lines.append("")

    # Table 1: users
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 1. USERS ({len(users)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO users (")
    lines.append("    id, email, password_hash, google_sub, institution_status, institution_domain,")
    lines.append("    institution_verified_at, display_name, bio, avatar_url, college, course,")
    lines.append("    graduation_year, location, github_url, linkedin_url, portfolio_url, twitter_url,")
    lines.append("    email_verified, password_changed_at, open_to_collaboration, preferred_collaboration, created_at")
    lines.append(") VALUES")
    user_val_rows = []
    for u in users:
        row = (
            f"({sql_str(u['id'])}, {sql_str(u['email'])}, {sql_str(u['passwordHash'])}, {sql_str(u.get('googleSub'))}, "
            f"{sql_str(u.get('institutionStatus', 'VERIFIED'))}, {sql_str(u.get('institutionDomain'))}, "
            f"{sql_ts(u.get('institutionVerifiedAt'))}, {sql_str(u.get('displayName'))}, {sql_str(u.get('bio'))}, "
            f"{sql_str(u.get('avatarUrl'))}, {sql_str(u.get('college'))}, {sql_str(u.get('course'))}, "
            f"{sql_int(u.get('graduationYear'))}, {sql_str(u.get('location'))}, {sql_str(u.get('githubUrl'))}, "
            f"{sql_str(u.get('linkedinUrl'))}, {sql_str(u.get('portfolioUrl'))}, {sql_str(u.get('twitterUrl'))}, "
            f"{sql_bool(u.get('emailVerified', True))}, {sql_ts(u.get('passwordChangedAt'))}, "
            f"{sql_bool(u.get('openToCollaboration', True))}, {sql_str(u.get('preferredCollaboration', 'HYBRID'))}, "
            f"{sql_ts(u.get('createdAt'))})"
        )
        user_val_rows.append(row)
    lines.append(",\n".join(user_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 2: user_roles
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("-- 2. USER ROLES")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO user_roles (user_id, role)")
    lines.append("SELECT v.user_id, v.role FROM (VALUES")
    role_val_rows = []
    for u in users:
        for r in u.get("roles", ["ROLE_USER"]):
            role_val_rows.append(f"({sql_str(u['id'])}, {sql_str(r)})")
    lines.append(",\n".join(role_val_rows))
    lines.append(") AS v(user_id, role)")
    lines.append("WHERE NOT EXISTS (SELECT 1 FROM user_roles r WHERE r.user_id = v.user_id AND r.role = v.role);")
    lines.append("")

    # Table 3: user_skills
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("-- 3. USER SKILLS")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO user_skills (user_id, name, category, proficiency)")
    lines.append("SELECT v.user_id, v.name, v.category, v.proficiency FROM (VALUES")
    skill_val_rows = []
    for u in users:
        for s in u.get("skills", []):
            skill_val_rows.append(f"({sql_str(u['id'])}, {sql_str(s['name'])}, {sql_str(s.get('category', 'TECHNICAL'))}, {sql_str(s.get('proficiency', 'INTERMEDIATE'))})")
    lines.append(",\n".join(skill_val_rows))
    lines.append(") AS v(user_id, name, category, proficiency)")
    lines.append("WHERE NOT EXISTS (SELECT 1 FROM user_skills s WHERE s.user_id = v.user_id AND s.name = v.name);")
    lines.append("")

    # Table 4: user_availability
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("-- 4. USER AVAILABILITY")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO user_availability (user_id, availability)")
    lines.append("SELECT v.user_id, v.availability FROM (VALUES")
    avail_val_rows = []
    for u in users:
        for a in u.get("availability", []):
            avail_val_rows.append(f"({sql_str(u['id'])}, {sql_str(a)})")
    lines.append(",\n".join(avail_val_rows))
    lines.append(") AS v(user_id, availability)")
    lines.append("WHERE NOT EXISTS (SELECT 1 FROM user_availability a WHERE a.user_id = v.user_id AND a.availability = v.availability);")
    lines.append("")

    # Table 5: user_looking_for
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("-- 5. USER LOOKING FOR")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO user_looking_for (user_id, looking_for)")
    lines.append("SELECT v.user_id, v.looking_for FROM (VALUES")
    lf_val_rows = []
    for u in users:
        for lf in u.get("lookingFor", []):
            lf_val_rows.append(f"({sql_str(u['id'])}, {sql_str(lf)})")
    lines.append(",\n".join(lf_val_rows))
    lines.append(") AS v(user_id, looking_for)")
    lines.append("WHERE NOT EXISTS (SELECT 1 FROM user_looking_for l WHERE l.user_id = v.user_id AND l.looking_for = v.looking_for);")
    lines.append("")

    # Table 6: project_posts
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 6. PROJECT POSTS ({len(projects)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO project_posts (")
    lines.append("    id, poster_id, title, brief_description, full_description, open_to_collab, created_at")
    lines.append(") VALUES")
    post_val_rows = []
    for p in projects:
        row = (
            f"({sql_str(p['id'])}, {sql_str(p['posterId'])}, {sql_str(p['title'])}, "
            f"{sql_str(p['briefDescription'])}, {sql_str(p['fullDescription'])}, "
            f"{sql_bool(p.get('openToCollab', True))}, {sql_ts(p.get('createdAt'))})"
        )
        post_val_rows.append(row)
    lines.append(",\n".join(post_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 7: post_desired_skills
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("-- 7. POST DESIRED SKILLS")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO post_desired_skills (post_id, skill)")
    lines.append("SELECT v.post_id, v.skill FROM (VALUES")
    pd_skill_rows = []
    for p in projects:
        for s in p.get("desiredSkills", []):
            pd_skill_rows.append(f"({sql_str(p['id'])}, {sql_str(s)})")
    lines.append(",\n".join(pd_skill_rows))
    lines.append(") AS v(post_id, skill)")
    lines.append("WHERE NOT EXISTS (SELECT 1 FROM post_desired_skills pds WHERE pds.post_id = v.post_id AND pds.skill = v.skill);")
    lines.append("")

    # Table 8: post_desired_availability
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("-- 8. POST DESIRED AVAILABILITY")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO post_desired_availability (post_id, slot)")
    lines.append("SELECT v.post_id, v.slot FROM (VALUES")
    pd_avail_rows = []
    for p in projects:
        for slot in p.get("desiredAvailability", []):
            pd_avail_rows.append(f"({sql_str(p['id'])}, {sql_str(slot)})")
    lines.append(",\n".join(pd_avail_rows))
    lines.append(") AS v(post_id, slot)")
    lines.append("WHERE NOT EXISTS (SELECT 1 FROM post_desired_availability pda WHERE pda.post_id = v.post_id AND pda.slot = v.slot);")
    lines.append("")

    # Table 9: collab_requests
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 9. COLLAB REQUESTS ({len(collab_requests)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO collab_requests (")
    lines.append("    id, requestor_id, poster_id, post_id, preview_message, status, created_at, responded_at, cooldown_until")
    lines.append(") VALUES")
    req_val_rows = []
    for r in collab_requests:
        row = (
            f"({sql_str(r['id'])}, {sql_str(r['requestorId'])}, {sql_str(r['posterId'])}, "
            f"{sql_str(r['postId'])}, {sql_str(r['previewMessage'])}, {sql_str(r['status'])}, "
            f"{sql_ts(r.get('createdAt'))}, {sql_ts(r.get('respondedAt'))}, {sql_ts(r.get('cooldownUntil'))})"
        )
        req_val_rows.append(row)
    lines.append(",\n".join(req_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 10: commitment_offers
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 10. COMMITMENT OFFERS ({len(commitment_offers)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO commitment_offers (")
    lines.append("    id, collab_request_id, project_post_id, recipient_id, sender_id, proposed_role, terms, status, reissue_required, created_at, responded_at, expires_at")
    lines.append(") VALUES")
    off_val_rows = []
    for o in commitment_offers:
        row = (
            f"({sql_str(o['id'])}, {sql_str(o.get('collabRequestId'))}, {sql_str(o['projectPostId'])}, "
            f"{sql_str(o['recipientId'])}, {sql_str(o['senderId'])}, {sql_str(o['proposedRole'])}, "
            f"{sql_str(o.get('terms'))}, {sql_str(o['status'])}, {sql_bool(o.get('reissueRequired', False))}, "
            f"{sql_ts(o['createdAt'])}, {sql_ts(o.get('respondedAt'))}, {sql_ts(o.get('expiresAt'))})"
        )
        off_val_rows.append(row)
    lines.append(",\n".join(off_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 11: collaborations
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 11. COLLABORATIONS ({len(collabs)} records: 20 ACTIVE, 12 ARCHIVED)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO collaborations (")
    lines.append("    id, project_post_id, status, created_at, archived_at")
    lines.append(") VALUES")
    collab_val_rows = []
    for c in collabs:
        row = (
            f"({sql_str(c['id'])}, {sql_str(c['projectPostId'])}, {sql_str(c['status'])}, "
            f"{sql_ts(c.get('createdAt'))}, {sql_ts(c.get('archivedAt'))})"
        )
        collab_val_rows.append(row)
    lines.append(",\n".join(collab_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 12: collaboration_members
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 12. COLLABORATION MEMBERS ({len(collab_members)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO collaboration_members (")
    lines.append("    id, collaboration_id, user_id, role, status, joined_at, departure_status, archive_eligible")
    lines.append(") VALUES")
    cm_val_rows = []
    for m in collab_members:
        row = (
            f"({sql_str(m['id'])}, {sql_str(m['collaborationId'])}, {sql_str(m['userId'])}, "
            f"{sql_str(m.get('role', 'MEMBER'))}, {sql_str(m.get('status', 'ACTIVE'))}, "
            f"{sql_ts(m.get('joinedAt'))}, {sql_str(m.get('departureStatus', 'NONE'))}, "
            f"{sql_bool(m.get('archiveEligible', False))})"
        )
        cm_val_rows.append(row)
    lines.append(",\n".join(cm_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 13: membership_audit_events
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 13. MEMBERSHIP AUDIT EVENTS ({len(audit_events)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO membership_audit_events (")
    lines.append("    id, collaboration_id, user_id, actor_id, event_type, reason, details, created_at")
    lines.append(") VALUES")
    audit_val_rows = []
    for a in audit_events:
        row = (
            f"({sql_str(a['id'])}, {sql_str(a['collaborationId'])}, {sql_str(a['userId'])}, "
            f"{sql_str(a['actorId'])}, {sql_str(a['eventType'])}, {sql_str(a.get('reason'))}, "
            f"{sql_str(a.get('details'))}, {sql_ts(a['createdAt'])})"
        )
        audit_val_rows.append(row)
    lines.append(",\n".join(audit_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 14: chat_messages
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 14. CHAT MESSAGES ({len(chat_messages)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO chat_messages (")
    lines.append("    id, collab_request_id, collaboration_id, sender_id, content, is_read, sent_at, reply_to_id, is_edited, is_deleted, message_type")
    lines.append(") VALUES")
    msg_val_rows = []
    for m in chat_messages:
        row = (
            f"({sql_str(m['id'])}, {sql_str(m.get('collabRequestId'))}, {sql_str(m.get('collaborationId'))}, "
            f"{sql_str(m['senderId'])}, {sql_str(m['content'])}, {sql_bool(m.get('isRead', False))}, "
            f"{sql_ts(m.get('sentAt'))}, {sql_str(m.get('replyToId'))}, {sql_bool(m.get('isEdited', False))}, "
            f"{sql_bool(m.get('isDeleted', False))}, {sql_str(m.get('messageType', 'USER'))})"
        )
        msg_val_rows.append(row)
    lines.append(",\n".join(msg_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 15: chat_message_reads
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 15. CHAT MESSAGE READS ({len(chat_reads)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO chat_message_reads (id, message_id, user_id, read_at) VALUES")
    read_val_rows = []
    for r in chat_reads:
        read_val_rows.append(f"({sql_str(r['id'])}, {sql_str(r['messageId'])}, {sql_str(r['userId'])}, {sql_ts(r['readAt'])})")
    lines.append(",\n".join(read_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 16: conversation_read_states
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 16. CONVERSATION READ STATES ({len(read_states)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO conversation_read_states (id, user_id, conversation_type, conversation_id, last_read_message_id, last_read_at) VALUES")
    state_val_rows = []
    for s in read_states:
        state_val_rows.append(
            f"({sql_str(s['id'])}, {sql_str(s['userId'])}, {sql_str(s['conversationType'])}, "
            f"{sql_str(s['conversationId'])}, {sql_str(s.get('lastReadMessageId'))}, {sql_ts(s['lastReadAt'])})"
        )
    lines.append(",\n".join(state_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    # Table 17: notifications
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append(f"-- 17. NOTIFICATIONS ({len(notifications)} records)")
    lines.append("-- -----------------------------------------------------------------------------")
    lines.append("INSERT INTO notifications (id, recipient_id, type, title, message, is_read, target_url, created_at) VALUES")
    notif_val_rows = []
    for n in notifications:
        notif_val_rows.append(
            f"({sql_str(n['id'])}, {sql_str(n['recipientId'])}, {sql_str(n['type'])}, "
            f"{sql_str(n['title'])}, {sql_str(n['message'])}, {sql_bool(n.get('isRead', False))}, "
            f"{sql_str(n.get('targetUrl'))}, {sql_ts_local(n.get('createdAt'))})"
        )
    lines.append(",\n".join(notif_val_rows))
    lines.append("ON CONFLICT (id) DO NOTHING;")
    lines.append("")

    lines.append("COMMIT;")
    lines.append("-- =============================================================================")
    lines.append("-- END OF HUDDLE DEMO ECOSYSTEM SEED SCRIPT")
    lines.append("-- =============================================================================")

    with open(SEED_SQL_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Generated seed SQL: {SEED_SQL_PATH} ({len(lines)} lines)")

    # ─────────────────────────────────────────────────────────────────────────────
    # 6. GENERATE SQL CLEANUP SCRIPT (cleanup_huddle_demo_ecosystem.sql)
    # ─────────────────────────────────────────────────────────────────────────────
    print(f"Generating SQL cleanup script: {CLEANUP_SQL_PATH}...")
    c_lines = []
    c_lines.append("-- =============================================================================")
    c_lines.append("-- HUDDLE SYNTHETIC DEMO ECOSYSTEM CLEANUP SCRIPT")
    c_lines.append("-- Generated deterministically for Phase 3 Deliverable")
    c_lines.append(f"-- Timestamp: {datetime.now(timezone.utc).isoformat()}")
    c_lines.append("-- Target: Strictly the demo UUID prefix 'd0000000-0000-0000-'")
    c_lines.append("-- Reverse dependency order teardown. Zero broad email matching.")
    c_lines.append("-- =============================================================================")
    c_lines.append("")
    c_lines.append("BEGIN;")
    c_lines.append("")

    c_lines.append("-- 1. Delete Chat Message Reads")
    c_lines.append("DELETE FROM chat_message_reads WHERE id LIKE 'd0000000-0000-0000-0061-%';")
    c_lines.append("")

    c_lines.append("-- 2. Delete Conversation Read States")
    c_lines.append("DELETE FROM conversation_read_states WHERE id LIKE 'd0000000-0000-0000-0062-%';")
    c_lines.append("")

    c_lines.append("-- 3. Delete Chat Messages (break self-referencing reply_to_id first)")
    c_lines.append("UPDATE chat_messages SET reply_to_id = NULL WHERE id LIKE 'd0000000-0000-0000-0006-%';")
    c_lines.append("DELETE FROM chat_messages WHERE id LIKE 'd0000000-0000-0000-0006-%';")
    c_lines.append("")

    c_lines.append("-- 4. Delete Notifications")
    c_lines.append("DELETE FROM notifications WHERE id LIKE 'd0000000-0000-0000-0007-%';")
    c_lines.append("")

    c_lines.append("-- 5. Delete Membership Audit Events")
    c_lines.append("DELETE FROM membership_audit_events WHERE id LIKE 'd0000000-0000-0000-0052-%';")
    c_lines.append("")

    c_lines.append("-- 6. Delete Collaboration Members")
    c_lines.append("DELETE FROM collaboration_members WHERE id LIKE 'd0000000-0000-0000-0051-%';")
    c_lines.append("")

    c_lines.append("-- 7. Delete Collaborations")
    c_lines.append("DELETE FROM collaborations WHERE id LIKE 'd0000000-0000-0000-0005-%';")
    c_lines.append("")

    c_lines.append("-- 8. Delete Commitment Offers")
    c_lines.append("DELETE FROM commitment_offers WHERE id LIKE 'd0000000-0000-0000-0004-%';")
    c_lines.append("")

    c_lines.append("-- 9. Delete Collaboration Requests")
    c_lines.append("DELETE FROM collab_requests WHERE id LIKE 'd0000000-0000-0000-0003-%';")
    c_lines.append("")

    c_lines.append("-- 10. Delete Post Desired Skills")
    c_lines.append("DELETE FROM post_desired_skills WHERE post_id LIKE 'd0000000-0000-0000-0002-%';")
    c_lines.append("")

    c_lines.append("-- 11. Delete Post Desired Availability")
    c_lines.append("DELETE FROM post_desired_availability WHERE post_id LIKE 'd0000000-0000-0000-0002-%';")
    c_lines.append("")

    c_lines.append("-- 12. Delete Project Posts")
    c_lines.append("DELETE FROM project_posts WHERE id LIKE 'd0000000-0000-0000-0002-%';")
    c_lines.append("")

    c_lines.append("-- 13. Delete User Looking For")
    c_lines.append("DELETE FROM user_looking_for WHERE user_id LIKE 'd0000000-0000-0000-0001-%';")
    c_lines.append("")

    c_lines.append("-- 14. Delete User Availability")
    c_lines.append("DELETE FROM user_availability WHERE user_id LIKE 'd0000000-0000-0000-0001-%';")
    c_lines.append("")

    c_lines.append("-- 15. Delete User Skills")
    c_lines.append("DELETE FROM user_skills WHERE user_id LIKE 'd0000000-0000-0000-0001-%';")
    c_lines.append("")

    c_lines.append("-- 16. Delete User Roles")
    c_lines.append("DELETE FROM user_roles WHERE user_id LIKE 'd0000000-0000-0000-0001-%';")
    c_lines.append("")

    c_lines.append("-- 17. Delete Users")
    c_lines.append("DELETE FROM users WHERE id LIKE 'd0000000-0000-0000-0001-%';")
    c_lines.append("")

    c_lines.append("COMMIT;")
    c_lines.append("")
    c_lines.append("-- =============================================================================")
    c_lines.append("-- VERIFICATION QUERIES (Should all return 0 rows)")
    c_lines.append("-- =============================================================================")
    c_lines.append("SELECT 'users' AS tbl, COUNT(*) FROM users WHERE id LIKE 'd0000000-0000-0000-0001-%'")
    c_lines.append("UNION ALL SELECT 'project_posts', COUNT(*) FROM project_posts WHERE id LIKE 'd0000000-0000-0000-0002-%'")
    c_lines.append("UNION ALL SELECT 'collab_requests', COUNT(*) FROM collab_requests WHERE id LIKE 'd0000000-0000-0000-0003-%'")
    c_lines.append("UNION ALL SELECT 'commitment_offers', COUNT(*) FROM commitment_offers WHERE id LIKE 'd0000000-0000-0000-0004-%'")
    c_lines.append("UNION ALL SELECT 'collaborations', COUNT(*) FROM collaborations WHERE id LIKE 'd0000000-0000-0000-0005-%'")
    c_lines.append("UNION ALL SELECT 'collaboration_members', COUNT(*) FROM collaboration_members WHERE id LIKE 'd0000000-0000-0000-0051-%'")
    c_lines.append("UNION ALL SELECT 'membership_audit_events', COUNT(*) FROM membership_audit_events WHERE id LIKE 'd0000000-0000-0000-0052-%'")
    c_lines.append("UNION ALL SELECT 'chat_messages', COUNT(*) FROM chat_messages WHERE id LIKE 'd0000000-0000-0000-0006-%'")
    c_lines.append("UNION ALL SELECT 'chat_message_reads', COUNT(*) FROM chat_message_reads WHERE id LIKE 'd0000000-0000-0000-0061-%'")
    c_lines.append("UNION ALL SELECT 'conversation_read_states', COUNT(*) FROM conversation_read_states WHERE id LIKE 'd0000000-0000-0000-0062-%'")
    c_lines.append("UNION ALL SELECT 'notifications', COUNT(*) FROM notifications WHERE id LIKE 'd0000000-0000-0000-0007-%';")

    with open(CLEANUP_SQL_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(c_lines))
    print(f"Generated cleanup SQL: {CLEANUP_SQL_PATH} ({len(c_lines)} lines)")


if __name__ == "__main__":
    reconcile_and_generate()
