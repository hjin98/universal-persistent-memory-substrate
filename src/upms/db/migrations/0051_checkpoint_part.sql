SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.span ADD COLUMN checkpoint_part text
    CHECK (checkpoint_part IN ('retained', 'reference_list'));

-- Only the old checkpoint writers used these notation values. The channel distinguishes
-- an unmarked checkpoint from an ordinary span when deciding retrieval eligibility.
CREATE OR REPLACE VIEW canonical.open_span AS
    SELECT s.revision_id, s.tenant_id, s.span_no, s.byte_start, s.byte_end, s.source_class, s.language,
           s.script, s.language_confidence, CASE WHEN legacy.part IS NULL THEN s.notation END AS notation,
           s.origin_ref, s.analysis_generation,
           s.language_detection, s.language_deferred, s.language_retry_at, s.language_corrected,
           coalesce(o.opened_position, s.commit_position) AS commit_position,
           coalesce(o.committed_at, s.committed_at) AS committed_at,
           coalesce(s.checkpoint_part, legacy.part) AS checkpoint_part,
           (e.channel IS DISTINCT FROM 'task_checkpoint' OR
            coalesce(s.checkpoint_part, legacy.part) IS NOT DISTINCT FROM 'retained') AS retrieval_eligible
    FROM canonical.span s
    LEFT JOIN canonical.opening o USING (tenant_id, revision_id)
    LEFT JOIN canonical.event e USING (tenant_id, revision_id)
    CROSS JOIN LATERAL (SELECT CASE s.notation WHEN 'checkpoint_retrieval_v1' THEN 'retained'
                                               WHEN 'checkpoint_reference_list_v1' THEN 'reference_list' END) legacy(part)
    WHERE o.revision_id IS NULL OR o.opened_position IS NOT NULL;

REVOKE SELECT (notation) ON canonical.open_span FROM upms_worker;
GRANT SELECT (checkpoint_part, retrieval_eligible) ON canonical.open_span TO upms_worker;

RESET ROLE;
