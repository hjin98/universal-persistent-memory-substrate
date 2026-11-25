SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.processing ADD COLUMN output_coverage jsonb NOT NULL DEFAULT '{}';
CREATE TABLE serving.a_unprocessed (
  tenant_id text NOT NULL,
  scope_id text NOT NULL,
  embedding_version text NOT NULL,
  revision_id text NOT NULL,
  reason text NOT NULL,
  PRIMARY KEY (tenant_id, scope_id, embedding_version, revision_id)
);
CREATE TABLE serving.a_label (
  tenant_id text NOT NULL,
  revision_id text NOT NULL,
  binding text NOT NULL,
  sealed bytea NOT NULL,
  PRIMARY KEY (tenant_id, revision_id, binding)
);
CREATE TABLE serving.a_cleanup (
  tenant_id text NOT NULL,
  scope_id text NOT NULL,
  PRIMARY KEY (tenant_id, scope_id)
);
REVOKE ALL ON serving.a_unprocessed, serving.a_label, serving.a_cleanup FROM upms_worker;
GRANT INSERT, UPDATE, DELETE ON serving.a_unprocessed, serving.a_label, serving.a_cleanup TO upms_core;

RESET ROLE;
