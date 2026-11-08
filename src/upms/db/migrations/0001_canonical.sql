-- UPMS schema version 1: canonical tables of D4 0.36 §5.2, the committer
-- fence of §6.1, and the database roles of §3.2.
--
-- Protected fields (italic in §5.2) never appear as plaintext columns. Each
-- table's protected fields are serialized together and sealed under the data
-- key of the row's deletion unit (§15) into one `sealed` bytea column; the
-- mapping from table to unit is reading I-1 of src/upms/README.md. Where a constraint
-- needs a protected value (key_registry_entry's identifier), the column holds
-- a keyed hash instead (§9.6).
--
-- Every canonical row carries tenant_id, commit_position and committed_at (§5.1).
-- Run by the migration runner as the cluster's bootstrap superuser, inside
-- one transaction; objects are owned by upms_owner.

CREATE EXTENSION IF NOT EXISTS btree_gist;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'upms_owner') THEN
    CREATE ROLE upms_owner NOLOGIN;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'upms_core') THEN
    CREATE ROLE upms_core LOGIN;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'upms_worker') THEN
    CREATE ROLE upms_worker LOGIN;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'upms_backup') THEN
    CREATE ROLE upms_backup LOGIN REPLICATION;
  END IF;
END
$$;

REVOKE ALL ON SCHEMA public FROM PUBLIC;
CREATE SCHEMA canonical AUTHORIZATION upms_owner;
CREATE SCHEMA serving AUTHORIZATION upms_owner;
CREATE SCHEMA upms_meta AUTHORIZATION upms_owner;

SET LOCAL ROLE upms_owner;

-- ---------------------------------------------------------------- BCP 47 (§5.2; F-I1-08, F-I2-01)

-- Well-formedness by RFC 5646 §2.1, with its §2.2.9 checks that need no
-- registry (no repeated variant, no repeated extension singleton). The same
-- rules as upms.bcp47.is_well_formed; tests check that the two agree.
CREATE FUNCTION canonical.bcp47_well_formed(tag text) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
  t text := lower(tag);
  m text[];
  parts text[];
BEGIN
  IF t !~ '^[a-z0-9]+(-[a-z0-9]+)*$' THEN
    RETURN false;
  END IF;
  IF t IN ('en-gb-oed', 'i-ami', 'i-bnn', 'i-default', 'i-enochian', 'i-hak', 'i-klingon',
           'i-lux', 'i-mingo', 'i-navajo', 'i-pwn', 'i-tao', 'i-tay', 'i-tsu', 'sgn-be-fr',
           'sgn-be-nl', 'sgn-ch-de', 'art-lojban', 'cel-gaulish', 'no-bok', 'no-nyn',
           'zh-guoyu', 'zh-hakka', 'zh-min', 'zh-min-nan', 'zh-xiang')
     OR t ~ '^x(-[a-z0-9]{1,8})+$' THEN
    RETURN true;
  END IF;
  m := regexp_match(t,
    '^([a-z]{2,3}(?:-[a-z]{3}){0,3}|[a-z]{4}|[a-z]{5,8})'
    '(?:-([a-z]{4}))?'
    '(?:-([a-z]{2}|[0-9]{3}))?'
    '((?:-(?:[a-z0-9]{5,8}|[0-9][a-z0-9]{3}))*)'
    '((?:-[0-9a-wy-z](?:-[a-z0-9]{2,8})+)*)'
    '(?:-(x(?:-[a-z0-9]{1,8})+))?$');
  IF m IS NULL THEN
    RETURN false;
  END IF;
  parts := array_remove(string_to_array(m[4], '-'), '');
  IF cardinality(parts) <> (SELECT count(DISTINCT v) FROM unnest(parts) AS v) THEN
    RETURN false;
  END IF;
  parts := ARRAY(SELECT p FROM unnest(string_to_array(m[5], '-')) AS p WHERE length(p) = 1);
  RETURN cardinality(parts) = (SELECT count(DISTINCT v) FROM unnest(parts) AS v);
END
$fn$;

-- ---------------------------------------------------------------- committer (§6.1)

CREATE TABLE upms_meta.tenant (
  tenant_id      text PRIMARY KEY,
  last_position  bigint NOT NULL DEFAULT 0 CHECK (last_position >= 0)
);

