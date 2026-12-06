"""Explicit coordination, key offers and decision integrity (D4 §12.1)."""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import unicodedata
from contextlib import ExitStack, nullcontext
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from itertools import combinations

from cryptography.exceptions import InvalidTag
from psycopg.types.range import TimestamptzRange

from . import embedding, label_index
from . import authz, bcp47, canonical, capture, crypto, release, rendering, sessions
from .committer import CommitResult, request_ref
from .errors import UpmsError
from .ids import is_id, new_id
from .index_jobs import ensure_scope_index_key

KINDS = ("decision", "commitment", "blocker", "ownership_claim", "interface_agreement")
CLOSED = ("superseded", "fulfilled", "released", "withdrawn")
RECORD_FIELDS = {"scope", "kind", "key", "value", "due", "supersedes", "decision",
                 "key_offer_ref", "key_choice", "marks", "restriction_tags", "declarations"}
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


def _label_vectors(conn, committer):
    if getattr(committer, "label_model", None) is None:
        return lambda key: ()
    cache = {}

    def get(key):
        if key.revision not in cache:
            cache[key.revision] = label_index.load(conn, committer, key)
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
        return {"label": _string(value["label"], "key"), "language": value["language"].lower()}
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
    try:
        key = committer.unwrap(row[0], row[1], revision, bytes(row[2]), row[3])
        return json.loads(crypto.open_sealed(key, committer.tenant_id, revision, purpose, bytes(sealed)))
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
    identifier_hmac: bytes | None = None
    index_key_version: int | None = None

    def public(self):
        out = {"key_id": self.key_id, "labels": self.labels}
        if self.system is not None:
            out.update(system=self.system, identifier=self.identifier)
        return out

    def terms(self):
        return [*self.labels.values(), self.identifier]


def load_key(conn, committer, caller, key_id):
    row = conn.execute(
        "SELECT revision_id, scope, system, sealed, identifier_hmac, index_key_version"
        " FROM canonical.key_registry_entry"
        " WHERE tenant_id = %s AND key_id = %s", (committer.tenant_id, key_id)).fetchone()
    if row is None or not authz.readable(conn, caller, row[0]):
        return None
    rev, scope, system, sealed, digest, version = row
    doc = _open(conn, committer, rev, "registry", sealed)
    return Key(key_id, rev, scope, system, doc["identifier"], doc["labels"], digest, version)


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


def _new_key(txn, caller, scope, key, choice, *, classes, tags):
    label = _string(choice.get("label"), "key_choice")
    language = choice.get("language")
    if set(choice) != {"label", "language"} or not bcp47.is_well_formed(language):
        raise _invalid("key_choice")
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
    key_id = new_id()
    doc = {"identifier": identifier, "labels": {language.lower(): label}}
    payload_bytes = len(canonical.dumps(doc))
    capture._quota(txn.conn, scope, payload_bytes)
    _record(txn, key_id, scope, caller, classes, tags, kind="key_registry_entry")
    txn.insert("key_registry_entry", {
        "key_id": key_id, "revision_id": key_id, "scope": scope, "system": system, "identifier_hmac": digest, "index_key_version": version,
        "payload_bytes": payload_bytes, "sealed": txn.seal(key_id, scope, "registry", doc)})
    return Key(key_id, key_id, scope, system, identifier, doc["labels"])


def _declarations(conn, caller, args):
    declarations = capture.parse_declarations(args)
    if caller.session_id is not None:
        capture._declarations_given(declarations)
    try:
        capture._capture_metadata(declarations, None)
    except UnicodeEncodeError:
        raise UpmsError("capture_rejected", reason="invalid_utf8") from None
    for d in declarations or []:
        if d["kind"] == "referent":
            ref = d.get("referent_ref")
            if not is_id(ref) or not authz.readable(conn, caller, ref):
                raise UpmsError("declaration_referent_unreadable")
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


# A content-bearing receipt can still carry no memory. Count only actual views.
_VIEW_ITEMS = (" AND (released_revisions <> '[]'::jsonb"
               " OR released_hub_lines <> '[]'::jsonb)")


