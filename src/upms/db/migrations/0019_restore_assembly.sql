SET LOCAL ROLE upms_owner;

ALTER TABLE upms_meta.restore_state ALTER COLUMN archive_id DROP NOT NULL;
ALTER TABLE upms_meta.restore_state DROP CONSTRAINT restore_state_log_source_check;
ALTER TABLE upms_meta.restore_state ADD CONSTRAINT restore_state_log_source_check
  CHECK (log_source IN ('archive', 'surviving_in_place', 'surviving_copy', 'replica', 'replica_unproven'));
ALTER TABLE upms_meta.restore_state
  ADD COLUMN fault_class text NOT NULL DEFAULT 'machine_loss',
  ADD COLUMN gap_interval tstzrange,
  ADD COLUMN continuity_candidate jsonb,
  ADD COLUMN replica_log_socket text;

ALTER TABLE canonical.restore_record ADD COLUMN continuity jsonb;
ALTER TABLE canonical.unresolved_copy ADD COLUMN custody_at timestamptz;

CREATE TABLE canonical.restore_continuity (
  restore_id text NOT NULL,
  candidate_digest text NOT NULL,
  tenant_id text NOT NULL REFERENCES upms_meta.tenant,
  commit_position bigint NOT NULL,
  committed_at timestamptz NOT NULL,
  attesting_principal text NOT NULL,
  observed_at timestamptz NOT NULL,
  basis jsonb NOT NULL,
  PRIMARY KEY (restore_id, candidate_digest),
  FOREIGN KEY (attesting_principal, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id)
);
GRANT SELECT, INSERT ON canonical.restore_continuity TO upms_core;

RESET ROLE;