CREATE TABLE upms_meta.committer (
  tenant_id      text PRIMARY KEY REFERENCES upms_meta.tenant,
  generation     bigint NOT NULL CHECK (generation >= 1),
  holder         text NOT NULL,
  lease_expiry   timestamptz NOT NULL
);

-- Outbox consumers (§6.3): durable watermark and per-position deduplication.
CREATE TABLE upms_meta.consumer_watermark (
  tenant_id      text NOT NULL REFERENCES upms_meta.tenant,
  consumer       text NOT NULL CHECK (consumer IN ('indexer', 'projection', 'purge')),
  position       bigint NOT NULL DEFAULT 0,
  PRIMARY KEY (tenant_id, consumer)
);

CREATE TABLE upms_meta.outbox_done (
  outbox_position bigint NOT NULL,
  consumer        text NOT NULL,
  result          text NOT NULL CHECK (result IN ('finished', 'failed')),
  coverage_effect jsonb,
  PRIMARY KEY (outbox_position, consumer)
);

-- ---------------------------------------------------------------- principals and sessions (§4)

CREATE TABLE canonical.principal (
  principal_id     text PRIMARY KEY,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  principal_kind   text NOT NULL CHECK (principal_kind IN ('human', 'service')),
  service_name     text CHECK (service_name IN
                     ('capture', 'indexer', 'purge', 'projection', 'recovery', 'cli', 'mcp')),
  credential_hmac  bytea NOT NULL,
  CHECK ((principal_kind = 'service') = (service_name IS NOT NULL))
);
-- One human user per tenant in this slice (§4.1).
CREATE UNIQUE INDEX principal_one_human ON canonical.principal (tenant_id)
  WHERE principal_kind = 'human';
CREATE UNIQUE INDEX principal_one_per_service ON canonical.principal (tenant_id, service_name)
  WHERE principal_kind = 'service';

CREATE TABLE canonical.session (
  session_id         text PRIMARY KEY,
  tenant_id          text NOT NULL REFERENCES upms_meta.tenant,
  commit_position    bigint NOT NULL,
  committed_at       timestamptz NOT NULL,
  principal_id       text NOT NULL REFERENCES canonical.principal,
  integration_name   text NOT NULL,
  integration_build  text NOT NULL,
  session_key_hmac   bytea,
  forked_from        text REFERENCES canonical.session
);
CREATE UNIQUE INDEX session_key_unique ON canonical.session (tenant_id, session_key_hmac)
  WHERE session_key_hmac IS NOT NULL;

-- Append-only (§4.3): no role may update or delete it.
CREATE TABLE canonical.session_group_history (
  session_id       text NOT NULL REFERENCES canonical.session,
  from_position    bigint NOT NULL,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  group_id         text NOT NULL,
  PRIMARY KEY (session_id, from_position)
);

-- ---------------------------------------------------------------- scopes and permissions (§5.2, §7)

CREATE TABLE canonical.scope (
  scope_id         text PRIMARY KEY,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  scope_type       text NOT NULL CHECK (scope_type = 'personal'),
  owner            text NOT NULL REFERENCES canonical.principal,
  parent           text REFERENCES canonical.scope,
  config_revision  integer NOT NULL CHECK (config_revision >= 1),
  -- The KMS scope key wrapping this scope's data, index and hub keys (§15);
  -- a physical detail §5.2 leaves to the implementation.
  scope_key_ref    text NOT NULL
);
CREATE UNIQUE INDEX scope_one_personal ON canonical.scope (tenant_id, owner)
  WHERE scope_type = 'personal';

CREATE TABLE canonical.permission_revision (
  scope_id         text NOT NULL REFERENCES canonical.scope,
  revision_no      integer NOT NULL CHECK (revision_no >= 1),
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  -- [{"who": "owner"|"other", "rights": "rwcm" with '-' for absent}]
  entries          jsonb NOT NULL CHECK (jsonb_typeof(entries) = 'array'),
  PRIMARY KEY (scope_id, revision_no)
);

CREATE TABLE canonical.scope_config (
  scope_id               text NOT NULL REFERENCES canonical.scope,
  revision_no            integer NOT NULL CHECK (revision_no >= 1),
  tenant_id              text NOT NULL REFERENCES upms_meta.tenant,
  commit_position        bigint NOT NULL,
  committed_at           timestamptz NOT NULL,
  eligible_processors    jsonb NOT NULL CHECK (jsonb_typeof(eligible_processors) = 'array'),
  narrative_language     text NOT NULL,
  quota_bytes            bigint NOT NULL CHECK (quota_bytes > 0),
  default_session_grant  jsonb NOT NULL,
  PRIMARY KEY (scope_id, revision_no)
);

