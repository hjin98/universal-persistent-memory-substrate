SET LOCAL ROLE upms_owner;

-- Replacement admission reserves bytes until the stage is consumed or expired.
-- Legacy stages complete or expire at startup. Redactions carry no reservation.
ALTER TABLE upms_meta.lifecycle_stage
  ADD COLUMN reserved_scope text,
  ADD COLUMN reserved_bytes bigint CHECK (reserved_bytes > 0),
  ADD CHECK ((reserved_scope IS NULL) = (reserved_bytes IS NULL)),
  ADD FOREIGN KEY (reserved_scope, tenant_id) REFERENCES canonical.scope (scope_id, tenant_id);

CREATE INDEX lifecycle_stage_reserved_scope ON upms_meta.lifecycle_stage (reserved_scope)
  WHERE reserved_scope IS NOT NULL;

RESET ROLE;
