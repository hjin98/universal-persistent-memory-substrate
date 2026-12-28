"""Explicit coordination, key offers and decision integrity (D4 §12.1)."""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import unicodedata
from contextlib import ExitStack, nullcontext, suppress
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from functools import cache
from itertools import batched, combinations, takewhile

from cryptography.exceptions import InvalidTag
from psycopg.types.json import Jsonb
from psycopg.types.range import TimestamptzRange

from . import embedding, label_index
from . import authz, bcp47, canonical, capture, crypto, lexical, release, rendering, sessions
from .committer import YieldCapture, request_ref
from .delivery import escape, render
from .errors import UpmsError
from .ids import is_id, new_id
from .index_jobs import ensure_scope_index_key

KINDS = ("decision", "commitment", "blocker", "ownership_claim", "interface_agreement")
CLOSED = ("superseded", "fulfilled", "released", "withdrawn")
# The half of D4 §11.1's fixed notice that every agent answer with coordination content carries.
STATUS_NOTICE = "A status change or conflict that you cannot read may also exist."
RECORD_FIELDS = {"scope", "kind", "key", "value", "due", "supersedes", "decision",
                 "key_offer_ref", "key_choice", "marks", "restriction_tags", "declarations", "expected_revision"}
CLOSE_FIELDS = {"scope", "revision", "expected_revision", "to_status", "receipt_ref", "marks",
                "restriction_tags", "declarations"}


def normalized(label):
    return " ".join(unicodedata.normalize("NFKC", label).casefold().split())


def edit_distance(left, right, *, check=None):
    """Levenshtein distance, with an early exit outside the supported bound."""
    if abs(len(left) - len(right)) > 2:
        return 3
    previous = range(len(right) + 1)
    for i, char in enumerate(left, 1):
        if check is not None:
            check()
        row = [i]
        for j, other in enumerate(right, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j - 1] + (char != other)))
        if min(row) > 2:
            return 3
        previous = row
    return previous[-1]


def similarity_criterion(left, right, *, check=None, label_score=None):
    a, b = normalized(left), normalized(right)
    if not a or not b:
        return None
    if a == b:
        return "normalized_equality"
    if edit_distance(a, b, check=check) <= 2:
        return "edit_distance"
    if set(re.findall(r"[^\W_]+", a)) & set(re.findall(r"[^\W_]+", b)):
        return "shared_tokens"
    if label_score is not None:
        if check is not None:
            check()
        score = label_score(a, b)
        if check is not None:
            check()
        if score >= embedding.LABEL_THRESHOLD:
            return "label_embedding"
    return None


def similar(left, right, *, check=None, label_score=None):
    return similarity_criterion(left, right, check=check, label_score=label_score) is not None


def _label_vectors(conn, committer, *, preparing=False):
    if getattr(committer, "label_model", None) is None:
        return lambda key: ()
    cache = {}

    def get(key):
        if key.revision not in cache:
            cache[key.revision] = label_index.load(conn, committer, key, preparing=preparing)
        return cache[key.revision]

    return get


def _invalid(reason):
    return UpmsError("plan_invalid", reason=reason)


def _string(value, reason, limit=256):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or "\x00" in value:
        raise _invalid(reason)
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise _invalid(reason) from None
    capture._never_store(value)
    return value


def _utc(value):
    """A stored time as UTC ISO 8601 (D4 §5.1), whatever the database session's time zone."""
    return None if value is None else value.astimezone(timezone.utc).isoformat()


def _time(value, reason):
    try:
        date = datetime.fromisoformat(value)
        if date.utcoffset() is not None:
            return date
    except (ValueError, TypeError, OverflowError):
        pass
    raise _invalid(reason)


def _key_input(value):
    if isinstance(value, str):
        return {"label": _string(value, "key")}
    if isinstance(value, dict) and set(value) == {"system", "identifier"}:
        return {k: _string(v, "key") for k, v in value.items()}
    if isinstance(value, dict) and set(value) == {"label", "language"} and bcp47.is_well_formed(value["language"]):
        language = value["language"].lower()
        capture._never_store(language)
        return {"label": _string(value["label"], "key"), "language": language}
    if isinstance(value, dict) and set(value) == {"key_id"} and is_id(value["key_id"]):
        return value
    raise _invalid("key")


def _open(conn, committer, revision, purpose, sealed):
    row = conn.execute(
        "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
        " WHERE tenant_id = %s AND key_kind = 'unit_data' AND subject_ref = %s AND state = 'live'",
        (committer.tenant_id, revision)).fetchone()
    if row is None:
        raise UpmsError("payload_unavailable", reason="key")
    def lease():
        key, at = committer.unwrap_with_time(row[0], row[1], revision, bytes(row[2]), row[3])
        return lexical.Lease(key, crypto.KeyCache.expires_at(at))

    try:
        return lexical.open_copy(lease, committer.key_cache.clock, committer.tenant_id, revision, purpose,
                                 bytes(sealed), json.loads, step=getattr(conn, "step", None))
    except (crypto.ScopeKeyAbsent, ValueError, InvalidTag):
        raise UpmsError("payload_unavailable", reason="integrity") from None


@dataclass(frozen=True)
class Key:
    key_id: str
    revision: str
    scope: str
    system: str | None
    identifier: str
    labels: dict

    def public(self):
        out = {"key_id": self.key_id, "labels": dict(self.labels)}      # one Key serves many records
        if self.system is not None:
            out.update(system=self.system, identifier=self.identifier)
        return out

    def terms(self):
        return [*self.labels.values(), self.identifier]


def _entries(conn, committer, key_ids):
    return {key_id: entry for key_id, *entry in conn.execute(
        "SELECT key_id, revision_id, scope, system, sealed FROM canonical.key_registry_entry"
        " WHERE tenant_id = %s AND key_id = ANY(%s)", (committer.tenant_id, key_ids))}


def _key(conn, committer, key_id, entry):
    rev, scope, system, sealed = entry
    doc = _open(conn, committer, rev, "registry", sealed)
    return Key(key_id, rev, scope, system, doc["identifier"], doc["labels"])


def load_key(conn, committer, caller, key_id):
    entry = _entries(conn, committer, [key_id]).get(key_id)
    if entry is None or not authz.readable(conn, caller, entry[0]):
        return None
    return _key(conn, committer, key_id, entry)


def checks(conn, committer, caller, revisions, key_ids):
    """``authz.readable`` and ``load_key`` for many records at once, for an explicit or proactive caller: whether
    the caller may use one of ``revisions``, and the key of one of ``key_ids``, which is opened once."""
    entries = _entries(conn, committer, key_ids)
    readable = authz.readable_revisions(
        conn, caller, {*revisions, *(entry[0] for entry in entries.values())} - {None})

    @cache
    def opened(key_id):
        entry = entries.get(key_id)
        return _key(conn, committer, key_id, entry) if entry is not None and entry[0] in readable else None

    def key(key_id):
        if (found := opened(key_id)) is not None:
            _use_again(found.revision)
        return found

    return readable.__contains__, key


def _use_again(revision):
    """Asked before each use of a key that was opened for an earlier record: no removal reached it since, and its
    time still runs (D4 §15, Amendment 21)."""
    crypto.check_read(revision)
    crypto.check()


def _identifier_digest(key, scope, system, identifier):
    return hmac.digest(key, canonical.dumps(["coordination-key", scope, system, identifier]), "sha256")[:16]


def rekey_scope(txn, scope, version, lease):
    """Rekey canonical registry lookups in the exact-tier cutover transaction."""
    rows = txn.conn.execute(
        "SELECT key_id, revision_id, system, sealed FROM canonical.key_registry_entry"
        " WHERE tenant_id=%s AND scope=%s AND identifier_hmac IS NOT NULL AND index_key_version<>%s",
        (txn.tenant_id, scope, version)).fetchall()
    clock = txn._committer.key_cache.clock
    for identity, revision, system, sealed in rows:
        doc = _open(txn.conn, txn._committer, revision, "registry", sealed)
        digest = _identifier_digest(lease.use(clock), scope, system, doc["identifier"])
        txn.conn.execute("UPDATE canonical.key_registry_entry SET identifier_hmac=%s, index_key_version=%s"
                         " WHERE tenant_id=%s AND key_id=%s", (digest, version, txn.tenant_id, identity))