CREATE TABLE canonical.epoch (
  scope_id         text PRIMARY KEY REFERENCES canonical.scope,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  evidence_epoch   bigint NOT NULL DEFAULT 0 CHECK (evidence_epoch >= 0),
  barrier_epoch    bigint NOT NULL DEFAULT 0 CHECK (barrier_epoch >= 0)
);

-- ---------------------------------------------------------------- records (§5.2, §5.3)

CREATE TABLE canonical.record (
  revision_id       text PRIMARY KEY,
  tenant_id         text NOT NULL REFERENCES upms_meta.tenant,
  commit_position   bigint NOT NULL,
  committed_at      timestamptz NOT NULL,
  logical_id        text NOT NULL,
  kind              text NOT NULL CHECK (kind IN
                      ('event', 'rendering', 'coordination', 'key_registry_entry',
                       'control', 'processing', 'release')),
  home_scope        text NOT NULL REFERENCES canonical.scope,
  owner             text NOT NULL,
  schema_version    integer NOT NULL CHECK (schema_version >= 1),
  source_classes    text[] NOT NULL
                      CHECK (source_classes <@ ARRAY['A', 'R', 'X', 'C', 'M']::text[]
                             AND cardinality(source_classes) >= 1),
  restriction_tags  text[] NOT NULL DEFAULT '{}',
  archive_state     text NOT NULL DEFAULT 'active' CHECK (archive_state IN ('active', 'archived')),
  prior_revision    text REFERENCES canonical.record
);
CREATE INDEX record_logical ON canonical.record (tenant_id, logical_id, commit_position);

CREATE TABLE canonical.event (
  revision_id             text PRIMARY KEY REFERENCES canonical.record,
  tenant_id               text NOT NULL REFERENCES upms_meta.tenant,
  commit_position         bigint NOT NULL,
  committed_at            timestamptz NOT NULL,
  channel                 text NOT NULL CHECK (channel IN
                            ('direct_entry', 'agent_note', 'captured_turn', 'task_checkpoint')),
  witness_principal       text NOT NULL REFERENCES canonical.principal,
  transmitter_identity    text,
  source_namespace        text NOT NULL,
  source_message_id       text,
  source_revision         text,
  observed_at             timestamptz NOT NULL,
  observed_precision      text NOT NULL CHECK (observed_precision IN ('exact', 'day', 'interval', 'unknown')),
  stated_occurrence_time  tstzrange,
  stated_precision        text NOT NULL DEFAULT 'unknown'
                            CHECK (stated_precision IN ('exact', 'day', 'interval', 'unknown')),
  -- "<unit>:<ciphertext sha256>:<staging run>": where the sealed payload is and
  -- how to verify and recover it; never a digest of the plaintext (F-I3-05).
  payload_ref             text NOT NULL,
  payload_bytes           bigint NOT NULL CHECK (payload_bytes >= 0),
  -- Keyed digest of the plaintext for ingestion-identity equality (T10 c),
  -- under a key derived from the request key and bound to the identity, so it
  -- confirms nothing to a reader without the key. Cleared on purge.
  content_hmac            bytea,
  session_id              text REFERENCES canonical.session,
  declarations_state      text NOT NULL CHECK (declarations_state IN ('present', 'missing', 'not_required'))
);
-- Ingestion identity (core §9.1).
CREATE UNIQUE INDEX event_ingestion_identity
  ON canonical.event (tenant_id, source_namespace, source_message_id, source_revision)
  NULLS NOT DISTINCT
  WHERE source_message_id IS NOT NULL;

CREATE TABLE canonical.span (
  revision_id          text NOT NULL REFERENCES canonical.record,
  span_no              integer NOT NULL CHECK (span_no >= 0),
  tenant_id            text NOT NULL REFERENCES upms_meta.tenant,
  commit_position      bigint NOT NULL,
  committed_at         timestamptz NOT NULL,
  byte_start           bigint NOT NULL CHECK (byte_start >= 0),
  byte_end             bigint NOT NULL,
  source_class         text NOT NULL CHECK (source_class IN ('A', 'R', 'X', 'C', 'M')),
  language             text NOT NULL CHECK (canonical.bcp47_well_formed(language)),
  script               text,
  language_confidence  numeric(4, 3) CHECK (language_confidence BETWEEN 0 AND 1),
  notation             text,
  origin_ref           text,
  PRIMARY KEY (revision_id, span_no),
  CHECK (byte_end > byte_start),
  -- Spans of one revision are disjoint (§5.2); coverage of the payload is
  -- checked by the committer, which knows the payload length.
  EXCLUDE USING gist (revision_id WITH =, int8range(byte_start, byte_end) WITH &&)
);

