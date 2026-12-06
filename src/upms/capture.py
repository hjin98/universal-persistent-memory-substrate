"""Capture: direct entry, notes, renderings, task checkpoints and session turns
(D4 0.51 §§8.1, 8.2, 8.4, 12.2, 13.3).

**Direct entry** through ``upms``: source class A for typed spans and R for pasted or file
input; no session, so no release ancestry (T63).

**An agent session's note** through ``upms-mcp`` (``save_note``): every span is M unless the
agent marks it as relayed (R: quoting the user or a pasted document) or external (X: a web
page, tool output or undeclared connector field); marks can only add classes, so no call
yields A or C (T64). The record carries **M plus the union of the source classes of every
revision released to the session's context-sharing group up to the write's position**, read
in the write's own transaction (§8.1). Declarations are required (``declarations_required``;
exactly one entry of kind ``none`` is the explicit empty declaration, reading R-3). The
context frame comes from authenticated metadata only: the session, the time and the scope;
every other field is ``unknown`` (§8.4, FRAME-1). The write carries one exposure edge,
``exposed_to_session_releases`` (§13.3). A note goes to a scope its session's owner owns,
the owner's personal scope by default, under the session grant.

Both share the pipeline below; only the classes, the frame, the event's channel and the
exposure edge differ.

Pipeline (§8.2):

1. **Limits**: inline UTF-8 text of at most 1 MiB; invalid UTF-8 or an
   exceeded limit is ``capture_rejected{reason}`` before anything is stored.
2. **Never-store check**: deterministic patterns only (``NEVER_STORE``); a
   match is ``never_store_match{category}``.
3. **Ingestion identity** (T10 c; reading I-14 in README.md): an event already captured
   under the same identity is found before any quota is charged. Equal bytes
   (compared by a keyed digest, never a plaintext hash, F-I3-05) are the same
   event; different bytes are ``capture_rejected{reason:
   ingestion_identity_conflict}`` and nothing is overwritten (F-I3-10).
4. **Authorization and quota**: direct entry is the scope owner's, and needs
   the current ``write`` right (F-I3-06); the quota is checked before staging
   and again inside the canonical transaction.
5. **Language tags**: the language identifier is a processor, so its input
   manifest and an attempt record (outcome ``uncertain``) commit **before** it
   receives the text (D4 §5.2 ``input_manifest``; F-I3-13); its completed
   output is a second processing record in the capture's commit.
6. **Payload**: a fresh data key for the event revision (its deletion unit);
   the payload is sealed and staged (fsync, read back, verify).
7. **Commit** in one canonical transaction: record and event, spans, context
   frame, declarations (each referent re-checked with the real read
   evaluation, F-I3-07), key inventory, the language processing output, epoch
   and outbox.
8. **Publish and acknowledge**: every acknowledgement, a replay or an
   ingestion duplicate included, first establishes that the event's payload is
   published, completing the publish from the staged object if needed;
   otherwise it reports ``payload_unavailable`` (F-I3-04).

Refusals are stored as the request's result (§6.2), under the target scope
when it exists and otherwise the tenant user's personal scope (F-I3-09).

``payload_ref`` is ``<unit>:<ciphertext sha256>:<staging run>``: enough to read
the object through ``ObjectStore.get`` and to recover an interrupted publish.

Startup completes matching local stages before cleanup. The mirror and backup
lookup paths of §8.2 step 7 remain separate work.
"""
from __future__ import annotations

import hashlib
from contextlib import ExitStack
import hmac
import json
import os
import re
from datetime import datetime, timezone
from typing import Callable

import psycopg
from psycopg.types.json import Jsonb
from dataclasses import dataclass

from . import authz, canonical, checkpoint, crypto, lang, rendering
from . import mirror
from .committer import TERMINAL, CommitResult, Committer, Txn
from .errors import UpmsError
from .ids import is_id, new_id
from .objectstore import ObjectConflict, ObjectStore, ObjectUnavailable, Staged

MAX_INLINE_BYTES = 1 << 20
MAX_FILE_BYTES = 10 << 20
FILE_SUFFIXES = {"": "text", ".txt": "text", ".text": "text", ".md": "markdown", ".markdown": "markdown"}
FILE_TYPES = ("text", "markdown")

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
LANGUAGE_PROCESSOR = "upms.lang"     # the processor identity a scope configuration binds (core §7.4)


