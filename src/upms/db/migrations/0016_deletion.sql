SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.deletion
  ADD COLUMN scope_id text,
  ADD COLUMN principal text,
  ADD COLUMN actor_session text,
  ADD COLUMN selection jsonb,
  ADD COLUMN effect_digest text,
  ADD COLUMN units jsonb NOT NULL DEFAULT '[]',
  ADD COLUMN barrier_position bigint,
  ADD COLUMN barrier_at timestamptz,
  ADD COLUMN barrier_ack_at timestamptz,
  ADD COLUMN purged_position bigint,
  ADD COLUMN barrier_cutoff jsonb,
  ADD COLUMN log_position bigint,
  ADD COLUMN reason_class text,
  ADD COLUMN missed_target boolean NOT NULL DEFAULT false,
  ADD COLUMN rewrite_segments jsonb NOT NULL DEFAULT '[]',
  ADD COLUMN attestations jsonb NOT NULL DEFAULT '[]',
  ADD COLUMN fresh_result_ref text;

CREATE INDEX deletion_work ON canonical.deletion (tenant_id, state, execute_at, commit_position);

-- Keep only a keyed identity of a deleted delivery. Never retain an equality
-- digest of its bytes, or its plaintext source namespace, message or revision.
ALTER TABLE canonical.tombstone ADD COLUMN ingestion_identity bytea;
CREATE INDEX tombstone_ingestion ON canonical.tombstone (tenant_id, ingestion_identity)
  WHERE ingestion_identity IS NOT NULL;

ALTER TABLE canonical.result_record
  ADD COLUMN deletion_binding jsonb,
  ADD COLUMN deletion_receipt jsonb,
  ADD COLUMN related_revisions jsonb NOT NULL DEFAULT '[]';
ALTER TABLE canonical.key_inventory
  ADD COLUMN destroyed_position bigint,
  ADD COLUMN unused_position bigint;

-- A deleted registry identity remains as a foreign-key anchor for authored
-- coordination records. Its matching digest and protected fields are removed.
ALTER TABLE canonical.key_registry_entry
  ALTER COLUMN identifier_hmac DROP NOT NULL,
  ALTER COLUMN sealed DROP NOT NULL,
  ADD COLUMN index_key_version integer NOT NULL DEFAULT 1;
DROP INDEX canonical.key_registry_unique;
CREATE UNIQUE INDEX key_registry_unique
  ON canonical.key_registry_entry (tenant_id, scope, system, identifier_hmac)
  NULLS NOT DISTINCT WHERE identifier_hmac IS NOT NULL;

GRANT INSERT ON serving.e1_body, serving.e2_body TO upms_core;

RESET ROLE;
