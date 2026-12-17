-- =============================================================================
-- HUDDLE SYNTHETIC DEMO ECOSYSTEM CLEANUP SCRIPT
-- Generated deterministically for Phase 3 Deliverable
-- Timestamp: 2026-11-19T03:56:07.802755+00:00
-- Target: Strictly the demo UUID prefix 'd0000000-0000-0000-'
-- Reverse dependency order teardown. Zero broad email matching.
-- =============================================================================

BEGIN;

-- 1. Delete Chat Message Reads
DELETE FROM chat_message_reads WHERE id LIKE 'd0000000-0000-0000-0061-%';

-- 2. Delete Conversation Read States
DELETE FROM conversation_read_states WHERE id LIKE 'd0000000-0000-0000-0062-%';

-- 3. Delete Chat Messages (break self-referencing reply_to_id first)
UPDATE chat_messages SET reply_to_id = NULL WHERE id LIKE 'd0000000-0000-0000-0006-%';
DELETE FROM chat_messages WHERE id LIKE 'd0000000-0000-0000-0006-%';

-- 4. Delete Notifications
DELETE FROM notifications WHERE id LIKE 'd0000000-0000-0000-0007-%';

-- 5. Delete Membership Audit Events
DELETE FROM membership_audit_events WHERE id LIKE 'd0000000-0000-0000-0052-%';

-- 6. Delete Collaboration Members
DELETE FROM collaboration_members WHERE id LIKE 'd0000000-0000-0000-0051-%';

-- 7. Delete Collaborations
DELETE FROM collaborations WHERE id LIKE 'd0000000-0000-0000-0005-%';

-- 8. Delete Commitment Offers
DELETE FROM commitment_offers WHERE id LIKE 'd0000000-0000-0000-0004-%';

-- 9. Delete Collaboration Requests
DELETE FROM collab_requests WHERE id LIKE 'd0000000-0000-0000-0003-%';

-- 10. Delete Post Desired Skills
DELETE FROM post_desired_skills WHERE post_id LIKE 'd0000000-0000-0000-0002-%';

-- 11. Delete Post Desired Availability
DELETE FROM post_desired_availability WHERE post_id LIKE 'd0000000-0000-0000-0002-%';

-- 12. Delete Project Posts
DELETE FROM project_posts WHERE id LIKE 'd0000000-0000-0000-0002-%';

-- 13. Delete User Looking For
DELETE FROM user_looking_for WHERE user_id LIKE 'd0000000-0000-0000-0001-%';

-- 14. Delete User Availability
DELETE FROM user_availability WHERE user_id LIKE 'd0000000-0000-0000-0001-%';

-- 15. Delete User Skills
DELETE FROM user_skills WHERE user_id LIKE 'd0000000-0000-0000-0001-%';

-- 16. Delete User Roles
DELETE FROM user_roles WHERE user_id LIKE 'd0000000-0000-0000-0001-%';

-- 17. Delete Users
DELETE FROM users WHERE id LIKE 'd0000000-0000-0000-0001-%';

COMMIT;

-- =============================================================================
-- VERIFICATION QUERIES (Should all return 0 rows)
-- =============================================================================
SELECT 'users' AS tbl, COUNT(*) FROM users WHERE id LIKE 'd0000000-0000-0000-0001-%'
UNION ALL SELECT 'project_posts', COUNT(*) FROM project_posts WHERE id LIKE 'd0000000-0000-0000-0002-%'
UNION ALL SELECT 'collab_requests', COUNT(*) FROM collab_requests WHERE id LIKE 'd0000000-0000-0000-0003-%'
UNION ALL SELECT 'commitment_offers', COUNT(*) FROM commitment_offers WHERE id LIKE 'd0000000-0000-0000-0004-%'
UNION ALL SELECT 'collaborations', COUNT(*) FROM collaborations WHERE id LIKE 'd0000000-0000-0000-0005-%'
UNION ALL SELECT 'collaboration_members', COUNT(*) FROM collaboration_members WHERE id LIKE 'd0000000-0000-0000-0051-%'
UNION ALL SELECT 'membership_audit_events', COUNT(*) FROM membership_audit_events WHERE id LIKE 'd0000000-0000-0000-0052-%'
UNION ALL SELECT 'chat_messages', COUNT(*) FROM chat_messages WHERE id LIKE 'd0000000-0000-0000-0006-%'
UNION ALL SELECT 'chat_message_reads', COUNT(*) FROM chat_message_reads WHERE id LIKE 'd0000000-0000-0000-0061-%'
UNION ALL SELECT 'conversation_read_states', COUNT(*) FROM conversation_read_states WHERE id LIKE 'd0000000-0000-0000-0062-%'
UNION ALL SELECT 'notifications', COUNT(*) FROM notifications WHERE id LIKE 'd0000000-0000-0000-0007-%';