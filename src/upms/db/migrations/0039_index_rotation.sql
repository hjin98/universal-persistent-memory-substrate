SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.key_inventory ADD COLUMN rotation_target boolean NOT NULL DEFAULT false;
ALTER TABLE canonical.key_inventory ADD CONSTRAINT key_rotation_target_kind
  CHECK (NOT rotation_target OR key_kind = 'scope_index');
DROP INDEX canonical.key_inventory_one_live;
CREATE UNIQUE INDEX key_inventory_one_live ON canonical.key_inventory
  (tenant_id, key_kind, subject_ref, rotation_target) WHERE state = 'live';

CREATE TABLE canonical.index_rotation (
  tenant_id text NOT NULL,
  scope_id text NOT NULL,
  request_id text NOT NULL,
  key_version integer NOT NULL,
  commit_position bigint NOT NULL,
  committed_at timestamptz NOT NULL,
  e1_done boolean NOT NULL DEFAULT false,
  e2_done boolean NOT NULL DEFAULT false,
  e1_epoch bigint,
  e2_epoch bigint,
  published boolean NOT NULL DEFAULT false,
  PRIMARY KEY (tenant_id, scope_id, request_id),
  UNIQUE (tenant_id, scope_id, key_version),
  FOREIGN KEY (scope_id, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id)
);
CREATE UNIQUE INDEX index_rotation_pending ON canonical.index_rotation (tenant_id, scope_id) WHERE NOT published;
GRANT SELECT, INSERT, UPDATE ON canonical.index_rotation TO upms_core;
GRANT SELECT ON canonical.index_rotation TO upms_backup;

CREATE TABLE serving.hub_line (
  tenant_id text NOT NULL,
  scope_id text NOT NULL,
  handle text NOT NULL,
  key_version integer NOT NULL,
  body_digest bytea NOT NULL,
  sealed bytea NOT NULL,
  PRIMARY KEY (tenant_id, scope_id, handle)
);
REVOKE ALL ON serving.hub_line FROM upms_worker;
GRANT SELECT, INSERT, UPDATE, DELETE ON serving.hub_line TO upms_core;

RESET ROLE;
