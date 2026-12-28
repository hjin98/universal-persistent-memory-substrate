"""Backfill whole-mention lookup keys, including keys from before Unicode comparison."""
from . import capture, coordination, reads
from .errors import UpmsError


# V2 collapsed spellings such as C and C#. Reindex from the sealed declaration.
OLD_KEY = (" AND (d.mention_key IS NULL OR octet_length(d.mention_key) = 32"
           " OR (octet_length(d.mention_key) = 33 AND substring(d.mention_key for 1) = '\\x01'::bytea))")


def backfill(committer, after=None, *, limit=32):
    """Index one background batch. Null keys never bring legacy rows into foreground lookup."""
    tenant = committer.tenant_id
    with reads.read_snapshot(committer.conninfo) as conn:
        rows = conn.execute(
            "SELECT d.revision_id, d.declaration_no, d.sealed FROM canonical.declaration d"
            " JOIN canonical.record r USING (tenant_id, revision_id)"
            " JOIN canonical.scope s ON s.tenant_id = r.tenant_id AND s.scope_id = r.home_scope"
            " WHERE d.tenant_id = %s AND d.declaration_kind = 'referent'"
            + OLD_KEY +
            " AND s.containment IS NULL AND (d.revision_id, d.declaration_no) > (%s, %s)"
            " AND EXISTS (SELECT 1 FROM canonical.key_inventory k WHERE k.tenant_id = d.tenant_id"
            " AND k.subject_ref = d.revision_id AND k.key_kind = 'unit_data' AND k.state = 'live')"
            " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = d.tenant_id"
            " AND t.logical_or_revision_id = d.revision_id)"
            " ORDER BY d.revision_id, d.declaration_no LIMIT %s", (tenant, *(after or ("", -1)), limit)).fetchall()
        if not rows:
            return None
        key = committer.content_key()
        updates = []
        for revision, number, sealed in rows:
            try:
                doc = coordination._open(conn, committer, revision, f"declaration:{number}", sealed)
            except UpmsError:
                continue  # try the row again on a later pass
            updates.append((capture.mention_digest(key, capture.mention_words(doc.get("mention") or "")),
                            tenant, revision, number))

    if updates:
        def index_batch(txn):
            with txn.conn.cursor() as cur:
                cur.executemany(
                    "UPDATE canonical.declaration d SET mention_key = %s"
                    " WHERE d.tenant_id = %s AND d.revision_id = %s AND d.declaration_no = %s"
                    + OLD_KEY +
                    " AND EXISTS (SELECT 1 FROM canonical.record r"
                    " JOIN canonical.scope s ON s.tenant_id = r.tenant_id AND s.scope_id = r.home_scope"
                    " WHERE r.tenant_id = d.tenant_id AND r.revision_id = d.revision_id"
                    " AND s.containment IS NULL)", updates)

        committer.internal(index_batch)
    return rows[-1][:2]
