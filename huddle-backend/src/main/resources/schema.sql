-- Safe, repeatable pre-JPA schema and data migration for Huddle.
-- Runs automatically on startup before Hibernate schema validation/update.

-- 1. Ensure columns exist with permissive nullability first
ALTER TABLE users ADD COLUMN IF NOT EXISTS institution_status VARCHAR(255);
ALTER TABLE users ADD COLUMN IF NOT EXISTS institution_domain VARCHAR(255);
ALTER TABLE users ADD COLUMN IF NOT EXISTS institution_verified_at TIMESTAMP(6) WITH TIME ZONE;
ALTER TABLE users ADD COLUMN IF NOT EXISTS google_sub VARCHAR(255);
ALTER TABLE users ALTER COLUMN password_hash DROP NOT NULL;

ALTER TABLE reports ADD COLUMN IF NOT EXISTS status VARCHAR(20);

-- 2. Populate institution_domain for existing users if missing
UPDATE users
SET institution_domain = SUBSTRING(email FROM POSITION('@' IN email) + 1)
WHERE institution_domain IS NULL AND email LIKE '%@%';

-- 3. Backfill institution_status for allowlisted domains as VERIFIED, non-allowlisted as PENDING
-- NOTE: The per-domain VERIFIED backfill is handled at runtime by InstitutionBackfillRunner
--       using app.allowed-email-domains, which is configurable per environment.
--       The previous hardcoded cityengineeringcollege.ac.in UPDATE has been removed to avoid
--       silently verifying accounts from the wrong institution in other deployments.
UPDATE users
SET institution_status = 'PENDING'
WHERE institution_status IS NULL;

-- 4. Backfill reports status
UPDATE reports
SET status = 'PENDING'
WHERE status IS NULL;

-- 5. Enforce NOT NULL constraints once data is clean
ALTER TABLE users ALTER COLUMN institution_status SET NOT NULL;
ALTER TABLE reports ALTER COLUMN status SET NOT NULL;

-- 6. Email verification and password reset schema updates
ALTER TABLE users ADD COLUMN IF NOT EXISTS email_verified BOOLEAN DEFAULT FALSE;
ALTER TABLE users ADD COLUMN IF NOT EXISTS password_changed_at TIMESTAMP(6) WITH TIME ZONE;

-- Backfill existing accounts: verified users remain verified so existing test/dev users are not locked out
UPDATE users SET email_verified = TRUE WHERE email_verified IS NULL;

-- Dedicated table for email verification tokens
CREATE TABLE IF NOT EXISTS email_verification_tokens (
    id VARCHAR(36) PRIMARY KEY,
    token_hash VARCHAR(64) NOT NULL UNIQUE,
    user_id VARCHAR(36) NOT NULL,
    expires_at TIMESTAMP(6) WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP(6) WITH TIME ZONE NOT NULL,
    used_at TIMESTAMP(6) WITH TIME ZONE,
    CONSTRAINT fk_evt_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_evt_token_hash ON email_verification_tokens(token_hash);
CREATE INDEX IF NOT EXISTS idx_evt_user_id ON email_verification_tokens(user_id);

-- Dedicated table for password reset tokens
CREATE TABLE IF NOT EXISTS password_reset_tokens (
    id VARCHAR(36) PRIMARY KEY,
    token_hash VARCHAR(64) NOT NULL UNIQUE,
    user_id VARCHAR(36) NOT NULL,
    expires_at TIMESTAMP(6) WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP(6) WITH TIME ZONE NOT NULL,
    used_at TIMESTAMP(6) WITH TIME ZONE,
    CONSTRAINT fk_prt_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_prt_token_hash ON password_reset_tokens(token_hash);
CREATE INDEX IF NOT EXISTS idx_prt_user_id ON password_reset_tokens(user_id);

-- File Integration Tables (for development mode - Flyway disabled)
-- project_files
CREATE TABLE IF NOT EXISTS project_files (
    id                VARCHAR(36)  PRIMARY KEY,
    collaboration_id  VARCHAR(36)  NOT NULL REFERENCES collaborations(id) ON DELETE CASCADE,
    parent_folder_id  VARCHAR(36)  REFERENCES project_files(id) ON DELETE CASCADE,
    name              VARCHAR(255) NOT NULL,
    file_type         VARCHAR(50),
    size_bytes        BIGINT,
    storage_path      VARCHAR(500),
    is_folder         BOOLEAN      NOT NULL DEFAULT FALSE,
    is_in_trash       BOOLEAN      NOT NULL DEFAULT FALSE,
    trashed_at        TIMESTAMP(6) WITH TIME ZONE,
    deleted_at        TIMESTAMP(6) WITH TIME ZONE,
    uploaded_by       VARCHAR(36)  NOT NULL REFERENCES users(id),
    created_at        TIMESTAMP(6) WITH TIME ZONE NOT NULL,
    updated_at        TIMESTAMP(6) WITH TIME ZONE NOT NULL,
    safety_state      VARCHAR(50)  NOT NULL DEFAULT 'PENDING_ASSESSMENT',
    safety_assessed_at TIMESTAMP(6) WITH TIME ZONE,
    safety_scan_result VARCHAR(500),
    safety_reviewed_by VARCHAR(36) REFERENCES users(id),
    safety_reviewed_at TIMESTAMP(6) WITH TIME ZONE,
    safety_review_notes VARCHAR(1000),
    incomplete_upload BOOLEAN      NOT NULL DEFAULT FALSE,
    upload_started_at TIMESTAMP(6) WITH TIME ZONE,
    CONSTRAINT uk_collab_parent_name UNIQUE (collaboration_id, parent_folder_id, name, is_in_trash)
);
CREATE INDEX IF NOT EXISTS idx_pf_collaboration_id ON project_files(collaboration_id);
CREATE INDEX IF NOT EXISTS idx_pf_parent_folder_id ON project_files(parent_folder_id);
CREATE INDEX IF NOT EXISTS idx_pf_uploaded_by ON project_files(uploaded_by);
CREATE INDEX IF NOT EXISTS idx_pf_is_in_trash ON project_files(is_in_trash);
CREATE INDEX IF NOT EXISTS idx_pf_collab_trash ON project_files(collaboration_id, is_in_trash);

-- file_versions
CREATE TABLE IF NOT EXISTS file_versions (
    id               VARCHAR(36)  PRIMARY KEY,
    project_file_id  VARCHAR(36)  NOT NULL REFERENCES project_files(id) ON DELETE CASCADE,
    version_number   INTEGER      NOT NULL,
    size_bytes       BIGINT       NOT NULL,
    storage_path     VARCHAR(500) NOT NULL,
    uploaded_by      VARCHAR(36)  NOT NULL REFERENCES users(id),
    created_at       TIMESTAMP(6) WITH TIME ZONE NOT NULL,
    safety_state      VARCHAR(50)  NOT NULL DEFAULT 'PENDING_ASSESSMENT',
    safety_assessed_at TIMESTAMP(6) WITH TIME ZONE,
    safety_scan_result VARCHAR(500),
    safety_reviewed_by VARCHAR(36) REFERENCES users(id),
    safety_reviewed_at TIMESTAMP(6) WITH TIME ZONE,
    safety_review_notes VARCHAR(1000),
    CONSTRAINT uk_file_version UNIQUE (project_file_id, version_number)
);
CREATE INDEX IF NOT EXISTS idx_fv_project_file_id ON file_versions(project_file_id);
