"""Structured task checkpoint payloads (D4 §§5.2, 12.2)."""
from __future__ import annotations

import hashlib
import hmac
import json
from datetime import datetime
from typing import NamedTuple

from . import canonical
from .errors import UpmsError
from .ids import is_id

TEXT_LISTS = ("open_questions", "blockers", "next_steps")
REF_LISTS = ("decision_refs", "obligation_refs", "artifact_refs")
DELETED = "input deleted"
FIELDS = {"task_ref", "objective", "confirmed_work", "task_state", *TEXT_LISTS, *REF_LISTS}
RETAINED = "retained"
REFERENCE_LIST = "reference_list"


def retrieval_span(alias="s"):
    return f"{alias}.retrieval_eligible"


def _strings(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) and v for v in value)


def task_name(value):
    if value is not None:
        if not isinstance(value, str) or not 1 <= len(value) <= 128 or "\x00" in value:
            raise UpmsError("plan_invalid", reason="task_ref")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            raise UpmsError("plan_invalid", reason="task_ref") from None
    return value


def prefix(fields: dict) -> bytes:
    """Validate and encode the authored fields, leaving the commit watermark to the committer."""
    return encode(fields)[0]


def encode(fields: dict):
    """Encode the canonical prefix and locate the reference members, including empty lists."""
    if set(fields) != FIELDS:
        raise UpmsError("capture_rejected", reason="checkpoint_fields")
    task, objective, state = (fields[k] for k in ("task_ref", "objective", "task_state"))
    if (task_name(task) is None or not isinstance(objective, str) or state not in ("open", "closed")
            or not all(_strings(fields[k]) for k in TEXT_LISTS + REF_LISTS)):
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
    from .capture import screen_fields

    document = {**fields, "confirmed_work": work}
    screen_fields(document)
    raw, omissions = bytearray(), []

    def object_parts(obj, *, work_entry=False):
        raw.extend(b"{")
        for index, (field, value) in enumerate(sorted(obj.items())):
            if index:
                raw.extend(b",")
            start = len(raw)
            raw.extend(canonical.dumps(field) + b":")
            if field == "confirmed_work":
                raw.extend(b"[")
                for n, entry in enumerate(value):
                    if n:
                        raw.extend(b",")
                    object_parts(entry, work_entry=True)
                raw.extend(b"]")
            else:
                raw.extend(canonical.dumps(value))
            if field in REF_LISTS or (work_entry and field == "evidence_refs"):
                omissions.append((start, len(raw)))
        raw.extend(b"}")

    object_parts(document)
    return bytes(raw[:-1]), omissions


def sections(start, end, omissions):
    """Partition a byte range. Omitted parts still belong to the canonical payload."""
    for lo, hi in omissions:
        if hi <= start:
            continue
        if lo >= end:
            break
        if start < lo:
            yield start, lo, True
        left, start = max(lo, start), min(end, hi)
        yield left, start, False
    if start < end:
        yield start, end, True


def record_references(txn, revision, fields):
    """Retain canonical links for author-only deletion accounting."""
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


class Row(NamedTuple):
    revision: str
    scope: str
    author: str
    session: str | None
    commit: int
    committed_at: datetime
    task: tuple[str, bytes]


