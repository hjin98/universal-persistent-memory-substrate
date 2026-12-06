-- Release history is append-only for all service roles. The offline
-- migration/restore account retains its separate database ownership.
REVOKE UPDATE, DELETE, TRUNCATE ON canonical.release FROM upms_core, upms_worker, upms_backup;
REVOKE UPDATE ON canonical.ancestry_edge FROM upms_core;

SET LOCAL ROLE upms_owner;

-- Exposed-to-session edges have a structured parent ref outside the
-- revision graph. Ordinary revision edges must stay acyclic.
CREATE FUNCTION canonical.check_ancestry_cycle() RETURNS trigger
LANGUAGE plpgsql AS $fn$
BEGIN
  IF NEW.edge_kind = 'exposed_to_session_releases' THEN
    RETURN NEW;
  END IF;

  -- The tenant fence serializes canonical writers, including concurrent
  -- edge insertions. Take the same row lock for standalone edge writes.
  PERFORM 1 FROM upms_meta.committer WHERE tenant_id = NEW.tenant_id FOR UPDATE;
  IF EXISTS (
    WITH RECURSIVE ancestors(revision) AS (
      SELECT NEW.parent_ref
      UNION
      SELECT e.parent_ref FROM canonical.ancestry_edge e JOIN ancestors a
        ON e.child_revision = a.revision
       WHERE e.tenant_id = NEW.tenant_id AND e.edge_kind <> 'exposed_to_session_releases'
    )
    SELECT 1 FROM ancestors WHERE revision = NEW.child_revision
  ) THEN
    RAISE check_violation USING MESSAGE = 'cyclic revision ancestry';
  END IF;
  RETURN NEW;
END
$fn$;

CREATE TRIGGER ancestry_cycle BEFORE INSERT ON canonical.ancestry_edge
  FOR EACH ROW EXECUTE FUNCTION canonical.check_ancestry_cycle();

-- These refer to the settings effective at evaluation, without rewriting
-- older records whose effective configuration was never recorded.
ALTER TABLE canonical.plan ADD COLUMN configuration_revision jsonb;
ALTER TABLE canonical.processing ADD COLUMN configuration_revision jsonb;
ALTER TABLE canonical.scope_config ADD COLUMN applied_by text,
  ADD FOREIGN KEY (applied_by, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id);

CREATE FUNCTION canonical.bind_evaluation_configuration() RETURNS trigger
LANGUAGE plpgsql AS $fn$
DECLARE
  at_position bigint;
  evaluated_scopes jsonb;
BEGIN
  IF TG_TABLE_NAME = 'plan' THEN
    at_position := NEW.commit_position;
    evaluated_scopes := NEW.fields->'scopes';
  ELSE
    SELECT m.snapshot_position, jsonb_build_array(r.home_scope)
      INTO STRICT at_position, evaluated_scopes
      FROM canonical.input_manifest m JOIN canonical.record r ON r.tenant_id = m.tenant_id
     WHERE m.tenant_id = NEW.tenant_id AND m.manifest_id = NEW.input_manifest_ref
       AND r.revision_id = NEW.revision_id;
  END IF;

  NEW.configuration_revision := jsonb_build_object(
    'instance', (SELECT max(revision_no) FROM canonical.instance_config
                  WHERE tenant_id = NEW.tenant_id AND commit_position <= at_position),
    'scopes',   (SELECT coalesce(jsonb_object_agg(scope_id, revision_no), '{}'::jsonb)
                   FROM (SELECT DISTINCT ON (scope_id) scope_id, revision_no
                           FROM canonical.scope_config
                          WHERE tenant_id = NEW.tenant_id AND commit_position <= at_position
                            AND evaluated_scopes ? scope_id
                          ORDER BY scope_id, revision_no DESC) as revisions));
  RETURN NEW;
END
$fn$;

CREATE TRIGGER bind_plan_configuration BEFORE INSERT ON canonical.plan
  FOR EACH ROW EXECUTE FUNCTION canonical.bind_evaluation_configuration();
CREATE TRIGGER bind_processing_configuration BEFORE INSERT ON canonical.processing
  FOR EACH ROW EXECUTE FUNCTION canonical.bind_evaluation_configuration();

RESET ROLE;
