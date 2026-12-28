SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.backup_inventory
  ADD COLUMN cut_history text,
  ADD COLUMN may_have_written boolean NOT NULL DEFAULT true;
ALTER TABLE upms_meta.archive_staging ADD COLUMN cut_history text;
ALTER TABLE canonical.key_inventory ADD COLUMN destruction_checked_position bigint;
ALTER TABLE canonical.restore_record ADD COLUMN replacements_not_recovered jsonb NOT NULL DEFAULT '[]';
CREATE INDEX archive_write_cuts ON canonical.backup_inventory (tenant_id, lower(covered_positions), commit_position)
  WHERE kind = 'archive' AND may_have_written;

-- What every read, save and answer looks up: the work done on one revision, the releases to one session,
-- and the renderings whose edits link to a record.
CREATE INDEX input_manifest_revisions ON canonical.input_manifest
  USING gin (input_revisions jsonb_path_ops) WITH (fastupdate = off);
CREATE INDEX processing_manifest ON canonical.processing (input_manifest_ref);
CREATE INDEX release_session ON canonical.release (tenant_id, session_id, commit_position);
CREATE INDEX rendering_links ON canonical.rendering USING gin (edit_link_refs) WITH (fastupdate = off);

CREATE FUNCTION upms_meta.archive_history(owner_tenant text) RETURNS TABLE(history text, restored bigint)
LANGUAGE sql STABLE SET search_path = pg_catalog AS $$
  SELECT r.restore_id, r.commit_position FROM (VALUES (1)) root
  LEFT JOIN LATERAL (SELECT restore_id, commit_position FROM canonical.restore_record
    WHERE tenant_id = owner_tenant ORDER BY commit_position DESC LIMIT 1) r ON true
$$;

-- An unmarked legacy cut may be from the current history. For a unit born
-- after the restore, only that possibility can still hold it.
CREATE FUNCTION upms_meta.archive_covers(cuts int8multirange, history text, units int8multirange,
                                        current_history text, restored bigint)
RETURNS boolean LANGUAGE sql IMMUTABLE SET search_path = pg_catalog AS $$
  SELECT NOT isempty(units) AND (lower_inf(cuts) OR CASE
    WHEN history IS NOT DISTINCT FROM current_history THEN cuts && units
    WHEN lower(units) > restored THEN history IS NULL AND cuts && units
    ELSE true END)
$$;

-- Live cleanup sets unused_position. A legacy wrap may leave later.
CREATE FUNCTION upms_meta.archive_unit_window(owner_tenant text, subject text) RETURNS int8range
LANGUAGE sql STABLE SET search_path = pg_catalog AS $$
  SELECT int8range(
    coalesce((SELECT commit_position FROM canonical.record WHERE tenant_id = owner_tenant AND revision_id = subject),
             (SELECT commit_position FROM canonical.result_record WHERE tenant_id = owner_tenant AND result_id = subject)),
    CASE WHEN count(*) = 0 THEN (SELECT min(d.purged_position) FROM canonical.deletion_unit u
      JOIN canonical.deletion d USING (tenant_id, deletion_id) WHERE u.tenant_id = owner_tenant AND u.revision_id = subject)
    WHEN bool_and(unused_position IS NOT NULL AND wrapped_removed_position IS NOT NULL)
      THEN max(greatest(unused_position, wrapped_removed_position)) END)
  FROM canonical.key_inventory WHERE tenant_id = owner_tenant AND key_kind = 'unit_data' AND subject_ref = subject
$$;

RESET ROLE;
