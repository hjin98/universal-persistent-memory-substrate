SET LOCAL ROLE upms_owner;

-- A new canonical transaction records its cut and time atomically. The time
-- of a pre-migration cut may be unknown until the first new transaction.
ALTER TABLE upms_meta.tenant ADD COLUMN last_committed_at timestamptz;

RESET ROLE;