CREATE TABLE canonical.context_frame (
  revision_id            text PRIMARY KEY REFERENCES canonical.event,
  tenant_id              text NOT NULL REFERENCES upms_meta.tenant,
  commit_position        bigint NOT NULL,
  committed_at           timestamptz NOT NULL,
  session_id             text REFERENCES canonical.session,
  session_unknown        boolean NOT NULL DEFAULT false,
  frame_time             timestamptz,
  time_zone              text,
  frame_scope            text,
  preceding_turn_refs    jsonb,
  -- speaker, addressees, task_ref, project_ref, files_in_use; each may be "unknown"
  sealed                 bytea NOT NULL,
  CHECK (frame_time IS NOT NULL OR time_zone IS NULL)
);

CREATE TABLE canonical.declaration (
  revision_id      text NOT NULL REFERENCES canonical.record,
  declaration_no   integer NOT NULL CHECK (declaration_no >= 0),
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  declaration_kind text NOT NULL CHECK (declaration_kind IN ('referent', 'index_term', 'none')),
  referent_ref     text,
  sealed           bytea NOT NULL,    -- mention, term
  PRIMARY KEY (revision_id, declaration_no),
  CHECK ((declaration_kind = 'referent') = (referent_ref IS NOT NULL))
);

CREATE TABLE canonical.rendering (
  revision_id      text PRIMARY KEY REFERENCES canonical.record,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  of_revision      text NOT NULL REFERENCES canonical.record,
  of_span          integer NOT NULL,
  edit_link_refs   jsonb NOT NULL DEFAULT '[]',
  sealed           bytea NOT NULL,    -- edits (insert_at, text, link_ref, basis), context_drawn_on
  FOREIGN KEY (of_revision, of_span) REFERENCES canonical.span (revision_id, span_no)
);

CREATE TABLE canonical.coordination (
  revision_id           text PRIMARY KEY REFERENCES canonical.record,
  tenant_id             text NOT NULL REFERENCES upms_meta.tenant,
  commit_position       bigint NOT NULL,
  committed_at          timestamptz NOT NULL,
  coord_kind            text NOT NULL CHECK (coord_kind IN
                          ('decision', 'commitment', 'blocker', 'ownership_claim', 'interface_agreement')),
  key_ref               text NOT NULL,
  author                text NOT NULL,
  scope                 text NOT NULL REFERENCES canonical.scope,
  due                   timestamptz,
  supersedes            text REFERENCES canonical.record,
  status                text NOT NULL CHECK (status IN
                          ('open', 'superseded', 'fulfilled', 'released', 'withdrawn')),
  decision_kind         text CHECK (decision_kind IN ('outcome', 'inquiry', 'external')),
  decider               text,
  authority_basis_ref   text,
  effective_interval    tstzrange,
  basis_records         jsonb,
  exposure_ref          text,
  decision_status       text CHECK (decision_status IN ('reported', 'recorded')),
  sealed                bytea NOT NULL,   -- value; decision purpose
  CHECK ((coord_kind = 'decision') = (decision_kind IS NOT NULL)),
  CHECK ((decision_kind IS NULL) = (decision_status IS NULL)),
  -- §24 R-8: an external decision is reported only.
  CHECK (decision_kind IS DISTINCT FROM 'external' OR decision_status = 'reported')
);

CREATE TABLE canonical.key_registry_entry (
  key_id           text PRIMARY KEY,
  revision_id      text NOT NULL UNIQUE REFERENCES canonical.record,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  scope            text NOT NULL REFERENCES canonical.scope,
  system           text,
  identifier_hmac  bytea NOT NULL,   -- keyed hash under the scope's index key (§9.6)
  curated_by       text,
  sealed           bytea NOT NULL    -- identifier, labels{lang: text}
);
CREATE UNIQUE INDEX key_registry_unique
  ON canonical.key_registry_entry (tenant_id, scope, system, identifier_hmac) NULLS NOT DISTINCT;

