SET LOCAL ROLE upms_owner;

CREATE TABLE canonical.opening (
    revision_id     text PRIMARY KEY REFERENCES canonical.record,
    tenant_id       text NOT NULL REFERENCES upms_meta.tenant,
    commit_position bigint NOT NULL,
    committed_at    timestamptz NOT NULL,
    span_plan       bytea,
    opened_position bigint,
    reason          text NOT NULL DEFAULT 'queued' CHECK (reason IN
        ('queued', 'disk_reserve', 'kms', 'payload', 'check_failed', 'restore_unresolved', 'unknown')),
    FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.record (revision_id, tenant_id),
    CHECK ((span_plan IS NULL AND opened_position > commit_position) IS TRUE
        OR (span_plan IS NOT NULL AND opened_position IS NULL))
);
CREATE INDEX opening_waiting ON canonical.opening (tenant_id, commit_position) WHERE opened_position IS NULL;
GRANT SELECT, INSERT, UPDATE, DELETE ON canonical.opening TO upms_core;

CREATE VIEW canonical.open_span AS
    SELECT s.revision_id, s.tenant_id, s.span_no, s.byte_start, s.byte_end, s.source_class, s.language,
           s.script, s.language_confidence, s.notation, s.origin_ref, s.analysis_generation,
           s.language_detection, s.language_deferred, s.language_retry_at, s.language_corrected,
           coalesce(o.opened_position, s.commit_position) AS commit_position,
           coalesce(o.committed_at, s.committed_at) AS committed_at
    FROM canonical.span s
    LEFT JOIN canonical.opening o USING (tenant_id, revision_id)
    WHERE o.revision_id IS NULL OR o.opened_position IS NOT NULL;

GRANT SELECT ON canonical.open_span TO upms_core;
GRANT SELECT (revision_id, span_no, tenant_id, commit_position, byte_start, byte_end,
              source_class, language, script, language_confidence, notation, analysis_generation)
    ON canonical.open_span TO upms_worker;

RESET ROLE;
