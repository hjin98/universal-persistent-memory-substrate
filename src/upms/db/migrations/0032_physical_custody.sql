SET LOCAL ROLE upms_owner;

-- The sampled columns would otherwise copy protected bytes to pg_statistic,
-- outside the heap and TOAST relations that the pre-base rewrite cleans.
ALTER TABLE canonical.key_inventory ALTER COLUMN wrapped_key SET STATISTICS 0;
ALTER TABLE upms_meta.lifecycle_stage
  ALTER COLUMN wrapped_key SET STATISTICS 0, ALTER COLUMN sealed SET STATISTICS 0;
ALTER TABLE canonical.context_frame ALTER COLUMN sealed SET STATISTICS 0;
ALTER TABLE canonical.declaration ALTER COLUMN sealed SET STATISTICS 0;
ALTER TABLE canonical.rendering ALTER COLUMN sealed SET STATISTICS 0;
ALTER TABLE canonical.coordination ALTER COLUMN sealed SET STATISTICS 0;
ALTER TABLE canonical.key_registry_entry
  ALTER COLUMN sealed SET STATISTICS 0, ALTER COLUMN identifier_hmac SET STATISTICS 0;
ALTER TABLE canonical.result_record ALTER COLUMN sealed SET STATISTICS 0;
ALTER TABLE serving.a_label ALTER COLUMN sealed SET STATISTICS 0;
ALTER TABLE serving.e1_body
  ALTER COLUMN postings SET STATISTICS 0, ALTER COLUMN summary SET STATISTICS 0, ALTER COLUMN statistics SET STATISTICS 0;
ALTER TABLE serving.e2_body
  ALTER COLUMN postings SET STATISTICS 0, ALTER COLUMN summary SET STATISTICS 0, ALTER COLUMN statistics SET STATISTICS 0;
ALTER TABLE serving.a_body
  ALTER COLUMN postings SET STATISTICS 0, ALTER COLUMN summary SET STATISTICS 0, ALTER COLUMN statistics SET STATISTICS 0;

CREATE OR REPLACE FUNCTION upms_meta.rewrite_key_inventory() RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
  LOCK TABLE canonical.key_inventory, upms_meta.lifecycle_stage, canonical.context_frame,
             canonical.declaration, canonical.rendering, canonical.coordination,
             canonical.key_registry_entry, canonical.result_record, serving.a_label,
             serving.e1_body, serving.e2_body, serving.a_body
    IN ACCESS EXCLUSIVE MODE NOWAIT;
  -- CLUSTER keeps what an older transaction could still see, so nothing may hold the
  -- horizon behind this transaction: no snapshot or transaction of this database (one
  -- can hold it by xid even when idle between READ COMMITTED statements), no standby's
  -- feedback, which holds every database's, no slot and no prepared transaction.
  PERFORM pg_current_xact_id();
  PERFORM pg_stat_clear_snapshot();
  IF current_setting('transaction_isolation') <> 'read committed'
     OR EXISTS (SELECT 1 FROM pg_stat_activity
                WHERE datname = current_database() AND pid <> pg_backend_pid()
                  AND (backend_xmin IS NOT NULL OR backend_xid IS NOT NULL))
     OR EXISTS (SELECT 1 FROM pg_stat_activity
                WHERE datname IS NULL AND age(backend_xmin) > age(pg_current_xact_id()::xid))
     OR EXISTS (SELECT 1 FROM pg_replication_slots WHERE age(xmin) > age(pg_current_xact_id()::xid))
     OR EXISTS (SELECT 1 FROM pg_prepared_xacts WHERE database = current_database()) THEN
    RETURN false;
  END IF;
  -- This backend's own snapshot counts the writers of every database. It must begin
  -- at its own transaction, and no later transaction may have removed anything since.
  IF (SELECT backend_xmin IS DISTINCT FROM backend_xid FROM pg_stat_activity
      WHERE pid = pg_backend_pid())
     OR pg_snapshot_xmax(pg_current_snapshot()) > pg_current_xact_id() THEN
    RETURN false;
  END IF;
  CLUSTER canonical.key_inventory USING key_inventory_pkey;
  CLUSTER upms_meta.lifecycle_stage USING lifecycle_stage_pkey;
  CLUSTER canonical.context_frame USING context_frame_pkey;
  CLUSTER canonical.declaration USING declaration_pkey;
  CLUSTER canonical.rendering USING rendering_pkey;
  CLUSTER canonical.coordination USING coordination_pkey;
  CLUSTER canonical.key_registry_entry USING key_registry_entry_pkey;
  CLUSTER canonical.result_record USING result_record_pkey;
  CLUSTER serving.a_label USING a_label_pkey;
  CLUSTER serving.e1_body USING e1_body_pkey;
  CLUSTER serving.e2_body USING e2_body_pkey;
  CLUSTER serving.a_body USING a_body_pkey;
  RETURN true;
END;
$$;

-- Older proofs covered the key inventory alone. Keep their copies listed.
UPDATE canonical.backup_inventory SET key_rewrite_position = NULL WHERE key_rewrite_position IS NOT NULL;
DELETE FROM upms_meta.key_inventory_rewrite;

RESET ROLE;

-- The bootstrap superuser owns the system catalogue. The migration's last
-- step rewrites it so even a dead sample cannot travel in a future base.
DELETE FROM pg_catalog.pg_statistic s USING pg_catalog.pg_attribute a,
       pg_catalog.pg_class c, pg_catalog.pg_namespace n
 WHERE s.starelid = a.attrelid AND s.staattnum = a.attnum
   AND c.oid = a.attrelid AND n.oid = c.relnamespace
   AND n.nspname IN ('canonical', 'upms_meta', 'serving') AND a.attstattarget = 0;