CREATE TABLE canonical.input_manifest (
  manifest_id         text PRIMARY KEY,
  tenant_id           text NOT NULL REFERENCES upms_meta.tenant,
  commit_position     bigint NOT NULL,
  committed_at        timestamptz NOT NULL,
  processor_identity  text NOT NULL,
  input_revisions     jsonb NOT NULL,
  versions            jsonb NOT NULL,
  lineage_exclusions  jsonb NOT NULL DEFAULT '[]',
  policy_refs         jsonb NOT NULL DEFAULT '[]',
  snapshot_position   bigint NOT NULL,
  input_coverage      jsonb NOT NULL
);

CREATE TABLE canonical.processing (
  revision_id         text PRIMARY KEY REFERENCES canonical.record,
  tenant_id           text NOT NULL REFERENCES upms_meta.tenant,
  commit_position     bigint NOT NULL,
  committed_at        timestamptz NOT NULL,
  processing_kind     text NOT NULL,
  invoker             text NOT NULL,
  input_manifest_ref  text NOT NULL REFERENCES canonical.input_manifest,
  program_version     text NOT NULL,
  configuration_ref   text NOT NULL,
  output_ref          text,
  outcome             text NOT NULL CHECK (outcome IN
                        ('completed', 'partial', 'failed', 'cancelled', 'uncertain')),
  started_at          timestamptz NOT NULL,
  completed_at        timestamptz
);

CREATE TABLE canonical.control (
  revision_id      text PRIMARY KEY REFERENCES canonical.record,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  control_kind     text NOT NULL CHECK (control_kind IN
                     ('correction', 'suppression', 'redaction', 'deletion_request',
                      'scope_config', 'permission_revision', 'restore')),
  target_refs      jsonb NOT NULL CHECK (jsonb_typeof(target_refs) = 'array'),
  state            text NOT NULL,
  reason_class     text,
  sealed           bytea               -- reason, when given
);

CREATE TABLE canonical.ancestry_edge (
  child_revision   text NOT NULL REFERENCES canonical.record,
  parent_ref       text NOT NULL,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  edge_kind        text NOT NULL CHECK (edge_kind IN
                     ('observed_from', 'exposed_to_session_releases', 'generated_by',
                      'renders', 'redaction_of', 'copy_of')),
  PRIMARY KEY (child_revision, parent_ref),
  CHECK (child_revision <> parent_ref)
);

-- ---------------------------------------------------------------- results, releases, plans

-- Result records (§6.2): a protected record, its own deletion unit; identity,
-- outcome and error code survive deletion of what it shows.
CREATE TABLE canonical.result_record (
  result_id        text PRIMARY KEY,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  operation        text NOT NULL,
  outcome          text NOT NULL CHECK (outcome IN ('committed', 'void')),
  error_code       text,
  sealed           bytea,              -- the complete structured result; NULL once deleted
  CHECK ((outcome = 'void') = (error_code IS NOT NULL))
);

-- A request is identified by keyed digests only (reading I-13): request_ref is
-- the HMAC of (tenant, principal, request_id) under the request key, which is
-- derived from the recovery-log key, so a log entry's request binding names
-- the same row and start-up can decide an entry from durable state alone.
CREATE TABLE canonical.idempotency (
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  principal        text NOT NULL,
  request_ref      bytea NOT NULL CHECK (length(request_ref) = 32),
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  operation        text NOT NULL,
  -- HMAC-SHA-256 under the request key of (request_ref, argument digest):
  -- never the unkeyed digest of the arguments, which would let a copy of the
  -- database confirm guessed content (core §5.6).
  request_digest   bytea NOT NULL CHECK (length(request_digest) = 32),
  outcome          text NOT NULL CHECK (outcome IN ('committed', 'void')),
  result_ref       text NOT NULL REFERENCES canonical.result_record,
  log_position     bigint,             -- the operation entry's position (§14.2 step 3)
  PRIMARY KEY (tenant_id, principal, request_ref)
);
-- One row per recovery-log operation entry: the log is per tenant and its
-- positions never repeat; start-up step (d) looks rows up by position.
CREATE UNIQUE INDEX idempotency_log_position
  ON canonical.idempotency (tenant_id, log_position) WHERE log_position IS NOT NULL;