def _new_key(txn, caller, scope, key, choice, *, classes, tags, identity=None):
    label = _string(choice.get("label"), "key_choice")
    language = choice.get("language")
    if set(choice) != {"label", "language"} or not bcp47.is_well_formed(language):
        raise _invalid("key_choice")
    language = language.lower()
    capture._never_store(language)
    system, identifier = key.get("system"), key.get("identifier", label)
    key_id, version, wrapped, wrapper = ensure_scope_index_key(txn, scope)
    index_key, _ = txn._committer.unwrap_with_time(key_id, version, scope, bytes(wrapped), wrapper, cache=False)
    digest = _identifier_digest(index_key, scope, system, identifier)
    existing = txn.conn.execute(
        "SELECT key_id FROM canonical.key_registry_entry WHERE tenant_id = %s AND scope = %s"
        " AND system IS NOT DISTINCT FROM %s AND identifier_hmac = %s",
        (txn.tenant_id, scope, system, digest)).fetchone()
    # A system-of-record identifier denotes the same key on repeated use.
    if existing and system is not None:
        found = load_key(txn.conn, txn._committer, caller, existing[0])
        if found is None:
            raise UpmsError("not_found_or_unauthorized")
        return found
    if existing:
        raise UpmsError("revision_conflict", reason="duplicate_key")
    key_id = identity or new_id()
    doc = {"identifier": identifier, "labels": {language: label}}
    payload_bytes = len(canonical.dumps(doc))
    capture._quota(txn.conn, scope, payload_bytes)
    _record(txn, key_id, scope, caller, classes, tags, kind="key_registry_entry")
    txn.insert("key_registry_entry", {
        "key_id": key_id, "revision_id": key_id, "scope": scope, "system": system, "identifier_hmac": digest, "index_key_version": version,
        "payload_bytes": payload_bytes, "sealed": txn.seal(key_id, scope, "registry", doc)})
    return Key(key_id, key_id, scope, system, identifier, doc["labels"])


def _declarations(conn, caller, args):
    declarations = args.get("declarations")
    capture.check_declarations(declarations, required=caller.session_id is not None)
    capture.check_declaration_referents(conn, caller, declarations)
    return declarations or []


def _classes(txn, caller, args, text):
    marks = capture.parse_marks(args.get("marks", []))
    if caller.session_id is None:
        if marks:
            raise _invalid("marks")
        return ["R"]          # CLI JSON input has no observed typing mode (I-72).
    runs = capture._note_runs(text.encode("utf-8"), marks) if marks else []
    if not all(capture._on_boundary(text.encode("utf-8"), boundary) for run in runs
               for boundary in (run.byte_start, run.byte_end)):
        raise UpmsError("capture_rejected", reason="input_mode_marks")
    inherited = capture.released_classes(txn.conn, txn.tenant_id, caller.session_id, txn.position)
    return sorted({"M", *inherited, *(run.source_class for run in runs)})


def _tags(args):
    tags = args.get("restriction_tags", [])
    if not isinstance(tags, list):
        raise _invalid("restriction_tags")
    return sorted({_string(tag, "restriction_tags", 128) for tag in tags})


def _record(txn, revision, scope, caller, classes, tags, *, kind="coordination"):
    txn.insert("record", {"revision_id": revision, "logical_id": new_id(), "kind": kind,
                          "home_scope": scope, "owner": caller.principal, "schema_version": 1,
                          "source_classes": classes, "restriction_tags": tags})


def _ancestry_and_declarations(txn, revision, scope, caller, declarations):
    if caller.session_id is not None:
        release.exposure_edge(txn, revision, caller.session_id)
    for no, d in enumerate(declarations):
        capture.store_declaration(txn, revision, scope, no, d)


def _basis(conn, caller, decider, refs):
    if not isinstance(refs, list):
        raise UpmsError("basis_invalid", reason="not_exact_revision")

    def readable_basis(reader, ref):
        if authz.readable(conn, reader, ref):
            return True
        inspector = replace(reader, route="inspection")
        if not authz.readable(conn, inspector, ref):
            return False
        tenant, = conn.execute("SELECT tenant_id FROM canonical.record WHERE revision_id = %s",
                               (ref,)).fetchone()
        return any(authz.readable(conn, inspector, act)
                   for _, act in withdrawn_basis(conn, tenant, [ref]))

    interpretation = False
    for ref in refs:
        if not is_id(ref):
            raise UpmsError("basis_invalid", reason="not_exact_revision")
        row = conn.execute("SELECT kind FROM canonical.record WHERE revision_id = %s", (ref,)).fetchone()
        if row is None:
            for revision, in conn.execute("SELECT revision_id FROM canonical.record WHERE logical_id = %s", (ref,)):
                if authz.readable(conn, caller, revision):
                    raise UpmsError("basis_invalid", reason="not_exact_revision")
        if row is None or not readable_basis(caller, ref) or (
                decider != caller.principal and not readable_basis(authz.Caller(decider), ref)):
            raise UpmsError("basis_invalid", reason="absent_or_unreadable")
        interpretation |= row[0] == "rendering"
    return interpretation


def _decision(txn, caller, args):
    decision = args.get("decision")
    allowed = {"status", "decision_kind", "decider", "authority_basis_ref", "purpose", "effective_interval",
               "basis_records", "exposure_ref"}
    if not isinstance(decision, dict) or set(decision) - allowed:
        raise _invalid("decision")
    status, kind = decision.get("status"), decision.get("decision_kind")
    if status == "validated":
        raise UpmsError("validated_not_accepted")
    if kind not in ("outcome", "inquiry", "external") or kind == "external" and status != "reported":
        raise UpmsError("decision_kind_unsupported")
    if status not in ("reported", "recorded"):
        raise _invalid("decision_status")
    decider = decision.get("decider", caller.principal)
    if not is_id(decider):
        raise _invalid("decider")
    if status == "recorded" and decider != caller.principal:
        raise UpmsError("forbidden")
    basis = decision.get("basis_records")
    interpretation = _basis(txn.conn, caller, decider, basis)
    if interpretation and status == "recorded":
        raise UpmsError("basis_invalid", reason="interpretation")
    interval = decision.get("effective_interval")
    if not isinstance(interval, list) or len(interval) != 2:
        raise _invalid("effective_interval")
    lower, upper = (_time(v, "effective_interval") if v is not None else None for v in interval)
    if lower is not None and upper is not None and lower >= upper:
        raise _invalid("effective_interval")
    exposure = _decision_exposure(txn, caller, status, decision.get("exposure_ref"))
    authority = decision.get("authority_basis_ref")
    if not is_id(authority):
        raise _invalid("authority_basis_ref")
    return ({"decision_kind": kind, "decision_status": status, "decider": decider,
             "authority_basis_ref": authority, "effective_interval": TimestamptzRange(lower, upper),
             "basis_records": basis, "exposure_ref": exposure},
            {"purpose": _string(decision.get("purpose"), "purpose", 4096), "interpretation_basis": interpretation})


# A content-bearing receipt can still carry no memory.
_VIEW_ITEMS = (" AND (released_revisions <> '[]'::jsonb"
               " OR released_hub_lines <> '[]'::jsonb)")
_BEGUN_SEND = "rr.state IN ('sending', 'sent', 'uncertain', 'aborted')"


def _decision_exposure(txn, caller, status, supplied):
    if caller.session_id is not None:
        group = sessions.group_of(txn.conn, caller.session_id, txn.position, txn.tenant_id)
        refs = release.releases_covered(txn.conn, group, txn.position - 1, txn.tenant_id)
        content = txn.conn.execute(
            "SELECT 1 FROM canonical.release r JOIN canonical.release_right rr USING (tenant_id, release_id)"
            " WHERE r.tenant_id = %s AND r.release_id = ANY(%s) AND entry_kind = 'content'"
            + _VIEW_ITEMS + " AND " + _BEGUN_SEND + " LIMIT 1", (txn.tenant_id, refs)).fetchone()
        if content is not None:
            return f"releases:{group}@{txn.position}"
    elif supplied is not None:
        refs = [supplied] if isinstance(supplied, str) else supplied
        if isinstance(refs, list) and refs and all(is_id(x) for x in refs):
            matches = dict(txn.conn.execute(
                "SELECT r.release_id, " + _BEGUN_SEND + " FROM canonical.release r"
                " JOIN canonical.release_right rr USING (tenant_id, release_id)"
                " WHERE r.tenant_id = %s AND r.principal = %s"
                " AND r.session_id IS NULL AND r.commit_position < %s AND entry_kind = 'content'"
                " AND r.release_id = ANY(%s)" + _VIEW_ITEMS, (txn.tenant_id, caller.principal, txn.position, refs)))
            if matches.keys() == set(refs) and any(matches.values()):
                return json.dumps(refs, separators=(",", ":"))
    if status == "recorded" or supplied is not None and caller.session_id is None:
        raise UpmsError("exposure_required")
    return None


