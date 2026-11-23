SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.coordination
  ADD COLUMN session_id text,
  ADD COLUMN transmitter_identity text,
  ADD COLUMN payload_bytes bigint NOT NULL DEFAULT 0 CHECK (payload_bytes >= 0),
  ADD FOREIGN KEY (session_id, tenant_id) REFERENCES canonical.session (session_id, tenant_id);
ALTER TABLE canonical.key_registry_entry
  ADD COLUMN payload_bytes bigint NOT NULL DEFAULT 0 CHECK (payload_bytes >= 0),
  ADD UNIQUE (key_id, tenant_id);
ALTER TABLE canonical.coordination
  ADD FOREIGN KEY (key_ref, tenant_id) REFERENCES canonical.key_registry_entry (key_id, tenant_id);
CREATE INDEX coordination_scope_kind ON canonical.coordination (tenant_id, scope, coord_kind, status);

-- An attributed transition or an unsuccessful attempt. A supersession uses
-- the new coordination revision as the act; a close has its own record.
CREATE TABLE canonical.coordination_action (
  revision_id text PRIMARY KEY,
  tenant_id text NOT NULL,
  commit_position bigint NOT NULL,
  committed_at timestamptz NOT NULL,
  target_ref text NOT NULL,
  requested_status text NOT NULL CHECK (requested_status IN ('superseded', 'fulfilled', 'released', 'withdrawn')),
  applied boolean NOT NULL,
  receipt_ref text,
  session_id text,
  transmitter_identity text NOT NULL,
  FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id),
  FOREIGN KEY (target_ref, tenant_id) REFERENCES canonical.record (revision_id, tenant_id),
  FOREIGN KEY (receipt_ref, tenant_id) REFERENCES canonical.record (revision_id, tenant_id),
  FOREIGN KEY (session_id, tenant_id) REFERENCES canonical.session (session_id, tenant_id)
);
CREATE INDEX coordination_actions_by_target ON canonical.coordination_action
  (tenant_id, target_ref, commit_position DESC);
GRANT SELECT, INSERT, DELETE ON canonical.coordination_action TO upms_core;

-- A key-offer page is proof of enumeration only if its content release committed.
ALTER TABLE canonical.release ADD COLUMN key_offer_ref text,
  ADD FOREIGN KEY (key_offer_ref, tenant_id) REFERENCES canonical.result_record (result_id, tenant_id);
CREATE INDEX releases_for_offer ON canonical.release (tenant_id, key_offer_ref)
  WHERE key_offer_ref IS NOT NULL;

-- The projection keeps only opaque change coordinates. Text is read from its
-- canonical encrypted source, after current reader eligibility has been checked.
CREATE TABLE serving.hub_change (
  tenant_id text NOT NULL,
  projection_version integer NOT NULL,
  outbox_position bigint NOT NULL,
  commit_position bigint NOT NULL,
  PRIMARY KEY (tenant_id, projection_version, outbox_position)
);
CREATE INDEX hub_change_by_commit ON serving.hub_change (tenant_id, projection_version, commit_position);
REVOKE ALL ON serving.hub_change FROM upms_worker;
GRANT SELECT, INSERT, DELETE ON serving.hub_change TO upms_core;

RESET ROLE;
