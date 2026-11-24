"""Structured task checkpoint payloads (D4 §§5.2, 12.2)."""
from __future__ import annotations

import hashlib
import hmac
import json

from . import canonical
from .errors import UpmsError
from .ids import is_id

TEXT_LISTS = ("open_questions", "blockers", "next_steps")
REF_LISTS = ("decision_refs", "obligation_refs", "artifact_refs")
FIELDS = {"task_ref", "objective", "confirmed_work", "task_state", *TEXT_LISTS, *REF_LISTS}


def _strings(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) and v for v in value)


def prefix(fields: dict) -> bytes:
    """Validate and encode the authored fields, leaving the commit watermark to the committer."""
    if set(fields) != FIELDS:
        raise UpmsError("capture_rejected", reason="checkpoint_fields")
    task, objective, state = (fields[k] for k in ("task_ref", "objective", "task_state"))
    if (not isinstance(task, str) or not 1 <= len(task) <= 128 or not isinstance(objective, str)
            or state not in ("open", "closed") or not all(_strings(fields[k]) for k in TEXT_LISTS + REF_LISTS)):
        raise UpmsError("capture_rejected", reason="checkpoint_fields")
    entries = fields["confirmed_work"]
    if not isinstance(entries, list):
        raise UpmsError("capture_rejected", reason="confirmed_work")
    work = []
    for entry in entries:
        if (not isinstance(entry, dict) or set(entry) - {"text", "evidence_refs"}
                or not isinstance(entry.get("text"), str) or not _strings(entry.get("evidence_refs", []))):
            raise UpmsError("capture_rejected", reason="confirmed_work")
        refs = entry.get("evidence_refs", [])
        work.append({"text": entry["text"], "evidence_refs": refs})
    try:
        # Check decoded strings too, so JSON escaping cannot mask an existing never-store rule.
        from .capture import _never_store

        def check_strings(value):
            if isinstance(value, str):
                _never_store(value)
            elif isinstance(value, dict):
                for item in value.values():
                    check_strings(item)
            elif isinstance(value, list):
                for item in value:
                    check_strings(item)

        document = {**fields, "confirmed_work": work}
        check_strings(document)
        return canonical.dumps(document)[:-1]
    except UnicodeEncodeError:
        raise UpmsError("capture_rejected", reason="invalid_utf8") from None


def record_references(txn, revision, fields):
    """Index local record identities from authored citations, without decoding their text later."""
    candidates = {ref for field in REF_LISTS for ref in fields[field] if is_id(ref)}
    candidates.update(ref for work in fields["confirmed_work"] for ref in work.get("evidence_refs", []) if is_id(ref))
    if candidates:
        txn.conn.execute(
            "INSERT INTO canonical.checkpoint_reference (tenant_id, commit_position, committed_at,"
            " child_revision, parent_ref) SELECT tenant_id, %s, %s, %s, revision_id FROM canonical.record"
            " WHERE tenant_id = %s AND revision_id = ANY(%s) AND revision_id <> %s",
            (txn.position, txn.committed_at, revision, txn.tenant_id, sorted(candidates), revision))


def suffix(position: int) -> bytes:
    return b',"watermark_position":%d}' % position


def task_key(committer, scope: str, task: str) -> bytes:
    """A scoped equality key for the checkpoint lookup, stable across credential replacement."""
    return hmac.digest(committer.content_key(), canonical.dumps(["checkpoint", scope, task]), hashlib.sha256)


def attributed(conn, caller, text: bytes, *, witness: str, session: str | None, check=None) -> tuple[str, dict]:
    """Qualify the author's work statements under the reader's current eligibility."""
    from . import authz

    payload = json.loads(text)
    author = witness if session is None else f"session:{session}"
    for work in payload["confirmed_work"]:
        if check is not None:
            check()
        refs = work["evidence_refs"]
        if not refs or not all(is_id(ref) and authz.readable(conn, caller, ref) for ref in refs):
            work["claimed_by"] = author
    return author, payload


def latest(conn, committer, store, *, caller, scope: str, task_ref: str) -> dict | None:
    """Read the latest checkpoint at this snapshot under the ordinary read evaluation."""
    from . import authz, reads

    row = conn.execute(
        "SELECT e.revision_id, e.witness_principal, e.session_id"
        " FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
        " WHERE e.tenant_id = %s AND r.home_scope = %s AND e.channel = 'task_checkpoint'"
        " AND e.checkpoint_task_key = %s ORDER BY e.commit_position DESC LIMIT 1",
        (committer.tenant_id, scope, task_key(committer, scope, task_ref))).fetchone()
    if row is None or not authz.readable(conn, caller, row[0]):
        return None
    revision, witness, session = row
    target = reads.target(conn, caller, committer.tenant_id, revision)
    _, payload = attributed(conn, caller, reads._text(committer, store, target), witness=witness, session=session)
    return {"revision_id": revision, "payload": payload}


def latest_rows(conn, tenant, scopes, position, eligible, task_hmac=None, *, check):
    """Select the first eligible revision in each task's descending history."""
    selected = set()
    for task, rev, scope, author, session, commit in conn.execute(
            "SELECT e.checkpoint_task_key, e.revision_id, r.home_scope, e.witness_principal, e.session_id,"
            " e.commit_position FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
            " WHERE e.tenant_id = %s AND r.home_scope = ANY(%s) AND e.channel = 'task_checkpoint'"
            " AND e.checkpoint_task_key IS NOT NULL AND e.commit_position <= %s"
            " AND (%s::bytea IS NULL OR e.checkpoint_task_key = %s)"
            " ORDER BY r.home_scope, e.checkpoint_task_key, e.commit_position DESC",
            (tenant, scopes, position, task_hmac, task_hmac)):
        check()
        key = scope, bytes(task)
        if key not in selected and eligible(rev):
            selected.add(key)
            yield rev, scope, author, session, commit


def project(conn, committer, store, caller, revision, *, check):
    """Return the display document and its supporting revisions. The cut stays internal."""
    from . import authz, reads

    target = reads.target(conn, caller, committer.tenant_id, revision)
    author, document = attributed(conn, caller, reads._text(committer, store, target),
                                  witness=target.witness, session=target.session_id, check=check)
    cut = document.pop("watermark_position")
    sources = [revision]

    def shown(refs):
        visible = []
        for ref in refs:
            check()
            if is_id(ref) and authz.deleted_link(conn, caller, ref):
                visible.append("input deleted")
            elif is_id(ref) and authz.readable(conn, caller, ref):
                visible.append(ref)
                sources.append(ref)
        return visible

    for field in REF_LISTS:
        document[field] = shown(document[field])
    for work in document["confirmed_work"]:
        check()
        work["evidence_refs"] = shown(work["evidence_refs"])
        if "claimed_by" in work:
            work["status"] = f"claimed by {author}"
    return cut, {"author": author, **document}, list(dict.fromkeys(sources))