def _can_close(conn, caller, revision, owner, session):
    rights = authz.rights_on(conn, caller, revision)
    author = caller.principal == owner and caller.session_id == session
    return "c" in rights or author and "w" in rights


def _target(conn, tenant, caller, revision):
    if (not is_id(revision) or not authz.readable(conn, caller, revision)
            or rendering.inactive(conn, tenant, [revision])):
        raise UpmsError("not_found_or_unauthorized")
    row = conn.execute(
        "SELECT scope, author, session_id, status, key_ref, coord_kind FROM canonical.coordination"
        " WHERE tenant_id = %s AND revision_id = %s", (tenant, revision)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    return row


def _act(txn, caller, revision, target, status, applied, receipt, transmitter):
    txn.insert("coordination_action", {
        "revision_id": revision, "target_ref": target, "requested_status": status,
        "applied": applied, "receipt_ref": receipt, "session_id": caller.session_id,
        "transmitter_identity": transmitter})
    if applied:
        txn.conn.execute("UPDATE canonical.coordination SET status = %s WHERE revision_id = %s AND tenant_id = %s",
                         (status, target, txn.tenant_id))


def _revision_conflict(conn, tenant, caller, revision):
    row = conn.execute(
        "SELECT revision_id FROM canonical.coordination_action WHERE tenant_id = %s"
        " AND target_ref = %s AND applied ORDER BY commit_position DESC LIMIT 1",
        (tenant, revision)).fetchone()
    active = row[0] if row is not None else revision
    fields = {"current_revision": active} if authz.readable(conn, caller, active) else {}
    return UpmsError("revision_conflict", **fields)


def _write(committer, caller, scope, request_id, operation, args, apply):
    # Encode malformed Unicode as an ASCII JSON value for the request binding,
    # while validations in apply still produce an ordinary stored refusal.
    wire = json.dumps(args, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    logical = {"scope": scope, "arguments_sha256": hashlib.sha256(wire.encode("ascii")).hexdigest()}
    if caller.session_id is not None:
        logical["session"] = caller.session_id
    with reads_snapshot(committer) as conn:
        result_scope = committer.result_scope_for(conn, caller.principal, scope)

    def authorize(txn):
        committer.check_open(scope)
        capture._authorize(txn.conn, caller, scope, txn.tenant_id)
        if caller.session_id is not None:
            capture._session_is_callers(txn.conn, caller, txn.tenant_id)

    def in_turn(txn):
        if committer.barrier_pending():
            raise YieldCapture                  # §16: a waiting barrier goes first, as before a capture
        return apply(txn)

    while True:
        try:
            return committer.commit(principal=caller.principal, request_id=request_id, operation=operation,
                                    logical_args=logical, result_scope=result_scope, authorize=authorize, apply=in_turn)
        except YieldCapture:
            committer.wait_for_barriers()


def reads_snapshot(committer):
    from .reads import read_snapshot

    return read_snapshot(committer.conninfo)


# The act that closed a record ``c``, if any. ``a.judge``: a tag, another owner, a control or a deletion can
# make it something else for a reader than for the store, so ``closed_for`` decides.
ACT = ("LEFT JOIN LATERAL (SELECT a.revision_id, a.requested_status, a.receipt_ref,"
       " cardinality(act.restriction_tags) > 0 OR act.owner <> %s"
       " OR EXISTS (SELECT 1 FROM canonical.control k WHERE k.tenant_id = a.tenant_id AND k.target_refs ? a.revision_id)"
       " OR EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = a.tenant_id"
       " AND t.logical_or_revision_id IN (act.revision_id, act.logical_id)) AS judge"
       " FROM canonical.coordination_action a JOIN canonical.record act USING (tenant_id, revision_id)"
       " WHERE a.target_ref = c.revision_id AND a.tenant_id = c.tenant_id AND a.applied"
       " AND (%s::bigint IS NULL OR a.commit_position <= %s) ORDER BY a.commit_position DESC LIMIT 1) a ON true")
# The record row of ``c``, looked up by identity: joined, the planner reads every record of the tenant for it.
RECORD = ("CROSS JOIN LATERAL (SELECT archive_state, source_classes FROM canonical.record"
          " WHERE tenant_id = c.tenant_id AND revision_id = c.revision_id OFFSET 0) r ")


CHECKED_ROWS = 256      # coordination records that are read and whose access is checked together


def pages(conn, tenant, scopes, caller, columns, *, bound=None, kind=None, revisions=None):
    """``columns`` of the active records of ``scopes`` in commit order, ``CHECKED_ROWS`` at a time (some can be
    archived and left out). A page is chosen by its identities first, so it looks up nothing of another."""
    after = -1, ""
    while True:
        page = conn.execute(
            "SELECT c.commit_position, c.revision_id, r.archive_state, " + columns +
            " FROM (SELECT * FROM canonical.coordination WHERE tenant_id = %s AND scope = ANY(%s)"
            " AND (%s::bigint IS NULL OR commit_position <= %s) AND (%s::text IS NULL OR coord_kind = %s)"
            " AND (%s::text[] IS NULL OR revision_id = ANY(%s)) AND (commit_position, revision_id) > (%s, %s)"
            " ORDER BY commit_position, revision_id LIMIT %s) c " + RECORD + ACT +
            " ORDER BY c.commit_position, c.revision_id",
            (tenant, list(scopes), bound, bound, kind, kind, revisions, revisions, *after, CHECKED_ROWS,
             caller.principal, bound, bound)).fetchall()
        yield [row[3:] for row in page if row[2] == "active"]
        if len(page) < CHECKED_ROWS:
            return
        after = page[-1][:2]


def closed_for(conn, caller, act, usable):
    """What an applied closing act does to its record for this reader (D4 §12.1): True, it gives the status.
    None, scope, right or tag exclude the act, also after its purge, and the record stands open. False, a
    control or a deletion withdrew an act that the reader may know of, and the record's line is withheld."""
    if usable(act):
        return True
    inspection = replace(caller, route="inspection")
    return False if authz.readable(conn, inspection, act) or authz.deleted_link(conn, inspection, act) else None


def _open_rows(conn, committer, caller, kind, candidates=None):
    from . import reads

    caller = replace(caller, route="proactive")
    scopes = reads.readable_scopes(conn, committer.tenant_id, caller)

    for page in pages(conn, committer.tenant_id, scopes, caller, "a.judge, c.revision_id, c.key_ref, c.author,"
                      " c.session_id, c.scope, a.revision_id", kind=kind, revisions=candidates):
        rows = [row[1:] for row in page if row[-1] is None or row[0]]
        usable, load = checks(conn, committer, caller, [ref for row in rows for ref in (row[0], row[-1])],
                              [row[1] for row in rows])
        for revision, key, author, session, scope, act in rows:
            if not usable(revision) or act is not None and closed_for(conn, caller, act, usable) is not None:
                continue
            labels = load(key)
            if labels is not None:
                yield revision, labels, author, session, scope


def offer_items(conn, committer, caller, kind, candidates):
    if not candidates:
        return
    rows = list(_open_rows(conn, committer, caller, kind, sorted(candidates)))
    if not rows:
        return
    position, = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                             (committer.tenant_id,)).fetchone()
    relations = {}
    for revision, key, author, session, scope in rows:
        if revision not in relations:           # one pass serves every offered record of a key
            relations.update(same_key_relations(conn, committer, replace(caller, route="proactive"), revision,
                                                [scope], position))
        relation, support = relations.get(revision, ({}, ()))
        classes, = conn.execute("SELECT source_classes FROM canonical.record WHERE tenant_id = %s"
                                " AND revision_id = %s", (committer.tenant_id, revision)).fetchone()
        _use_again(key.revision)
        item = {"revision_id": revision, "key": key.public(), "author": attribution(author, session),
                "kind": kind, "status": "open", "source_classes": sorted(classes)}
        item.update((name, relation[name]) for name in CONFLICT_FIELDS if relation.get(name))
        yield item, [revision, key.revision, *support], scope


def _prepare_offer(committer, caller, scope, request_id, args, processing):
    model = getattr(committer, "label_model", None)
    if model is None or processing is None or args.get("key_offer_ref") is not None:
        return frozenset(), None, False, None
    try:
        if set(args) - RECORD_FIELDS or args.get("kind") not in KINDS:
            return frozenset(), None, False, None
        tags = _tags(args)
        if not set(tags) <= embedding.SATISFIED_TAGS:
            return frozenset(), None, False, None
        key = _key_input(args.get("key"))
        if "label" not in key and "key_id" not in key:
            return frozenset(), None, False, None
        value = _string(args.get("value"), "value", capture.MAX_INLINE_BYTES)
        capture._limits(value.encode("utf-8"))
        with reads_snapshot(committer) as conn:
            tenant = committer.tenant_id
            committer.check_open(scope)
            capture._authorize(conn, caller, scope, tenant)
            if caller.session_id is not None:
                capture._session_is_callers(conn, caller, tenant)
            _declarations(conn, caller, args)
            if (embedding.policy(conn, tenant, scope) is None or conn.execute(
                    "SELECT 1 FROM canonical.idempotency WHERE tenant_id = %s AND principal = %s AND request_ref = %s",
                    (tenant, caller.principal, request_ref(committer.request_key, tenant, caller.principal, request_id))).fetchone()):
                return frozenset(), None, False, None
            vectors = _label_vectors(conn, committer, preparing=True)
            known = load_key(conn, committer, caller, key["key_id"]) if "key_id" in key else None
            if "key_id" in key and known is None:
                return frozenset(), None, False, None
            source = vectors(known) if known is not None else ()
            compared = {} if known is None else {known.revision: None, **label_index.stored(conn, committer, [known])}
    except crypto.KmsUnavailable:
        raise                   # it may pass before the commit, which would store the offer without the criterion
    except UpmsError:
        # The commit preserves validation and the three non-embedding criteria.
        return frozenset(), None, False, None
    # Every request-local fact is settled before any candidate is read, so no candidate,
    # perhaps one the caller later cannot read, decides whether the criterion applied or
    # which request reason is stored (F-I10B6-A01). Input-specific coverage travels
    # separately so release can suppress it when those inputs are no longer readable.
    if "label" in key:
        # A label request is embedded whatever the population holds (F-I10B6-C01).
        committer.require_free(caller.principal, request_id)
        try:
            # Nonessential embedding stops at the disk reserve, as background work does (D4 §16).
            if getattr(committer, "disk", None) is not None:
                committer.disk.require()
            source = (embedding.request_vector(model, processing, normalized(key["label"])),)
        except UpmsError as error:
            # Say so in the offer rather than silently dropping the criterion (F-C10B-R04).
            return frozenset(), error.fields.get("reason") or error.code, True, None
    try:
        with reads_snapshot(committer) as conn:
            vectors = _label_vectors(conn, committer, preparing=True)
            keys = [other for _, other, *_ in _open_rows(conn, committer, caller, args["kind"])]
            # By key: a record that takes a compared key before the commit is similar too (F-P42R-02).
            candidates = [(other.revision, vectors(other)) for other in keys]
            compared = {**label_index.stored(conn, committer, keys), **compared}
    except UpmsError:
        # A candidate the caller may read whose registry cannot be opened refuses the offer
        # before anything commits (F-I10B7-A01). Answering with every semantic match erased
        # would let that candidate decide which healthy candidates the offer names, and the
        # stored offer would keep that after the candidate became unreadable. Nothing is
        # recorded for the request, so a later attempt prepares afresh.
        raise
    missing = {revision for revision, vector in candidates if not vector}
    if known is not None and not source:
        missing.add(known.revision)
    return (frozenset(revision for revision, vector in candidates if label_index.matches(source, vector)),
            None, True, (compared, missing))


OFFER_TRIES = 5


class _ComparisonChanged(Exception):
    """A vector that this offer has not compared was published before its commit. It is prepared again (F-B33-07)."""


def _offer(txn, caller, scope, kind, key, semantic, tags, unevaluated=None, applicable=False, compared=None):
    known = None
    if "key_id" in key:
        known = load_key(txn.conn, txn._committer, caller, key["key_id"])
        if known is None:
            raise UpmsError("not_found_or_unauthorized")
        terms = known.terms()
    else:
        terms = [key.get("label", key.get("identifier"))]
    conn, committer = txn.conn, txn._committer
    semantic_enabled = (compared is not None and set(tags) <= embedding.SATISFIED_TAGS
                        and embedding.policy(conn, committer.tenant_id, scope) is not None
                        and (known is None or label_index.permitted(conn, committer, known)))
    rows, refs, similar_keys = list(_open_rows(conn, committer, caller, kind)), [], []
    # A write takes the reserved identities. So the deletion of what it created finds this offer's text also in an
    # archive from before the write.
    offer = {"scope": scope, "kind": kind, "key": key, "session_id": caller.session_id,
             "similar_open_records": refs, "similar_keys": similar_keys,
             "reserved": {"record": new_id(), "key": new_id()}}
    if compared is not None:
        digests, unavailable = compared
        keys = [other for _, other, *_ in rows] + ([known] if known is not None else [])
        stored = label_index.stored(conn, committer, keys)
        if semantic_enabled and any(digests.get(revision) != digest for revision, digest in stored.items()):
            raise _ComparisonChanged
        missing = {other.revision for other in keys if other.revision not in stored} | unavailable
        if missing_rows := [revision for revision, other, *_ in rows if other.revision in missing]:
            offer["uncompared_label_records"] = missing_rows
        if rows and known is not None and known.revision in missing:
            offer["named_label_uncompared_with"] = [revision for revision, *_ in rows]
    for revision, other, *_ in rows:
        if (any(similar(term, value) for term in terms for value in other.terms())
                or (semantic_enabled and other.revision in semantic and label_index.permitted(conn, committer, other))):
            refs.append(revision)
            similar_keys.append(other.revision)
    if unevaluated is not None:
        offer["criteria_unevaluated"] = [{"criterion": "label_embedding", "reason": unevaluated}]
    if applicable:
        offer["label_embedding_applicable"] = True
    return {"offer": offer}


def _load_offer(conn, committer, caller, offer_id, *, by_reference=False):
    refused = UpmsError("not_found_or_unauthorized") if by_reference else _invalid("key_offer")
    if not is_id(offer_id) or conn.execute(
            "SELECT 1 FROM canonical.idempotency WHERE tenant_id = %s AND principal = %s"
            " AND operation = 'record_coordination' AND result_ref = %s AND outcome = 'committed'",
            (committer.tenant_id, caller.principal, offer_id)).fetchone() is None:
        raise refused
    if by_reference and conn.execute(
            "SELECT 1 FROM canonical.release WHERE tenant_id = %s AND key_offer_ref = %s"
            " AND principal = %s AND session_id IS NOT DISTINCT FROM %s LIMIT 1",
            (committer.tenant_id, offer_id, caller.principal, caller.session_id)).fetchone() is None:
        raise refused
    offer = committer.open_result(conn, offer_id).get("offer")
    if offer is None or offer["session_id"] != caller.session_id:
        raise refused
    return offer


def _admit_offer(txn, caller, scope, kind, key, offer_id):
    offer = _load_offer(txn.conn, txn._committer, caller, offer_id)
    if (offer["scope"], offer["kind"], offer["key"]) != (scope, kind, key):
        raise _invalid("key_offer")
    current = {row[0] for row in _open_rows(txn.conn, txn._committer, caller, kind, offer["similar_open_records"])}
    pages = txn.conn.execute(
        "SELECT released_revisions FROM canonical.release WHERE tenant_id = %s AND key_offer_ref = %s"
        " AND principal = %s AND session_id IS NOT DISTINCT FROM %s AND entry_kind = 'content'",
        (txn.tenant_id, offer_id, caller.principal, caller.session_id)).fetchall()
    keys = {ref for ref, in txn.conn.execute(
        "SELECT revision_id FROM canonical.record WHERE tenant_id = %s AND kind = 'key_registry_entry'"
        " AND revision_id = ANY(%s)",
        (txn.tenant_id, [ref for (page,) in pages for ref in page]))}
    # A page's rows stand before its first key; a record it only names as a conflict was not offered yet.
    if not pages or not current <= {ref for (page,) in pages for ref in takewhile(lambda ref: ref not in keys, page)}:
        raise _invalid("key_offer_incomplete")
    if txn.conn.execute("SELECT 1 FROM upms_meta.restore_state s JOIN canonical.result_record r USING (tenant_id)"
                        " WHERE r.result_id = %s AND r.commit_position <= s.cut LIMIT 1", (offer_id,)).fetchone():
        return {**offer, "reserved": {}}    # a write that the restore lost may have used them (D4 §5.1)
    return offer


def _reserved(conn, offer, name):
    """The identity that the offer reserved for the record or key of its first write; a new one for a later write."""
    ref = offer.get("reserved", {}).get(name)       # an older offer has none
    if ref is None or conn.execute(
            "SELECT 1 FROM canonical.record WHERE revision_id = %s"
            " UNION ALL SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id = %s", (ref, ref)).fetchone():
        return new_id()
    return ref


def record(committer, caller, scope, request_id, args, transmitter, *, processing=None):
    _refuse_agent_tags(caller, args)
    for _ in range(OFFER_TRIES):
        with suppress(_ComparisonChanged):
            return _record_prepared(committer, caller, scope, request_id, args, transmitter, processing)
    # Nothing is stored for the request: which candidates changed must not decide a stored reason (F-I10B6-A01).
    raise UpmsError("processing_deferred", reason="comparison_changed")


def _record_prepared(committer, caller, scope, request_id, args, transmitter, processing):
    with committer.reading():
        semantic, unevaluated, applicable, compared = _prepare_offer(committer, caller, scope, request_id, args, processing)

    def apply(txn):
        if args.get("kind") in ("claim", "judgment", "objection"):
            raise UpmsError("unsupported_in_slice")
        if set(args) - RECORD_FIELDS or args.get("kind") not in KINDS:
            raise _invalid("coordination")
        declarations = _declarations(txn.conn, caller, args)
        kind, key = args["kind"], _key_input(args.get("key"))
        offer_id = args.get("key_offer_ref")
        value = _string(args.get("value"), "value", capture.MAX_INLINE_BYTES)
        capture._limits(value.encode("utf-8"))
        if offer_id is None:
            return _offer(txn, caller, scope, kind, key, semantic, _tags(args), unevaluated, applicable, compared)
        offer = _admit_offer(txn, caller, scope, kind, key, offer_id)
        choice = args.get("key_choice")
        if not isinstance(choice, dict) or len(choice) != 1:
            raise _invalid("key_choice")
        target = args.get("supersedes")
        operation, selected = next(iter(choice.items()))
        if operation == "supersede":
            if target is not None and target != selected:
                raise _invalid("key_choice")
            if not is_id(selected):
                raise UpmsError("not_found_or_unauthorized")
            target = selected
        prior = _target(txn.conn, txn.tenant_id, caller, target) if target is not None else None
        if prior is not None and (prior[0] != scope or prior[5] != kind):
            raise UpmsError("not_found_or_unauthorized")
        applied = prior is not None and _can_close(txn.conn, caller, target, prior[1], prior[2])
        if applied and (prior[3] != "open" or args.get("expected_revision", target) != target):
            raise _revision_conflict(txn.conn, txn.tenant_id, caller, target)
        if target is None and "expected_revision" in args:
            raise _invalid("expected_revision")
        classes, tags = _classes(txn, caller, args, value), _tags(args)
        if operation in ("reuse", "supersede"):
            key_id = prior[4] if operation == "supersede" else selected
            registry = load_key(txn.conn, committer, caller, key_id) if is_id(key_id) else None
            if registry is None or registry.scope != scope:
                raise UpmsError("not_found_or_unauthorized")
        elif operation == "new" and isinstance(selected, dict) and "key_id" not in key:
            registry = _new_key(txn, caller, scope, key, selected, classes=classes, tags=tags,
                                identity=_reserved(txn.conn, offer, "key"))
        else:
            raise _invalid("key_choice")
        if prior is not None and registry.key_id != prior[4]:
            raise _invalid("supersedes_key")
        due = _time(args["due"], "due") if args.get("due") is not None else None
        if kind == "decision":
            decision, protected = _decision(txn, caller, args)
        elif args.get("decision") is not None:
            raise _invalid("decision")
        else:
            decision, protected = {}, {}
        revision = _reserved(txn.conn, offer, "record")
        doc = {"value": value, **protected}
        payload_bytes = len(canonical.dumps(doc))
        capture._quota(txn.conn, scope, payload_bytes)
        if committer.disk is not None:
            disk_writes.enter_context(committer.disk.staging(payload_bytes + 64))
        _record(txn, revision, scope, caller, classes, tags)
        txn.insert("coordination", {
            "revision_id": revision, "coord_kind": kind, "key_ref": registry.key_id, "author": caller.principal,
            "scope": scope, "due": due, "supersedes": target if applied else None, "status": "open",
            "session_id": caller.session_id, "transmitter_identity": transmitter,
            "payload_bytes": payload_bytes, "sealed": txn.seal(revision, scope, "coordination", doc), **decision})
        _ancestry_and_declarations(txn, revision, scope, caller, declarations)
        # The offer repeats the text of the key, so it goes with the record and with the key (D4 §6.2).
        txn.conn.execute("UPDATE canonical.result_record SET related_revisions = related_revisions || %s"
                         " WHERE tenant_id = %s AND result_id = %s",
                         (Jsonb([revision, registry.revision]), txn.tenant_id, offer_id))
        if prior is not None:
            _act(txn, caller, revision, target, "superseded", applied, None, transmitter)
        txn.advance_epoch(scope)
        txn.outbox("coordination_recorded", [revision])
        return {"revision_id": revision, "key_id": registry.key_id, "status": "open",
                "conflict": prior is not None and not applied, "source_classes": classes}

    with (processing.capture() if processing is not None else nullcontext()), ExitStack() as disk_writes:
        return _write(committer, caller, scope, request_id, "record_coordination", args, apply)


def act(txn, caller, scope, target, status, applied, receipt, transmitter, classes, tags, declarations):
    """Record a change of a record's status, or the attempt as a conflict."""
    revision = new_id()
    _record(txn, revision, scope, caller, classes, tags)
    _act(txn, caller, revision, target, status, applied, receipt, transmitter)
    _ancestry_and_declarations(txn, revision, scope, caller, declarations)
    txn.advance_epoch(scope)
    txn.outbox("coordination_closed", [revision])
    return {"revision_id": revision, "target_ref": target, "status": status if applied else "conflict",
            "source_classes": classes}


def _refuse_agent_tags(caller, args):
    if caller.session_id is not None and args.get("restriction_tags", []) != []:
        raise _invalid("restriction_tags")


def close(committer, caller, scope, request_id, args, transmitter):
    _refuse_agent_tags(caller, args)
    def apply(txn):
        if set(args) - CLOSE_FIELDS:
            raise _invalid("argument")
        declarations = _declarations(txn.conn, caller, args)
        revision, status, receipt = (args.get(k) for k in ("revision", "to_status", "receipt_ref"))
        target_scope, owner, session, current, _, _ = _target(txn.conn, txn.tenant_id, caller, revision)
        if target_scope != scope:
            raise UpmsError("not_found_or_unauthorized")
        applied = _can_close(txn.conn, caller, revision, owner, session)
        if status not in CLOSED:
            raise _invalid("coordination_status")
        if applied and (current != "open" or args.get("expected_revision", revision) != revision):
            raise _revision_conflict(txn.conn, txn.tenant_id, caller, revision)
        if receipt is not None and (not is_id(receipt) or not authz.readable(txn.conn, caller, receipt)):
            raise UpmsError("not_found_or_unauthorized")
        return act(txn, caller, scope, revision, status, applied, receipt, transmitter,
                   _classes(txn, caller, args, ""), _tags(args), declarations)

    return _write(committer, caller, scope, request_id, "close_coordination", args, apply)


def attribution(principal, session):
    return principal if session is None else f"session:{session}"


def _vectors_incomplete(conn, committer, caller, kind, named, scopes, offer):
    """Keep the original limitation only for inputs still in the readable population."""
    live = (getattr(committer, "label_model", None) is not None
            and embedding.policy(conn, committer.tenant_id, offer["scope"]) is not None)
    if not live and not (offer.get("uncompared_label_records") or offer.get("named_label_uncompared_with")):
        return False
    rows = [row for row in _open_rows(conn, committer, caller, kind) if row[-1] in scopes]
    visible = {revision for revision, *_ in rows}
    if not visible:
        return False
    if visible.intersection(offer.get("uncompared_label_records", ())):
        return True
    vectors = _label_vectors(conn, committer)
    if live and any(not vectors(other) for _, other, *_ in rows):
        return True
    named_missing = not visible.isdisjoint(offer.get("named_label_uncompared_with", ()))
    if named is not None and (live or named_missing):
        known = load_key(conn, committer, caller, named)
        return known is not None and (named_missing or not vectors(known))
    return False


def _released_unevaluated(conn, committer, caller, offer, scopes):
    """An offer's unevaluated criteria as released now, under current eligibility.

    Stored reasons that do not depend on the population (the reserve, the lane, capture
    priority, the deadline, the label's length) are released as stored. The
    population-dependent `stored_vector_unavailable` needs either a still-eligible input
    from the original comparison or a current availability limit (F-B39-08, F-I10B5-A01)."""
    out = [entry for entry in offer.get("criteria_unevaluated") or []
           if entry.get("reason") != "stored_vector_unavailable"]
    if offer.get("label_embedding_applicable"):
        named = offer["key"].get("key_id") if isinstance(offer.get("key"), dict) else None
        if _vectors_incomplete(conn, committer, caller, offer["kind"], named, scopes, offer):
            out.append({"criterion": "label_embedding", "reason": "stored_vector_unavailable"})
    return out


def offer_result(delivery, server_key, caller, connection_id, process_id, offer_id=None, *, by_reference=False,
                 **options):
    """Open a stored offer, by default the one that a continuation names, and deliver it as one registered reader."""
    from . import tokens

    committer = delivery.committer
    if offer_id is None:
        offer_id = (tokens.verify(server_key, options["continuation"], kind="continuation", tenant=committer.tenant_id,
                                  principal=caller.principal, bind=caller.session_id).extra or {}).get("o")
    with committer.reading():
        with reads_snapshot(committer) as conn:
            offer = _load_offer(conn, committer, caller, offer_id, by_reference=by_reference)
        return _opened_offer(delivery, server_key, caller, connection_id, process_id, offer_id, offer,
                             by_reference=by_reference, **options)


def _opened_offer(delivery, server_key, caller, connection_id, process_id, offer_id, offer, *,
                  task_ref, max_content, continuation, by_reference):
    """Release a stored offer under current eligibility, recording each page as proof."""
    from . import reads, restore_coverage, tokens
    from .delivery import CLASS_LIMITS, DATA_NOTICE, Content, NothingFits, notice_page

    committer = delivery.committer
    tenant = committer.tenant_id
    scope = offer["scope"]
    with reads_snapshot(committer) as conn:
        scopes = reads.readable_scopes(conn, tenant, caller)
        authz.require_scope(conn, caller, scope, "r")
    task_args = {"task_ref": task_ref} if task_ref is not None else {}
    recovery = [{"tool": "upms_record_coordination",
                 "args": {"offer_ref": offer_id, "max_content": CLASS_LIMITS["recall"], **task_args}}]
    context = {**task_args, **({"offer_ref": offer_id} if by_reference else {})}
    if by_reference and max_content is not None:
        context["max_content"] = max_content
    start, expected = 0, None
    if continuation is not None:
        token = tokens.verify(server_key, continuation, kind="continuation", tenant=tenant,
                              principal=caller.principal, bind=caller.session_id)
        page = token.extra or {}
        if page.get("o") != offer_id or token.scopes != tuple(sorted(scopes)) or type(page.get("n")) is not int:
            raise UpmsError("position_unsatisfied", reason="token")
        start, expected = page["n"], page["f"]

    def build(bound, release_id):
        with reads_snapshot(committer) as conn:
            items = list(offer_items(conn, committer, caller, offer["kind"], set(offer["similar_open_records"])))
            unevaluated = _released_unevaluated(conn, committer, caller, offer, scopes)
            warnings = restore_coverage.required(restore_coverage.gap_lines, conn, tenant)
        items = [(item, refs) for item, refs, home in items if home in scopes]
        fingerprint = hashlib.sha256(canonical.dumps(
            [item for item, _ in items] + ([unevaluated] if unevaluated else []))).hexdigest()
        if expected is not None and fingerprint != expected:
            raise UpmsError("position_unsatisfied", reason="offer_projection_changed")
        total = len(items)

        def page(end, first=start, alone=False):
            last = end == total or alone
            notice = [STATUS_NOTICE] if caller.session_id is not None and (end > first or alone) else []
            token = None if last else tokens.issue(
                server_key, kind="continuation", tenant=tenant, principal=caller.principal, scopes=scopes,
                position=0, bind=caller.session_id, extra={"o": offer_id, "n": end, "f": fingerprint})
            rows = [item for item, _ in items[first:end]]
            counts = {"returned": len(rows), "total": total, "remaining": total - end}
            result = render({"key_offer": {"offer_id": offer_id, "similar_open_records": rows,
                                           "continuation_token": token, **counts, **({"notice": STATUS_NOTICE} if notice else {}),
                                           **({"criteria_unevaluated": unevaluated} if unevaluated else {}),
                                           **({"restore_coverage": warnings} if warnings else {})}})
            text = "\n".join([
                DATA_NOTICE, *notice, "Key offer. Similar keys are proposals.", *warnings,
                *(f"Not evaluated: {e['criterion']} ({e['reason']})." for e in unevaluated or ()),
                *(f"{r['revision_id']} {r['kind']} {r['status']} by {escape(r['author'])} {render(r['key'])};"
                  f" source classes {','.join(r['source_classes'])}"
                  + (f"; {conflicts}" if (conflicts := conflicts_text(r)) else "") for r in rows),
                reads.limitations(token is not None, "criteria not evaluated" if unevaluated else None)])
            return result, text, token, counts

        def validate(txn):
            live = list(offer_items(txn.conn, committer, caller, offer["kind"], set(offer["similar_open_records"])))
            current = [item for item, _, home in live if home in scopes]
            # Revalidate the released diagnostic too, under the release transaction's view.
            flag = _released_unevaluated(txn.conn, committer, caller, offer, scopes)
            current_print = hashlib.sha256(canonical.dumps(current + ([flag] if flag else []))).hexdigest()
            fresh = committer.open_result(txn.conn, offer_id).get("offer")
            if (fresh != offer or current_print != fingerprint
                    or restore_coverage.required(restore_coverage.gap_lines, txn.conn, tenant) != warnings):
                raise release.Reassemble()

        fit = reads.fit_page(delivery.sizer, bound, start, total, page)
        if fit is None:
            need = reads.first_page_size(delivery.sizer, total, lambda end: page(end, 0))
            row_size = reads.later_page_size(delivery.sizer, start, total, page)
            counts = {"returned": 0, "total": total, "remaining": total - start}
            alone = (notice_page(delivery.sizer, bound, page(start, alone=True), counts, validate=validate)
                     if caller.session_id is not None and start < total else None)
            raise NothingFits(recovery, counts, minimum=need, later_minimum=row_size, page=alone)
        end, (result, text, token, counts) = fit
        # Rows, then their keys, then the peers they name: _admit_offer reads the rows off this order.
        refs = list(dict.fromkeys(ref for part in (slice(1), slice(1, 2), slice(2, None))
                                  for _, sources in items[start:end] for ref in sources[part]))

        calls = [{"tool": "upms_record_coordination",
                  "args": {"continuation_token": token, **context}}] if token else []
        return Content(text, refs, "cut" if token else "complete", None, counts, calls, result=result,
                       key_offer_ref=offer_id, validate=validate)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id,
                         operation="record_coordination",
                         class_limit=CLASS_LIMITS["recall"] if caller.session_id else reads.NO_LIMIT,
                         max_content=max_content, task_ref=task_ref, scopes=scopes, home_scope=scope, build=build,
                         budget_key_offer_ref=offer_id)


