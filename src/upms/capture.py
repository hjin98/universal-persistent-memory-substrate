"""Capture by direct entry: ``capture_direct`` (D4 0.36 §8.1, §8.2, §8.4).

The owner's direct entry through ``upms``: source class A for typed spans and R
for pasted or file input; no session, so no release ancestry (T63).

Pipeline (§8.2):

1. **Limits**: inline UTF-8 text of at most 1 MiB; invalid UTF-8 or an
   exceeded limit is ``capture_rejected{reason}`` before anything is stored.
2. **Never-store check**: deterministic patterns only (``NEVER_STORE``); a
   match is ``never_store_match{category}``.
3. **Quota**: the scope's quota is checked before staging and again inside the
   canonical transaction; exceeding it is ``quota_exceeded``.
4. **Payload**: a fresh data key for the event revision (its deletion unit) is
   generated and wrapped; the payload is sealed and staged (fsync, read back,
   verify).
5. **Commit**, in one canonical transaction through the fenced committer: the
   record and event, spans with their language tags, the context frame, any
   declarations, the key-inventory row, the processing record of the language
   tags with its input manifest, the epoch advance and an outbox row.
6. **Publish** the staged object under its committed name, then acknowledge.

Same ingestion identity and same bytes is the same event; same identity and
different bytes is refused with ``capture_rejected{reason:
ingestion_identity_conflict}`` and nothing is overwritten (T10 c; reading I-14).

Not here: a data replica's payload mirror (§8.2 step 4, profile §3.5) and
start-up recovery of interrupted publishes (§8.2 step 7) belong to ``upmsd``'s
start-up; the session-bound capture operations need sessions and releases.
"""
from __future__ import annotations

import hashlib
import os
import re

import psycopg
from psycopg.types.json import Jsonb
from dataclasses import dataclass

from . import crypto, lang
from .committer import CommitResult, Committer, Txn
from .errors import UpmsError
from .ids import new_id
from .objectstore import ObjectStore

MAX_INLINE_BYTES = 1 << 20

# Deterministic never-store patterns (§8.2 step 2). `upms explain-capture` shows
# this list as the declared scope of the check, which is not a claim that every
# secret is recognizable (core §9.2).
NEVER_STORE = {
    "private_key_block": re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"),
    "aws_access_key_id": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "github_token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "slack_token": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),
    "openai_style_secret_key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b"),
}

DETECTOR_VERSION = lang.DETECTOR


@dataclass(frozen=True)
class ClassRun:
    """A byte range of the text with its source class: A typed, R pasted or file input."""

    byte_start: int
    byte_end: int
    source_class: str


def _limits(text: bytes) -> str:
    if len(text) > MAX_INLINE_BYTES:
        raise UpmsError("capture_rejected", reason="too_large")
    try:
        decoded = text.decode("utf-8")
    except UnicodeDecodeError:
        raise UpmsError("capture_rejected", reason="invalid_utf8") from None
    if not decoded:
        raise UpmsError("capture_rejected", reason="empty")
    return decoded


def _never_store(text: str) -> None:
    for category, pattern in NEVER_STORE.items():
        if pattern.search(text):
            raise UpmsError("never_store_match", category=category)


def _class_runs(text: bytes, runs: list[ClassRun] | None) -> list[ClassRun]:
    if runs is None:
        return [ClassRun(0, len(text), "R")]          # unknown input mode is R (§8.1)
    pos = 0
    for r in runs:
        if r.source_class not in ("A", "R") or r.byte_start != pos or r.byte_end <= r.byte_start:
            raise UpmsError("capture_rejected", reason="input_mode_marks")
        pos = r.byte_end
    if pos != len(text):
        raise UpmsError("capture_rejected", reason="input_mode_marks")
    return runs


def _on_boundary(text: bytes, offset: int) -> bool:
    return offset in (0, len(text)) or (text[offset] & 0xC0) != 0x80


