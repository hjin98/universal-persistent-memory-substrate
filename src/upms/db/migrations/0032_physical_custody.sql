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
DECLARE own xid8;
BEGIN
  LOCK TABLE canonical.key_inventory, upms_meta.lifecycle_stage, canonical.context_frame,
             canonical.declaration, canonical.rendering, canonical.coordination,
             canonical.key_registry_entry, canonical.result_record, serving.a_label,
             serving.e1_body, serving.e2_body, serving.a_body
    IN ACCESS EXCLUSIVE MODE NOWAIT;
  own := pg_current_xact_id();
  -- CLUSTER keeps a removed row that an older transaction could still see. The locks
  -- allow no removal from here on; one by a transaction later than this one is kept.
  IF current_setting('transaction_isolation') <> 'read committed'
     OR pg_snapshot_xmax(pg_current_snapshot()) > own THEN
    RETURN false;
  END IF;
  -- Refuse before the work while something evidently holds the horizon. The proof is
  -- the check after it.
  IF EXISTS (SELECT 1 FROM pg_stat_activity
             WHERE (datname = current_database() OR datname IS NULL) AND pid <> pg_backend_pid()
               AND (age(backend_xmin) > age(own::xid) OR backend_xid IS NOT NULL)) THEN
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
  -- CLUSTER never sets relfrozenxid above the cutoff it dropped removed rows by, unless
  -- an earlier one was already higher. At this transaction, nothing remains of what other
  -- transactions removed and committed before the locks. The caller must have removed
  -- nothing itself: CLUSTER keeps what its own transaction removed.
  RETURN NOT EXISTS (
    SELECT 1 FROM pg_class WHERE relfrozenxid <> own::xid AND oid IN (
      'canonical.key_inventory'::regclass, 'upms_meta.lifecycle_stage'::regclass,
      'canonical.context_frame'::regclass, 'canonical.declaration'::regclass,
      'canonical.rendering'::regclass, 'canonical.coordination'::regclass,
      'canonical.key_registry_entry'::regclass, 'canonical.result_record'::regclass,
      'serving.a_label'::regclass, 'serving.e1_body'::regclass,
      'serving.e2_body'::regclass, 'serving.a_body'::regclass));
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