CREATE TABLE canonical.plan (
  plan_id           text PRIMARY KEY,
  tenant_id         text NOT NULL REFERENCES upms_meta.tenant,
  commit_position   bigint NOT NULL,
  committed_at      timestamptz NOT NULL,
  fields            jsonb NOT NULL,
  compiler_version  text NOT NULL,
  sealed            bytea NOT NULL     -- query_text
);

-- A release record is a record revision of kind 'release' (§5.2, §5.3).
CREATE TABLE canonical.release (
  release_id          text PRIMARY KEY REFERENCES canonical.record,
  tenant_id           text NOT NULL REFERENCES upms_meta.tenant,
  commit_position     bigint NOT NULL,
  committed_at        timestamptz NOT NULL,
  principal           text NOT NULL,
  session_id          text REFERENCES canonical.session,
  operation           text NOT NULL,
  plan_ref            text REFERENCES canonical.plan,
  released_revisions  jsonb NOT NULL DEFAULT '[]',
  released_hub_lines  jsonb NOT NULL DEFAULT '[]'
);

CREATE TABLE canonical.release_right (
  right_id                 text PRIMARY KEY,
  tenant_id                text NOT NULL REFERENCES upms_meta.tenant,
  commit_position          bigint NOT NULL,
  committed_at             timestamptz NOT NULL,
  release_id               text REFERENCES canonical.release,
  send_owner_connection    text NOT NULL,
  send_owner_process       text NOT NULL,
  release_scope_set        jsonb NOT NULL,
  barrier_epochs_at_check  jsonb NOT NULL,
  state                    text NOT NULL CHECK (state IN
                             ('held', 'committed', 'sending', 'uncertain', 'sent',
                              'cancelled', 'fenced', 'aborted')),
  deadline                 timestamptz NOT NULL
);

-- ---------------------------------------------------------------- lifecycle (§12, §14)

CREATE TABLE canonical.deletion (
  deletion_id          text PRIMARY KEY,
  tenant_id            text NOT NULL REFERENCES upms_meta.tenant,
  commit_position      bigint NOT NULL,
  committed_at         timestamptz NOT NULL,
  request_ref          text NOT NULL,
  plan_ref             text,
  target_set_digest    bytea NOT NULL,
  target_revisions     jsonb NOT NULL,
  bulk                 boolean NOT NULL,
  execute_at           timestamptz,
  state                text NOT NULL,
  surfaces             jsonb NOT NULL DEFAULT '[]',
  backup_listing       jsonb NOT NULL DEFAULT '[]',
  retained_exceptions  jsonb NOT NULL DEFAULT '[]'
);

CREATE TABLE canonical.tombstone (
  tenant_id               text NOT NULL REFERENCES upms_meta.tenant,
  logical_or_revision_id  text NOT NULL,
  commit_position         bigint NOT NULL,
  committed_at            timestamptz NOT NULL,
  unit_kind               text NOT NULL,
  deleted_at              timestamptz NOT NULL,
  request_id              text NOT NULL,
  PRIMARY KEY (tenant_id, logical_or_revision_id)
);

CREATE TABLE canonical.key_inventory (
  key_id           text NOT NULL,
  key_version      integer NOT NULL CHECK (key_version >= 1),
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  key_kind         text NOT NULL CHECK (key_kind IN ('unit_data', 'scope_index', 'scope_hub', 'segment')),
  subject_ref      text NOT NULL,
  wrapped_key      bytea NOT NULL,
  scope_key_ref    text NOT NULL,
  copies           jsonb NOT NULL DEFAULT '[]',
  state            text NOT NULL CHECK (state IN ('live', 'retired', 'destroy_pending', 'destroyed')),
  PRIMARY KEY (key_id, key_version)
);
-- One live version per (key_kind, subject_ref) (§5.2). Rotation (not in this
-- increment) will need the rebuild exception the contract allows.
CREATE UNIQUE INDEX key_inventory_one_live
  ON canonical.key_inventory (tenant_id, key_kind, subject_ref) WHERE state = 'live';