def spans_for(text: bytes, runs: list[ClassRun]) -> list[tuple[int, int, str, lang.TaggedSpan]]:
    """Disjoint covering spans: language runs split further at source-class boundaries."""
    for r in runs:
        if not (_on_boundary(text, r.byte_start) and _on_boundary(text, r.byte_end)):
            raise UpmsError("capture_rejected", reason="input_mode_marks")
    tagged = lang.tag(text.decode("utf-8"))
    cuts = sorted({0, len(text)} | {t.byte_start for t in tagged} | {r.byte_start for r in runs})
    out = []
    for a, b in zip(cuts, cuts[1:]):
        t = next(t for t in tagged if t.byte_start <= a < t.byte_end)
        c = next(r for r in runs if r.byte_start <= a < r.byte_end)
        out.append((a, b, c.source_class, t))
    return out


def _quota(conn, scope: str, adding: int) -> None:
    quota, used = conn.execute(
        "SELECT (SELECT quota_bytes FROM canonical.scope_config WHERE scope_id = %s"
        "        ORDER BY revision_no DESC LIMIT 1),"
        "       (SELECT coalesce(sum(e.payload_bytes), 0) FROM canonical.event e"
        "        JOIN canonical.record r ON r.revision_id = e.revision_id WHERE r.home_scope = %s)",
        (scope, scope)).fetchone()
    if quota is None:
        raise UpmsError("not_found_or_unauthorized")
    if used + adding > quota:
        raise UpmsError("quota_exceeded")


