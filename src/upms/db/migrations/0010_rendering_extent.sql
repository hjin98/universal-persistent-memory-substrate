SET LOCAL ROLE upms_owner;

-- A pre-repair body omits extractions from copies in the rendering representation.
-- Keep the catalog for provenance and require a rebuild before serving E2 again.
DELETE FROM serving.e2_ready;

-- The copied revision was an input to every existing authored rendering.
UPDATE canonical.record AS rendered
SET source_classes = ARRAY(
  SELECT DISTINCT cls
  FROM unnest(rendered.source_classes || original.source_classes) AS classes(cls)
  ORDER BY cls
)
FROM canonical.rendering AS edit
JOIN canonical.record AS original
  ON (original.tenant_id, original.revision_id) = (edit.tenant_id, edit.of_revision)
WHERE (rendered.tenant_id, rendered.revision_id) = (edit.tenant_id, edit.revision_id)
  AND NOT original.source_classes <@ rendered.source_classes;

RESET ROLE;
