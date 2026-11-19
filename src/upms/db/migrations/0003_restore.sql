-- Schema version 3: restore (D4 0.48 §5.2, §14.4, §14.6; core 6.29 §12.7).
--
-- Adds the restore record's proof and unresolved entries, the unresolved-copy
-- entry, scope containment, the `dispositioned` outcome, receipts recreated by
-- replay, `restore_ref` on the revisions a restore review commits, ended
-- sessions, and the restore state that keeps a restored instance closed until
-- its restore completes.
--
-- Every change accepts the rows of schema version 2 as they are: restore loads an
-- older archive's data into this schema (reading I-41).

SET LOCAL ROLE upms_owner;

-- ---------------------------------------------------------------- restore record (§5.2, §14.4 step 4)

-- `machine_loss` is the fault class of an archive restore (§14.3, "Loss of this
-- machine, archives only"; reading I-42).
ALTER TABLE canonical.restore_record DROP CONSTRAINT restore_record_fault_class_check;
ALTER TABLE canonical.restore_record ADD CONSTRAINT restore_record_fault_class_check CHECK (fault_class IN
  ('process_failure', 'node_loss', 'site_loss', 'corruption', 'machine_loss'));
ALTER TABLE canonical.restore_record
  ADD COLUMN archive_id          text,
  ADD COLUMN proof               text NOT NULL DEFAULT 'proven'
                                 CHECK (proof IN ('proven', 'unproven_acknowledged')),
  ADD COLUMN unproven_interval   tstzrange,
  ADD COLUMN acknowledged_at     timestamptz,
  -- The positions of the operation entries the restore left unresolved (SC-D446-01).
  ADD COLUMN unresolved_entries  jsonb NOT NULL DEFAULT '[]'
                                 CHECK (jsonb_typeof(unresolved_entries) = 'array'),
  ADD CONSTRAINT restore_record_unproven_fields CHECK (
    (proof = 'unproven_acknowledged') = (unproven_interval IS NOT NULL AND acknowledged_at IS NOT NULL));
ALTER TABLE canonical.restore_record ALTER COLUMN proof DROP DEFAULT;

-- ---------------------------------------------------------------- unresolved-copy entry (§5.2, §14.5)

-- Payload-free: identities, times and states only. Written `open` by every archive
-- restore; reconciliation (`upms backup reconcile`) is a later increment.
CREATE TABLE canonical.unresolved_copy (
  restore_id        text PRIMARY KEY REFERENCES canonical.restore_record,
  tenant_id         text NOT NULL REFERENCES upms_meta.tenant,
  commit_position   bigint NOT NULL,
  committed_at      timestamptz NOT NULL,
  archive_time      timestamptz NOT NULL,
  state             text NOT NULL CHECK (state IN ('open', 'reconciled', 'attested_none')),
  named_targets     jsonb NOT NULL DEFAULT '[]' CHECK (jsonb_typeof(named_targets) = 'array'),
  scans             jsonb NOT NULL DEFAULT '[]' CHECK (jsonb_typeof(scans) = 'array'),
  residual_entries  jsonb NOT NULL DEFAULT '[]' CHECK (jsonb_typeof(residual_entries) = 'array')
);

-- ---------------------------------------------------------------- containment (§5.2, §14.6)

-- A restore identity while the scope is contained after an acknowledged unproven
-- restore; cleared only by that scope's restore review.
ALTER TABLE canonical.scope ADD COLUMN containment text REFERENCES canonical.restore_record;

-- The revisions a restore review commits name the restore (§14.6).
ALTER TABLE canonical.scope_config ADD COLUMN restore_ref text REFERENCES canonical.restore_record;
ALTER TABLE canonical.permission_revision ADD COLUMN restore_ref text REFERENCES canonical.restore_record;

-- Every session that existed before an unproven restore is ended (§14.6). A stable session
-- key binds at most one session that is not ended; ended ones keep their history (F-R6A-05).
ALTER TABLE canonical.session ADD COLUMN ended_by_restore text REFERENCES canonical.restore_record;
DROP INDEX canonical.session_key_unique;
CREATE UNIQUE INDEX session_key_unique ON canonical.session (tenant_id, session_key_hmac)
  WHERE session_key_hmac IS NOT NULL AND ended_by_restore IS NULL;

-- ---------------------------------------------------------------- outcomes and receipts (§14.4 step 3)

-- `dispositioned`: the owner set aside or reissued an entry whose outcome restore
-- could not establish; a retry returns the receipt, never success.
ALTER TABLE canonical.idempotency DROP CONSTRAINT idempotency_outcome_check;
ALTER TABLE canonical.idempotency ADD CONSTRAINT idempotency_outcome_check CHECK (outcome IN
  ('committed', 'void', 'dispositioned'));
ALTER TABLE canonical.result_record DROP CONSTRAINT result_record_outcome_check;
ALTER TABLE canonical.result_record ADD CONSTRAINT result_record_outcome_check CHECK (outcome IN
  ('committed', 'void', 'dispositioned'));
-- A result record whose complete result did not survive the restore: replay recreates
-- it from the decision's terminal receipt (outcome, error code, the identities it names),
-- with `sealed` NULL, and a retry returns that receipt with the result listed as missing
-- since the restore. The receipt is content-free by §14.1.
ALTER TABLE canonical.result_record
  -- The restore's identity; replay writes it before the restore record commits (§14.4 step 4).
  ADD COLUMN missing_since_restore text,
  ADD COLUMN receipt               jsonb,
  ADD CONSTRAINT result_record_receipt_fields CHECK (
    (missing_since_restore IS NULL) = (receipt IS NULL)
    AND (missing_since_restore IS NULL OR sealed IS NULL));

-- ---------------------------------------------------------------- the restore state (§14.4)

-- Not canonical state: one row per restore while the instance is closed. The row
-- exists before any archived data is loaded, so a restore interrupted at any point
-- leaves an instance that the committer refuses to serve (reading I-40).
CREATE TABLE upms_meta.restore_state (
  restore_id        text PRIMARY KEY,
  tenant_id         text NOT NULL,
  archive_id        text NOT NULL,
  cut               bigint,
  cut_at            timestamptz,
  state             text NOT NULL CHECK (state IN ('loading', 'closed_unproven', 'replaying', 'open')),
  proof             text CHECK (proof IN ('proven', 'unproven')),
  unproven_interval tstzrange,
  log_head          bigint,
  log_source        text CHECK (log_source IN ('archive', 'surviving_in_place', 'surviving_copy')),
  started_at        timestamptz NOT NULL DEFAULT clock_timestamp(),
  acknowledged_at   timestamptz
);

-- Every reference to a restore record is tenant-bound (F-I8-02, F-I9-03).
ALTER TABLE canonical.restore_record ADD UNIQUE (restore_id, tenant_id);
ALTER TABLE canonical.unresolved_copy ADD FOREIGN KEY (restore_id, tenant_id)
  REFERENCES canonical.restore_record (restore_id, tenant_id);
ALTER TABLE canonical.scope ADD FOREIGN KEY (containment, tenant_id)
  REFERENCES canonical.restore_record (restore_id, tenant_id);
ALTER TABLE canonical.scope_config ADD FOREIGN KEY (restore_ref, tenant_id)
  REFERENCES canonical.restore_record (restore_id, tenant_id);
ALTER TABLE canonical.permission_revision ADD FOREIGN KEY (restore_ref, tenant_id)
  REFERENCES canonical.restore_record (restore_id, tenant_id);
ALTER TABLE canonical.session ADD FOREIGN KEY (ended_by_restore, tenant_id)
  REFERENCES canonical.restore_record (restore_id, tenant_id);

RESET ROLE;

GRANT SELECT, INSERT, UPDATE, DELETE ON canonical.unresolved_copy TO upms_core;
GRANT SELECT, INSERT, UPDATE, DELETE ON upms_meta.restore_state TO upms_core;
