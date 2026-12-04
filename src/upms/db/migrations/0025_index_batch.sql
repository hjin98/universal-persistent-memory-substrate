SET LOCAL ROLE upms_owner;

-- A replacement's completed batches have encrypted bodies but no published
-- catalog entries until the entire pinned range can be switched at once.
CREATE TABLE serving.index_batch (
  tenant_id text NOT NULL REFERENCES upms_meta.tenant,
  scope_id text NOT NULL,
  tier text NOT NULL CHECK (tier IN ('E1', 'E2', 'A')),
  program text NOT NULL,
  progress jsonb NOT NULL,
  PRIMARY KEY (tenant_id, scope_id, tier, program)
);
GRANT SELECT, INSERT, UPDATE, DELETE ON serving.index_batch TO upms_core;
REVOKE ALL ON serving.index_batch FROM upms_worker;

RESET ROLE;