def latest_rows(conn, tenant, scopes, position, load, eligible, task_hmac=None, *, principal, check):
    """The latest eligible checkpoint of each task, by any author, and the latest one that ``principal``
    wrote for any of these tasks (D4 §§11.1, 12.2).

    Each is the first eligible row of a descending history. ``load`` judges the next rows of all undecided
    histories in one step, and the steps double: neither many tasks nor many hidden rows ask one by one."""
    histories, own = {}, []
    for task, rev, scope, author, session, commit, at in conn.execute(
            "SELECT e.checkpoint_task_key, e.revision_id, r.home_scope, e.witness_principal, e.session_id,"
            " e.commit_position, e.committed_at FROM canonical.event e JOIN canonical.record r"
            " USING (tenant_id, revision_id)"
            " WHERE e.tenant_id = %s AND r.home_scope = ANY(%s) AND e.channel = 'task_checkpoint'"
            " AND e.checkpoint_task_key IS NOT NULL AND e.commit_position <= %s"
            " AND (%s::bytea IS NULL OR e.checkpoint_task_key = %s)"
            " ORDER BY r.home_scope, e.checkpoint_task_key, e.commit_position DESC",
            (tenant, scopes, position, task_hmac, task_hmac)):
        check()
        row = Row(rev, scope, author, session, commit, at, (scope, bytes(task)))
        histories.setdefault(row.task, []).append(row)
        if author == principal:
            own.append(row)
    own.sort(key=lambda row: row.commit, reverse=True)
    pending, latest = {**histories, None: own}, {}
    start, size = 0, 1
    while pending:
        load([row.revision for rows in pending.values() for row in rows[start:start + size]])
        for task, rows in list(pending.items()):
            found = next((row for row in rows[start:start + size] if eligible(row.revision)), None)
            if found is not None:
                latest[task] = found
            if found is not None or len(rows) <= start + size:
                del pending[task]
        start, size = start + size, size * 2
    return {task: latest[task] for task in histories if task in latest}, latest.get(None)


def reference_lists(document):
    """Each list of references as ``(holder, field)``, in reading order."""
    yield from ((work, "evidence_refs") for work in document["confirmed_work"])
    yield from ((document, field) for field in REF_LISTS)


def own_words(ref) -> bool:
    """Whether a projected reference is the author's own text: a file, a commit, a ticket. It proves nothing."""
    return not is_id(ref) and ref != DELETED


def project(conn, committer, store, caller, revision, *, check, target=None, authored=False):
    """Return the display document and its supporting revisions. The cut stays internal."""
    from . import reads

    if target is None:
        target = reads.target(conn, caller, committer.tenant_id, revision)
    return reads._text(committer, store, target,
                       lambda text: _shown(conn, caller, target, revision, text, check, authored=authored),
                       step=getattr(conn, "step", None))


def _shown(conn, caller, target, revision, text, check, *, authored=False):
    from . import authz

    author = target.witness if target.session_id is None else f"session:{target.session_id}"
    document = json.loads(text)
    cut = document.pop("watermark_position")
    sources = [revision]
    lists = list(reference_lists(document))
    if authored:
        for holder, field in lists:
            check()
            # History has only the author's words. Claim status must also be
            # independent of the record references that history withholds.
            refs = [ref if ref != DELETED else f'"{ref}"' for ref in holder[field] if not is_id(ref)]
            if field == "evidence_refs":
                holder.update(claimed_by=author, status=f"claimed by {author}")
            if refs:
                holder[field] = refs
            else:
                del holder[field]
        return cut, {"author": author, **document}, sources
    identities, deleted = set(), set()
    for holder, field in lists:
        for ref in holder[field]:
            check()
            if is_id(ref):
                identities.add(ref)
    check()
    readable = authz.readable_revisions(conn, caller, identities, deleted=deleted)
    check()

    def shown(refs):
        visible = []
        for ref in refs:
            check()
            if not is_id(ref):          # judged by its form alone, so it tells nothing about any record
                visible.append(ref if ref != DELETED else f'"{ref}"')      # no text passes for the mark
            elif ref in deleted:
                visible.append(DELETED)
            elif ref in readable:
                visible.append(ref)
                sources.append(ref)
        return visible

    for holder, field in lists:
        check()
        refs = shown(holder[field])
        if field == "evidence_refs" and (not refs or not all(map(is_id, refs))):
            holder["claimed_by"] = author
            holder["status"] = f"claimed by {author}"
        holder[field] = refs
    return cut, {"author": author, **document}, list(dict.fromkeys(sources))