CREATE TABLE canonical.segment (
  segment_id         text PRIMARY KEY,
  tenant_id          text NOT NULL REFERENCES upms_meta.tenant,
  commit_position    bigint NOT NULL,
  committed_at       timestamptz NOT NULL,
  tier               text NOT NULL CHECK (tier IN ('E1', 'A')),
  analyzer_version   text,
  embedding_version  text,
  covered_watermark  bigint NOT NULL,
  state              text NOT NULL CHECK (state IN ('building', 'published', 'retired')),
  summary_ref        text,
  stats_ref          text,
  CHECK ((tier = 'E1') = (analyzer_version IS NOT NULL)),
  CHECK ((tier = 'A') = (embedding_version IS NOT NULL))
);

CREATE TABLE canonical.restore_record (
  restore_id            text PRIMARY KEY,
  tenant_id             text NOT NULL REFERENCES upms_meta.tenant,
  commit_position       bigint NOT NULL,
  committed_at          timestamptz NOT NULL,
  fault_class           text NOT NULL CHECK (fault_class IN
                          ('process_failure', 'node_loss', 'site_loss', 'corruption')),
  backup_position       bigint,
  log_position_applied  bigint NOT NULL,
  gap_interval          tstzrange,
  missing_references    jsonb NOT NULL DEFAULT '[]'
);

CREATE TABLE canonical.backup_inventory (
  backup_id          text PRIMARY KEY,
  tenant_id          text NOT NULL REFERENCES upms_meta.tenant,
  commit_position    bigint NOT NULL,
  committed_at       timestamptz NOT NULL,
  kind               text NOT NULL CHECK (kind IN
                       ('base', 'wal_segment', 'payload_snapshot', 'key_inventory_snapshot')),
  covered_positions  int8range NOT NULL,
  location           text NOT NULL,
  rotation_due       timestamptz NOT NULL
);

CREATE TABLE canonical.outbox (
  outbox_position  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  tenant_id        text NOT NULL REFERENCES upms_meta.tenant,
  commit_position  bigint NOT NULL,
  committed_at     timestamptz NOT NULL,
  event_kind       text NOT NULL,
  refs             jsonb NOT NULL CHECK (jsonb_typeof(refs) = 'array')
);
CREATE INDEX outbox_by_commit ON canonical.outbox (tenant_id, commit_position);

-- ---------------------------------------------------------------- tenant agreement (F-I8-01, F-I8-02)

-- A transaction never spans tenants (core §9.1). Every foreign key between
-- canonical tables has a tenant-bound twin, so the database refuses a row whose
-- referenced scope, principal, session or record belongs to another tenant
-- (tests/test_structure.py checks this for every such key). References held in
-- JSON or text without a foreign key (outbox refs, ancestry parents, key
-- subjects, idempotency principals) are bound by the code that writes them.
ALTER TABLE canonical.principal ADD UNIQUE (principal_id, tenant_id);
ALTER TABLE canonical.scope ADD UNIQUE (scope_id, tenant_id);
ALTER TABLE canonical.session ADD UNIQUE (session_id, tenant_id);
ALTER TABLE canonical.record ADD UNIQUE (revision_id, tenant_id);

