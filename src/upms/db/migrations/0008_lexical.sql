SET LOCAL ROLE upms_owner;

-- The canonical descriptor is the publication authority; the encrypted body is
-- staged by the worker and is outside fidelity-plane archives.
ALTER TABLE canonical.segment
  ADD COLUMN scope_id text,
  ADD COLUMN first_position bigint,
  ADD COLUMN index_key_version integer,
  ADD CHECK (scope_id IS NULL OR
             (tier = 'E1' AND first_position IS NOT NULL AND first_position > 0
              AND covered_watermark >= first_position - 1
              AND index_key_version IS NOT NULL AND index_key_version > 0));
CREATE INDEX segment_e1_published ON canonical.segment (tenant_id, scope_id, covered_watermark)
  WHERE tier = 'E1' AND state = 'published';

CREATE TABLE serving.e1_body (
  segment_id text PRIMARY KEY,
  tenant_id text NOT NULL,
  scope_id text NOT NULL,
  postings bytea NOT NULL,
  summary bytea,
  statistics bytea
);

-- A restore has no serving rows, even when the archive retained old descriptors.
CREATE TABLE serving.e1_ready (
  tenant_id text NOT NULL,
  scope_id text NOT NULL,
  key_version integer NOT NULL,
  key_check bytea NOT NULL,
  PRIMARY KEY (tenant_id, scope_id)
);

CREATE TABLE serving.e1_rebuild (
  request_id text PRIMARY KEY,
  tenant_id text NOT NULL,
  scope_id text NOT NULL,
  requested_at timestamptz NOT NULL DEFAULT clock_timestamp(),
  completed_at timestamptz
);

-- Keep the installed worker privilege limited to the current indexing input.
REVOKE SELECT (commit_position, logical_id, kind, source_classes, restriction_tags, archive_state, prior_revision)
  ON canonical.record FROM upms_worker;
REVOKE SELECT (commit_position, channel, observed_at, payload_bytes, session_id)
  ON canonical.event FROM upms_worker;
REVOKE SELECT (source_class, language_confidence, notation) ON canonical.span FROM upms_worker;
REVOKE SELECT (outbox_position, tenant_id, commit_position, event_kind, refs)
  ON canonical.outbox FROM upms_worker;
REVOKE SELECT (segment_id, tenant_id, tier, analyzer_version, embedding_version, covered_watermark, state)
  ON canonical.segment FROM upms_worker;
GRANT SELECT (logical_id) ON canonical.record TO upms_worker;
GRANT SELECT (tenant_id, logical_or_revision_id) ON canonical.tombstone TO upms_worker;

REVOKE INSERT, UPDATE, DELETE ON serving.e1_ready, serving.e1_rebuild FROM upms_worker;
REVOKE UPDATE ON serving.e1_body FROM upms_worker;

-- An acknowledged incident survives rebuilding the serving plane and archive restore.
CREATE TABLE canonical.e1_pruning_incident (
  tenant_id text PRIMARY KEY REFERENCES upms_meta.tenant,
  commit_position bigint NOT NULL,
  committed_at timestamptz NOT NULL
);

-- Publication is exclusively under upmsd's committer fence.
GRANT INSERT, UPDATE ON serving.e1_ready, serving.e1_rebuild TO upms_core;
GRANT DELETE, UPDATE (segment_id) ON serving.e1_body TO upms_core;
CREATE UNIQUE INDEX key_inventory_scope_index_version
  ON canonical.key_inventory (tenant_id, subject_ref, key_version) WHERE key_kind = 'scope_index';

RESET ROLE;
