-- Schema version 7: release accounting and revocation (D4 0.51 §10.10, §13.1, §13.2).
--
-- A release record states the size of what its send owner hands over: `c_ref`, the content,
-- and `e_ref`, the control envelope, in the reference tokens named by `size_unit` (§22). A
-- response without memory content commits a size-only entry (`entry_kind = 'size_only'`):
-- no released item and `c_ref = 0`. Releases committed before this version carry no sizes.
-- `task_key` names the task allowance the content was drawn from; `task_allowance` holds each
-- session task's returned-content allowance, locked while a release draws it down (§10.10).
-- A release fenced after its record committed gets a `release_revocation` control.

SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.release
  ADD COLUMN entry_kind text NOT NULL DEFAULT 'content' CHECK (entry_kind IN ('content', 'size_only')),
  ADD COLUMN c_ref      integer CHECK (c_ref >= 0),
  ADD COLUMN e_ref      integer CHECK (e_ref >= 0),
  ADD COLUMN size_unit  text,
  ADD COLUMN task_key   text,
  ADD CONSTRAINT release_sizes_together
    CHECK ((c_ref IS NULL) = (e_ref IS NULL) AND (c_ref IS NULL) = (size_unit IS NULL)),
  ADD CONSTRAINT release_size_only_carries_nothing
    CHECK (entry_kind = 'content' OR (c_ref = 0 AND released_revisions = '[]'::jsonb
                                      AND released_hub_lines = '[]'::jsonb)),
  ADD CONSTRAINT release_task_needs_session
    CHECK (task_key IS NULL OR session_id IS NOT NULL);

CREATE TABLE canonical.task_allowance (
  tenant_id           text NOT NULL REFERENCES upms_meta.tenant,
  session_id          text NOT NULL REFERENCES canonical.session,
  task_key            text NOT NULL,
  commit_position     bigint NOT NULL,
  committed_at        timestamptz NOT NULL,
  content_ref_tokens  integer NOT NULL CHECK (content_ref_tokens >= 0),
  PRIMARY KEY (tenant_id, session_id, task_key),
  FOREIGN KEY (session_id, tenant_id) REFERENCES canonical.session (session_id, tenant_id)
);

ALTER TABLE canonical.control DROP CONSTRAINT control_control_kind_check;
ALTER TABLE canonical.control ADD CONSTRAINT control_control_kind_check CHECK (control_kind IN
  ('correction', 'suppression', 'redaction', 'deletion_request', 'scope_config',
   'permission_revision', 'restore', 'backup_config', 'restore_review', 'attestation',
   'release_revocation'));

RESET ROLE;

-- Allowances are drawn down by summing committed releases, never by rewriting the row.
REVOKE UPDATE, DELETE ON canonical.task_allowance FROM upms_core;
