-- Older releases retain unknown byte coverage; new releases record exact ranges.
SET LOCAL ROLE upms_owner;
ALTER TABLE canonical.release ADD COLUMN released_spans jsonb;
REVOKE UPDATE, DELETE ON canonical.release FROM upms_core;
RESET ROLE;
