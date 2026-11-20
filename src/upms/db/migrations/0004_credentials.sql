-- Schema version 4: credential replacement on restore (D4 0.51 §14.7, §5.2; D-173).
--
-- The restore record names the credential replacement: its time and every principal
-- identity replaced, never a secret or a hash. The restore state carries the same value
-- from the load, where the replacement happens, to the restore record.
--
-- Every change accepts the rows of schema version 3 as they are: restore loads an
-- older archive's data into this schema (reading I-41).

SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.restore_record
  ADD COLUMN credentials_replaced jsonb
    CHECK (credentials_replaced IS NULL OR (jsonb_typeof(credentials_replaced) = 'object'
           AND credentials_replaced ? 'at' AND jsonb_typeof(credentials_replaced -> 'principals') = 'array'));

ALTER TABLE upms_meta.restore_state
  ADD COLUMN credentials_replaced jsonb;

RESET ROLE;