LINE_RELATION_LIMIT = 8
LINE_DEPENDENCY_LIMIT = 64
VALUE_EXCERPT_BYTES = 240
CONFLICT_FIELDS = ("conflicts", "conflicts_omitted", "unknown_conflicts_omitted")


@dataclass(frozen=True)
class ProjectedRecord:
    revision: str
    content: dict
    sources: list[str]
    key_id: str
    key_revision: str
    key: Key | None
    scope: str
    value: str | None


@dataclass
class Relationships:
    conflicts: list[dict] = field(default_factory=list)
    duplicates: list[str] = field(default_factory=list)
    dependencies: dict[str, None] = field(default_factory=dict)
    conflicts_omitted: int = 0
    unknown_conflicts_omitted: int = 0
    more_possible_duplicates: bool = False

    def _support(self, refs):
        for ref in refs:
            self.dependencies[ref] = None

    def conflict(self, peer, author, reason, sources, *, unknown=False):
        self._support(sources)
        if len(self.conflicts) < LINE_RELATION_LIMIT:
            entry = {"revision_id": peer, "author": author, "reason": reason}
            if unknown:
                entry["state"] = "unknown: payload unavailable"
            self.conflicts.append(entry)
        else:
            self.conflicts_omitted += 1
            self.unknown_conflicts_omitted += int(unknown)

    def duplicate(self, peer, registry):
        if len(self.duplicates) < LINE_RELATION_LIMIT:
            self._support((peer, registry))
            self.duplicates.append(peer)
        else:
            self.more_possible_duplicates = True

    def project(self, content, sources, *, check=None):
        content["conflicts"] = self.conflicts
        for ref in self.dependencies:
            if check is not None:
                check()
            sources.append(ref)
        content["possible_duplicate_key"] = self.duplicates
        if self.conflicts_omitted:
            content["conflicts_omitted"] = self.conflicts_omitted
        if self.unknown_conflicts_omitted:
            content["unknown_conflicts_omitted"] = self.unknown_conflicts_omitted
        if self.more_possible_duplicates:
            content["more_possible_duplicates"] = True


