SET LOCAL ROLE upms_owner;

-- NULL preserves the positional declaration of predecessor segments.
ALTER TABLE canonical.segment ADD COLUMN span_ranges jsonb, ADD COLUMN rebuild_cut bigint;

CREATE TABLE serving.index_retry (
  tenant_id text NOT NULL REFERENCES upms_meta.tenant,
  scope_id text NOT NULL,
  tier text NOT NULL CHECK (tier IN ('E1', 'E2', 'A')),
  program text NOT NULL,
  revision_id text NOT NULL,
  span_no integer NOT NULL,
  attempts integer NOT NULL CHECK (attempts > 0),
  PRIMARY KEY (tenant_id, scope_id, tier, program, revision_id, span_no)
);
GRANT SELECT, INSERT, UPDATE, DELETE ON serving.index_retry TO upms_core;
REVOKE ALL ON serving.index_retry FROM upms_worker;

RESET ROLE;