def _decision_exposure(txn, caller, status, supplied):
    if caller.session_id is not None:
        group = sessions.group_of(txn.conn, caller.session_id, txn.position, txn.tenant_id)
        refs = release.releases_covered(txn.conn, group, txn.position - 1, txn.tenant_id)
        content = txn.conn.execute(
            "SELECT 1 FROM canonical.release WHERE tenant_id = %s AND release_id = ANY(%s)"
            " AND entry_kind = 'content'" + _VIEW_ITEMS + " LIMIT 1", (txn.tenant_id, refs)).fetchone()
        if content is not None:
            return f"releases:{group}@{txn.position}"
    elif supplied is not None:
        refs = [supplied] if isinstance(supplied, str) else supplied
        if isinstance(refs, list) and refs and all(is_id(x) for x in refs):
            matches = txn.conn.execute(
                "SELECT release_id FROM canonical.release WHERE tenant_id = %s AND principal = %s"
                " AND session_id IS NULL AND commit_position < %s AND entry_kind = 'content'"
                " AND release_id = ANY(%s)" + _VIEW_ITEMS, (txn.tenant_id, caller.principal, txn.position, refs))
            if {row[0] for row in matches} == set(refs):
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

    return committer.commit(principal=caller.principal, request_id=request_id, operation=operation,
                            logical_args=logical, result_scope=result_scope, authorize=authorize, apply=apply)


def reads_snapshot(committer):
    from .reads import read_snapshot

    return read_snapshot(committer.conninfo)


def _open_rows(conn, committer, caller, kind, candidates=None):
    from . import reads

    caller = replace(caller, route="proactive")
    scopes = reads.readable_scopes(conn, committer.tenant_id, caller)
    for revision, key, author, session, scope in conn.execute(
            "SELECT c.revision_id, c.key_ref, c.author, c.session_id, c.scope FROM canonical.coordination c"
            " JOIN canonical.record r USING (tenant_id, revision_id)"
            " WHERE c.tenant_id = %s AND c.coord_kind = %s AND c.scope = ANY(%s)"
            " AND c.status = 'open' AND r.archive_state = 'active'"
            " AND (%s::text[] IS NULL OR c.revision_id = ANY(%s))"
            " ORDER BY c.commit_position, c.revision_id", (committer.tenant_id, kind, scopes, candidates, candidates)):
        if not authz.readable(conn, caller, revision) or rendering.inactive(conn, committer.tenant_id, [revision]):
            continue
        labels = load_key(conn, committer, caller, key)
        if labels is not None:
            yield revision, labels, author, session, scope


def offer_items(conn, committer, caller, kind, candidates):
    if not candidates:
        return
    for revision, key, author, session, scope in _open_rows(conn, committer, caller, kind, sorted(candidates)):
        yield {"revision_id": revision, "key": key.public(), "author": attribution(author, session),
               "kind": kind, "status": "open"}, [revision, key.revision], scope


def _prepare_offer(committer, caller, scope, request_id, args, processing):
    model = getattr(committer, "label_model", None)
    if model is None or processing is None or args.get("key_offer_ref") is not None:
        return frozenset(), None, False
    try:
        if set(args) - RECORD_FIELDS or args.get("kind") not in KINDS:
            return frozenset(), None, False
        tags = _tags(args)
        if not set(tags) <= embedding.SATISFIED_TAGS:
            return frozenset(), None, False
        key = _key_input(args.get("key"))
        if "label" not in key and "key_id" not in key:
            return frozenset(), None, False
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
                return frozenset(), None, False
            vectors = _label_vectors(conn, committer)
            known = load_key(conn, committer, caller, key["key_id"]) if "key_id" in key else None
            if "key_id" in key and known is None:
                return frozenset(), None, False
            source = vectors(known) if known is not None else ()
    except UpmsError:
        # The commit preserves validation and the three non-embedding criteria.
        return frozenset(), None, False
    # Every request-local fact is settled before any candidate is read, so no candidate,
    # perhaps one the caller later cannot read, decides whether the criterion applied or
    # which request reason is stored (F-I10B6-A01). Whether stored vectors were missing
    # is not recorded here either: it depends on the comparison population and is computed
    # at release from current inputs only (F-I10B5-A01).
    if "label" in key:
        # A label request is embedded whatever the population holds (F-I10B6-C01).
        try:
            # Nonessential embedding stops at the disk reserve, as background work does (D4 §16).
            if getattr(committer, "disk", None) is not None:
                committer.disk.require()
            source = (embedding.request_vector(model, processing, normalized(key["label"])),)
        except UpmsError as error:
            # Say so in the offer rather than silently dropping the criterion (F-C10B-R04).
            return frozenset(), error.fields.get("reason") or error.code, True
    try:
        with reads_snapshot(committer) as conn:
            vectors = _label_vectors(conn, committer)
            candidates = [(rev, vectors(other)) for rev, other, *_ in
                          _open_rows(conn, committer, caller, args["kind"])]
    except UpmsError:
        # A candidate the caller may read whose registry cannot be opened refuses the offer
        # before anything commits (F-I10B7-A01). Answering with every semantic match erased
        # would let that candidate decide which healthy candidates the offer names, and the
        # stored offer would keep that after the candidate became unreadable. Nothing is
        # recorded for the request, so a later attempt prepares afresh.
        raise
    return frozenset(rev for rev, vector in candidates if label_index.matches(source, vector)), None, True