def projection_rows(conn, committer, caller, scopes, position, when, eligible, revision=None, *, check, inspect=None,
                    deleted=None, same_key_as=None, prefetch=None):
    """Attributed record, conflict and duplicate-key fields with their supporting revisions; with
    ``same_key_as``, only of the records with that record's key and kind, and with no other support
    than their conflicts have. ``prefetch`` is told once of the listed records, their closing acts
    and their keys, before ``eligible`` is asked about them."""
    same_key_only = same_key_as is not None
    records = []
    rows = list(conn.execute(
            "SELECT c.revision_id, c.key_ref, c.coord_kind, c.due, c.author, c.session_id, c.sealed,"
            " c.decision_kind, c.decision_status, c.decider, c.authority_basis_ref, c.effective_interval,"
            " c.basis_records, c.scope, coalesce(a.requested_status, 'open'), a.revision_id, a.receipt_ref"
            " FROM canonical.coordination c " + ACT +
            " WHERE c.tenant_id = %s AND c.scope = ANY(%s) AND c.commit_position <= %s"
            " AND (a.revision_id IS NULL OR a.judge OR c.revision_id = %s)"
            " AND (NOT %s OR (c.key_ref, c.coord_kind) = (SELECT key_ref, coord_kind"
            " FROM canonical.coordination WHERE tenant_id = c.tenant_id AND revision_id = %s))"
            " ORDER BY c.commit_position DESC, c.revision_id",
            (caller.principal, position, position, committer.tenant_id, scopes, position, revision, same_key_only,
             same_key_as)))
    keys = {key_id: key for key_id, *key in conn.execute(
        "SELECT key_id, revision_id, system, sealed FROM canonical.key_registry_entry WHERE tenant_id = %s"
        " AND key_id = ANY(%s)", (committer.tenant_id, list({row[1] for row in rows})))}
    if prefetch is not None:
        prefetch([ref for row in rows for ref in (row[0], row[15]) if ref is not None]
                 + [key_rev for key_rev, _, _ in keys.values()])
    key_docs = {}
    for row in rows:
        check()
        rev, key_id, kind, due, principal, session, sealed, *decision = row
        d_kind, d_status, decider, authority, interval, basis, scope, status, action, receipt = decision
        key_row = keys.get(key_id)
        if key_row is None or not eligible(rev):
            continue
        if action is not None:
            closed = closed_for(conn, caller, action, eligible)
            if closed is None:
                status, action, receipt = "open", None, None
            elif not closed or rev != revision:
                continue
        key_rev, system, key_sealed = key_row
        key_visible = eligible(key_rev)
        key_deleted = not key_visible and deleted is not None and deleted(key_rev)
        if not key_visible and not key_deleted:
            continue
        author = attribution(principal, session)
        content = {"kind": kind, "author": author, "status": status,
                   "recorded": True, "due": _utc(due),
                   "overdue": kind == "commitment" and status == "open" and due is not None and due < when}
        if revision == rev:
            from .lifecycle import suppressed

            if suppressed(conn, committer.tenant_id, rev):
                content.update(status="suppressed", coordination_status=status)
        sources = [rev] if key_deleted else [rev, key_rev]
        if action is not None:
            sources.append(action)
        doc = None
        try:
            doc = _open(conn, committer, rev, "coordination", sealed)
        except UpmsError as error:
            if error.code != "payload_unavailable":
                raise
        if key_docs.get(key_rev) is not None:       # open the key of many records once
            _use_again(key_rev)
        elif key_rev not in key_docs:
            key_docs[key_rev] = None
            try:
                if not key_deleted:
                    key_docs[key_rev] = _open(conn, committer, key_rev, "registry", key_sealed)
            except UpmsError as error:
                if error.code != "payload_unavailable":
                    raise
        key_doc = key_docs[key_rev]
        key = Key(key_id, key_rev, scope, system, key_doc["identifier"], key_doc["labels"]) if key_doc else None
        value = doc["value"] if doc is not None else None
        if value is None or (key is None and not key_deleted):
            content["availability"] = "payload_unavailable"
        else:
            content.update(key="input deleted" if key_deleted else key.public(), value=value)
            if revision is None:
                excerpt = value[:VALUE_EXCERPT_BYTES].encode("utf-8")[:VALUE_EXCERPT_BYTES].decode(
                    "utf-8", errors="ignore")
                content["value"] = excerpt
                if excerpt != value:
                    content["value_truncated"] = True
        if kind == "commitment" and status == "fulfilled":
            if receipt is None:
                content["completion"] = f"claimed fulfilled by {author}"
            elif eligible(receipt):
                sources.append(receipt)
                content["completion"] = "fulfilled"
                content["receipt_ref"] = receipt
            else:
                content["completion"] = "fulfilled; receipt private"
        if d_status is not None:
            fields, shown = decision_projection(
                conn, committer.tenant_id, doc, inspect if inspect is not None else eligible,
                kind=d_kind, status=d_status, decider=decider, authority=authority, interval=interval, basis=basis,
                deleted=deleted, names=basis_names(caller) if rev == revision else 0)
            sources.extend(shown)
            content["decision"] = fields
        records.append(ProjectedRecord(rev, content, sources, rev if key_deleted else key_id,
                                       rev if key_deleted else key_rev, key, scope, value))

    relations = _relationships(records, check, revision,
                               label_vectors=None if same_key_only else _label_vectors(conn, committer),
                               same_key_only=same_key_only)

    for act, target, status, owner, session in conn.execute(
            "SELECT a.revision_id, a.target_ref, a.requested_status, r.owner, a.session_id"
            " FROM canonical.coordination_action a JOIN canonical.record r USING (tenant_id, revision_id)"
            " WHERE a.tenant_id = %s AND NOT a.applied AND a.commit_position <= %s"
            " AND r.home_scope = ANY(%s) ORDER BY a.commit_position, a.revision_id",
            (committer.tenant_id, position, scopes)):
        check()
        if not eligible(act) or not eligible(target):
            continue
        if target in relations:
            relations[target].conflict(act, attribution(owner, session), "unauthorized_" + status, (act,))
        if act in relations:
            target_owner = conn.execute(
                "SELECT author, session_id, key_ref FROM canonical.coordination WHERE revision_id = %s",
                (target,)).fetchone()
            if target_owner is not None:
                principal, session, key_ref = target_owner
                if eligible(key_ref):
                    relations[act].conflict(target, attribution(principal, session),
                                            "unauthorized_" + status, (target, key_ref))

    for row in records:
        check()
        if revision is not None and row.revision != revision:
            continue
        sources = [] if same_key_only else row.sources
        relations[row.revision].project(row.content, sources, check=check)
        yield row.revision, row.content, sources, row.scope


