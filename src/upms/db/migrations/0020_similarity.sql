SET LOCAL ROLE upms_owner;

DO $$
DECLARE prior name;
BEGIN
  SELECT conname INTO STRICT prior FROM pg_constraint
    WHERE conrelid = 'canonical.segment'::regclass AND contype = 'c'
      AND pg_get_constraintdef(oid) LIKE '%scope_id IS NULL%';
  EXECUTE format('ALTER TABLE canonical.segment DROP CONSTRAINT %I', prior);
END
$$;
ALTER TABLE canonical.segment
  ADD CHECK (scope_id IS NULL OR
             (first_position IS NOT NULL AND first_position > 0
              AND covered_watermark >= first_position - 1
              AND index_key_version IS NOT NULL AND index_key_version > 0));
CREATE INDEX segment_a_published ON canonical.segment
  (tenant_id, scope_id, embedding_version, covered_watermark)
  WHERE tier = 'A' AND state = 'published';

CREATE TABLE serving.a_body (LIKE serving.e1_body INCLUDING ALL);
CREATE TABLE serving.a_rebuild (LIKE serving.e1_rebuild INCLUDING ALL);
CREATE TABLE serving.a_ready (
  tenant_id text NOT NULL,
  scope_id text NOT NULL,
  embedding_version text NOT NULL,
  PRIMARY KEY (tenant_id, scope_id, embedding_version)
);
CREATE TABLE serving.a_rewrite (
  tenant_id text NOT NULL,
  scope_id text NOT NULL,
  segment_id text NOT NULL,
  PRIMARY KEY (tenant_id, segment_id)
);
REVOKE INSERT, UPDATE, DELETE ON serving.a_ready, serving.a_rebuild, serving.a_rewrite FROM upms_worker;
REVOKE SELECT ON serving.a_rewrite FROM upms_worker;
REVOKE UPDATE ON serving.a_body FROM upms_worker;
GRANT INSERT, UPDATE ON serving.a_ready, serving.a_rebuild TO upms_core;
GRANT INSERT, DELETE ON serving.a_rewrite TO upms_core;
GRANT INSERT, DELETE, UPDATE (segment_id) ON serving.a_body TO upms_core;

RESET ROLE;