ALTER TABLE canonical.scope ADD FOREIGN KEY (owner, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id);
ALTER TABLE canonical.session ADD FOREIGN KEY (principal_id, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id);
ALTER TABLE canonical.session ADD FOREIGN KEY (forked_from, tenant_id) REFERENCES canonical.session (session_id, tenant_id);
ALTER TABLE canonical.session_group_history ADD FOREIGN KEY (session_id, tenant_id) REFERENCES canonical.session (session_id, tenant_id);
ALTER TABLE canonical.permission_revision ADD FOREIGN KEY (scope_id, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id);
ALTER TABLE canonical.scope_config ADD FOREIGN KEY (scope_id, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id);
ALTER TABLE canonical.epoch ADD FOREIGN KEY (scope_id, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id);
ALTER TABLE canonical.record ADD FOREIGN KEY (home_scope, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id);
ALTER TABLE canonical.record ADD FOREIGN KEY (owner, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id);
ALTER TABLE canonical.event ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.event ADD FOREIGN KEY (witness_principal, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id);
ALTER TABLE canonical.event ADD FOREIGN KEY (session_id, tenant_id) REFERENCES canonical.session (session_id, tenant_id);
ALTER TABLE canonical.span ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.context_frame ADD FOREIGN KEY (session_id, tenant_id) REFERENCES canonical.session (session_id, tenant_id);
ALTER TABLE canonical.declaration ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.rendering ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.coordination ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.coordination ADD FOREIGN KEY (scope, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id);
ALTER TABLE canonical.key_registry_entry ADD FOREIGN KEY (scope, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id);
ALTER TABLE canonical.processing ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.control ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.ancestry_edge ADD FOREIGN KEY (child_revision, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.release ADD FOREIGN KEY (release_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.release ADD FOREIGN KEY (principal, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id);
ALTER TABLE canonical.release ADD FOREIGN KEY (session_id, tenant_id) REFERENCES canonical.session (session_id, tenant_id);
ALTER TABLE canonical.event ADD UNIQUE (revision_id, tenant_id);
ALTER TABLE canonical.result_record ADD UNIQUE (result_id, tenant_id);
ALTER TABLE canonical.input_manifest ADD UNIQUE (manifest_id, tenant_id);
ALTER TABLE canonical.plan ADD UNIQUE (plan_id, tenant_id);
ALTER TABLE canonical.release ADD UNIQUE (release_id, tenant_id);
ALTER TABLE canonical.context_frame ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.event (revision_id, tenant_id);
ALTER TABLE canonical.coordination ADD FOREIGN KEY (supersedes, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.idempotency ADD FOREIGN KEY (result_ref, tenant_id) REFERENCES canonical.result_record (result_id, tenant_id);
ALTER TABLE canonical.key_registry_entry ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.processing ADD FOREIGN KEY (input_manifest_ref, tenant_id) REFERENCES canonical.input_manifest (manifest_id, tenant_id);
ALTER TABLE canonical.record ADD FOREIGN KEY (prior_revision, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.release ADD FOREIGN KEY (plan_ref, tenant_id) REFERENCES canonical.plan (plan_id, tenant_id);
ALTER TABLE canonical.release_right ADD FOREIGN KEY (release_id, tenant_id) REFERENCES canonical.release (release_id, tenant_id);
ALTER TABLE canonical.rendering ADD FOREIGN KEY (of_revision, tenant_id) REFERENCES canonical.record (revision_id, tenant_id);
ALTER TABLE canonical.scope ADD FOREIGN KEY (parent, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id);
-- Deliberately not tenant-bound: idempotency.principal (no foreign key), so a refusal naming a
-- principal of another tenant can still be stored as that request's result.

RESET ROLE;

-- ---------------------------------------------------------------- grants (§3.1, §3.2; evidence S-1)

GRANT USAGE ON SCHEMA canonical, upms_meta TO upms_core;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA canonical TO upms_core;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA upms_meta TO upms_core;
-- upmsd checks the schema version at start (§5.4) and may read, never change, the migration record.
GRANT USAGE ON SCHEMA upms_migration TO upms_core;
GRANT SELECT ON upms_migration.record TO upms_core;
-- session_group_history is append-only (§4.3).
REVOKE UPDATE, DELETE ON canonical.session_group_history FROM upms_core;
GRANT USAGE ON SCHEMA serving TO upms_core;

-- Workers: serving plane read and write; canonical read only of the columns
-- indexing needs; no write on any canonical table.
GRANT USAGE ON SCHEMA canonical, serving TO upms_worker;
-- Serving-plane tables come with later migrations; they inherit these grants.
ALTER DEFAULT PRIVILEGES FOR ROLE upms_owner IN SCHEMA serving
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO upms_worker;
ALTER DEFAULT PRIVILEGES FOR ROLE upms_owner IN SCHEMA serving
  GRANT SELECT ON TABLES TO upms_core;
ALTER DEFAULT PRIVILEGES FOR ROLE upms_owner IN SCHEMA canonical
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO upms_core;
GRANT SELECT (revision_id, tenant_id, commit_position, logical_id, kind, home_scope,
              source_classes, restriction_tags, archive_state, prior_revision)
  ON canonical.record TO upms_worker;
GRANT SELECT (revision_id, tenant_id, commit_position, channel, observed_at,
              payload_ref, payload_bytes, session_id)
  ON canonical.event TO upms_worker;
GRANT SELECT (revision_id, span_no, tenant_id, commit_position, byte_start, byte_end,
              source_class, language, script, language_confidence, notation)
  ON canonical.span TO upms_worker;
GRANT SELECT (outbox_position, tenant_id, commit_position, event_kind, refs)
  ON canonical.outbox TO upms_worker;
GRANT SELECT (segment_id, tenant_id, tier, analyzer_version, embedding_version,
              covered_watermark, state)
  ON canonical.segment TO upms_worker;
