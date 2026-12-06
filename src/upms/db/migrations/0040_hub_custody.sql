SET LOCAL ROLE upms_owner;

-- A delivered page has no authority as a projection input.
TRUNCATE serving.hub_line;
ALTER TABLE serving.hub_line DROP COLUMN body_digest;
ALTER TABLE serving.hub_line ALTER COLUMN sealed SET STATISTICS 0;

CREATE TABLE upms_meta.hub_custody_exit (
  tenant_id text PRIMARY KEY REFERENCES upms_meta.tenant,
  commit_position bigint NOT NULL
);
GRANT SELECT, INSERT, UPDATE ON upms_meta.hub_custody_exit TO upms_core;

-- Replay the recent source window through the existing projection consumer.
-- Coverage coordinates in hub_change remain valid while these bodies rebuild.
WITH recent AS (
  SELECT tenant_id, min(commit_position) AS first_position FROM canonical.event
  WHERE channel <> 'task_checkpoint' AND observed_at >= statement_timestamp() - interval '7 days'
  GROUP BY tenant_id
)
UPDATE upms_meta.consumer_watermark w
 SET position = coalesce((
   SELECT max(o.outbox_position) FROM canonical.outbox o
    WHERE o.tenant_id=w.tenant_id AND o.commit_position < recent.first_position
      AND o.outbox_position <= w.position), 0)
 FROM recent WHERE w.tenant_id=recent.tenant_id AND w.consumer='projection';
DELETE FROM upms_meta.outbox_done d USING upms_meta.consumer_watermark w, canonical.outbox o
 WHERE d.outbox_position=o.outbox_position AND o.tenant_id=w.tenant_id
   AND d.consumer='projection' AND w.consumer='projection' AND d.outbox_position > w.position;

CREATE OR REPLACE FUNCTION upms_meta.rewrite_key_inventory() RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE own xid8;
BEGIN
  LOCK TABLE canonical.key_inventory, upms_meta.lifecycle_stage, canonical.context_frame,
             canonical.declaration, canonical.rendering, canonical.coordination,
             canonical.key_registry_entry, canonical.result_record, serving.a_label,
             serving.e1_body, serving.e2_body, serving.a_body, serving.hub_line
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
  CLUSTER serving.hub_line USING hub_line_pkey;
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
      'serving.e2_body'::regclass, 'serving.a_body'::regclass, 'serving.hub_line'::regclass));
END;
$$;

-- Earlier certificates did not rewrite the hub relation. Keep those copies in custody.
UPDATE canonical.backup_inventory SET key_rewrite_position = NULL WHERE key_rewrite_position IS NOT NULL;
DELETE FROM upms_meta.key_inventory_rewrite;

RESET ROLE;

-- Drop live legacy samples. The migration finishes with a guarded catalogue
-- rewrite so their dead tuples cannot enter a certified base.
DELETE FROM pg_catalog.pg_statistic s
 WHERE s.starelid = 'serving.hub_line'::regclass;
