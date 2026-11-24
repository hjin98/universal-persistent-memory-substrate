SET LOCAL ROLE upms_owner;

CREATE TABLE upms_meta.replica_resync (
  tenant_id text PRIMARY KEY REFERENCES upms_meta.tenant,
  disable_position bigint NOT NULL,
  verified_position bigint NOT NULL CHECK (verified_position > disable_position)
);
GRANT SELECT, INSERT, UPDATE ON upms_meta.replica_resync TO upms_core;

-- Prior builds recorded the recovery cut as the entire base's custody range.
UPDATE canonical.backup_inventory
SET covered_positions = int8range(0, upper(covered_positions), '[)')
WHERE kind = 'base' AND target = 'secondary' AND NOT upper_inf(covered_positions);

ALTER TABLE canonical.backup_inventory DROP CONSTRAINT backup_inventory_kind_check;
ALTER TABLE canonical.backup_inventory ADD CONSTRAINT backup_inventory_kind_check CHECK (kind IN
  ('base', 'wal_segment', 'payload_snapshot', 'key_inventory_snapshot', 'archive', 'physical_residual'));

RESET ROLE;
