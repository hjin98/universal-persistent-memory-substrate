-- A preview reference is published as delivery evidence, including recovery envelopes.
SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.release
  ADD COLUMN deletion_preview_ref text,
  ADD FOREIGN KEY (deletion_preview_ref, tenant_id) REFERENCES canonical.result_record (result_id, tenant_id);
CREATE INDEX release_deletion_preview ON canonical.release
  (tenant_id, deletion_preview_ref, principal, session_id)
  WHERE deletion_preview_ref IS NOT NULL;

RESET ROLE;