def same_key_relations(conn, committer, caller, revision, scopes, position, *, only=None, check=lambda: None):
    """The fields, with the conflicts this caller can read now, and every record that those conflicts
    rest on, named or only counted: of the open records that share a record's key and kind, or of
    ``only`` one record."""
    judged = {}

    def prefetch(refs):
        if len(refs) > 8:       # for fewer, one by one costs no more
            for batch in batched(refs, CHECKED_ROWS):
                readable = authz.readable_revisions(conn, caller, batch)
                judged.update((ref, ref in readable) for ref in batch)

    def eligible(ref):
        if ref not in judged:
            judged[ref] = authz.readable(conn, caller, ref) and not rendering.inactive(conn, committer.tenant_id, [ref])
        return judged[ref]

    return {ref: (fields, support) for ref, fields, support, _ in projection_rows(
        conn, committer, caller, scopes, position, datetime.now(timezone.utc), eligible, only,
        check=check, same_key_as=revision, prefetch=prefetch)}


def fewer_names(row, names):
    """The row with at most ``names`` conflicts and possible duplicates named; the counts keep the rest."""
    conflicts, duplicates = row.get("conflicts") or (), row.get("possible_duplicate_key") or ()
    out = dict(row)
    if rest := conflicts[names:]:
        out.update(conflicts=conflicts[:names], conflicts_omitted=row.get("conflicts_omitted", 0) + len(rest))
        if unknown := row.get("unknown_conflicts_omitted", 0) + sum("state" in peer for peer in rest):
            out["unknown_conflicts_omitted"] = unknown
    if duplicates[names:]:
        out.update(possible_duplicate_key=duplicates[:names], more_possible_duplicates=True)
    return out


