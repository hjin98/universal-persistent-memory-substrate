-- 0046: which replacement ended the refusals after a restore (D4 section 18). Null until one is proved.
SET LOCAL ROLE upms_owner;

ALTER TABLE upms_meta.restore_state ADD COLUMN proved_secondary text;

RESET ROLE;
