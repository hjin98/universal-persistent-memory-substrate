"""The restore gap and tier availability on assembled inspection surfaces (D-123)."""
from datetime import timezone

import psycopg

from . import similarity


class CoverageUnavailable(Exception):
    """Required restore coverage could not be read."""


def required(read, *args, retry_query_cancel=False):
    try:
        return read(*args)
    except psycopg.Error as error:
        if retry_query_cancel and isinstance(error, psycopg.errors.QueryCanceled):
            raise
        raise CoverageUnavailable() from None


def gap_lines(conn, tenant, *, limit=None):
    lines = []
    for identity, lower, upper in conn.execute(
            "SELECT restore_id, lower(gap_interval), upper(gap_interval) FROM canonical.restore_record"
            " WHERE tenant_id = %s AND gap_interval IS NOT NULL AND NOT isempty(gap_interval)"
            " ORDER BY commit_position, restore_id LIMIT %s", (tenant, limit)):
        start = lower.astimezone(timezone.utc).isoformat()
        if upper is None:
            lines.append(f"records committed after {start} may be missing; gap end unknown (restore {identity})")
        else:
            end = upper.astimezone(timezone.utc).isoformat()
            lines.append(f"records committed between {start} and {end} may be missing (restore {identity})")
    return lines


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
                       " AND missing_references @> jsonb_build_array(jsonb_build_object('ref', %s::text))"
                       " ORDER BY commit_position DESC LIMIT 1", (tenant, identity)).fetchone()
    return f"{kind} missing since restore {row[0]}" if row else None
