SET LOCAL ROLE upms_owner;

-- Incomplete canonical provenance requires recreating the affected database.
DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM canonical.rendering AS edit
    JOIN canonical.record AS original
      ON (original.tenant_id, original.revision_id) = (edit.tenant_id, edit.of_revision)
    JOIN canonical.record AS rendered
      ON (rendered.tenant_id, rendered.revision_id) = (edit.tenant_id, edit.revision_id)
    WHERE NOT (original.source_classes <@ rendered.source_classes)
  ) THEN
    RAISE EXCEPTION 'Rebuild the database and re-add the renderings to preserve canonical source classes'
      USING ERRCODE = 'check_violation';
  END IF;
END
$$;

-- Pre-repair E2 bodies omit extractions from copies in the rendering representation.
DELETE FROM serving.e2_ready;

RESET ROLE;