def _offer(txn, caller, scope, kind, key, semantic, tags, unevaluated=None, applicable=False):
    known = None
    if "key_id" in key:
        known = load_key(txn.conn, txn._committer, caller, key["key_id"])
        if known is None:
            raise UpmsError("not_found_or_unauthorized")
        terms = known.terms()
    else:
        terms = [key.get("label", key.get("identifier"))]
    conn, committer = txn.conn, txn._committer
    semantic_enabled = (semantic and set(tags) <= embedding.SATISFIED_TAGS
                        and embedding.policy(conn, committer.tenant_id, scope) is not None
                        and (known is None or label_index.permitted(conn, committer, known)))
    refs = []
    for revision, other, *_ in _open_rows(conn, committer, caller, kind):
        if (any(similar(term, value) for term in terms for value in other.terms())
                or (semantic_enabled and revision in semantic and label_index.permitted(conn, committer, other))):
            refs.append(revision)
    offer = {"scope": scope, "kind": kind, "key": key, "session_id": caller.session_id,
             "similar_open_records": refs}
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
    result = committer.open_result(conn, offer_id)
    offer = result.get("offer")
    if offer is None or offer["session_id"] != caller.session_id:
        raise refused
    return result


def continued_offer(committer, server_key, caller, continuation):
    from . import tokens

    token = tokens.verify(server_key, continuation, kind="continuation", tenant=committer.tenant_id,
                          principal=caller.principal, bind=caller.session_id)
    offer_id = (token.extra or {}).get("o")
    with reads_snapshot(committer) as conn:
        result = _load_offer(conn, committer, caller, offer_id)
    return CommitResult(None, "committed", result, True, offer_id)


def referenced_offer(committer, caller, offer_id):
    with reads_snapshot(committer) as conn:
        result = _load_offer(conn, committer, caller, offer_id, by_reference=True)
    return CommitResult(None, "committed", result, True, offer_id)


def _admit_offer(txn, caller, scope, kind, key, offer_id):
    offer = _load_offer(txn.conn, txn._committer, caller, offer_id)["offer"]
    if (offer["scope"], offer["kind"], offer["key"]) != (scope, kind, key):
        raise _invalid("key_offer")
    current = {item["revision_id"] for item, _, _ in offer_items(
        txn.conn, txn._committer, caller, kind, set(offer["similar_open_records"]))}
    pages = txn.conn.execute(
        "SELECT released_revisions FROM canonical.release WHERE tenant_id = %s AND key_offer_ref = %s"
        " AND principal = %s AND session_id IS NOT DISTINCT FROM %s AND entry_kind = 'content'",
        (txn.tenant_id, offer_id, caller.principal, caller.session_id)).fetchall()
    if not pages or not current <= {revision for (page,) in pages for revision in page}:
        raise _invalid("key_offer_incomplete")