def conflicts_text(row, names=LINE_RELATION_LIMIT):
    """A row's conflicts for a text rendering (D4 §§11.1, 12.1 item 4): how many, the first ``names``
    peers by reason and author, unknown ones apart, and where to read the rest. Empty without any."""
    row, named = fewer_names(row, names), {}
    conflicts, omitted = row.get("conflicts") or (), row.get("conflicts_omitted", 0)
    for peer in conflicts:
        label = peer["reason"] + (f" {peer['state']}" if "state" in peer else "")
        named.setdefault((label, peer["author"]), []).append(peer["revision_id"])
    if not conflicts and not omitted:
        return ""
    parts = [f"{label} {', '.join(peers)} by {escape(author)}" for (label, author), peers in named.items()]
    if omitted:
        unknown = row.get("unknown_conflicts_omitted", 0)
        parts.append(f"{omitted} more" + (f", {unknown} of them unknown" if unknown else "")
                     + ": upms_get_overview level L1")
    return f"conflicts: {len(conflicts) + omitted} ({'; '.join(parts)})"


def _relationships(records, check, revision=None, *, label_vectors=None, same_key_only=False):
    open_rows, relations = [], {}
    target = None
    for row in records:
        check()
        if revision is None or row.revision == revision:
            relations[row.revision] = Relationships()
        if row.content["status"] == "open":
            open_rows.append(row)
            if row.revision == revision:
                target = row
    if revision is None:
        pairs = combinations(open_rows, 2)
    elif target is not None:
        pairs = ((target, peer) for peer in open_rows if peer.revision != revision)
    else:
        return relations
    for first, second in pairs:
        check()
        kind = first.content["kind"]
        if kind != second.content["kind"]:
            continue
        same = first.key_id == second.key_id
        ownership = kind == "ownership_claim"
        unknown = not ownership and (first.value is None or second.value is None)
        first_rel, second_rel = relations[first.revision], relations.get(second.revision)
        if same and (ownership or unknown or first.value != second.value):
            first_rel.conflict(second.revision, second.content["author"], "same_key",
                               (second.revision, second.key_revision), unknown=unknown)
            if second_rel is not None:
                second_rel.conflict(first.revision, first.content["author"], "same_key",
                                    (first.revision, first.key_revision), unknown=unknown)
        key, other_key = first.key, second.key
        if not same_key_only and not same and key is not None and other_key is not None:
            if key.system is None and other_key.system is None and (
                    any(similar(a, b, check=check, label_score=None)
                        for a in key.labels.values() for b in other_key.labels.values())
                    or (label_vectors is not None and label_index.matches(label_vectors(key), label_vectors(other_key)))):
                first_rel.duplicate(second.revision, other_key.revision)
                if second_rel is not None:
                    second_rel.duplicate(first.revision, key.revision)
    return relations


