SET LOCAL ROLE upms_owner;

-- A work index separate from the immutable target/effect document. Completed
-- units remain addressable for custody attestations, but leave the work index.
ALTER TABLE canonical.deletion ADD COLUMN custody_summary jsonb;
ALTER TABLE canonical.deletion ADD UNIQUE (tenant_id, deletion_id);
CREATE TABLE canonical.deletion_unit (
  tenant_id text NOT NULL REFERENCES upms_meta.tenant,
  deletion_id text NOT NULL,
  revision_id text NOT NULL,
  commit_position bigint NOT NULL,
  committed_at timestamptz NOT NULL,
  pending boolean NOT NULL,
  PRIMARY KEY (tenant_id, deletion_id, revision_id),
  FOREIGN KEY (tenant_id, deletion_id) REFERENCES canonical.deletion (tenant_id, deletion_id) ON DELETE CASCADE
);
CREATE INDEX deletion_unit_pending ON canonical.deletion_unit (tenant_id, deletion_id, revision_id) WHERE pending;
CREATE INDEX deletion_unit_subject ON canonical.deletion_unit (tenant_id, revision_id, deletion_id);
CREATE INDEX deletion_live_work ON canonical.deletion
  (tenant_id, (state = 'purge_failed'), barrier_at, deletion_id)
  WHERE state IN ('requested', 'serving_blocked', 'purging', 'purge_failed');
CREATE INDEX deletion_custody_work ON canonical.deletion (tenant_id, deletion_id)
  WHERE state IN ('purged_live', 'managed_complete');
CREATE INDEX deletion_due_work ON canonical.deletion (tenant_id, execute_at, deletion_id) WHERE state = 'scheduled';
CREATE INDEX key_retirement_work ON canonical.key_inventory (tenant_id, key_id, key_version)
  WHERE state IN ('retired','destroy_pending');
CREATE INDEX key_physical_exit ON canonical.key_inventory (tenant_id, wrapped_removed_position DESC)
  WHERE wrapped_removed_position IS NOT NULL;
CREATE INDEX key_physical_destroyed ON canonical.key_inventory (tenant_id, destroyed_position DESC)
  WHERE destroyed_position IS NOT NULL;
CREATE INDEX result_related_units ON canonical.result_record USING gin (related_revisions);
CREATE INDEX unit_key_custody ON canonical.key_inventory (tenant_id, subject_ref) WHERE key_kind = 'unit_data';
CREATE INDEX rendering_source ON canonical.rendering (tenant_id, of_revision);
GRANT SELECT, INSERT, UPDATE, DELETE ON canonical.deletion_unit TO upms_core;

CREATE FUNCTION upms_meta.index_deletion_units(owner_tenant text, identity text) RETURNS void
LANGUAGE sql SET search_path = pg_catalog AS $$
  INSERT INTO canonical.deletion_unit (tenant_id, deletion_id, revision_id, commit_position, committed_at, pending)
    SELECT d.tenant_id, d.deletion_id, u.ref, d.barrier_position, d.barrier_at, d.purged_position IS NULL
      FROM canonical.deletion d, jsonb_to_recordset(d.units) AS u(ref text)
     WHERE d.tenant_id = owner_tenant AND d.deletion_id = identity AND d.barrier_position IS NOT NULL
    ON CONFLICT DO NOTHING;
  UPDATE canonical.deletion d SET custody_summary = (
    SELECT jsonb_build_object(
      'created', coalesce(min(u.created), d.commit_position),
      'restore_created', CASE WHEN count(r.revision_id) = count(*) THEN min(r.commit_position) END,
      'legacy_pending', coalesce(sum(k.pending), 0),
      'legacy_exit', max(k.exit_at))
    FROM jsonb_to_recordset(d.units) AS u(ref text, created bigint)
    LEFT JOIN canonical.record r ON r.tenant_id = d.tenant_id AND r.revision_id = u.ref
    LEFT JOIN LATERAL (
      SELECT count(*) FILTER (WHERE wrapped_removed_position IS NULL AND destroyed_position IS NULL) AS pending,
             max(coalesce(wrapped_removed_position, destroyed_position)) AS exit_at
       FROM canonical.key_inventory WHERE d.purged_position IS NOT NULL AND tenant_id = d.tenant_id
         AND key_kind = 'unit_data' AND subject_ref = u.ref
    ) k ON true
  ) WHERE d.tenant_id = owner_tenant AND d.deletion_id = identity AND d.barrier_position IS NOT NULL
      AND d.custody_summary IS NULL;
$$;
REVOKE ALL ON FUNCTION upms_meta.index_deletion_units(text, text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION upms_meta.index_deletion_units(text, text) TO upms_core;
SELECT upms_meta.index_deletion_units(tenant_id, deletion_id)
  FROM canonical.deletion WHERE barrier_position IS NOT NULL;

RESET ROLE;
