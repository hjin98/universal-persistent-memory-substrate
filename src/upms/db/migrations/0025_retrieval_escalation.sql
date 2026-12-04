SET LOCAL ROLE upms_owner;

-- §10.6. Canonical-only capabilities end at every restore.
CREATE TABLE canonical.retrieval_escalation (
  approval_ref text PRIMARY KEY,
  tenant_id text NOT NULL REFERENCES upms_meta.tenant,
  commit_position bigint NOT NULL,
  committed_at timestamptz NOT NULL,
  state jsonb NOT NULL,
  binding bytea NOT NULL,
  phase smallint NOT NULL CHECK (phase BETWEEN 1 AND 4)
);
CREATE UNIQUE INDEX retrieval_escalation_open ON canonical.retrieval_escalation (tenant_id, binding)
  WHERE phase IN (1, 2);
GRANT SELECT, INSERT, UPDATE ON canonical.retrieval_escalation TO upms_core;

ALTER TABLE canonical.task_allowance
  ALTER COLUMN content_ref_tokens DROP NOT NULL,
  ALTER COLUMN content_ref_tokens TYPE bigint,
  ADD COLUMN engine_used_ms bigint NOT NULL DEFAULT 0 CHECK (engine_used_ms >= 0);
GRANT UPDATE (content_ref_tokens, engine_used_ms) ON canonical.task_allowance TO upms_core;

ALTER TABLE canonical.declaration ADD COLUMN mention_key bytea;
GRANT UPDATE (mention_key) ON canonical.declaration TO upms_core;
CREATE INDEX declaration_mention_key ON canonical.declaration (tenant_id, mention_key)
  WHERE declaration_kind = 'referent' AND mention_key IS NOT NULL;
CREATE INDEX declaration_mention_backfill ON canonical.declaration (tenant_id, revision_id, declaration_no)
  WHERE declaration_kind = 'referent' AND mention_key IS NULL;
CREATE INDEX capture_missing_declarations ON canonical.event (tenant_id, session_id, commit_position)
  WHERE declarations_state = 'missing';
CREATE INDEX capture_unknown_preceding_turns ON canonical.context_frame (tenant_id, revision_id)
  WHERE preceding_turn_refs = '"unknown"'::jsonb;

RESET ROLE;
