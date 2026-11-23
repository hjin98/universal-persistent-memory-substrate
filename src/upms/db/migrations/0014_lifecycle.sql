SET LOCAL ROLE upms_owner;

-- The local, protected preparation of a log-first replacement. The recovery
-- log retains only identities and offsets. The canonical commit consumes this row.
CREATE TABLE upms_meta.lifecycle_stage (
  revision_id text PRIMARY KEY,
  tenant_id text NOT NULL REFERENCES upms_meta.tenant,
  commit_position bigint NOT NULL,
  committed_at timestamptz NOT NULL,
  key_id text NOT NULL,
  scope_key_ref text NOT NULL,
  wrapped_key bytea NOT NULL,
  sealed bytea NOT NULL
);
GRANT SELECT, INSERT, DELETE ON upms_meta.lifecycle_stage TO upms_core;

ALTER TABLE canonical.event ADD COLUMN redaction_offsets jsonb;
ALTER TABLE canonical.release_right ADD COLUMN proactive boolean NOT NULL DEFAULT false;

ALTER TABLE canonical.control ADD COLUMN replacement_ref text,
  ADD COLUMN actor_session text;  -- keep attribution if the session is missing since restore
CREATE VIEW canonical.inactive_revision AS
  SELECT tenant_id, jsonb_array_elements_text(target_refs) AS revision_id
    FROM canonical.control WHERE control_kind IN ('correction', 'redaction') AND state = 'applied'
  UNION ALL SELECT tenant_id, prior_revision FROM canonical.record WHERE prior_revision IS NOT NULL
  UNION ALL SELECT tenant_id, parent_ref FROM canonical.ancestry_edge WHERE edge_kind = 'redaction_of';
GRANT SELECT ON canonical.inactive_revision TO upms_core, upms_worker;

REVOKE UPDATE, DELETE ON canonical.control FROM upms_core;

CREATE INDEX control_targets ON canonical.control USING gin (target_refs);
CREATE INDEX lifecycle_redaction_parent ON canonical.ancestry_edge (tenant_id, parent_ref)
  WHERE edge_kind = 'redaction_of';
CREATE INDEX record_prior ON canonical.record (tenant_id, prior_revision) WHERE prior_revision IS NOT NULL;

RESET ROLE;
