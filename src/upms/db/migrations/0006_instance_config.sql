-- Schema version 6: instance configuration revisions (D4 0.51 §17).
--
-- "Every effective configuration is stored as a scope_config or instance configuration
-- revision, attributed and committed." The instance configuration is the TOML file that
-- ``upmsd`` validates at start; each revision records the file's digest, its settings (the
-- file holds no secret) and who applied it. ``upmsd`` serves only under a configuration whose
-- digest is the newest revision (reading I-70).

SET LOCAL ROLE upms_owner;

CREATE TABLE canonical.instance_config (
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  revision_no      integer NOT NULL CHECK (revision_no >= 1),
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  schema_version   integer NOT NULL CHECK (schema_version >= 1),
  digest           text NOT NULL CHECK (digest ~ '^[0-9a-f]{64}$'),
  settings         jsonb NOT NULL CHECK (jsonb_typeof(settings) = 'object'),
  applied_by       text NOT NULL REFERENCES canonical.principal,
  transmitter      text NOT NULL REFERENCES canonical.principal,
  PRIMARY KEY (tenant_id, revision_no),
  FOREIGN KEY (applied_by, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id),
  FOREIGN KEY (transmitter, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id)
);

RESET ROLE;

-- Revisions are append-only.
REVOKE UPDATE, DELETE ON canonical.instance_config FROM upms_core;
