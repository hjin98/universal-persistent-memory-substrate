SET LOCAL ROLE upms_owner;

CREATE TABLE canonical.session_grant (
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  session_id       text NOT NULL,
  scope_id         text NOT NULL,
  revision_no      integer NOT NULL CHECK (revision_no > 0),
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  grant_rights     jsonb NOT NULL CHECK (
    jsonb_typeof(grant_rights) = 'object' AND
    (grant_rights -> 'manage') IS NOT DISTINCT FROM 'false'::jsonb),
  PRIMARY KEY (tenant_id, session_id, scope_id, revision_no),
  FOREIGN KEY (session_id, tenant_id) REFERENCES canonical.session (session_id, tenant_id),
  FOREIGN KEY (scope_id, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id)
);
GRANT SELECT, INSERT ON canonical.session_grant TO upms_core;
REVOKE UPDATE, DELETE ON canonical.session_grant FROM upms_core;

ALTER TABLE canonical.event
  ADD COLUMN checkpoint_task_key bytea CHECK (
    checkpoint_task_key IS NULL OR (channel = 'task_checkpoint' AND length(checkpoint_task_key) = 32));
CREATE INDEX checkpoint_task_position ON canonical.event (tenant_id, checkpoint_task_key, commit_position DESC)
  WHERE channel = 'task_checkpoint';

RESET ROLE;
