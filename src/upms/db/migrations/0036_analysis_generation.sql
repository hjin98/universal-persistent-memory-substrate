SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.span
  ADD COLUMN analysis_generation integer NOT NULL DEFAULT 0 CHECK (analysis_generation >= 0),
  ADD COLUMN language_detection jsonb,
  ADD COLUMN language_deferred text,
  ADD COLUMN language_retry_at timestamptz,
  ADD COLUMN language_corrected boolean NOT NULL DEFAULT false;

CREATE INDEX deferred_language_spans ON canonical.span (tenant_id, language_deferred, revision_id, span_no)
  WHERE language_deferred IS NOT NULL;
GRANT SELECT (analysis_generation) ON canonical.span TO upms_worker;

ALTER TABLE canonical.control ADD COLUMN language_tag jsonb;
ALTER TABLE canonical.segment ADD COLUMN analysis_generations jsonb,
  ADD COLUMN windowed_renderings boolean NOT NULL DEFAULT false;

-- A predecessor could record a long rendering as covered without writing all
-- its windows. Revisit that prefix while retaining its independent originals.
UPDATE canonical.segment p SET scan=NULL, continuation=CASE WHEN EXISTS (
    SELECT 1 FROM canonical.rendering r WHERE r.tenant_id=p.tenant_id AND r.revision_id=p.continuation->>0
  ) THEN NULL ELSE p.continuation END
  WHERE p.tier='A' AND p.embedding_version LIKE 'e5-2-%';
ALTER TABLE canonical.scope_config ADD COLUMN reviewed_language_binding jsonb;

-- Only the current containment interval can be recovered on an upgrade
-- without inferring approval of a historical identifier binding.
CREATE FUNCTION upms_meta.backfill_deferred_language(target_tenant text) RETURNS void
LANGUAGE sql AS $$
UPDATE canonical.span x SET language_deferred=s.containment
  FROM canonical.record r JOIN canonical.scope s ON (s.tenant_id,s.scope_id)=(r.tenant_id,r.home_scope)
  JOIN canonical.restore_record rr ON (rr.tenant_id,rr.restore_id)=(s.tenant_id,s.containment)
  WHERE (x.tenant_id,x.revision_id)=(r.tenant_id,r.revision_id) AND x.commit_position > rr.commit_position
    AND r.prior_revision IS NULL AND r.kind IN ('event','rendering')
    AND x.language='und' AND x.language_confidence IS NULL
    AND x.language_deferred IS NULL AND (target_tenant IS NULL OR x.tenant_id=target_tenant);
$$;
REVOKE ALL ON FUNCTION upms_meta.backfill_deferred_language(text) FROM PUBLIC;
SELECT upms_meta.backfill_deferred_language(NULL);

CREATE OR REPLACE VIEW canonical.inactive_revision AS
  SELECT tenant_id, jsonb_array_elements_text(target_refs) AS revision_id
    FROM canonical.control WHERE control_kind IN ('correction', 'redaction')
      AND state = 'applied' AND reason_class IS DISTINCT FROM 'language_tag'
  UNION ALL SELECT tenant_id, prior_revision FROM canonical.record WHERE prior_revision IS NOT NULL
  UNION ALL SELECT tenant_id, parent_ref FROM canonical.ancestry_edge WHERE edge_kind = 'redaction_of';

-- A tag-only correction leaves the rendering and its original citation live.
CREATE OR REPLACE VIEW serving.rendering_retired AS
SELECT ren.tenant_id, ren.revision_id
FROM canonical.rendering ren
WHERE EXISTS (
  SELECT 1
  FROM jsonb_array_elements_text(ren.edit_link_refs || jsonb_build_array(ren.of_revision, ren.revision_id)) dep(ref)
  JOIN canonical.record r ON r.tenant_id = ren.tenant_id AND r.revision_id = dep.ref
  WHERE (dep.ref IN (ren.of_revision, ren.revision_id) AND EXISTS (
    SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = ren.tenant_id
      AND t.logical_or_revision_id IN (r.revision_id, r.logical_id)
  )) OR EXISTS (
    SELECT 1 FROM canonical.control c WHERE c.tenant_id = ren.tenant_id
      AND c.control_kind IN ('correction', 'redaction') AND c.state = 'applied'
      AND c.reason_class IS DISTINCT FROM 'language_tag'
      AND c.target_refs ? dep.ref
  ) OR EXISTS (
    SELECT 1 FROM canonical.record replacement WHERE replacement.tenant_id = ren.tenant_id
      AND replacement.prior_revision = dep.ref
  ) OR EXISTS (
    SELECT 1 FROM canonical.ancestry_edge a WHERE a.tenant_id = ren.tenant_id
      AND a.edge_kind = 'redaction_of' AND a.parent_ref = dep.ref
  )
);

RESET ROLE;