AUTHORITY_UNAVAILABLE = "authority basis unavailable"


def decision_authority_text(fields):
    ref = fields["authority_basis_ref"]
    return f"authority basis {ref}" if ref != AUTHORITY_UNAVAILABLE else AUTHORITY_UNAVAILABLE


def decision_projection(conn, tenant, doc, eligible, *, kind, status, decider, authority, interval, basis,
                        deleted=None, names=0):
    """Publish the decision fields and the readable support for their qualifications. A read of the whole record
    lists up to ``names`` of the cited basis records, every one with None, and counts the rest, which stay among the
    record's sources. One that the reader may not know of is in none of these: the envelope says for each result
    that it covers only what they may read."""
    bounds = [_utc(x) for x in (interval.lower, interval.upper)]
    lower, upper = (bound if bound is not None else "open" for bound in bounds)
    effective = f"{interval.bounds[0]}{lower}, {upper}{interval.bounds[1]}"
    shown, labels = _decision_labels(conn, tenant, basis, kind, eligible)
    if is_id(authority) and eligible(authority) and (deleted is None or not deleted(authority)):
        shown.append(authority)
    else:
        authority = AUTHORITY_UNAVAILABLE
    fields = {"status": status, "kind": kind, "decider": decider, "authority_basis_ref": authority,
              "effective_interval": bounds, "labels": labels}
    if deleted is not None and any(deleted(ref) for ref in basis):
        labels.append("input deleted")
    if names != 0:
        cited = [link for ref in basis if (link := ref if eligible(ref) else "input deleted" if deleted is not None
                                           and deleted(ref) else None) is not None]
        if cited:
            fields["basis_records"] = cited[:names]
            shown += [ref for ref in cited if ref != "input deleted"]
        if names is not None and len(cited) > names:
            fields["basis_records_omitted"] = len(cited) - names
    if doc is not None:
        fields.update(purpose=doc["purpose"],
                      display=f"decided by {decider} under {authority} for {render(doc['purpose'])}, effective {effective}")
    return fields, shown


def basis_names(caller):
    return None if caller.session_id is None else LINE_RELATION_LIMIT      # a person reads the whole record (D4 §10.10)


def _decision_labels(conn, tenant, basis, kind, eligible):
    """One decision-status owner for hubs and targeted inspection.

    The basis kind and author withdrawal remain historical qualifications of the exact citation.
    """
    labels, sources = [], []
    for (ref,) in conn.execute(
            "SELECT revision_id FROM canonical.record WHERE tenant_id = %s AND revision_id = ANY(%s)"
            " AND kind = 'rendering' ORDER BY revision_id", (tenant, basis)):
        if eligible(ref):
            labels.append("cites an interpretation")
            sources.append(ref)
            break
    if kind == "outcome":
        labels.append("evidential routes: none recorded in Slice 1")
    for target, act in withdrawn_basis(conn, tenant, basis):
        if eligible(target) and eligible(act):
            sources.extend((target, act))
            labels.append("cites a withdrawn record")
            break                 # one readable witness supports the existential label
    return sources, labels


def withdrawn_basis(conn, tenant, basis):
    return conn.execute(
        "SELECT target.revision_id, c.revision_id FROM canonical.control c"
        " JOIN canonical.record actor ON actor.tenant_id = c.tenant_id AND actor.revision_id = c.revision_id"
        " JOIN canonical.record target ON target.tenant_id = c.tenant_id AND c.target_refs ? target.revision_id"
        " LEFT JOIN canonical.event e ON e.tenant_id = target.tenant_id AND e.revision_id = target.revision_id"
        " LEFT JOIN canonical.coordination co ON co.tenant_id = target.tenant_id AND co.revision_id = target.revision_id"
        " WHERE c.tenant_id = %s AND target.revision_id = ANY(%s) AND c.control_kind = 'correction'"
        " AND c.state = 'applied' AND c.reason_class = 'retraction' AND target.owner = actor.owner"
        " AND c.actor_session IS NOT DISTINCT FROM coalesce(e.session_id, co.session_id)"
        " UNION ALL"
        " SELECT c.revision_id, a.revision_id FROM canonical.coordination c"
        " JOIN canonical.coordination_action a ON a.target_ref = c.revision_id AND a.tenant_id = c.tenant_id"
        " JOIN canonical.record r ON r.revision_id = a.revision_id"
        " WHERE c.tenant_id = %s AND c.revision_id = ANY(%s) AND a.applied"
        " AND a.requested_status = 'withdrawn' AND c.author = r.owner"
        " AND c.session_id IS NOT DISTINCT FROM a.session_id ORDER BY 1, 2",
        (tenant, basis, tenant, basis))