def record(committer, caller, scope, request_id, args, transmitter, *, processing=None):
    semantic, unevaluated, applicable = _prepare_offer(committer, caller, scope, request_id, args, processing)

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
            return _offer(txn, caller, scope, kind, key, semantic, _tags(args), unevaluated, applicable)
        _admit_offer(txn, caller, scope, kind, key, offer_id)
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
        if applied and prior[3] != "open":
            raise UpmsError("revision_conflict")
        classes, tags = _classes(txn, caller, args, value), _tags(args)
        if operation in ("reuse", "supersede"):
            key_id = prior[4] if operation == "supersede" else selected
            registry = load_key(txn.conn, committer, caller, key_id) if is_id(key_id) else None
            if registry is None or registry.scope != scope:
                raise UpmsError("not_found_or_unauthorized")
        elif operation == "new" and isinstance(selected, dict) and "key_id" not in key:
            registry = _new_key(txn, caller, scope, key, selected, classes=classes, tags=tags)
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
        revision = new_id()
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
        if prior is not None:
            _act(txn, caller, revision, target, "superseded", applied, None, transmitter)
        txn.advance_epoch(scope)
        txn.outbox("coordination_recorded", [revision])
        return {"revision_id": revision, "key_id": registry.key_id, "status": "open",
                "conflict": prior is not None and not applied, "source_classes": classes}

    with (processing.capture() if processing is not None else nullcontext()), ExitStack() as disk_writes:
        return _write(committer, caller, scope, request_id, "record_coordination", args, apply)


def close(committer, caller, scope, request_id, args, transmitter):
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
            row = txn.conn.execute(
                "SELECT revision_id FROM canonical.coordination_action WHERE tenant_id = %s"
                " AND target_ref = %s AND applied ORDER BY commit_position DESC LIMIT 1",
                (txn.tenant_id, revision)).fetchone()
            active = row[0] if row is not None else revision
            fields = {"current_revision": active} if authz.readable(txn.conn, caller, active) else {}
            raise UpmsError("revision_conflict", **fields)
        if receipt is not None and (not is_id(receipt) or not authz.readable(txn.conn, caller, receipt)):
            raise UpmsError("not_found_or_unauthorized")
        act = new_id()
        classes, tags = _classes(txn, caller, args, ""), _tags(args)
        _record(txn, act, scope, caller, classes, tags)
        _act(txn, caller, act, revision, status, applied, receipt, transmitter)
        _ancestry_and_declarations(txn, act, scope, caller, declarations)
        txn.advance_epoch(scope)
        txn.outbox("coordination_closed", [act])
        return {"revision_id": act, "target_ref": revision, "status": status if applied else "conflict",
                "source_classes": classes}

    return _write(committer, caller, scope, request_id, "close_coordination", args, apply)


def attribution(principal, session):
    return principal if session is None else f"session:{session}"


def _vectors_incomplete(conn, committer, caller, kind, named, scopes):
    """Whether a stored vector the comparison needs is missing, from release-time inputs only.

    The inputs are the caller's currently readable comparison population and the named
    key, nothing historical (F-I10B5-A01): two histories that differ only in what is now
    unreadable release the same answer. With no readable candidate there is nothing to
    compare, so the named key alone never sets it."""
    vectors = _label_vectors(conn, committer)
    candidates = [vectors(other) for _revision, other, _author, _session, home in
                  _open_rows(conn, committer, caller, kind) if home in scopes]
    if not candidates:
        return False
    if any(not vector for vector in candidates):
        return True
    if named is not None:
        known = load_key(conn, committer, caller, named)
        return known is not None and not vectors(known)
    return False


def _released_unevaluated(conn, committer, caller, offer, scopes):
    """An offer's unevaluated criteria as released now, under current eligibility.

    Stored reasons that do not depend on the population (the reserve, the lane, capture
    priority, the deadline, the label's length) are released as stored. The
    population-dependent `stored_vector_unavailable` is never taken from the stored offer:
    it is computed now, for every offer to which the criterion applied (F-I10B4-A02,
    F-I10B5-A01)."""
    out = [entry for entry in offer.get("criteria_unevaluated") or []
           if entry.get("reason") != "stored_vector_unavailable"]
    if (offer.get("label_embedding_applicable")
            and getattr(committer, "label_model", None) is not None
            and embedding.policy(conn, committer.tenant_id, offer["scope"]) is not None):
        named = offer["key"].get("key_id") if isinstance(offer.get("key"), dict) else None
        if _vectors_incomplete(conn, committer, caller, offer["kind"], named, scopes):
            out.append({"criterion": "label_embedding", "reason": "stored_vector_unavailable"})
    return out


