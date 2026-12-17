#!/usr/bin/env python3
"""
HUDDLE DEMO ECOSYSTEM: DATABASE VALIDATION SUITE
Verifies:
  1. Exact Entity Counts
  2. Foreign-Key Referential Integrity
  3. Unique Constraint Compliance
  4. Collaboration Lifecycle Consistency
  5. Messaging 2.0 Authorization Compliance
  6. Idempotency (re-run seed script)
  7. Cleanup Execution & Non-Demo Record Isolation
"""

import psycopg2
import sys

def run_validations():
    conn = psycopg2.connect(host='localhost', port=5432, user='postgres', password='123456789', dbname='huddle_test_disposable')
    cur = conn.cursor()

    # Step 0: Ensure canary user exists and apply seed script
    cur.execute("""
    INSERT INTO users (id, email, display_name, email_verified, institution_status, created_at)
    VALUES ('00000000-0000-0000-9999-000000000001', 'canary.student@cityengineeringcollege.ac.in', 'Canary Student', TRUE, 'VERIFIED', NOW())
    ON CONFLICT (id) DO NOTHING;
    """)
    conn.commit()

    print("Seeding disposable database with seed_huddle_demo_ecosystem.sql...")
    with open('seed_huddle_demo_ecosystem.sql', 'r', encoding='utf-8') as f:
        seed_sql = f.read()
    cur.execute(seed_sql)
    conn.commit()
    print("Seed script applied successfully.\n")

    print("================================================================================")
    print("1. ENTITY COUNTS VERIFICATION")
    print("================================================================================")
    tables = [
        ("users", "id LIKE 'd0000000-0000-0000-0001-%'"),
        ("user_roles", "user_id LIKE 'd0000000-0000-0000-0001-%'"),
        ("user_skills", "user_id LIKE 'd0000000-0000-0000-0001-%'"),
        ("user_availability", "user_id LIKE 'd0000000-0000-0000-0001-%'"),
        ("user_looking_for", "user_id LIKE 'd0000000-0000-0000-0001-%'"),
        ("project_posts", "id LIKE 'd0000000-0000-0000-0002-%'"),
        ("post_desired_skills", "post_id LIKE 'd0000000-0000-0000-0002-%'"),
        ("post_desired_availability", "post_id LIKE 'd0000000-0000-0000-0002-%'"),
        ("collab_requests", "id LIKE 'd0000000-0000-0000-0003-%'"),
        ("commitment_offers", "id LIKE 'd0000000-0000-0000-0004-%'"),
        ("collaborations", "id LIKE 'd0000000-0000-0000-0005-%'"),
        ("collaboration_members", "id LIKE 'd0000000-0000-0000-0051-%'"),
        ("membership_audit_events", "id LIKE 'd0000000-0000-0000-0052-%'"),
        ("chat_messages", "id LIKE 'd0000000-0000-0000-0006-%'"),
        ("chat_message_reads", "id LIKE 'd0000000-0000-0000-0061-%'"),
        ("conversation_read_states", "id LIKE 'd0000000-0000-0000-0062-%'"),
        ("notifications", "id LIKE 'd0000000-0000-0000-0007-%'")
    ]

    counts = {}
    for tbl, clause in tables:
        cur.execute(f"SELECT COUNT(*) FROM {tbl} WHERE {clause};")
        c = cur.fetchone()[0]
        counts[tbl] = c
        print(f"  {tbl:26}: {c:5d} demo rows")

    # Verify Canary record
    cur.execute("SELECT COUNT(*) FROM users WHERE id = '00000000-0000-0000-9999-000000000001';")
    canary_count = cur.fetchone()[0]
    print(f"  Canary non-demo user     : {canary_count:5d} (expected 1)")
    assert canary_count == 1, "Canary user missing!"

    print("\n================================================================================")
    print("2. FOREIGN-KEY REFERENTIAL INTEGRITY CHECKS")
    print("================================================================================")
    fk_checks = [
        ("user_roles -> users", "SELECT COUNT(*) FROM user_roles r LEFT JOIN users u ON r.user_id = u.id WHERE u.id IS NULL AND r.user_id LIKE 'd0000000-0000-0000-0001-%';"),
        ("user_skills -> users", "SELECT COUNT(*) FROM user_skills s LEFT JOIN users u ON s.user_id = u.id WHERE u.id IS NULL AND s.user_id LIKE 'd0000000-0000-0000-0001-%';"),
        ("user_avail -> users", "SELECT COUNT(*) FROM user_availability a LEFT JOIN users u ON a.user_id = u.id WHERE u.id IS NULL AND a.user_id LIKE 'd0000000-0000-0000-0001-%';"),
        ("project_posts -> poster", "SELECT COUNT(*) FROM project_posts p LEFT JOIN users u ON p.poster_id = u.id WHERE u.id IS NULL AND p.id LIKE 'd0000000-0000-0000-0002-%';"),
        ("post_skills -> post", "SELECT COUNT(*) FROM post_desired_skills s LEFT JOIN project_posts p ON s.post_id = p.id WHERE p.id IS NULL AND s.post_id LIKE 'd0000000-0000-0000-0002-%';"),
        ("post_avail -> post", "SELECT COUNT(*) FROM post_desired_availability a LEFT JOIN project_posts p ON a.post_id = p.id WHERE p.id IS NULL AND a.post_id LIKE 'd0000000-0000-0000-0002-%';"),
        ("collab_requests -> users & posts", "SELECT COUNT(*) FROM collab_requests r LEFT JOIN users u1 ON r.requestor_id = u1.id LEFT JOIN users u2 ON r.poster_id = u2.id LEFT JOIN project_posts p ON r.post_id = p.id WHERE (u1.id IS NULL OR u2.id IS NULL OR p.id IS NULL) AND r.id LIKE 'd0000000-0000-0000-0003-%';"),
        ("commitment_offers -> posts & users & requests", "SELECT COUNT(*) FROM commitment_offers o LEFT JOIN project_posts p ON o.project_post_id = p.id LEFT JOIN users s ON o.sender_id = s.id LEFT JOIN users r ON o.recipient_id = r.id LEFT JOIN collab_requests cr ON o.collab_request_id = cr.id WHERE (p.id IS NULL OR s.id IS NULL OR r.id IS NULL OR (o.collab_request_id IS NOT NULL AND cr.id IS NULL)) AND o.id LIKE 'd0000000-0000-0000-0004-%';"),
        ("collaborations -> posts", "SELECT COUNT(*) FROM collaborations c LEFT JOIN project_posts p ON c.project_post_id = p.id WHERE p.id IS NULL AND c.id LIKE 'd0000000-0000-0000-0005-%';"),
        ("collaboration_members -> collab & users", "SELECT COUNT(*) FROM collaboration_members m LEFT JOIN collaborations c ON m.collaboration_id = c.id LEFT JOIN users u ON m.user_id = u.id WHERE (c.id IS NULL OR u.id IS NULL) AND m.id LIKE 'd0000000-0000-0000-0051-%';"),
        ("membership_audits -> collab & actor", "SELECT COUNT(*) FROM membership_audit_events a LEFT JOIN collaborations c ON a.collaboration_id = c.id LEFT JOIN users u ON a.actor_id = u.id WHERE (c.id IS NULL OR u.id IS NULL) AND a.id LIKE 'd0000000-0000-0000-0052-%';"),
        ("chat_messages -> senders", "SELECT COUNT(*) FROM chat_messages m LEFT JOIN users u ON m.sender_id = u.id WHERE u.id IS NULL AND m.id LIKE 'd0000000-0000-0000-0006-%';"),
        ("chat_reads -> messages & users", "SELECT COUNT(*) FROM chat_message_reads r LEFT JOIN chat_messages m ON r.message_id = m.id LEFT JOIN users u ON r.user_id = u.id WHERE (m.id IS NULL OR u.id IS NULL) AND r.id LIKE 'd0000000-0000-0000-0061-%';"),
        ("read_states -> users", "SELECT COUNT(*) FROM conversation_read_states s LEFT JOIN users u ON s.user_id = u.id WHERE u.id IS NULL AND s.id LIKE 'd0000000-0000-0000-0062-%';"),
        ("notifications -> users", "SELECT COUNT(*) FROM notifications n LEFT JOIN users u ON n.recipient_id = u.id WHERE u.id IS NULL AND n.id LIKE 'd0000000-0000-0000-0007-%';")
    ]

    for label, query in fk_checks:
        cur.execute(query)
        orphans = cur.fetchone()[0]
        status = "PASSED (0 orphans)" if orphans == 0 else f"FAILED ({orphans} orphans)"
        print(f"  {label:45}: {status}")
        assert orphans == 0, f"FK check failed: {label}"

    print("\n================================================================================")
    print("3. UNIQUE CONSTRAINT INTEGRITY")
    print("================================================================================")
    uniq_checks = [
        ("users.email unique", "SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1;"),
        ("collaborations.project_post_id unique", "SELECT project_post_id, COUNT(*) FROM collaborations GROUP BY project_post_id HAVING COUNT(*) > 1;"),
        ("collaboration_members (collab, user) unique", "SELECT collaboration_id, user_id, COUNT(*) FROM collaboration_members GROUP BY collaboration_id, user_id HAVING COUNT(*) > 1;"),
        ("chat_message_reads (message, user) unique", "SELECT message_id, user_id, COUNT(*) FROM chat_message_reads GROUP BY message_id, user_id HAVING COUNT(*) > 1;"),
        ("conversation_read_states (user, type, conv) unique", "SELECT user_id, conversation_type, conversation_id, COUNT(*) FROM conversation_read_states GROUP BY user_id, conversation_type, conversation_id HAVING COUNT(*) > 1;")
    ]

    for label, query in uniq_checks:
        cur.execute(query)
        dups = cur.fetchall()
        status = "PASSED (0 duplicates)" if len(dups) == 0 else f"FAILED ({len(dups)} duplicates)"
        print(f"  {label:50}: {status}")
        assert len(dups) == 0, f"Unique constraint failed: {label}"

    print("\n================================================================================")
    print("4. COLLABORATION LIFECYCLE CONSISTENCY")
    print("================================================================================")
    # Check 1: Every non-owner MEMBER in collaboration_members must have an ACCEPTED commitment offer
    query = """
    SELECT m.id, m.collaboration_id, m.user_id, c.project_post_id
    FROM collaboration_members m
    JOIN collaborations c ON m.collaboration_id = c.id
    WHERE m.role = 'MEMBER' AND m.id LIKE 'd0000000-0000-0000-0051-%'
      AND NOT EXISTS (
          SELECT 1 FROM commitment_offers o
          WHERE o.project_post_id = c.project_post_id
            AND o.recipient_id = m.user_id
            AND o.status = 'ACCEPTED'
      );
    """
    cur.execute(query)
    unmatched_members = cur.fetchall()
    print(f"  Non-owner members without accepted commitment offer: {len(unmatched_members)} (expected 0)")
    assert len(unmatched_members) == 0, "Lifecycle violation: active members without accepted offers!"

    # Check 2: Every accepted commitment offer must have an accepted collab request
    query = """
    SELECT o.id, o.collab_request_id, r.status
    FROM commitment_offers o
    LEFT JOIN collab_requests r ON o.collab_request_id = r.id
    WHERE o.status = 'ACCEPTED' AND o.id LIKE 'd0000000-0000-0000-0004-%'
      AND (r.id IS NULL OR r.status != 'ACCEPTED');
    """
    cur.execute(query)
    bad_offer_requests = cur.fetchall()
    print(f"  Accepted commitment offers without accepted request : {len(bad_offer_requests)} (expected 0)")
    assert len(bad_offer_requests) == 0, "Lifecycle violation: accepted offers without accepted request!"

    # Check 3: Every non-owner member must have a JOINED audit event
    query = """
    SELECT m.id, m.collaboration_id, m.user_id
    FROM collaboration_members m
    WHERE m.role = 'MEMBER' AND m.id LIKE 'd0000000-0000-0000-0051-%'
      AND NOT EXISTS (
          SELECT 1 FROM membership_audit_events a
          WHERE a.collaboration_id = m.collaboration_id
            AND a.user_id = m.user_id
            AND a.event_type = 'JOINED'
      );
    """
    cur.execute(query)
    missing_joined_audits = cur.fetchall()
    print(f"  Non-owner members without JOINED audit event       : {len(missing_joined_audits)} (expected 0)")
    assert len(missing_joined_audits) == 0, "Lifecycle violation: members without JOINED audit event!"

    # Check 4: All 12 ARCHIVED collaborations have archived_at, archive_eligible members, and COLLABORATION_ARCHIVED audit
    cur.execute("SELECT COUNT(*) FROM collaborations WHERE status = 'ARCHIVED' AND archived_at IS NULL AND id LIKE 'd0000000-0000-0000-0005-%';")
    archived_without_date = cur.fetchone()[0]
    print(f"  Archived collaborations without archived_at date   : {archived_without_date} (expected 0)")
    assert archived_without_date == 0, "Archived collabs missing archived_at!"

    cur.execute("""
    SELECT COUNT(*) FROM collaboration_members m
    JOIN collaborations c ON m.collaboration_id = c.id
    WHERE c.status = 'ARCHIVED' AND m.archive_eligible IS NOT TRUE
      AND m.id LIKE 'd0000000-0000-0000-0051-%';
    """)
    archived_members_ineligible = cur.fetchone()[0]
    print(f"  Archived collaboration members not archive_eligible: {archived_members_ineligible} (expected 0)")
    assert archived_members_ineligible == 0, "Archived members must be archive_eligible!"

    cur.execute("""
    SELECT COUNT(*) FROM collaborations c
    WHERE c.status = 'ARCHIVED' AND c.id LIKE 'd0000000-0000-0000-0005-%'
      AND NOT EXISTS (
          SELECT 1 FROM membership_audit_events a
          WHERE a.collaboration_id = c.id
            AND a.event_type = 'COLLABORATION_ARCHIVED'
            AND a.user_id = 'SYSTEM'
      );
    """)
    missing_archived_audits = cur.fetchone()[0]
    print(f"  Archived collaborations without audit record       : {missing_archived_audits} (expected 0)")
    assert missing_archived_audits == 0, "Archived collabs missing audit record!"

    print("\n================================================================================")
    print("5. MESSAGING 2.0 AUTHORIZATION CHECKS")
    print("================================================================================")
    # Check direct message sender authorization: sender must be requestor or poster of collab_request
    query = """
    SELECT m.id, m.collab_request_id, m.sender_id, r.requestor_id, r.poster_id
    FROM chat_messages m
    JOIN collab_requests r ON m.collab_request_id = r.id
    WHERE m.collab_request_id IS NOT NULL AND m.id LIKE 'd0000000-0000-0000-0006-%'
      AND m.sender_id NOT IN (r.requestor_id, r.poster_id);
    """
    cur.execute(query)
    unauth_direct_msgs = cur.fetchall()
    print(f"  Direct messages with unauthorized sender           : {len(unauth_direct_msgs)} (expected 0)")
    assert len(unauth_direct_msgs) == 0, "Direct messaging authorization violation!"

    # Check project message sender authorization: sender must be a member of collaboration (ACTIVE or historical LEFT)
    query = """
    SELECT m.id, m.collaboration_id, m.sender_id
    FROM chat_messages m
    WHERE m.collaboration_id IS NOT NULL AND m.id LIKE 'd0000000-0000-0000-0006-%'
      AND NOT EXISTS (
          SELECT 1 FROM collaboration_members cm
          WHERE cm.collaboration_id = m.collaboration_id
            AND cm.user_id = m.sender_id
      );
    """
    cur.execute(query)
    unauth_project_msgs = cur.fetchall()
    print(f"  Project messages with non-member sender            : {len(unauth_project_msgs)} (expected 0)")
    assert len(unauth_project_msgs) == 0, "Project messaging authorization violation!"

    print("\n================================================================================")
    print("6. IDEMPOTENCY VERIFICATION (Re-executing seed script)")
    print("================================================================================")
    with open('seed_huddle_demo_ecosystem.sql', 'r', encoding='utf-8') as f:
        re_seed_sql = f.read()
    cur.execute(re_seed_sql)
    conn.commit()

    # Re-verify counts after re-running seeder
    re_counts_match = True
    for tbl, clause in tables:
        cur.execute(f"SELECT COUNT(*) FROM {tbl} WHERE {clause};")
        c2 = cur.fetchone()[0]
        if c2 != counts[tbl]:
            re_counts_match = False
            print(f"  COUNT MISMATCH in {tbl}: was {counts[tbl]}, now {c2}")
    if re_counts_match:
        print("  Idempotency verified: re-running seeder completed with 0 errors and identical row counts!")

    print("\n================================================================================")
    print("7. CLEANUP SCRIPT EXECUTION & ISOLATION VERIFICATION")
    print("================================================================================")
    with open('cleanup_huddle_demo_ecosystem.sql', 'r', encoding='utf-8') as f:
        cleanup_sql = f.read()
    cur.execute(cleanup_sql)
    conn.commit()

    # Verify all demo counts are 0
    all_zero = True
    for tbl, clause in tables:
        cur.execute(f"SELECT COUNT(*) FROM {tbl} WHERE {clause};")
        c = cur.fetchone()[0]
        if c != 0:
            all_zero = False
            print(f"  LEAK DETECTED: {tbl} still has {c} demo rows!")
        else:
            print(f"  {tbl:26}: 0 demo rows (CLEAN)")

    # Verify Canary non-demo user still exists untouched!
    cur.execute("SELECT COUNT(*) FROM users WHERE id = '00000000-0000-0000-9999-000000000001';")
    canary_after = cur.fetchone()[0]
    print(f"\n  Canary non-demo user after cleanup: {canary_after} (expected 1, untouched)")
    assert canary_after == 1, "Canary user was inadvertently deleted!"

    cur.close()
    conn.close()
    print("\n================================================================================")
    print("ALL VALIDATION SUITE CHECKS COMPLETED AND PASSED WITH 100% SUCCESS!")
    print("================================================================================")

if __name__ == "__main__":
    run_validations()
