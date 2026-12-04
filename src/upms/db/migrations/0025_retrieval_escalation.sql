-- §10.6. Recovery-log replay retains the original binding even if the restored
-- archive lacks the session. A missing or ended session cannot use a grant.
CREATE TABLE canonical.retrieval_escalation (
  approval_ref text PRIMARY KEY,
  tenant_id text NOT NULL REFERENCES upms_meta.tenant,
  commit_position bigint NOT NULL,
  committed_at timestamptz NOT NULL,
  state jsonb NOT NULL,
  phase smallint NOT NULL CHECK (phase BETWEEN 1 AND 3)
);
GRANT SELECT, INSERT, UPDATE ON canonical.retrieval_escalation TO upms_core;

ALTER TABLE canonical.task_allowance
  ALTER COLUMN content_ref_tokens DROP NOT NULL,
  ALTER COLUMN content_ref_tokens TYPE bigint,
  ADD COLUMN engine_used_ms bigint NOT NULL DEFAULT 0 CHECK (engine_used_ms >= 0);
GRANT UPDATE (content_ref_tokens, engine_used_ms) ON canonical.task_allowance TO upms_core;
