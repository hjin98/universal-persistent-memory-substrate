-- The physical backup includes whole WAL segments. Start it in a fresh segment.
GRANT EXECUTE ON FUNCTION pg_catalog.pg_switch_wal() TO upms_core;
-- The owner-only rewrite function checks for old snapshots without returning their details.
GRANT pg_read_all_stats TO upms_owner;

SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.key_inventory ADD COLUMN wrapped_removed_position bigint;
ALTER TABLE canonical.backup_inventory ADD COLUMN key_rewrite_position bigint;
UPDATE canonical.key_inventory
   SET wrapped_removed_position = destroyed_position
 WHERE key_kind = 'unit_data' AND state = 'destroyed' AND octet_length(wrapped_key) = 0;

CREATE TABLE upms_meta.key_inventory_rewrite (
  tenant_id text NOT NULL REFERENCES upms_meta.tenant (tenant_id),
  wal_segment text NOT NULL,
  commit_position bigint NOT NULL,
  PRIMARY KEY (tenant_id, commit_position)
);

GRANT SELECT, INSERT ON upms_meta.key_inventory_rewrite TO upms_core;

CREATE FUNCTION upms_meta.rewrite_key_inventory() RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
  LOCK TABLE canonical.key_inventory IN ACCESS EXCLUSIVE MODE NOWAIT;
  -- CLUSTER can copy recently dead tuples if an old visibility horizon is held.
  IF EXISTS (SELECT 1 FROM pg_stat_activity
             WHERE datname = current_database() AND pid <> pg_backend_pid() AND backend_xmin IS NOT NULL)
     OR EXISTS (SELECT 1 FROM pg_replication_slots
                WHERE xmin IS NOT NULL AND (database IS NULL OR database = current_database()))
     OR EXISTS (SELECT 1 FROM pg_prepared_xacts WHERE database = current_database()) THEN
    RETURN false;
  END IF;
  CLUSTER canonical.key_inventory USING key_inventory_pkey;
  RETURN true;
END;
$$;
REVOKE ALL ON FUNCTION upms_meta.rewrite_key_inventory() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION upms_meta.rewrite_key_inventory() TO upms_core;

RESET ROLE;
