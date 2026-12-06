SET LOCAL ROLE upms_owner;

CREATE INDEX input_manifest_excluded_gin ON canonical.input_manifest
  USING gin ((input_coverage->'excluded') jsonb_path_ops)
  WHERE input_coverage ? 'excluded';

RESET ROLE;
