"""The restore gap and tier availability on assembled inspection surfaces (D-123)."""
from datetime import timezone

import psycopg

from . import authz, similarity
from .db.serving import is_outage


class CoverageUnavailable(Exception):
    """Required restore coverage could not be read."""


def required(read, *args):
    try:
        return read(*args)
    except psycopg.Error as error:
        if is_outage(error):
            raise
        raise CoverageUnavailable() from None


def _utc(at):
    return at.astimezone(timezone.utc).isoformat()


def unproven_line(identity, start):
    """After a restore that could not prove its log is complete (D4 §14.4 step 4, core §12.7)."""
    return _gap_line(identity, True, start, None)


def _gap_line(identity, unproven, start, end, count=1):
    restore = f"(restore {identity})" if count == 1 else f"({count} gaps, latest restore {identity})"
    if unproven:
        return (f"records committed after {_utc(start)} may be missing, including deletions, restrictive controls"
                f" and objections {restore}")
    if end is None:
        return f"records committed after {_utc(start)} may be missing; gap end unknown {restore}"
    if count == 1:
        return f"records committed between {_utc(start)} and {_utc(end)} may be missing {restore}"
    return (f"records committed in {count} gaps between {_utc(start)} and {_utc(end)} may be missing"
            f" (latest restore {identity})")


def gap_lines(conn, tenant, *, record=None, individual=False):
    """Group applicable gaps by wording, except on owner status.

    An answer about one ``record`` (its logical identity or a revision) is outside a gap if the record is an
    independent capture and began after that restore. Other answers can rest on older records and carry the line.
    A proven archive restore of a build before schema 19 recorded no gap. Its copy entry has the archive's time."""
    groups = {}
    for identity, unproven, lower, upper in conn.execute(
            "SELECT r.restore_id, r.proof = 'unproven_acknowledged',"
            " coalesce(lower(r.unproven_interval), lower(r.gap_interval), c.archive_time),"
            " upper(r.gap_interval)"
            " FROM canonical.restore_record r LEFT JOIN canonical.unresolved_copy c USING (restore_id, tenant_id)"
            " WHERE r.tenant_id = %(tenant)s AND (r.proof = 'unproven_acknowledged' OR NOT isempty(r.gap_interval)"
            "  OR (r.gap_interval IS NULL AND c.archive_time IS NOT NULL))"
            " AND (%(record)s::text IS NULL OR EXISTS (SELECT 1 FROM canonical.record p"
            "  LEFT JOIN canonical.event e USING (revision_id, tenant_id) WHERE p.tenant_id = r.tenant_id"
            "  AND p.logical_id IN (SELECT logical_id FROM canonical.record WHERE tenant_id = %(tenant)s"
            "   AND (logical_id = %(record)s OR revision_id = %(record)s))"
            "  AND (p.commit_position <= r.commit_position OR e.channel IS DISTINCT FROM 'direct_entry'"
            "   OR EXISTS (SELECT 1 FROM canonical.ancestry_edge a WHERE a.tenant_id = p.tenant_id"
            "              AND a.child_revision = p.revision_id)"
            "   OR EXISTS (SELECT 1 FROM canonical.declaration d WHERE d.tenant_id = p.tenant_id"
            "              AND d.revision_id = p.revision_id AND d.referent_ref IS NOT NULL))))"
            " ORDER BY r.commit_position, r.restore_id",
            {"tenant": tenant, "record": record}):
        end = None if unproven or upper is None or upper <= lower else upper
        wording = (unproven, end is None)
        group = identity if individual else wording
        _, _, start, latest_end, count = groups.get(group, (identity, unproven, lower, end, 0))
        groups[group] = (identity, unproven, min(start, lower), max(latest_end, end) if end is not None else None,
                         count + 1)
    return [_gap_line(*gap) for gap in groups.values()]