def offer_result(delivery, server_key, caller, connection_id, process_id, result, *,
                 scope, task_ref, max_content, continuation, by_reference=False):
    """Release a stored offer under current eligibility, recording each page as proof."""
    from . import reads, tokens
    from .delivery import CLASS_LIMITS, DATA_NOTICE, Content, NothingFits, render

    committer = delivery.committer
    tenant = committer.tenant_id
    offer_id = result.result_id
    offer = result.result["offer"]
    if offer["session_id"] != caller.session_id:
        raise UpmsError("not_found_or_unauthorized")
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
        items = [(item, refs) for item, refs, home in items if home in scopes]
        fingerprint = hashlib.sha256(canonical.dumps(
            [item for item, _ in items] + ([unevaluated] if unevaluated else []))).hexdigest()
        if expected is not None and fingerprint != expected:
            raise UpmsError("position_unsatisfied", reason="offer_projection_changed")
        total = len(items)

        def page(end, first=start):
            last = end == total
            token = None if last else tokens.issue(
                server_key, kind="continuation", tenant=tenant, principal=caller.principal, scopes=scopes,
                position=0, bind=caller.session_id, extra={"o": offer_id, "n": end, "f": fingerprint})
            rows = [item for item, _ in items[first:end]]
            counts = {"returned": len(rows), "total": total, "remaining": total - end}
            result = render({"key_offer": {"offer_id": offer_id, "similar_open_records": rows,
                                           "continuation_token": token, **counts,
                                           **({"criteria_unevaluated": unevaluated} if unevaluated else {})}})
            text = DATA_NOTICE + "\nKey offer. Similar keys are proposals.\n" + "\n".join(
                f"{r['revision_id']} by {r['author']} {render(r['key'])}" for r in rows)
            return result, text, token, counts

        fit = reads.fit_page(delivery.sizer, bound, start, total, page)
        if fit is None:
            need = reads.first_page_size(delivery.sizer, total, lambda end: page(end, 0))
            row_size = reads.later_page_size(delivery.sizer, start, total, page)
            counts = {"returned": 0, "total": total, "remaining": total - start}
            raise NothingFits(recovery, counts, minimum=need, later_minimum=row_size)
        end, (result, text, token, counts) = fit
        refs = list(dict.fromkeys(ref for _, sources in items[start:end] for ref in sources))

        def validate(txn):
            live = list(offer_items(txn.conn, committer, caller, offer["kind"], set(offer["similar_open_records"])))
            current = [item for item, _, home in live if home in scopes]
            # Revalidate the released diagnostic too, under the release transaction's view.
            flag = _released_unevaluated(txn.conn, committer, caller, offer, scopes)
            current_print = hashlib.sha256(canonical.dumps(current + ([flag] if flag else []))).hexdigest()
            fresh = committer.open_result(txn.conn, offer_id).get("offer")
            if fresh != offer or current_print != fingerprint:
                raise release.Reassemble()

        calls = [{"tool": "upms_record_coordination",
                  "args": {"continuation_token": token, **context}}] if token else []
        return Content(text, refs, "cut" if token else "complete", None, counts, calls, result=result,
                       key_offer_ref=offer_id, validate=validate)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id,
                         operation="record_coordination", class_limit=CLASS_LIMITS["recall"],
                         max_content=max_content, task_ref=task_ref, scopes=scopes, home_scope=scope, build=build,
                         budget_key_offer_ref=offer_id)