def capture_direct(committer: Committer, store: ObjectStore, *, principal: str, request_id: str,
                   scope: str, text: bytes, input_modes: list[ClassRun] | None = None,
                   source_namespace: str = "upms-cli", source_message_id: str | None = None,
                   declarations: list[dict] | None = None, time_zone: str | None = None) -> CommitResult:
    payload_digest = hashlib.sha256(text).hexdigest()
    logical = {"scope": scope, "payload_sha256": payload_digest,
               "input_modes": None if input_modes is None
               else [[r.byte_start, r.byte_end, r.source_class] for r in input_modes],
               "source_namespace": source_namespace, "source_message_id": source_message_id,
               "declarations": declarations or [], "time_zone": time_zone}

    def authorize(txn: Txn) -> None:
        # Direct entry is the owner's (§8.1); the scope must be theirs (§7.1, own scope).
        row = txn.conn.execute("SELECT owner FROM canonical.scope WHERE scope_id = %s",
                               (scope,)).fetchone()
        if row is None or row[0] != principal:
            raise UpmsError("not_found_or_unauthorized")

    def commit(apply) -> CommitResult:
        return committer.commit(principal=principal, request_id=request_id,
                                operation="capture_direct", logical_args=logical,
                                result_scope=scope, authorize=authorize, apply=apply)

    try:
        decoded = _limits(text)                          # §8.2 steps 1-3, before anything is staged
        _never_store(decoded)
        runs = _class_runs(text, input_modes)
        spans = spans_for(text, runs)
        with psycopg.connect(committer.conninfo, autocommit=True) as c:
            _quota(c, scope, len(text))
            scope_key_ref = committer.scope_key_ref(c, scope)
    except UpmsError as refusal:
        # The refusal is the call's first result and is stored like any other (§6.2).
        def refuse(txn: Txn, e: UpmsError = refusal) -> dict:
            raise e
        return commit(refuse)

    rev, run_id, key_id = new_id(), new_id(), new_id()
    key = os.urandom(crypto.KEY_BYTES)
    wrapped = committer.kms.wrap(scope_key_ref, key, crypto.wrap_context(committer.tenant_id, key_id, 1, rev))
    staged = store.stage(run_id, rev, crypto.seal(key, committer.tenant_id, rev, "payload", text))
    published: dict = {}
    def apply(txn: Txn) -> dict:
        if source_message_id is not None:
            prior = txn.conn.execute(
                "SELECT revision_id, payload_ref FROM canonical.event WHERE tenant_id = %s"
                " AND source_namespace = %s AND source_message_id = %s AND source_revision IS NULL",
                (txn.tenant_id, source_namespace, source_message_id)).fetchone()
            if prior is not None:
                if prior[1].split(":", 1)[1] == payload_digest:
                    return {"revision_id": prior[0], "existing": True}
                raise UpmsError("capture_rejected", reason="ingestion_identity_conflict")
        _quota(txn.conn, scope, len(text))
        for d in declarations or []:
            if d.get("kind") == "referent":
                ok = txn.conn.execute(
                    "SELECT 1 FROM canonical.record WHERE revision_id = %s AND home_scope IN"
                    " (SELECT scope_id FROM canonical.scope WHERE owner = %s)",
                    (d.get("referent_ref"), principal)).fetchone()
                if ok is None:
                    raise UpmsError("declaration_referent_unreadable")
            elif d.get("kind") not in ("index_term", "none"):
                raise UpmsError("capture_rejected", reason="declaration_kind")
        txn.insert("key_inventory", {
            "key_id": key_id, "key_version": 1, "key_kind": "unit_data", "subject_ref": rev,
            "wrapped_key": wrapped, "scope_key_ref": scope_key_ref,
            "copies": [{"wrapper": "kms", "identity": scope_key_ref}], "state": "live"})
        txn._unit_keys[rev] = (key, committer.key_cache.clock())
        classes = sorted({c for _, _, c, _ in spans})
        txn.insert("record", {"revision_id": rev, "logical_id": new_id(), "kind": "event",
                              "home_scope": scope, "owner": principal, "schema_version": 1,
                              "source_classes": classes})
        txn.insert("event", {
            "revision_id": rev, "channel": "direct_entry", "witness_principal": principal,
            "transmitter_identity": "cli", "source_namespace": source_namespace,
            "source_message_id": source_message_id, "observed_at": txn.committed_at,
            "observed_precision": "exact", "payload_ref": f"{rev}:{payload_digest}",
            "payload_bytes": len(text),
            "declarations_state": "present" if declarations else "not_required"})
        for no, (a, b, cls, t) in enumerate(spans):
            txn.insert("span", {"revision_id": rev, "span_no": no, "byte_start": a, "byte_end": b,
                                "source_class": cls, "language": t.language, "script": t.script,
                                "language_confidence": None if t.confidence is None
                                else round(t.confidence, 3)})
        txn.insert("context_frame", {
            "revision_id": rev, "session_unknown": False, "frame_time": txn.committed_at,
            "time_zone": time_zone, "frame_scope": scope, "preceding_turn_refs": Jsonb("unknown"),
            "sealed": txn.seal(rev, scope, "context_frame", {
                "speaker": principal, "addressees": "unknown", "task_ref": "unknown",
                "project_ref": "unknown", "files_in_use": "unknown"})})
        for no, d in enumerate(declarations or []):
            txn.insert("declaration", {
                "revision_id": rev, "declaration_no": no, "declaration_kind": d["kind"],
                "referent_ref": d.get("referent_ref"),
                "sealed": txn.seal(rev, scope, f"declaration:{no}",
                                   {"mention": d.get("mention"), "term": d.get("term")})})
        manifest, proc = new_id(), new_id()
        txn.insert("input_manifest", {
            "manifest_id": manifest, "processor_identity": DETECTOR_VERSION,
            "input_revisions": [{"revision_id": rev, "source_classes": classes}],
            "versions": {"detector": DETECTOR_VERSION, "rule": "I-12"},
            "snapshot_position": txn.position, "input_coverage": {"spans": len(spans)}})
        txn.insert("record", {"revision_id": proc, "logical_id": proc, "kind": "processing",
                              "home_scope": scope, "owner": principal, "schema_version": 1,
                              "source_classes": classes})
        txn.insert("processing", {
            "revision_id": proc, "processing_kind": "language_tags", "invoker": "capture",
            "input_manifest_ref": manifest, "program_version": DETECTOR_VERSION,
            "configuration_ref": "lang.THRESHOLD=0.8", "output_ref": rev, "outcome": "completed",
            "started_at": txn.committed_at, "completed_at": txn.committed_at})
        txn.advance_epoch(scope)
        txn.outbox("event_committed", [rev])
        published["staged"] = staged
        return {"revision_id": rev, "spans": len(spans)}

    result = commit(apply)
    if result.outcome == "committed" and "staged" in published:
        store.publish(published["staged"])               # §8.2 step 6: then acknowledge
    return result