def tiers(conn, tenant, scopes):
    """A targeted read may run with E0 alone. Each other tier reports its own publication."""
    if conn.execute("SELECT 1 FROM canonical.restore_record WHERE tenant_id = %s LIMIT 1",
                    (tenant,)).fetchone() is None:
        return None
    state = {"fidelity": "available", "E0": "available", "A": "unavailable"}
    for tier in ("e1", "e2"):
        ready, = conn.execute(f"SELECT count(*) FROM serving.{tier}_ready WHERE tenant_id = %s"
                              " AND scope_id = ANY(%s)", (tenant, scopes)).fetchone()
        state[tier.upper()] = "available" if scopes and ready == len(set(scopes)) else "unavailable"
    from . import embedding
    if scopes and set(scopes) <= similarity.ready_scopes(conn, tenant, embedding.served(tenant)):
        state["A"] = "available"
    return state


def missing_reference(conn, tenant, identity, kind):
    row = conn.execute("SELECT restore_id FROM canonical.restore_record WHERE tenant_id = %s"
                       " AND EXISTS (SELECT 1 FROM jsonb_array_elements(missing_references) AS gap(value)"
                       " WHERE gap.value->>'ref' = %s AND NOT gap.value ? 'control')"
                       " ORDER BY commit_position DESC LIMIT 1", (tenant, identity)).fetchone()
    return f"{kind} missing since restore {row[0]}" if row else None


def replacement_needed(conn, tenant, control, identity):
    """Only a still-needed, absent redaction replacement can carry this gap."""
    return conn.execute(
        "SELECT 1 FROM canonical.control c WHERE c.tenant_id = %(tenant)s AND c.revision_id = %(control)s"
        " AND c.control_kind = 'redaction' AND c.state = 'applied' AND c.replacement_ref = %(ref)s"
        " AND NOT EXISTS (SELECT 1 FROM canonical.record WHERE tenant_id = c.tenant_id AND revision_id = %(ref)s)"
        " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone WHERE tenant_id = c.tenant_id"
        "                 AND logical_or_revision_id = %(ref)s)"
        " AND NOT EXISTS (SELECT 1 FROM canonical.control later WHERE later.tenant_id = c.tenant_id"
        "                 AND later.control_kind = 'redaction' AND later.state = 'applied'"
        "                 AND later.target_refs @> jsonb_build_array(%(ref)s::text))",
        {"tenant": tenant, "control": control, "ref": identity}).fetchone() is not None


def redaction_gap(conn, tenant, caller, control, original, identity):
    # The event supplies the inherited scope and restrictions. The control's owner is also
    # the replacement's owner. History has already checked that the caller can read the control.
    proof = conn.execute(
        "SELECT original.restriction_tags FROM canonical.record original JOIN canonical.record decision"
        " ON decision.tenant_id = original.tenant_id AND decision.home_scope = original.home_scope"
        " WHERE original.tenant_id = %s AND original.revision_id = %s AND original.kind = 'event'"
        " AND decision.revision_id = %s", (tenant, original, control)).fetchone()
    if proof is None or not authz.tags_allow(caller, proof[0]):
        return None
    while later := conn.execute("SELECT revision_id, replacement_ref FROM canonical.control WHERE tenant_id = %s"
                                " AND control_kind = 'redaction' AND state = 'applied'"
                                " AND target_refs @> jsonb_build_array(%s::text)", (tenant, identity)).fetchone():
        control, identity = later
        if not authz.readable(conn, caller, control):
            return None
    if not replacement_needed(conn, tenant, control, identity):
        return None
    binding = {"ref": identity, "control": control}
    row = conn.execute(
        "SELECT r.restore_id, gap.value, gap.lost FROM canonical.restore_record r"
        " CROSS JOIN LATERAL (SELECT value, false AS lost FROM jsonb_array_elements(r.replacements_not_recovered)"
        " UNION ALL SELECT value, true FROM jsonb_array_elements(r.missing_references)) gap"
        " WHERE r.tenant_id = %s AND gap.value @> %s::jsonb ORDER BY r.commit_position DESC LIMIT 1",
        (tenant, psycopg.types.json.Jsonb(binding))).fetchone()
    if row is None or not authz.tags_allow(caller, row[1].get("restriction_tags", ())):
        return None
    outcome = "missing since restore" if row[2] else "not recovered at restore"
    return f"cleaned text {outcome} {row[0]}"
