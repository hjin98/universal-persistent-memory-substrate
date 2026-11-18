-- Schema version 2: optional backup (D4 0.48 §5.2, §14.5; core 6.29 §12.7).
--
-- Adds the backup configuration, archive rows in the backup inventory, and the
-- archive pin that the purge scheduler and key destruction consult (§14.5 step 2).
-- Restore's own tables and columns (restore_record's proof and unresolved
-- entries, unresolved_copy, scope containment, the dispositioned outcome) come
-- with the restore increment.

SET LOCAL ROLE upms_owner;

-- ---------------------------------------------------------------- backup configuration (§5.2)

-- Changed only by the tenant owner by direct entry (§17); each revision is also a
-- `backup_config` entry of the recovery log (§14.1). No credential is held here:
-- a remote target's locator names an rclone remote and path, never a token.
CREATE TABLE canonical.backup_config (
  tenant_id            text NOT NULL REFERENCES upms_meta.tenant,
  revision_no          integer NOT NULL CHECK (revision_no >= 1),
  commit_position      bigint NOT NULL,
  committed_at         timestamptz NOT NULL,
  replica_enabled      boolean NOT NULL,
  targets              jsonb NOT NULL CHECK (jsonb_typeof(targets) = 'array'),
  recovery_public_key  text,
  signing_public_key   text,
  PRIMARY KEY (tenant_id, revision_no),
  -- Archive targets need both public keys: archives are encrypted to the one and
  -- verified with the other (§15).
  CHECK (jsonb_array_length(targets) = 0
         OR (recovery_public_key IS NOT NULL AND signing_public_key IS NOT NULL))
);

-- ---------------------------------------------------------------- archives in the inventory (§5.2, §14.5)

-- One row per copy of an archive on one target. `closure` is independent of
-- `state` (F-D444-02): {"closure": "closed"}, {"closure": "undecided",
-- "positions": [...]} or {"closure": "unknown"}.
ALTER TABLE canonical.backup_inventory DROP CONSTRAINT backup_inventory_kind_check;
ALTER TABLE canonical.backup_inventory ADD CONSTRAINT backup_inventory_kind_check CHECK (kind IN
  ('base', 'wal_segment', 'payload_snapshot', 'key_inventory_snapshot', 'archive'));
ALTER TABLE canonical.backup_inventory ALTER COLUMN rotation_due DROP NOT NULL;
ALTER TABLE canonical.backup_inventory
  ADD COLUMN archive_id  text,
  ADD COLUMN target      text,
  ADD COLUMN name        text,
  ADD COLUMN state       text CHECK (state IN ('staged', 'verified', 'current', 'replaced', 'removed',
                           'provider_held', 'expired_by_provider_policy', 'attested_destroyed',
                           'unreachable', 'failed')),
  ADD COLUMN closure     jsonb CHECK (closure IS NULL OR closure->>'closure' IN ('closed', 'undecided', 'unknown')),
  ADD COLUMN exit_basis  text CHECK (exit_basis IN ('verified_removal', 'replaced',
                           'expired_by_provider_policy', 'attested')),
  ADD COLUMN state_at    timestamptz,
  ADD COLUMN current_at  timestamptz,      -- when the copy was recorded verified and current
  ADD COLUMN cut_at      timestamptz,      -- when the archive's snapshot was taken (its loss boundary)
  -- Whether bytes of this copy may still be on the target, whatever its state: a failed or
  -- abandoned publication keeps it true until a deletion has been verified (F-I5B-05).
  ADD COLUMN may_exist   boolean,
  -- The names on the target this copy has claimed: a name is claimed only after it was seen
  -- absent under the tenant's archive lock, and only claimed names are ever deleted (F-I5R-01).
  ADD COLUMN claimed_names jsonb,
  -- The outcome of the publication attempt, kept apart from the copy's later lifecycle (F-I5R-04).
  ADD COLUMN attempt     text CHECK (attempt IN ('succeeded', 'failed')),
  ADD COLUMN attempt_at  timestamptz,
  ADD COLUMN failure     text,
  -- Whether this copy's bytes were written to a provider backend, resolved when the copy was
  -- staged and kept for good: a later change of what a remote name means never moves it (F-I5V-02).
  ADD COLUMN off_machine boolean;
ALTER TABLE canonical.backup_inventory ADD CONSTRAINT backup_inventory_archive_fields CHECK (
  (kind = 'archive') = (archive_id IS NOT NULL AND target IS NOT NULL AND name IS NOT NULL
                        AND state IS NOT NULL AND closure IS NOT NULL AND state_at IS NOT NULL
                        AND cut_at IS NOT NULL AND may_exist IS NOT NULL AND claimed_names IS NOT NULL
                        AND off_machine IS NOT NULL));
CREATE UNIQUE INDEX backup_inventory_one_copy
  ON canonical.backup_inventory (tenant_id, target, name) WHERE kind = 'archive';

-- Control kinds of D4 0.48 §5.2 for backup and restore records.
ALTER TABLE canonical.control DROP CONSTRAINT control_control_kind_check;
ALTER TABLE canonical.control ADD CONSTRAINT control_control_kind_check CHECK (control_kind IN
  ('correction', 'suppression', 'redaction', 'deletion_request', 'scope_config',
   'permission_revision', 'restore', 'backup_config', 'restore_review', 'attestation'));

-- ---------------------------------------------------------------- archive pin (§14.5 step 2)

-- While a build is open, purge and key destruction defer removing **any** payload
-- object or key version of the tenant (the pin is tenant-wide; `cut` is the
-- build's exact snapshot cut, recorded for diagnosis, not a removal boundary).
-- The pin is held by the build's own database session: `lock_key` names a
-- session advisory lock that the build holds for its whole life, so the pin ends
-- exactly when the build's process or connection ends (F-I5R-07). `expires_at`
-- is the build's deadline (2 h, initial default), which the build enforces on
-- itself; it never releases the pin of a build that is still running.
CREATE TABLE upms_meta.archive_pin (
  archive_id   text PRIMARY KEY,
  tenant_id    text NOT NULL REFERENCES upms_meta.tenant,
  cut          bigint NOT NULL,
  lock_key     bigint NOT NULL,
  pinned_at    timestamptz NOT NULL DEFAULT clock_timestamp(),
  expires_at   timestamptz NOT NULL
);

RESET ROLE;

GRANT SELECT, INSERT, UPDATE, DELETE ON upms_meta.archive_pin TO upms_core;
-- The archive writer's logical dump reads the outbox position sequence's state (§14.5 step 1).
GRANT SELECT ON SEQUENCE canonical.outbox_outbox_position_seq TO upms_core;
