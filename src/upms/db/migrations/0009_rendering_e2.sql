SET LOCAL ROLE upms_owner;

-- Rendering revisions reuse the protected payload and context-frame storage.
ALTER TABLE canonical.event DROP CONSTRAINT event_channel_check,
  ADD CHECK (channel IN ('direct_entry', 'agent_note', 'captured_turn', 'task_checkpoint', 'author_rendering'));

ALTER TABLE canonical.segment DROP CONSTRAINT segment_tier_check;
ALTER TABLE canonical.segment ADD CHECK (tier IN ('E1', 'E2', 'A'));
-- Migration 8 let PostgreSQL name its scoped segment constraint.
DO $$
DECLARE prior name;
BEGIN
  SELECT conname INTO STRICT prior FROM pg_constraint
    WHERE conrelid = 'canonical.segment'::regclass AND contype = 'c'
      AND pg_get_constraintdef(oid) LIKE '%scope_id IS NULL%';
  EXECUTE format('ALTER TABLE canonical.segment DROP CONSTRAINT %I', prior);
END
$$;
ALTER TABLE canonical.segment
  ADD COLUMN extractor_version text,
  ADD CHECK ((tier = 'E2') = (extractor_version IS NOT NULL)),
  ADD CHECK (scope_id IS NULL OR
             (tier IN ('E1', 'E2') AND first_position IS NOT NULL AND first_position > 0
              AND covered_watermark >= first_position - 1
              AND index_key_version IS NOT NULL AND index_key_version > 0));
CREATE INDEX segment_e2_published ON canonical.segment (tenant_id, scope_id, covered_watermark)
  WHERE tier = 'E2' AND state = 'published';

CREATE TABLE serving.e2_body (LIKE serving.e1_body INCLUDING ALL);
CREATE TABLE serving.e2_ready (LIKE serving.e1_ready INCLUDING ALL);
CREATE TABLE serving.e2_rebuild (LIKE serving.e1_rebuild INCLUDING ALL);
REVOKE INSERT, UPDATE, DELETE ON serving.e2_ready, serving.e2_rebuild FROM upms_worker;
REVOKE UPDATE ON serving.e2_body FROM upms_worker;
GRANT INSERT, UPDATE ON serving.e2_ready, serving.e2_rebuild TO upms_core;
GRANT DELETE, UPDATE (segment_id) ON serving.e2_body TO upms_core;

GRANT SELECT (tenant_id, revision_id, of_revision, of_span) ON canonical.rendering TO upms_worker;

-- Expose only the rendering identities the worker must omit when rebuilding.
-- The view reads canonical dependency and barrier facts with its owner's grants.
CREATE VIEW serving.rendering_retired AS
SELECT ren.tenant_id, ren.revision_id
FROM canonical.rendering ren
WHERE EXISTS (
  SELECT 1
  FROM jsonb_array_elements_text(ren.edit_link_refs || jsonb_build_array(ren.of_revision, ren.revision_id)) dep(ref)
  JOIN canonical.record r ON r.tenant_id = ren.tenant_id AND r.revision_id = dep.ref
  WHERE EXISTS (
    SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = ren.tenant_id
      AND t.logical_or_revision_id IN (r.revision_id, r.logical_id)
  ) OR EXISTS (
    SELECT 1 FROM canonical.control c WHERE c.tenant_id = ren.tenant_id
      AND c.control_kind IN ('correction', 'redaction') AND c.state = 'applied'
      AND c.target_refs ? dep.ref
  ) OR EXISTS (
    SELECT 1 FROM canonical.record replacement WHERE replacement.tenant_id = ren.tenant_id
      AND replacement.prior_revision = dep.ref
  ) OR EXISTS (
    SELECT 1 FROM canonical.ancestry_edge a WHERE a.tenant_id = ren.tenant_id
      AND a.edge_kind = 'redaction_of' AND a.parent_ref = dep.ref
  )
);
REVOKE INSERT, UPDATE, DELETE ON serving.rendering_retired FROM upms_worker;

RESET ROLE;
