-- Schema version 5: scope-key versions, their rotation and destruction (D4 0.51 §15, §5.2; R11).
--
-- A scope key's versions are KMS state (§15). Each version is one key in the KMS, named by its
-- reference; this table records which scope it serves, which version it is, and its state:
-- ``pending`` (a rotation's candidate, recorded before the KMS creates it), ``live`` (the scope
-- wraps new keys under it), ``retired`` (superseded by a rotation, which rewrapped every key
-- version it protected), ``destroyed`` (a retired version removed from the KMS) or ``abandoned``
-- (a candidate whose rotation did not commit, removed from the KMS). The positions bound the
-- interval in which archives may hold it (readings I-63, I-67).
--
-- Every change accepts the rows of schema version 4 as they are: restore loads an older archive's
-- data into this schema (reading I-41) and then adds the version-1 rows this backfill adds here
-- (``keys.backfill_versions``).

SET LOCAL ROLE upms_owner;

CREATE TABLE canonical.scope_key_version (
  scope_key_ref       text PRIMARY KEY,
  tenant_id           text NOT NULL REFERENCES upms_meta.tenant,
  commit_position     bigint NOT NULL,
  committed_at        timestamptz NOT NULL,
  scope_id            text NOT NULL,
  version             integer NOT NULL CHECK (version >= 1),
  state               text NOT NULL CHECK (state IN ('pending', 'live', 'retired', 'destroyed', 'abandoned')),
  retired_position    bigint CHECK (retired_position IS NULL OR retired_position > commit_position),
  destroyed_position  bigint CHECK (destroyed_position IS NULL OR (destroyed_position > commit_position
                                    AND destroyed_position >= coalesce(retired_position, 0))),
  CHECK ((state IN ('pending', 'live', 'abandoned')) = (retired_position IS NULL)),
  CHECK ((state IN ('destroyed', 'abandoned')) = (destroyed_position IS NOT NULL)),
  UNIQUE (scope_id, version),
  FOREIGN KEY (scope_id, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id)
);
-- One live version per scope.
CREATE UNIQUE INDEX scope_key_version_one_live
  ON canonical.scope_key_version (tenant_id, scope_id) WHERE state = 'live';
-- At most one rotation candidate per scope.
CREATE UNIQUE INDEX scope_key_version_one_pending
  ON canonical.scope_key_version (tenant_id, scope_id) WHERE state = 'pending';

-- An archive in staging (reading I-68): recorded by the writer before its build starts and removed
-- only once its staging directory is gone, so a staged or publishing copy, or one a crashed writer
-- left behind, holds the scope-key versions it may contain. ``staging_dir`` is that directory (the
-- real path of the staging root joined with the archive's identifier), so a later run removes the
-- directory the record names, whatever its own staging root (F-I7R-01). ``cut`` is the build's
-- snapshot cut, once known. The next writer run removes each record's directory, then the record.
CREATE TABLE upms_meta.archive_staging (
  archive_id   text PRIMARY KEY,
  tenant_id    text NOT NULL REFERENCES upms_meta.tenant,
  staging_dir  text NOT NULL,
  cut          bigint,
  staged_at    timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- Every existing scope's key is its version 1.
INSERT INTO canonical.scope_key_version
  (scope_key_ref, tenant_id, commit_position, committed_at, scope_id, version, state)
SELECT scope_key_ref, tenant_id, commit_position, committed_at, scope_id, 1, 'live'
  FROM canonical.scope
ON CONFLICT DO NOTHING;

RESET ROLE;

GRANT SELECT, INSERT, UPDATE, DELETE ON upms_meta.archive_staging TO upms_core;