def _language_processor_eligible(conn, scope: str) -> tuple[bool, int | None]:
    """Whether the scope's current configuration binds the language identifier, and which
    configuration revision says so (F-I5-06)."""
    row = conn.execute("SELECT eligible_processors, revision_no FROM canonical.scope_config"
                       " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,)).fetchone()
    if row is None:
        return False, None
    contained = conn.execute("SELECT containment FROM canonical.scope WHERE scope_id = %s", (scope,)).fetchone()
    if contained is not None and contained[0] is not None:
        return False, row[1]        # §14.6: no processor for a contained scope's content; tags `und`
    return LANGUAGE_PROCESSOR in row[0], row[1]


@dataclass(frozen=True)
class ClassRun:
    """A byte range of the text with its source class: A typed, R pasted or file input."""

    byte_start: int
    byte_end: int
    source_class: str


def _limits(text: bytes, *, declared_file: bool = False) -> str:
    if len(text) > (MAX_FILE_BYTES if declared_file else MAX_INLINE_BYTES):
        raise UpmsError("capture_rejected", reason="too_large")
    if text.startswith((b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")):
        raise UpmsError("capture_rejected", reason="file_type")
    try:
        decoded = text.decode("utf-8")
    except UnicodeDecodeError:
        raise UpmsError("capture_rejected", reason="invalid_utf8") from None
    if declared_file and ("\x00" in decoded or decoded.startswith(("%PDF-", "!<arch>"))):
        raise UpmsError("capture_rejected", reason="file_type")
    if not decoded:
        raise UpmsError("capture_rejected", reason="empty")
    return decoded


def _never_store(text: str) -> None:
    for category, pattern in NEVER_STORE.items():
        if pattern.search(text):
            raise UpmsError("never_store_match", category=category)


def _class_runs(text: bytes, runs: list[ClassRun] | None, source: "Source") -> list[ClassRun]:
    if runs is None:
        return [ClassRun(0, len(text), source.default_class)]   # direct entry: unknown mode is R (§8.1)
    pos = 0
    for r in runs:
        if r.source_class not in source.marks or r.byte_start != pos or r.byte_end <= r.byte_start:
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
        "        WHERE EXISTS (SELECT 1 FROM canonical.record r WHERE r.revision_id = e.revision_id"
        "                      AND r.home_scope = %s OFFSET 0))"
        "     + (SELECT coalesce(sum(payload_bytes), 0) FROM canonical.coordination WHERE scope = %s)"
        "     + (SELECT coalesce(sum(payload_bytes), 0) FROM canonical.key_registry_entry WHERE scope = %s)"
        "     + (SELECT coalesce(sum(reserved_bytes), 0) FROM upms_meta.lifecycle_stage WHERE reserved_scope = %s)",
        (scope, scope, scope, scope, scope)).fetchone()
    if quota is None:
        raise UpmsError("not_found_or_unauthorized")
    if used + adding > quota:
        raise UpmsError("quota_exceeded")


def content_hmac(committer: Committer, namespace: str, message_id: str, text: bytes) -> bytes:
    """Keyed digest of an ingested payload, bound to its ingestion identity (F-I3-05)."""
    msg = canonical.dumps([committer.tenant_id, namespace, message_id]) + b"|" + text
    return hmac.new(committer.content_key(), b"upms/content/v1|" + msg, hashlib.sha256).digest()


def parse_payload_ref(ref: str) -> tuple[str, str, str]:
    unit, digest, run = ref.split(":")
    return unit, digest, run


def ensure_published(committer: Committer, store: ObjectStore, revision_id: str) -> None:
    """Establish that the event's sealed payload is published before acknowledging (F-I3-04)."""
    with committer._commit_lock, psycopg.connect(committer.conninfo, autocommit=True) as c:
        row = c.execute(
            "SELECT e.payload_ref FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
            " WHERE e.revision_id = %s AND e.tenant_id = %s"
            " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
            " AND t.logical_or_revision_id IN (e.revision_id, r.logical_id))",
            (revision_id, committer.tenant_id)).fetchone()
        if row is None:
            raise UpmsError("payload_unavailable", reason="no_event")
        _publish_ref(store, row[0])
        secondary = mirror.pending_copy(committer)
        if secondary is not None:
            mirror.publish(secondary, *parse_payload_ref(row[0]))


def _publish_ref(store: ObjectStore, ref: str) -> None:
    unit, digest, run = parse_payload_ref(ref)
    try:
        store.make_durable(unit, digest)                  # readable is not enough (F-I4-04)
        return
    except ObjectUnavailable:
        pass
    except ObjectConflict:
        raise UpmsError("payload_unavailable", reason="integrity") from None
    staged = store.find_staged(run, unit, digest)
    if staged is None:
        # An overlapping publisher may have consumed the staged name.
        try:
            store.make_durable(unit, digest)
        except (ObjectUnavailable, ObjectConflict):
            raise UpmsError("payload_unavailable", reason="not_published") from None
        return
    try:
        store.publish(staged)
        store.make_durable(unit, digest)
    except (ObjectUnavailable, ObjectConflict):
        raise UpmsError("payload_unavailable", reason="object") from None


def recover_publishes(committer: Committer, store: ObjectStore) -> dict[str, str]:
    """Recover committed objects before expiring stages. Return unrecovered refs for repair."""
    repair = {}
    with psycopg.connect(committer.conninfo, autocommit=True) as conn, committer._commit_lock:
        secondary = mirror.pending_copy(committer)
        for revision, ref in mirror.live_references(conn, committer.tenant_id):
            try:
                _publish_ref(store, ref)
            except UpmsError as error:
                if error.code != "payload_unavailable":
                    raise
                if secondary is None:
                    repair[revision] = ref
                    continue
                try:
                    unit, digest, run = parse_payload_ref(ref)
                    mirror.publish(secondary, unit, digest, run)
                    mirror.copy(secondary, store, unit, digest, run)
                except (OSError, ObjectUnavailable, ObjectConflict, UpmsError):
                    repair[revision] = ref
                    continue
            if secondary is not None:
                try:
                    unit, digest, run = parse_payload_ref(ref)
                    # Complete any committed stage before copying from the primary.
                    try:
                        mirror.publish(secondary, unit, digest, run)
                    except UpmsError:
                        mirror.copy(store, secondary, unit, digest, run)
                except (OSError, ObjectUnavailable, ObjectConflict):
                    # An available primary remains readable; status still checks the mirror.
                    pass
    expire_uncommitted(committer, store)
    return repair


def expire_uncommitted(committer: Committer, store: ObjectStore) -> None:
    """Expire stages while preserving a committed reference that awaits publication."""
    with committer._commit_lock, psycopg.connect(committer.conninfo, autocommit=True) as conn:
        def protected(run, unit):
            row = conn.execute(
                "SELECT e.payload_ref FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
                " WHERE e.tenant_id = %s AND e.revision_id = %s"
                " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
                " AND t.logical_or_revision_id IN (e.revision_id, r.logical_id))",
                (committer.tenant_id, unit)).fetchone()
            return row is not None and parse_payload_ref(row[0])[2] == run

        store.expire_staged(protected)
        secondary = mirror.pending_copy(committer)
        if secondary is not None:
            secondary.expire_staged(protected)


@dataclass(frozen=True)
class Source:
    """What distinguishes one capture path from another."""

    operation: str                  # the request's operation name (§6.2)
    channel: str                    # event.channel
    transmitter: str                # event.transmitter_identity
    caller: authz.Caller            # the writer: the owner, with the session for an agent note
    marks: tuple[str, ...]          # the classes a run may carry
    default_class: str              # the class of the whole text when no run is given
    declarations_required: bool
    turn_role: str | None = None

    @property
    def session_id(self) -> str | None:
        return self.caller.session_id

    @property
    def model_derived(self) -> bool:
        return self.session_id is not None and self.turn_role not in ("user", "tool")


def ingestion_identity(committer, namespace, message_id, source_revision=None):
    return hmac.digest(committer.content_key(),
                       canonical.dumps(["deleted-ingestion-v1", namespace, message_id, source_revision]), "sha256")


def _ingested(conn, committer, namespace: str, message_id: str | None, source_revision: str | None = None):
    if message_id is None:
        return None
    retired = conn.execute(
        "SELECT logical_or_revision_id FROM canonical.tombstone WHERE tenant_id = %s AND ingestion_identity = %s",
        (committer.tenant_id, ingestion_identity(committer, namespace, message_id, source_revision))).fetchone()
    if retired is not None:
        return retired[0], None
    return conn.execute(
        "SELECT revision_id, content_hmac FROM canonical.event WHERE tenant_id = %s"
        " AND source_namespace = %s AND source_message_id = %s AND source_revision IS NOT DISTINCT FROM %s",
        (committer.tenant_id, namespace, message_id, source_revision)).fetchone()


def capture_direct(committer: Committer, store: ObjectStore, *, principal: str, request_id: str,
                   scope: str, text: bytes, input_modes: list[ClassRun] | None = None,
                   source_namespace: str = "upms-cli", source_message_id: str | None = None,
                   declarations: list[dict] | None = None, time_zone: str | None = None,
                   source_revision: str | None = None, hook: Callable[[str], None] | None = None,
                   file_type: str | None = None) -> CommitResult:
    source = Source("capture_direct", "direct_entry", "cli", authz.Caller(principal), ("A", "R"), "R", False)
    return _capture(committer, store, source, request_id=request_id, scope=scope, text=text,
                    input_modes=input_modes, source_namespace=source_namespace,
                    source_message_id=source_message_id, source_revision=source_revision,
                    declarations=declarations, time_zone=time_zone, hook=hook, file_type=file_type)


def save_note(committer: Committer, store: ObjectStore, *, principal: str, session_id: str,
              request_id: str, scope: str, text: bytes, marks: list[ClassRun] | None,
              declarations: list[dict] | None, hook: Callable[[str], None] | None = None) -> CommitResult:
    """An agent session's note (§8.1): ``marks`` are the R and X runs; the rest is M."""
    runs = None if marks is None else _note_runs(text, marks)
    source = Source("save_note", "agent_note", "mcp", authz.Caller(principal, session_id), ("M", "R", "X"),
                    "M", True)
    return _capture(committer, store, source, request_id=request_id, scope=scope, text=text,
                    input_modes=runs, source_namespace="upms-mcp", source_message_id=None,
                    declarations=declarations, time_zone=None, hook=hook)


def add_rendering(committer: Committer, store: ObjectStore, *, principal: str, session_id: str,
                  request_id: str, scope: str, edit: rendering.Edit, marks: list[ClassRun],
                  declarations: list[dict] | None, hook: Callable[[str], None] | None = None) -> CommitResult:
    source = Source("add_rendering", "author_rendering", "mcp", authz.Caller(principal, session_id),
                    ("M", "R", "X"), "M", True)
    return _capture(committer, store, source, request_id=request_id, scope=scope, text=b"",
                    input_modes=marks, source_namespace="upms-mcp", source_message_id=None,
                    declarations=declarations, time_zone=None, edit=edit, hook=hook)


def save_checkpoint(committer: Committer, store: ObjectStore, *, principal: str, session_id: str | None,
                    request_id: str, scope: str, arguments: dict,
                    hook: Callable[[str], None] | None = None) -> CommitResult:
    agent = session_id is not None
    transmitter = "mcp" if agent else "cli"
    cls = "M" if agent else "A" if arguments.get("typed_at_prompt") is True else "R"
    source = Source("save_checkpoint", "task_checkpoint", transmitter, authz.Caller(principal, session_id),
                    ("M", "R", "X") if agent else (cls,), cls, agent)
    return _capture(committer, store, source, request_id=request_id, scope=scope, text=b"",
                    input_modes=None, source_namespace=f"upms-{transmitter}", source_message_id=None,
                    declarations=None, time_zone=None, checkpoint_args=arguments, hook=hook)


def parse_frame(frame: object) -> dict:
    """Accept only adapter-observed, typed frame fields. Missing fields stay unknown."""
    if not isinstance(frame, dict) or set(frame) - {
            "speaker", "addressees", "task_ref", "project_ref", "files_in_use", "time", "time_zone",
            "preceding_turn_refs"}:
        raise UpmsError("capture_rejected", reason="context_frame")
    for field, value in frame.items():
        if value == "unknown":
            continue
        if field in ("addressees", "files_in_use", "preceding_turn_refs"):
            if not isinstance(value, list) or not all(isinstance(v, str) and v for v in value):
                raise UpmsError("capture_rejected", reason="context_frame")
            if field == "preceding_turn_refs" and not all(is_id(v) for v in value):
                raise UpmsError("capture_rejected", reason="context_frame")
        elif not isinstance(value, str) or not value or "\x00" in value:
            raise UpmsError("capture_rejected", reason="context_frame")
        if field == "time":
            try:
                if datetime.fromisoformat(value).utcoffset() is None:
                    raise ValueError
            except (ValueError, OverflowError):
                raise UpmsError("capture_rejected", reason="context_frame") from None
    try:
        canonical.dumps(frame)
    except UnicodeEncodeError:
        raise UpmsError("capture_rejected", reason="invalid_utf8") from None
    return frame


def capture_turn(committer: Committer, store: ObjectStore, *, principal: str, session_id: str,
                 transmitter: str, role: str, request_id: str, scope: str, text: bytes, marks: list[ClassRun],
                 declarations: list[dict] | None, frame: dict, source_message_id: str | None = None,
                 source_revision: str | None = None, hook: Callable[[str], None] | None = None) -> CommitResult:
    if role not in ("user", "agent", "tool") or (marks and role != "agent"):
        raise UpmsError("capture_rejected", reason="turn_role")
    cls = {"user": "R", "agent": "M", "tool": "X"}[role]
    source = Source("capture_turn", "captured_turn", transmitter, authz.Caller(principal, session_id),
                    ("M", "R", "X") if role == "agent" else (cls,), cls, False, role)
    return _capture(committer, store, source, request_id=request_id, scope=scope, text=text,
                    input_modes=_note_runs(text, marks) if role == "agent" and marks else None,
                    source_namespace="upms-session:" + session_id, source_message_id=source_message_id,
                    source_revision=source_revision, declarations=declarations, time_zone=None, frame=parse_frame(frame), hook=hook)


def _note_runs(text: bytes, marks: list[ClassRun]) -> list[ClassRun]:
    """The agent's R and X marks, in order and disjoint, with M filling the rest."""
    runs, pos = [], 0
    for m in sorted(marks, key=lambda r: r.byte_start):
        if m.source_class not in ("R", "X") or m.byte_start < pos or m.byte_end <= m.byte_start \
                or m.byte_end > len(text):
            raise UpmsError("capture_rejected", reason="input_mode_marks")
        if m.byte_start > pos:
            runs.append(ClassRun(pos, m.byte_start, "M"))
        runs.append(m)
        pos = m.byte_end
    if pos < len(text):
        runs.append(ClassRun(pos, len(text), "M"))
    return runs


def released_classes(conn, tenant: str, session_id: str, position: int) -> set[str]:
    """The source classes of every revision released to the session's context-sharing group up
    to ``position`` (§8.1): what UPMS knows the session had."""
    from . import release, sessions
    group = sessions.group_of(conn, session_id, position, tenant)
    if group is None:
        raise UpmsError("not_found_or_unauthorized")
    covered = release.releases_covered(conn, group, position, tenant)
    if not covered:
        return set()
    rows = conn.execute(
        "SELECT DISTINCT unnest(r.source_classes) FROM canonical.record r"
        " WHERE r.tenant_id = %s AND r.revision_id IN (SELECT jsonb_array_elements_text(l.released_revisions)"
        "  FROM canonical.release l WHERE l.tenant_id = %s AND l.release_id = ANY(%s))",
        (tenant, tenant, covered)).fetchall()
    return {r[0] for r in rows}


def _capture(committer: Committer, store: ObjectStore, source: Source, *, request_id: str, scope: str,
             text: bytes, input_modes: list[ClassRun] | None, source_namespace: str,
             source_message_id: str | None, declarations: list[dict] | None,
             time_zone: str | None, source_revision: str | None = None, edit: rendering.Edit | None = None,
             checkpoint_args: dict | None = None, frame: dict | None = None,
             hook: Callable[[str], None] | None = None, file_type: str | None = None) -> CommitResult:
    if frame is None:
        observed_at = datetime.now(timezone.utc)
    else:
        observed = frame.get("time", "unknown")
        observed_at = None if observed == "unknown" else datetime.fromisoformat(observed)
    caller = source.caller
    principal = caller.principal
    logical = {"scope": scope, "payload_sha256": hashlib.sha256(text).hexdigest(),
               "input_modes": None if input_modes is None
               else [[r.byte_start, r.byte_end, r.source_class] for r in input_modes],
               "source_namespace": source_namespace, "source_message_id": source_message_id,
               "declarations": declarations or [], "time_zone": time_zone}
    if file_type is not None:
        logical["file_type"] = file_type
    if source_revision is not None:
        logical["source_revision"] = source_revision
    if source.session_id is not None:
        logical["session"] = source.session_id
    if edit is not None:
        logical.update(edit.logical())
    if frame is not None:
        logical.update(frame=frame, turn_role=source.turn_role)
    binding = None
    checkpoint_task = None
    if checkpoint_args is not None:
        # Include malformed wire values in the comparison. The committer persists only the
        # keyed binding and the eventual content-free refusal, never the submitted values.
        wire = json.dumps(checkpoint_args, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
        logical["checkpoint_args_sha256"] = hashlib.sha256(wire.encode("ascii")).hexdigest()
        binding = committer.binding(principal, request_id, source.operation, logical)
    try:
        equality_input = text if frame is None else canonical.dumps(logical)
    except UnicodeEncodeError:
        raise UpmsError("capture_rejected", reason="invalid_utf8") from None
    equality = content_hmac(committer, source_namespace, source_message_id, equality_input) \
        if source_message_id is not None else None

    def authorize(txn: Txn) -> None:
        committer.check_open(scope)
        _authorize(txn.conn, caller, scope, txn.tenant_id)
        if source.session_id is not None:
            _session_is_callers(txn.conn, caller, txn.tenant_id)

    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        result_scope = committer.result_scope_for(c, principal, scope)
        prior = binding is not None and committer.stored(c, binding) is not None

    def commit(apply) -> CommitResult:
        if binding is not None:
            return committer.commit_bound(binding=binding, operation=source.operation,
                                          result_scope=result_scope, authorize=authorize, apply=apply)
        return committer.commit(principal=principal, request_id=request_id,
                                operation=source.operation, logical_args=logical,
                                result_scope=result_scope, authorize=authorize, apply=apply)

    def finish(result: CommitResult) -> CommitResult:
        """Every return of a committed capture passes here (F-I3-04, F-I4-03). A surviving
        receipt whose result content was deleted is returned as it is (F-I4-08)."""
        if result.outcome == "committed" and "revision_id" in result.result:
            if hook is not None and not result.replayed and not result.result.get("existing"):
                hook("capture.after_commit_before_rename")
            ensure_published(committer, store, result.result["revision_id"])
        return result

    def duplicate(txn: Txn) -> dict | None:
        """The ingestion-identity check, run before any quota is charged (F-I3-10)."""
        prior = _ingested(txn.conn, committer, source_namespace, source_message_id, source_revision)
        if prior is None:
            return None
        if prior[1] is not None and hmac.compare_digest(bytes(prior[1]), equality):
            return {"revision_id": prior[0], "existing": True}
        raise UpmsError("capture_rejected", reason="ingestion_identity_conflict")

    if prior:
        return finish(commit(_never_new))

    copied_classes = set()
    try:
        if checkpoint_args is not None:
            allowed = checkpoint.FIELDS | {"declarations", "scope"}
            if source.declarations_required:
                allowed.add("marks")
            else:
                allowed.add("typed_at_prompt")
            if set(checkpoint_args) - allowed:
                raise UpmsError("plan_invalid", reason="argument")
            if not is_id(checkpoint_args.get("scope", scope)):
                raise UpmsError("not_found_or_unauthorized")
            declarations = parse_declarations(checkpoint_args)
            fields = {k: checkpoint_args[k] for k in checkpoint.FIELDS if k in checkpoint_args}
            text = checkpoint.prefix(fields)
            checkpoint_task = fields["task_ref"]
            if source.declarations_required:
                input_modes = _note_runs(text, parse_marks(checkpoint_args.get("marks", [])))
        if source.declarations_required:
            _declarations_given(declarations)            # §8.4, before anything is stored
        if checkpoint_task is not None or frame is not None:
            _capture_metadata(declarations, frame)
        if edit is not None:
            from . import reads

            committer.check_open(scope)
            with reads.read_snapshot(committer.conninfo) as c:
                _authorize(c, caller, scope, committer.tenant_id)
                _session_is_callers(c, caller, committer.tenant_id)
                a, b = edit.authorize(c, committer.tenant_id, caller)
                target = reads.target(c, caller, committer.tenant_id, edit.revision)
                copied_classes.update(target.record_classes)
                original = reads._text(committer, store, target)
                text = rendering.apply(original[a:b], edit.edits)
            input_modes = _note_runs(text, input_modes or [])
            for insertion in edit.edits:
                _never_store(insertion["basis"])
        minimum_bytes = text if checkpoint_task is None else text + checkpoint.suffix(1)
        if file_type is not None and (file_type not in FILE_TYPES or input_modes is not None):
            raise UpmsError("capture_rejected", reason="file_type")
        decoded = _limits(minimum_bytes) if file_type is None else _limits(minimum_bytes, declared_file=True)
        _never_store(decoded)
        runs = _class_runs(text, input_modes, source)
        if not all(_on_boundary(text, r.byte_start) and _on_boundary(text, r.byte_end) for r in runs):
            raise UpmsError("capture_rejected", reason="input_mode_marks")
        committer.check_open(scope)                      # contained at start-up (F-I6-04)
        with psycopg.connect(committer.conninfo, autocommit=True) as c:
            _authorize(c, caller, scope, committer.tenant_id)
            if source.session_id is not None:
                _session_is_callers(c, caller, committer.tenant_id)
            if _ingested(c, committer, source_namespace, source_message_id, source_revision) is not None:
                # Resolved inside the commit, before quota (equal bytes: the same event).
                return finish(commit(lambda txn: duplicate(txn) or _never_new(txn)))
            from .purge import admission
            admission(c, committer.tenant_id)
            _quota(c, scope, len(minimum_bytes))
            if committer.disk is not None:
                committer.disk.require(2 * (len(minimum_bytes) + 64))
            scope_key_ref = committer.scope_key_ref(c, scope)
            eligible, _ = _language_processor_eligible(c, scope)    # preflight only
    except UpmsError as refusal:
        def refuse(txn: Txn, e: UpmsError = refusal) -> dict:
            raise e
        if refusal.code == "disk_reserve":
            outcome = commit(refuse)         # replay wins over a transient refusal
            return finish(outcome)
        if refusal.code not in TERMINAL:
            raise
        return finish(commit(refuse))           # a replay of an earlier success is still published

    rev, run_id, key_id = new_id(), new_id(), new_id()
    classes = sorted({r.source_class for r in runs} | copied_classes)
    if source.model_derived:
        classes = sorted(set(classes) | {"M"})           # model-derived (§8.1); the release union
                                                         # is added in the commit, below
    # UPMS processing outputs carry M plus their inputs' classes (D4 §9.2; F-I5-07); the
    # event keeps its observed classes.
    processing_classes = sorted(set(classes) | {"M"})
    manifest, attempt = new_id(), new_id()

    def record_attempt(txn: Txn) -> bool:
        # §5.2: the manifest is committed before the processor receives input (F-I3-13), and
        # eligibility is read and bound in this same fenced transaction (F-I6-05).
        _authorize(txn.conn, caller, scope, txn.tenant_id)   # bound again under the fence (F-I7-02)
        if edit is not None:
            edit.authorize(txn.conn, txn.tenant_id, caller)
        ok, config_revision = _language_processor_eligible(txn.conn, scope)
        if not ok:
            return False
        txn.insert("input_manifest", {
            "manifest_id": manifest, "processor_identity": DETECTOR_VERSION,
            "input_revisions": [{"revision_id": rev, "source_classes": classes,
                                 "payload_bytes": len(text)}],
            "versions": {"detector": DETECTOR_VERSION, "rule": "I-12",
                         "scripts": lang.script_data_version()},
            "policy_refs": [{"scope_config": scope, "revision_no": config_revision,
                             "eligible": LANGUAGE_PROCESSOR}],
            "snapshot_position": txn.position, "input_coverage": {"bytes": len(text)}})
        txn.insert("record", {"revision_id": attempt, "logical_id": attempt, "kind": "processing",
                              "home_scope": scope, "owner": principal, "schema_version": 1,
                              "source_classes": processing_classes})
        txn.insert("processing", {
            "revision_id": attempt, "processing_kind": "language_tags", "invoker": "capture",
            "input_manifest_ref": manifest, "program_version": DETECTOR_VERSION,
            "configuration_ref": "lang.THRESHOLD=0.8", "outcome": "uncertain",
            "started_at": txn.committed_at})
        return True

    if eligible:
        eligible = committer.internal(record_attempt)    # admitted, or excluded since preflight
    if eligible:
        spans = spans_for(text, runs)                    # the processor receives input only now
    else:
        # The scope does not bind the language identifier: it receives nothing, and every
        # span is tagged und, reported as degraded (core §7.4, §5.9; reading I-15; F-I5-06).
        spans = [(r.byte_start, r.byte_end, r.source_class,
                  lang.TaggedSpan(r.byte_start, r.byte_end, "und", "Zyyy", None)) for r in runs]
    if edit is not None:
        # A rendering represents one original span. Keep its positions continuous
        # across insertions and source-class marks.
        tags = {(t.language, t.script) for _, _, _, t in spans}
        language, script = next(iter(tags)) if len(tags) == 1 else ("und", "Zyyy")
        confidence = [t.confidence for _, _, _, t in spans if t.confidence is not None]
        spans = [(0, len(text), "M", lang.TaggedSpan(0, len(text), language, script,
                 min(confidence) if confidence and len(tags) == 1 else None))]
    key = os.urandom(crypto.KEY_BYTES)
    wrapped = committer.kms.wrap(scope_key_ref, key, crypto.wrap_context(committer.tenant_id, key_id, 1, rev))
    def stage(payload: bytes) -> Staged:
        sealed = crypto.seal(key, committer.tenant_id, rev, "payload", payload)
        if committer.disk is None:
            staged = store.stage(run_id, rev, sealed)
        else:
            with committer.disk.staging(2 * len(sealed)):
                staged = store.stage(run_id, rev, sealed)
        if hook is not None:
            hook("capture.after_stage")
        return staged

    staged_payload = stage(text) if checkpoint_task is None else None

    def apply(txn: Txn) -> dict:
        dup = duplicate(txn)
        if dup is not None:
            return dup
        if edit is not None:
            edit.authorize(txn.conn, txn.tenant_id, caller)
        payload = text if checkpoint_task is None else text + checkpoint.suffix(txn.position)
        if checkpoint_task is not None:
            _limits(payload)
        from .purge import admission
        admission(txn.conn, txn.tenant_id)
        _quota(txn.conn, scope, len(payload))
        if committer.disk is not None:
            disk_writes.enter_context(committer.disk.staging(len(payload) + 64))
        record_classes = classes
        if source.model_derived:
            record_classes = sorted(set(classes) | released_classes(txn.conn, txn.tenant_id,
                                                                    source.session_id, txn.position))
        for d in declarations or []:
            if d.get("kind") == "referent":
                # Readable as a read would serve it: rights, then containment (§14.6).
                if not is_id(d.get("referent_ref")) or not authz.readable(txn.conn, caller, d["referent_ref"]):
                    raise UpmsError("declaration_referent_unreadable")
            elif d.get("kind") not in ("index_term", "none"):
                raise UpmsError("capture_rejected", reason="declaration_kind")
        staged = staged_payload if staged_payload is not None else stage(payload)
        try:
            store.require_staged(staged)
        except ObjectUnavailable:
            raise UpmsError("payload_unavailable", reason="stage") from None
        mirror.stage(store, mirror.pending_copy(committer), staged)
        payload_ref = f"{rev}:{staged.digest}:{run_id}"
        payload_spans = spans
        if checkpoint_task is not None:
            payload_spans = [*spans, (len(text), len(payload), source.default_class,
                             lang.TaggedSpan(len(text), len(payload), "und", "Zyyy", None))]
        # The key was wrapped before this transaction; a rotation committed since then moved the
        # scope to a new version, so the key is wrapped again under the scope's current one, which
        # this fenced transaction reads (reading I-62).
        current = committer.scope_key_ref(txn.conn, scope)
        wrapper, wrapped_now = scope_key_ref, wrapped
        if current != scope_key_ref:
            wrapper = current
            wrapped_now = committer.kms.wrap(current, key, crypto.wrap_context(committer.tenant_id, key_id, 1, rev))
        txn.insert("key_inventory", {
            "key_id": key_id, "key_version": 1, "key_kind": "unit_data", "subject_ref": rev,
            "wrapped_key": wrapped_now, "scope_key_ref": wrapper,
            "copies": [{"wrapper": "kms", "identity": wrapper}], "state": "live"})
        txn._unit_keys[rev] = (key, committer.key_cache.clock())
        txn.insert("record", {"revision_id": rev, "logical_id": new_id(),
                              "kind": "rendering" if edit is not None else "event",
                              "home_scope": scope, "owner": principal, "schema_version": 1,
                              "source_classes": record_classes})
        event = {
            "revision_id": rev, "channel": source.channel, "witness_principal": principal,
            "transmitter_identity": source.transmitter, "source_namespace": source_namespace,
            "source_message_id": source_message_id, "source_revision": source_revision,
            "observed_at": observed_at,
            "observed_precision": "unknown" if observed_at is None else "exact",
            "payload_ref": payload_ref, "payload_bytes": len(payload),
            "content_hmac": equality, "session_id": source.session_id,
            "declarations_state": ("present" if declarations else
                                   "missing" if source.turn_role == "agent" else "not_required")}
        if checkpoint_task is not None:
            event["checkpoint_task_key"] = checkpoint.task_key(committer, scope, checkpoint_task)
        txn.insert("event", event)
        if checkpoint_task is not None:
            checkpoint.record_references(txn, rev, fields)
        contained, = txn.conn.execute("SELECT containment FROM canonical.scope WHERE scope_id = %s",
                                       (scope,)).fetchone()
        for no, (a, b, cls, t) in enumerate(payload_spans):
            txn.insert("span", {"revision_id": rev, "span_no": no, "byte_start": a, "byte_end": b,
                                "source_class": cls, "language": t.language, "script": t.script,
                                "language_deferred": contained if not eligible else None,
                                "language_confidence": None if t.confidence is None
                                else round(t.confidence, 3)})
        if edit is not None:
            txn.insert("rendering", {"revision_id": rev, "of_revision": edit.revision, "of_span": edit.span,
                                     "edit_link_refs": edit.links(),
                                     "sealed": txn.seal(rev, scope, "rendering",
                                                        {"edits": edit.edits, "context_drawn_on": edit.context,
                                                         "marks": logical["input_modes"]})})
            txn.insert("ancestry_edge", {"child_revision": rev, "parent_ref": edit.revision,
                                         "edge_kind": "renders"})
        # The frame holds only what the path authenticates (§8.4): the session and the speaker
        # it implies, the time and the scope; nothing is inferred from the content (FRAME-1).
        speaker = principal if source.session_id is None else f"session:{source.session_id}"
        metadata = frame or {}
        if source.turn_role == "user":
            speaker = principal
        elif source.turn_role == "tool":
            speaker = "unknown"
        if frame is not None:
            time_zone_value = frame.get("time_zone")
            time_zone_value = None if time_zone_value == "unknown" or observed_at is None else time_zone_value
        else:
            time_zone_value = time_zone
        txn.insert("context_frame", {
            "revision_id": rev, "session_id": source.session_id, "session_unknown": False,
            "frame_time": observed_at, "time_zone": time_zone_value, "frame_scope": scope,
            "preceding_turn_refs": Jsonb(metadata.get("preceding_turn_refs", "unknown")),
            "sealed": txn.seal(rev, scope, "context_frame", {
                "speaker": metadata.get("speaker", speaker), "addressees": metadata.get("addressees", "unknown"),
                "task_ref": metadata.get("task_ref", checkpoint_task or "unknown"),
                "project_ref": metadata.get("project_ref", "unknown"),
                "files_in_use": metadata.get("files_in_use", "unknown")})})
        if source.session_id is not None:
            from . import release
            release.exposure_edge(txn, rev, source.session_id)     # §13.3
        for no, d in enumerate(declarations or []):
            store_declaration(txn, rev, scope, no, d)
        if hook is not None:
            txn.before_commit = lambda: hook("commit.mid_canonical_transaction")
        if not eligible:
            txn.advance_epoch(scope)
            txn.outbox("event_committed", [rev])
            # Under containment, language processing is deferred (§14.6, §8.3); otherwise the
            # scope's configuration does not bind the identifier (I-15).
            return {"revision_id": rev, "spans": len(payload_spans), "source_classes": record_classes,
                    "language_tags": "deferred_contained" if contained else "processor_ineligible"}
        output = new_id()
        txn.insert("record", {"revision_id": output, "logical_id": output, "kind": "processing",
                              "home_scope": scope, "owner": principal, "schema_version": 1,
                              "source_classes": processing_classes})
        txn.insert("processing", {
            "revision_id": output, "processing_kind": "language_tags", "invoker": "capture",
            "input_manifest_ref": manifest, "program_version": DETECTOR_VERSION,
            "configuration_ref": "lang.THRESHOLD=0.8", "output_ref": rev, "outcome": "completed",
            "started_at": txn.committed_at, "completed_at": txn.committed_at})
        txn.advance_epoch(scope)
        txn.outbox("event_committed", [rev])
        return {"revision_id": rev, "spans": len(payload_spans), "source_classes": record_classes}

    with ExitStack() as disk_writes:
        return finish(commit(apply))


def _authorize(conn, caller: authz.Caller, scope: str, tenant: str) -> None:
    """Direct entry is the scope owner's (§8.1), in the committer's tenant (F-I7-02), and needs
    the current ``write`` right (F-I3-06)."""
    row = conn.execute(
        "SELECT s.owner FROM canonical.scope s JOIN canonical.principal p ON p.principal_id = s.owner"
        " WHERE s.scope_id = %s AND s.tenant_id = %s AND p.tenant_id = %s",
        (scope, tenant, tenant)).fetchone()
    if row is None or row[0] != caller.principal:
        raise UpmsError("not_found_or_unauthorized")
    authz.require_scope(conn, caller, scope, "w")


def _session_is_callers(conn, caller: authz.Caller, tenant: str) -> None:
    """An agent note's session is the writer's own, in this tenant, and not ended."""
    if conn.execute("SELECT 1 FROM canonical.session WHERE session_id = %s AND principal_id = %s"
                    " AND tenant_id = %s AND ended_by_restore IS NULL",
                    (caller.session_id, caller.principal, tenant)).fetchone() is None:
        raise UpmsError("not_found_or_unauthorized")


def _declarations_given(declarations: list[dict] | None) -> None:
    """§8.4: required from an agent session; exactly one ``none`` entry is the explicit empty
    declaration, and ``none`` beside another entry is not a declaration (reading R-3)."""
    if not declarations:
        raise UpmsError("declarations_required")
    if any(d.get("kind") == "none" for d in declarations) and len(declarations) != 1:
        raise UpmsError("capture_rejected", reason="declaration_kind")


def _capture_metadata(declarations: list[dict] | None, frame: dict | None) -> None:
    for d in declarations or []:
        kind = d.get("kind")
        optional = {"referent": {"referent_ref", "mention"}, "index_term": {"term", "mention"}, "none": set()}
        if (not isinstance(kind, str) or kind not in optional or set(d) - (optional[kind] | {"kind"})
                or any(not isinstance(v, str) for v in d.values())
                or (kind == "index_term" and not d.get("term"))
                or (kind == "none" and len(declarations) != 1)):
            raise UpmsError("capture_rejected", reason="declaration_kind")
    # Metadata is memory too, subject to the same deterministic screening.
    _never_store(canonical.dumps([declarations, frame]).decode("utf-8"))


def parse_marks(value: object) -> list[ClassRun]:
    if not isinstance(value, list) or not all(
            isinstance(m, list) and len(m) == 3 and type(m[0]) is int and type(m[1]) is int
            and isinstance(m[2], str) for m in value):
        raise UpmsError("capture_rejected", reason="input_mode_marks")
    return [ClassRun(*m) for m in value]


def mention_words(text):
    return tuple(word.strip(".,;:!?").casefold() for word in text.split())


def mention_digest(key, words):
    return hmac.digest(key, canonical.dumps(["referent-phrase", list(words)]), "sha256")


def store_declaration(txn, revision, scope, number, declaration):
    kind = declaration["kind"]
    mention = declaration.get("mention")
    words = mention_words(mention or "")
    txn.insert("declaration", {
        "revision_id": revision, "declaration_no": number, "declaration_kind": kind,
        "referent_ref": declaration.get("referent_ref"),
        "mention_key": (mention_digest(txn._committer.content_key(), words)
                           if kind == "referent" else None),
        "sealed": txn.seal(revision, scope, f"declaration:{number}",
                           {"mention": mention, "term": declaration.get("term")})})


def parse_declarations(args: dict) -> list[dict] | None:
    value = args.get("declarations")
    if value is not None and not (isinstance(value, list) and all(
            isinstance(d, dict) and all(isinstance(v, str) for v in d.values()) for d in value)):
        raise UpmsError("capture_rejected", reason="declaration_kind")
    try:
        canonical.dumps(value)
    except UnicodeEncodeError:
        raise UpmsError("capture_rejected", reason="invalid_utf8") from None
    return value


def _never_new(txn: Txn) -> dict:
    # The identity was seen before the commit; it cannot have disappeared under the fence
    # unless the event was deleted, in which case the capture is refused, not recreated.
    raise UpmsError("capture_rejected", reason="ingestion_identity_conflict")