LINE_RELATION_LIMIT = 8
LINE_DEPENDENCY_LIMIT = 64
VALUE_EXCERPT_BYTES = 240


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
    bounded: bool = True
    conflicts: list[dict] = field(default_factory=list)
    duplicates: list[str] = field(default_factory=list)
    dependencies: dict[str, None] = field(default_factory=dict)
    conflicts_omitted: int = 0
    unknown_conflicts_omitted: int = 0
    more_possible_duplicates: bool = False

    def _support(self, refs):
        # A hub needs only one more dependency to determine whole-line omission.
        for ref in refs:
            if self.bounded and len(self.dependencies) > LINE_DEPENDENCY_LIMIT:
                break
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


def projection_rows(conn, committer, scopes, position, when, eligible, revision=None, *, check, inspect=None,
                    deleted=None, same_key_only=False):
    """Attributed record, conflict and duplicate-key fields with their supporting revisions."""
    records = []
    for row in conn.execute(
            "SELECT c.revision_id, c.key_ref, c.coord_kind, c.due, c.author, c.session_id, c.sealed,"
            " c.decision_kind, c.decision_status, c.decider, c.authority_basis_ref, c.effective_interval,"
            " c.basis_records, c.scope, coalesce(a.requested_status, 'open'), a.revision_id, a.receipt_ref"
            " FROM canonical.coordination c LEFT JOIN LATERAL ("
            " SELECT revision_id, requested_status, receipt_ref FROM canonical.coordination_action"
            " WHERE target_ref = c.revision_id AND tenant_id = c.tenant_id AND applied AND commit_position <= %s"
            " ORDER BY commit_position DESC LIMIT 1) a ON true"
            " WHERE c.tenant_id = %s AND c.scope = ANY(%s) AND c.commit_position <= %s"
            " AND (a.revision_id IS NULL OR c.revision_id = %s)"
            " AND (NOT %s OR (c.key_ref, c.coord_kind) = (SELECT key_ref, coord_kind"
            " FROM canonical.coordination WHERE tenant_id = c.tenant_id AND revision_id = %s))"
            " ORDER BY c.commit_position DESC, c.revision_id",
            (position, committer.tenant_id, scopes, position, revision, same_key_only, revision)):
        check()
        rev, key_id, kind, due, principal, session, sealed, *decision = row
        d_kind, d_status, decider, authority, interval, basis, scope, status, action, receipt = decision
        key_row = conn.execute(
            "SELECT revision_id, system, sealed FROM canonical.key_registry_entry WHERE tenant_id = %s"
            " AND key_id = %s", (committer.tenant_id, key_id)).fetchone()
        if key_row is None or not all(eligible(ref) for ref in (rev, action) if ref is not None):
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
        doc = key_doc = None
        try:
            doc = _open(conn, committer, rev, "coordination", sealed)
        except UpmsError as error:
            if error.code != "payload_unavailable":
                raise
        try:
            if not key_deleted:
                key_doc = _open(conn, committer, key_rev, "registry", key_sealed)
        except UpmsError as error:
            if error.code != "payload_unavailable":
                raise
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
                deleted=deleted)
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
        relations[row.revision].project(row.content, row.sources, check=check)
        yield row.revision, row.content, row.sources, row.scope


def _relationships(records, check, revision=None, *, label_vectors=None, same_key_only=False):
    open_rows, relations = [], {}
    target = None
    for row in records:
        check()
        if revision is None or row.revision == revision:
            relations[row.revision] = Relationships(bounded=revision is None)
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


def decision_projection(conn, tenant, doc, eligible, *, kind, status, decider, authority, interval, basis,
                        deleted=None):
    """Publish the decision fields and the readable support for their qualifications."""
    bounds = [_utc(x) for x in (interval.lower, interval.upper)]
    lower, upper = (bound if bound is not None else "open" for bound in bounds)
    effective = f"{interval.bounds[0]}{lower}, {upper}{interval.bounds[1]}"
    shown, labels = _decision_labels(conn, tenant, basis, kind, eligible)
    fields = {"status": status, "kind": kind, "decider": decider, "authority_basis_ref": authority,
              "effective_interval": bounds, "labels": labels}
    if deleted is not None and any(deleted(ref) for ref in basis):
        labels.append("input deleted")
    if doc is not None:
        fields.update(purpose=doc["purpose"],
                      display=f"decided by {decider} under {authority} for {doc['purpose']}, effective {effective}")
    return fields, shown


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
