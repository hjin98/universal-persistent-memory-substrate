SET LOCAL ROLE upms_owner;

-- A preview result can bind only one confirmed deletion. Leave the binding on
-- the deletion even after the protected preview is purged.
ALTER TABLE canonical.deletion ADD COLUMN preview_ref text;
CREATE UNIQUE INDEX deletion_preview_unique ON canonical.deletion (tenant_id, preview_ref)
  WHERE preview_ref IS NOT NULL;

-- Authored checkpoint citations are identity edges, distinct from causal ancestry.
CREATE TABLE canonical.checkpoint_reference (
  tenant_id text NOT NULL REFERENCES upms_meta.tenant,
  commit_position bigint NOT NULL,
  committed_at timestamptz NOT NULL,
  child_revision text NOT NULL,
  parent_ref text NOT NULL,
  PRIMARY KEY (tenant_id, child_revision, parent_ref),
  FOREIGN KEY (child_revision, tenant_id) REFERENCES canonical.record (revision_id, tenant_id),
  FOREIGN KEY (parent_ref, tenant_id) REFERENCES canonical.record (revision_id, tenant_id),
  CHECK (child_revision <> parent_ref)
);
CREATE INDEX checkpoint_reference_parent ON canonical.checkpoint_reference (tenant_id, parent_ref);
REVOKE UPDATE, DELETE ON canonical.checkpoint_reference FROM upms_core;

-- A deleted insertion link remains an authored citation. The source span and
-- the rendering itself still retire their representations when tombstoned.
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
