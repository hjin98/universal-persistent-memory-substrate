"""Canonical correction, suppression and redaction (D4 §§7.1, 12.3–12.5)."""
from __future__ import annotations

from contextlib import suppress
import json
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from .db.serving import connect
from . import authz, bcp47, canonical, capture, checkpoint, coordination, crypto, lang, reads, release, rendering
from . import mirror
from . import borders, lexical, opening
from .committer import request_ref
from .errors import UpmsError
from .objectstore import ObjectUnavailable
from .ids import is_id, new_id
from .logged import Prepared, Unlogged

WRITE_OPERATIONS = ("correct", "suppress", "lift_suppression", "redact")


def suppressed(conn, tenant, revision):
    """Whether the item is put away. A suppression holds for the item: a correction or redaction gives it a new
    revision and lifts nothing, so the last act on any of its revisions decides (core §6.6; D4 §12.4)."""
    row = conn.execute(
        "SELECT state FROM canonical.control"
        " WHERE tenant_id = %s AND control_kind = 'suppression' AND target_refs ?| (SELECT array_agg(r.revision_id)"
        " FROM canonical.record o JOIN canonical.record r USING (tenant_id, logical_id)"
        " WHERE o.tenant_id = %s AND o.revision_id = %s)"
        " ORDER BY commit_position DESC LIMIT 1", (tenant, tenant, revision)).fetchone()
    return row is not None and row[0] == "active"


def redacted(conn, tenant, revision):
    return conn.execute(
        "SELECT 1 FROM canonical.control WHERE tenant_id = %s AND control_kind = 'redaction'"
        " AND state = 'applied' AND target_refs @> jsonb_build_array(%s::text) LIMIT 1",
        (tenant, revision)).fetchone() is not None


def _invalid(reason):
    return UpmsError("capture_rejected", reason=reason)


def _ranges(value):
    if not isinstance(value, list) or not 0 < len(value) <= 4096:
        raise _invalid("redaction_ranges")
    pairs = []
    for part in value:
        if (not isinstance(part, dict) or set(part) != {"byte_start", "byte_end"}
                or any(type(at) is not int for at in part.values())):
            raise _invalid("redaction_ranges")
        pairs.append([part["byte_start"], part["byte_end"]])
    return sorted(pairs)


def retain(raw: bytes, ranges: list) -> tuple[bytes, list]:
    """Return retained bytes and [new start, new end, original start] intervals."""
    parts, offsets, cursor, new = [], [], 0, 0
    for start, end in [*ranges, [len(raw), len(raw)]]:
        if (not cursor <= start <= end <= len(raw)
                or not all(capture._on_boundary(raw, at) for at in (start, end))):
            raise _invalid("redaction_boundary")
        if cursor < start:
            parts.append(raw[cursor:start])
            offsets.append([new, new + start - cursor, cursor])
            new += start - cursor
        cursor = end
    return b"".join(parts), offsets


def _authorized(conn, tenant, principal, state):
    target = state["target"]
    caller = authz.Caller(principal, state.get("actor_session"), route="inspection")
    if not is_id(target):
        raise UpmsError("not_found_or_unauthorized")
    authz.require(conn, caller, target, "w")
    row = conn.execute(
        "SELECT logical_id, home_scope, kind, owner, restriction_tags FROM canonical.record"
        " WHERE tenant_id = %s AND revision_id = %s", (tenant, target)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    if caller.session_id is None and row[3] != principal:
        authz.require_scope(conn, caller, row[1], "c")
    return row


def _current(conn, tenant, target, logical, expected, caller=None):
    current, = conn.execute(
        "SELECT revision_id FROM canonical.record WHERE tenant_id = %s AND logical_id = %s"
        " ORDER BY commit_position DESC, revision_id DESC LIMIT 1", (tenant, logical)).fetchone()
    if current != expected or current != target or rendering.inactive(conn, tenant, [target]):
        fields = {"current_revision": current} if caller is None or authz.readable(conn, caller, current) else {}
        raise UpmsError("revision_conflict", **fields)


def _new_text(value):
    """The bytes of a corrected text, if text of this form may be stored."""
    if not isinstance(value, str):
        raise _invalid("replacement")
    try:
        payload = value.encode("utf-8")
    except UnicodeEncodeError:
        raise _invalid("invalid_utf8") from None
    capture._never_store(capture._limits(payload))
    return payload


def _may_replace(conn, tenant, caller, target, mode):
    """Whether the caller may supersede or withdraw this coordination record (D4 §12.1 item 4). A new text needs an
    open record, since no status returns to open (core §6.9). A retraction changes no status."""
    author, session, status = conn.execute(
        "SELECT author, session_id, status FROM canonical.coordination WHERE tenant_id = %s AND revision_id = %s",
        (tenant, target)).fetchone()
    if not coordination._can_close(conn, caller, target, author, session):
        return False
    if mode == "replacement" and status != "open":
        raise coordination._revision_conflict(conn, tenant, caller, target)
    return True


def _control(txn, state, principal, control, kind):
    scope, target = state["scope_id"], state["target"]
    # A control cannot disclose a target to a reader barred by its tags.
    row = txn.conn.execute("SELECT restriction_tags FROM canonical.record"
                           " WHERE tenant_id = %s AND revision_id = %s", (txn.tenant_id, target)).fetchone()
    txn.insert("record", {"revision_id": control, "logical_id": control, "kind": "control",
                          "home_scope": scope, "owner": principal, "schema_version": 1,
                          "source_classes": ["M"] if state.get("actor_session") else ["A"],
                          "restriction_tags": row[0] if row else []})
    txn.insert("control", {"revision_id": control, "control_kind": kind,
                           "target_refs": [target], "state": state.get("state", "applied"),
                           "reason_class": state.get("mode"), "replacement_ref": state.get("replacement"),
                           "actor_session": state.get("actor_session"),
                           "language_tag": Jsonb(state["language_tag"]) if "language_tag" in state else None})
    if state.get("actor_session") and txn.conn.execute(
            "SELECT 1 FROM canonical.session WHERE tenant_id = %s AND session_id = %s",
            (txn.tenant_id, state["actor_session"])).fetchone() is not None:
        release.exposure_edge(txn, control, state["actor_session"])
    if kind == "correction" and state.get("mode") != "language_tag":
        from .similarity import queue_rewrite
        queue_rewrite(txn, scope, target)
    txn.advance_epoch(scope)
    txn.outbox(kind + "_applied", [control, *([state["replacement"]] if state.get("replacement") else [])])


def set_suppression(committer, caller, operation, request_id, args):
    state = {"target": args.get("target_revision"), "actor_session": caller.session_id}

    def authorize(txn):
        _, scope, *_ = _authorized(txn.conn, txn.tenant_id, caller.principal, state)
        committer.check_open(scope)
        state["scope_id"] = scope

    def apply(txn):
        if set(args) - {"target_revision", "expected_revision"}:
            raise _invalid("argument")
        target = state["target"]
        logical, *_ = _authorized(txn.conn, txn.tenant_id, caller.principal, state)
        _current(txn.conn, txn.tenant_id, target, logical, args.get("expected_revision", target), caller)
        active = operation == "suppress"
        state["state"] = "active" if active else "lifted"
        control = new_id()
        _control(txn, state, caller.principal, control, "suppression")
        # Suppression changes proactive eligibility, including already assembled output.
        return {"control_id": control, "status": "suppressed" if active else "lifted",
                "proactive_cutoff_position": txn.position,
                "barrier_cutoff": release.fence(txn, [state["scope_id"]], caller.principal, proactive_only=True,
                                               hub_revisions=[state["target"]]).cutoff}

    with connect(committer.conninfo, autocommit=True) as conn:
        scope = committer.result_scope_for(conn, caller.principal, None)
    return committer.commit(principal=caller.principal, request_id=request_id, operation=operation,
                            logical_args={**args, "actor_session": caller.session_id}, result_scope=scope,
                            authorize=authorize, apply=apply)


class Barrier:
    """A correction or redaction, prepared under current authorization and logged without text."""

    def __init__(self, kind, tenant, committer=None, store=None, hook=None):
        self.kind, self.tenant = kind, tenant
        self.committer, self.store, self.hook = committer, store, hook
        self.ops = None
        self.prepared_plan = None
        self.unpublished: set[str] = set()      # replacements in force whose file may still be staged

    def validate(self, args):
        redaction = self.kind == "redaction"
        field = "event_revision" if redaction else "target_revision"
        modes = {"remove_spans"} if redaction else {"replacement", "retraction", "language_tag"}
        if set(args) - {field, "expected_revision", "actor_session", *modes}:
            raise _invalid("argument")
        return {**args, "target": args.get(field)}

    def authorize(self, conn, principal, state):
        _authorized(conn, self.tenant, principal, state)

    def reading(self):
        return self.committer.reading()

    def prepare(self, conn, principal, state):
        target = state["target"]
        logical, scope, kind, _, _ = _authorized(conn, self.tenant, principal, state)
        expected = state.get("expected_revision", target)
        caller = authz.Caller(principal, state.get("actor_session"), route="inspection")
        _current(conn, self.tenant, target, logical, expected, caller)
        replay = {"target": target, "scope_id": scope, "actor_session": caller.session_id,
                  "mode": "replacement"}
        reserved_bytes = None
        given = {"replacement", "retraction", "language_tag"} & state.keys()
        if kind == "coordination" and (given == {"replacement"}
                                       or given == {"retraction"} and state["retraction"] is True):
            mode, = given                                   # the form, then the right, then the old text
            if mode == "replacement":
                _new_text(state["replacement"])
            if not _may_replace(conn, self.tenant, authz.Caller(principal, caller.session_id), target, mode):
                return Unlogged(scope, lambda txn: self._conflict(txn, principal, state, mode))
        if "language_tag" in state:
            requested = state["language_tag"]
            if ("retraction" in state or "replacement" in state or kind != "event"
                    or not isinstance(requested, dict) or set(requested) != {"span", "tag"}
                    or type(requested["span"]) is not int or not 0 <= requested["span"] <= 2**31 - 1
                    or not bcp47.is_well_formed(requested["tag"])):
                raise _invalid("language_tag")
            capture._never_store(requested["tag"])
            status = opening.state(conn, self.tenant, target)
            if opening.waiting(status):
                authz.require(conn, caller, target, "r")
                raise opening.unavailable(target)
            span = requested["span"]
            if conn.execute("SELECT 1 FROM canonical.event WHERE tenant_id=%s AND revision_id=%s"
                            " AND channel='task_checkpoint'", (self.tenant, target)).fetchone():
                row = conn.execute(
                    "SELECT span_no FROM canonical.open_span WHERE tenant_id=%s AND revision_id=%s AND checkpoint_part=%s"
                    " ORDER BY span_no OFFSET %s LIMIT 1", (self.tenant, target, checkpoint.RETAINED, span)).fetchone()
                if row is None:
                    raise _invalid("language_span")
                span, = row
            generation = _generation(conn, self.tenant, target, span)
            if generation is None:
                raise _invalid("language_span")
            replay.update(mode="language_tag", language_tag={**requested, "span": span, "generation": generation + 1})
            if span != requested["span"]:
                # Replay applies the stored row. A reissued request names the retrieval ordinal again.
                replay["named_span"] = requested["span"]
            stage = None
            if requested["tag"].lower() == "zh":
                start, end, script = conn.execute(
                    "SELECT byte_start, byte_end, script FROM canonical.span"
                    " WHERE tenant_id=%s AND revision_id=%s AND span_no=%s",
                    (self.tenant, target, span)).fetchone()
                replay["language_tag"]["script"] = script
                if script not in ("Hans", "Hant") and self.store is not None:
                    # The text is read once the scope is admitted, before anything is logged.
                    stage = {"classify": reads.target(conn, caller, self.tenant, target), "range": (start, end)}
        elif self.kind == "redaction":
            if kind != "event":
                raise _invalid("redaction_target")
            selected = reads.target(conn, caller, self.tenant, target, payload_only=True)
            if selected.channel == "task_checkpoint":
                raise _invalid("redaction_target")
            ranges = _ranges(state.get("remove_spans"))
            if any(a >= b for a, b in ranges):
                raise _invalid("redaction_ranges")
            raw = reads._text(self.committer, self.store, selected, allow_waiting=True)
            payload, offsets = retain(raw, ranges)
            from . import deletion
            replay["purge_units"] = deletion.units(conn, self.committer, [target])
            replay["remove_spans"] = ranges
            stage = {"payload": payload.decode("utf-8"), "offsets": offsets}
            original_map, = conn.execute(
                "SELECT redaction_offsets FROM canonical.event WHERE tenant_id=%s AND revision_id=%s",
                (self.tenant, target)).fetchone()
            if original_map is not None:
                gaps, complete = borders.gap_maps(conn, self.tenant, [target])[target]
                stage["stored_offsets"] = borders.redaction_map(offsets, gaps, complete)
            if (opening.waiting(selected.opening) or offsets and conn.execute(
                    "SELECT 1 FROM canonical.span WHERE tenant_id=%s AND revision_id=%s"
                    " ORDER BY span_no OFFSET %s LIMIT 1",
                    (self.tenant, target, max(0, opening.LIMIT - len(offsets) + 1))).fetchone()):
                rows, prior_waiting = opening.project(conn, self.tenant, target, payload, offsets)
                if prior_waiting or len(rows) > opening.LIMIT:
                    stage.update(rows=rows, span_plan=opening.pack(rows))
                    replay["prepared_payload"] = True
        elif state.get("retraction") is True and "replacement" not in state:
            if kind not in ("event", "coordination", "rendering"):
                raise _invalid("correction_target")
            replay["mode"], stage = "retraction", None
        elif "replacement" in state and "retraction" not in state:
            stage, payload_bytes = self._replacement(conn, caller, target, kind, state["replacement"])
            capture._quota(conn, scope, payload_bytes)
            reserved_bytes = payload_bytes
        else:
            raise _invalid("correction_mode")
        ids = [new_id()]
        refs = [target] + ([caller.session_id] if caller.session_id is not None else [])
        if stage is not None and "classify" not in stage:
            replay["replacement"] = new_id()
            ids.append(replay["replacement"])
            refs.append(replay["replacement"])
        return Prepared(replay, ids, refs, {"current_revision": expected}, scope, stage, reserved_bytes)

    def _conflict(self, txn, principal, state, mode):
        """Record the attempt on another author's record, as a refused closing is. It adds no text and no
        correction, so the log has nothing to keep."""
        target, caller = state["target"], authz.Caller(principal, state.get("actor_session"))
        _, scope, _, _, tags = _authorized(txn.conn, self.tenant, principal, state)
        self.committer.check_open(scope)
        return coordination.act(txn, caller, scope, target, "superseded" if mode == "replacement" else "withdrawn",
                                False, None, "mcp" if caller.session_id else "cli",
                                coordination._classes(txn, caller, {}, ""), tags, [])

    def _chinese_script(self, target, start, end, recorded):
        """The script of a span corrected to ``zh`` without one (D4 §12.3)."""
        try:
            text = reads._text(self.committer, self.store, target)[start:end].decode("utf-8")
        except UpmsError as error:
            # Only a lost text leaves the tag without its script. After an outage the owner asks again: the
            # correction ends the search for the span's language, so nothing would add the script (F-B29-06).
            if error.code != "payload_unavailable" or error.fields.get("reason") in ("kms", "key_deadline", "payload_io"):
                raise
            return recorded
        return lang.chinese_script(text) if lang.has_han(text) else recorded

    def _replacement(self, conn, caller, target, kind, value):
        if kind == "event":
            selected = reads.target(conn, caller, self.tenant, target)
            if selected.channel == "task_checkpoint":
                if not isinstance(value, dict):
                    raise _invalid("checkpoint_fields")
                # The watermark is assigned at commit. Allow for any bigint position.
                size = len(checkpoint.prefix(value)) + len(checkpoint.suffix(2**63 - 1))
                return {"checkpoint": value}, size
        if kind == "rendering":
            if not isinstance(value, dict) or set(value) - {"edits", "context_drawn_on"}:
                raise _invalid("rendering_edit")
            source, span = conn.execute(
                "SELECT of_revision, of_span FROM canonical.rendering WHERE tenant_id = %s AND revision_id = %s",
                (self.tenant, target)).fetchone()
            edit = rendering.parse(source, span, value.get("edits"), value.get("context_drawn_on", []))
            capture.screen_fields(edit.edits)
            start, end = edit.authorize(conn, self.tenant, caller)
            original = reads._text(self.committer, self.store, reads.target(conn, caller, self.tenant, source))
            raw = rendering.apply(original[start:end], edit.edits)
            data = {"rendering": edit.logical(), "payload": raw.decode("utf-8")}
        elif kind in ("event", "coordination"):
            data = {"payload": value}
        else:
            raise _invalid("replacement")
        payload = _new_text(data["payload"])
        if kind == "coordination":
            sealed, = conn.execute("SELECT sealed FROM canonical.coordination"
                                   " WHERE tenant_id = %s AND revision_id = %s", (self.tenant, target)).fetchone()
            document = self._coordination_document(conn, target, sealed, data["payload"])
            payload = canonical.dumps(document)
        return data, len(payload)

    def _coordination_document(self, conn, target, sealed, value):
        doc = coordination._open(conn, self.committer, target, "coordination", sealed)
        doc["value"] = value
        return doc

    def stage(self, prepared):
        if "classify" in prepared.stage:
            tag = prepared.replayable_state["language_tag"]
            tag["script"] = self._chinese_script(prepared.stage["classify"], *prepared.stage["range"], tag["script"])
            return
        scope = prepared.result_scope
        revision = prepared.replayable_state["replacement"]
        if "span_plan" in prepared.stage:
            self._stage_opening(prepared.stage, scope, revision)
            if self.hook is not None:
                self.hook("redact.after_stage")
            return
        def write(txn):
            crypto.check_read(scope)
            if prepared.reserved_bytes is not None:
                capture._quota(txn.conn, scope, prepared.reserved_bytes)
            key_id = new_id()
            scope_key = self.committer.scope_key_ref(txn.conn, scope)
            key = crypto.new_key()
            wrapped = self.committer.kms.wrap(
                scope_key, key, crypto.wrap_context(self.tenant, key_id, 1, revision))
            sealed = crypto.seal(key, self.tenant, revision, "lifecycle_stage", canonical.dumps(prepared.stage))
            txn.conn.execute(
                "INSERT INTO upms_meta.lifecycle_stage"
                " (revision_id, tenant_id, commit_position, committed_at, key_id, scope_key_ref, wrapped_key, sealed,"
                " reserved_scope, reserved_bytes) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (revision, txn.tenant_id, txn.position, txn.committed_at, key_id, scope_key, wrapped, sealed,
                 scope if prepared.reserved_bytes is not None else None, prepared.reserved_bytes))
        self.committer.internal(write)
        if self.kind == "redaction" and self.hook is not None:
            self.hook("redact.after_stage")

    def _stage_opening(self, data, scope, revision):
        """Stash the already verified payload object and encrypted preparation metadata."""
        key_id, run = new_id(), new_id()
        raw = data["payload"].encode()
        with reads.read_snapshot(self.committer.conninfo) as conn:
            wrapper = self.committer.scope_key_ref(conn, scope)
        wrapped, sealed = capture.seal_new(self.committer, wrapper, key_id, revision, raw)
        with capture.payload_io():
            staged = self.store.stage(run, revision, sealed)
            self.store.require_staged(staged)
        binding = mirror.generation(self.committer)
        remote_stage = mirror.stage(self.store, binding.store, staged) if binding is not None else None
        metadata = {"offsets": data["offsets"]}
        if "stored_offsets" in data:
            metadata["stored_offsets"] = data["stored_offsets"]
        metadata.update(payload_bytes=len(raw), payload_ref=f"{revision}:{staged.digest}:{run}")

        def write(txn):
            mirror.require_stage(self.committer, binding, remote_stage)
            key, _ = self.committer.unwrap_with_time(key_id, 1, revision, wrapped, wrapper, cache=False)
            metadata_cipher = crypto.seal(key, self.tenant, revision, "lifecycle_stage", canonical.dumps(metadata))
            txn.conn.execute(
                "INSERT INTO upms_meta.lifecycle_stage"
                " (revision_id, tenant_id, commit_position, committed_at, key_id, scope_key_ref, wrapped_key, sealed)"
                " VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                (revision, txn.tenant_id, txn.position, txn.committed_at, key_id, wrapper, wrapped, metadata_cipher))
        self.committer.internal(write)
        # An undecided request can regenerate this cache from its verified
        # stage and the still-live original. The first commit stores the plan.
        self.prepared_plan = revision, data["rows"], data["span_plan"], crypto.started()

    def preconditions_hold(self, conn, entry):
        state = entry["replayable_state"]
        target = state["target"]
        row = conn.execute("SELECT logical_id FROM canonical.record WHERE tenant_id = %s AND revision_id = %s",
                           (self.tenant, target)).fetchone()
        if row is None:
            return False
        try:
            _current(conn, self.tenant, target, row[0], entry["preconditions"]["current_revision"])
        except UpmsError:
            return False
        if state["mode"] == "language_tag":
            tag = state["language_tag"]
            return _generation(conn, self.tenant, target, tag["span"]) == tag["generation"] - 1
        return True

    def apply_live(self, txn, entry):
        state = entry["replayable_state"]
        principal = entry["request_binding"]["principal"]
        target = state["target"]
        logical, scope, kind, _, _ = _authorized(txn.conn, txn.tenant_id, principal, state)
        _current(txn.conn, txn.tenant_id, target, logical, entry["preconditions"]["current_revision"],
                 authz.Caller(principal, state.get("actor_session"), route="inspection"))
        if kind == "coordination" and not _may_replace(
                txn.conn, self.tenant, authz.Caller(principal, state.get("actor_session")), target, state["mode"]):
            raise UpmsError("forbidden")
        revision = state.get("replacement")
        waiting = revision is not None and self._publish(txn, state, principal, kind)
        if self.kind == "redaction" and self.hook is not None:
            self.hook("commit.mid_canonical_transaction")
        control = entry["allocated_ids"][0]
        if state["mode"] == "language_tag":
            if not self.preconditions_hold(txn.conn, entry):
                raise UpmsError("revision_conflict", reason="analysis_generation")
            _apply_language_tag(txn, state)
        _control(txn, state, principal, control, self.kind)
        from . import deletion

        if self.kind == "redaction":
            targets = deletion.units(txn.conn, self.committer, [target])
            if targets != state.get("purge_units", targets):
                raise UpmsError("revision_conflict", reason="redaction_dependencies")
            deletion.redaction_barrier(txn, entry, targets)
            cutoff, = txn.conn.execute("SELECT barrier_cutoff FROM canonical.deletion WHERE deletion_id = %s",
                                       (control,)).fetchone()
        else:
            cutoff, _ = deletion.fence_removal(txn, {scope}, principal, [target], analysis=state["mode"] == "language_tag")
        result = {"status": "applied", "control_id": control, "revision_id": revision or control,
                  "barrier_cutoff": cutoff}
        if waiting:
            result["_opening_required"] = True
        return result

    def apply_decided(self, txn, entry):
        state = entry["replayable_state"]
        control = entry["allocated_ids"][0]
        if txn.conn.execute("SELECT 1 FROM canonical.control WHERE tenant_id = %s AND revision_id = %s",
                            (txn.tenant_id, control)).fetchone() is None:
            principal = entry["request_binding"]["principal"]
            if state["mode"] == "language_tag":
                _apply_language_tag(txn, state, replay=True)
            _control(txn, state, principal, control, self.kind)
            if self.kind != "redaction":
                from . import deletion

                deletion.fence_removal(txn, {state["scope_id"]}, principal, [state["target"]],
                                       analysis=state["mode"] == "language_tag")
        if self.kind == "redaction":
            self._restore_deletion(txn, entry)

    def _restore_deletion(self, txn, entry):
        from . import deletion
        state = entry["replayable_state"]
        targets = state.get("purge_units")
        if targets is None:
            # Existing redaction entries predate the ingestion identity barrier.
            targets = deletion.units(txn.conn, txn._committer, [state["target"]])
            if not targets:
                targets = [{"ref": state["target"], "scope": state["scope_id"], "kind": "event", "created": 0}]
        deletion.redaction_barrier(txn, entry, targets)

    def after_commit(self, ops, entry, result):
        if self.kind != "redaction":
            return
        if self.prepared_plan is not None and self.prepared_plan[0] == entry["replayable_state"].get("replacement"):
            self.prepared_plan = None
        control = entry["allocated_ids"][0]
        # During upgrade, a previously committed redaction can have no deletion.
        with connect(ops.committer.conninfo, autocommit=True) as conn:
            missing = conn.execute(
                "SELECT 1 FROM canonical.control c WHERE c.revision_id = %s AND c.tenant_id = %s"
                " AND NOT EXISTS (SELECT 1 FROM canonical.deletion d WHERE d.deletion_id = c.revision_id)",
                (control, ops.committer.tenant_id)).fetchone()
        if missing:
            ops.committer.internal(lambda txn: self._restore_deletion(txn, entry))

    def _open_stage(self, conn, revision):
        row = conn.execute(
            "SELECT key_id, scope_key_ref, wrapped_key, sealed FROM upms_meta.lifecycle_stage"
            " WHERE tenant_id = %s AND revision_id = %s", (self.tenant, revision)).fetchone()
        if row is None:
            raise UpmsError("payload_unavailable", reason="lifecycle_stage")
        key_id, wrapper, wrapped, sealed = row
        key, _ = self.committer.unwrap_with_time(key_id, 1, revision, bytes(wrapped), wrapper, cache=False)
        data = json.loads(crypto.open_sealed(key, self.tenant, revision, "lifecycle_stage", bytes(sealed)))
        return key_id, wrapper, bytes(wrapped), key, data

    def _sealed_payload(self, txn, revision):
        """The replacement's text, sealed, and its size. Key and text end with this call, before it is staged
        (D4 §9.6; F-B19-02)."""
        *_, key, data = self._open_stage(txn.conn, revision)
        raw = _payload(data, txn.position)
        if "checkpoint" in data:
            capture._limits(raw)
        return crypto.seal(key, self.tenant, revision, "payload", raw), len(raw)

    def _stage_payload(self, txn, revision):
        """``(payload reference, size)`` of the replacement's staged object."""
        run = new_id()
        sealed, size = self._sealed_payload(txn, revision)
        with capture.payload_io():
            staged = self.store.stage(run, revision, sealed)
        mirror.stage(self.store, mirror.pending_copy(txn._committer), staged, short=True)
        with capture.payload_io():
            try:
                self.store.require_staged(staged)
            except ObjectUnavailable:
                raise UpmsError("payload_unavailable", reason="stage") from None
        return f"{revision}:{staged.digest}:{run}", size

    def replacement_for_reissue(self, conn, revision):
        *_, key, data = self._open_stage(conn, revision)
        if "payload_ref" in data:
            unit, digest, run = capture.parse_payload_ref(data["payload_ref"])
            with capture.payload_io():
                staged = self.store.find_staged(run, unit, digest)
                if staged is None:
                    raise UpmsError("payload_unavailable", reason="stage")
                return crypto.open_sealed(key, self.tenant, revision, "payload", self.store.read_staged(staged)).decode()
        if "checkpoint" in data:
            return data["checkpoint"]
        if "rendering" in data:
            edit = data["rendering"]
            return {field: edit[field] for field in ("edits", "context_drawn_on")}
        return data["payload"]

    def _publish(self, txn, state, principal, kind):
        revision, scope, target = (state[f] for f in ("replacement", "scope_id", "target"))
        prepared = state.get("prepared_payload", False)
        payload = self._stage_payload(txn, revision) if not prepared and kind != "coordination" else None
        key_id, wrapper, wrapped, key, data = self._open_stage(txn.conn, revision)
        del key
        if prepared:
            payload = data["payload_ref"], data["payload_bytes"]
            unit, digest, run = capture.parse_payload_ref(payload[0])
            with capture.payload_io():
                staged = self.store.find_staged(run, unit, digest)
            if staged is None:
                raise UpmsError("payload_unavailable", reason="stage")
            cached = self.prepared_plan
            if cached is not None and cached[0] == revision and self.committer.key_cache.takes(cached[3]):
                crypto.admit(cached[3])
                rows = opening.refresh(txn.conn, self.tenant, target, cached[1])
                plan = cached[2] if rows is cached[1] else opening.pack(rows)
            else:
                rows, _ = opening.project(txn.conn, self.tenant, target, None, data["offsets"])
                plan = opening.pack(rows)
            data.update(span_plan=plan, span_count=len(rows), rows=rows)
            mirror.stage(self.store, mirror.pending_copy(txn._committer), staged, short=True)
        wrapped, current = capture.rewrap(txn, self.committer, scope, key_id, revision, wrapped, wrapper)
        txn.insert("key_inventory", {"key_id": key_id, "key_version": 1, "key_kind": "unit_data",
                                     "subject_ref": revision, "wrapped_key": wrapped,
                                     "scope_key_ref": current, "copies": [{"wrapper": "kms", "identity": current}],
                                     "state": "live"})
        old = _row(txn, "record", target)
        session = state.get("actor_session")
        classes = set(old["source_classes"])
        if self.kind == "correction":
            classes |= {"M", *capture.released_classes(txn.conn, txn.tenant_id, session, txn.position)} \
                if session is not None else {"R"}
        txn.insert("record", {**old, "revision_id": revision, "prior_revision": target,
                              "owner": principal, "source_classes": sorted(classes)})
        if kind == "coordination":
            self._coordination(txn, state, principal, data)
        else:
            self._event(txn, state, principal, data, *payload)
        if self.kind == "redaction":
            for parent, in txn.conn.execute(
                    "SELECT parent_ref FROM canonical.ancestry_edge WHERE tenant_id = %s AND child_revision = %s"
                    " AND edge_kind = 'exposed_to_session_releases'", (txn.tenant_id, target)):
                txn.insert("ancestry_edge", {"child_revision": revision, "parent_ref": parent,
                                             "edge_kind": "exposed_to_session_releases"})
        elif session is not None:
            release.exposure_edge(txn, revision, session)
        txn.conn.execute("DELETE FROM upms_meta.lifecycle_stage WHERE tenant_id = %s AND revision_id = %s",
                         (txn.tenant_id, revision))
        return data.get("span_count", 0) > opening.LIMIT

    def _coordination(self, txn, state, principal, data):
        revision, scope, target = (state[f] for f in ("replacement", "scope_id", "target"))
        session = state.get("actor_session")
        fields = _row(txn, "coordination", target)
        doc = self._coordination_document(txn.conn, target, fields.pop("sealed"), data["payload"])
        payload_bytes = len(canonical.dumps(doc))
        transmitter = "mcp" if session else "cli"
        txn.insert("coordination", {**fields, "revision_id": revision, "author": principal,
                                    "supersedes": target, "status": "open", "session_id": session,
                                    "transmitter_identity": transmitter, "payload_bytes": payload_bytes,
                                    "sealed": txn.seal(revision, scope, "coordination", doc)})
        coordination._act(txn, authz.Caller(principal, session), revision, target, "superseded", True,
                          None, transmitter)

    def _event(self, txn, state, principal, data, payload_ref, size):
        revision, scope, target = (state[f] for f in ("replacement", "scope_id", "target"))
        session = state.get("actor_session")
        old = _row(txn, "event", target)
        cp = data.get("checkpoint")
        copied = "offsets" in data
        txn.insert("event", {**old, "revision_id": revision,
                             "witness_principal": old["witness_principal"] if copied else principal,
                             "session_id": old["session_id"] if copied else session,
                             "source_message_id": None, "source_revision": None, "content_hmac": None,
                             "observed_at": old["observed_at"] if copied else txn.committed_at,
                             "observed_precision": old["observed_precision"] if copied else "exact",
                             "declarations_state": old["declarations_state"] if copied else "not_required",
                             "checkpoint_task_key": checkpoint.task_key(self.committer, scope, cp["task_ref"])
                             if cp is not None else None,
                             "redaction_offsets": data.get("stored_offsets", data.get("offsets")),
                             "payload_ref": payload_ref, "payload_bytes": size})
        if cp is not None:
            checkpoint.record_references(txn, revision, cp)
        if copied:
            if data.get("span_count", 0) > opening.LIMIT:
                txn.insert("opening", {"revision_id": revision,
                                       "span_plan": data["span_plan"]})
            else:
                rows = data.get("rows")
                if rows is None:
                    rows, _ = opening.project(txn.conn, self.tenant, target, None, data["offsets"])
                opening.insert(txn, revision, rows)
            txn.insert("ancestry_edge", {"child_revision": revision, "parent_ref": target, "edge_kind": "redaction_of"})
        elif cp is not None:
            _, omissions = checkpoint.encode(cp)
            txn.insert_all("span", [
                {"revision_id": revision, "span_no": number, "byte_start": start, "byte_end": end,
                 "source_class": "M" if session else "R", "language": "und", "script": "Zyyy",
                 "checkpoint_part": checkpoint.RETAINED if searchable else checkpoint.REFERENCE_LIST}
                for number, (start, end, searchable) in enumerate(checkpoint.sections(0, size, omissions))])
        elif size:
            txn.insert("span", {"revision_id": revision, "span_no": 0, "byte_start": 0, "byte_end": size,
                                "source_class": "M" if session else "R", "language": "und", "script": "Zyyy"})
        edit_data = data.get("rendering")
        if edit_data is not None:
            edit = rendering.parse(edit_data["of_revision"], edit_data["of_span"],
                                   edit_data["edits"], edit_data["context_drawn_on"])
            edit.authorize(txn.conn, txn.tenant_id, authz.Caller(principal, session))
            txn.insert("rendering", {"revision_id": revision, "of_revision": edit.revision, "of_span": edit.span,
                                     "edit_link_refs": edit.links(),
                                     "sealed": txn.seal(revision, scope, "rendering", edit_data)})
            txn.insert("ancestry_edge", {"child_revision": revision, "parent_ref": edit.revision,
                                         "edge_kind": "renders"})
        if copied:
            frame = _row(txn, "context_frame", target)
            document = coordination._open(txn.conn, self.committer, target, "context_frame", frame.pop("sealed"))
            if frame["preceding_turn_refs"] is not None:
                frame["preceding_turn_refs"] = Jsonb(frame["preceding_turn_refs"])
        else:
            frame = {"session_id": session, "frame_time": txn.committed_at, "frame_scope": scope}
            document = {
                "speaker": principal if session is None else f"session:{session}",
                "addressees": "unknown", "task_ref": cp["task_ref"] if cp else "unknown",
                "project_ref": "unknown", "files_in_use": "unknown"}
        txn.insert("context_frame", {**frame, "revision_id": revision,
                                     "sealed": txn.seal(revision, scope, "context_frame", document)})

    def publish_completed(self, entry):
        """The new text of a change that a later operation completed. Its own request may never come back
        (F-B29-03). The publication worker picks it up."""
        revision = entry["replayable_state"].get("replacement")
        if revision is not None and self.store is not None:
            self.unpublished.add(revision)

    def retry_publication(self, due=None):
        """No lock is held. A file that cannot be written now does not stop the later operation."""
        for revision in list(self.unpublished):
            if due is not None and revision not in due:
                continue
            try:
                capture.publish_live(self.committer, self.store, revision)
            except Exception as error:       # leave this text queued and give the others their turn
                with suppress(OSError):         # a log that is gone stops no later one
                    print(f"upms: publication_failed kind={type(error).__name__}", file=sys.stderr, flush=True)
                continue
            self.unpublished.discard(revision)

    def finish(self, result):
        cutoff = result.result.get("barrier_cutoff")
        if cutoff is None:
            return
        revision = result.result["revision_id"]
        if revision != result.result["control_id"]:
            with reads.read_snapshot(self.committer.conninfo) as conn:
                event = conn.execute(
                    "SELECT 1 FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
                    f" WHERE e.tenant_id=%s AND e.revision_id=%s AND {opening.LIVE}",
                    (self.tenant, revision)).fetchone()
            if event is not None:
                try:
                    capture.ensure_published(self.committer, self.store, revision)
                except Exception:
                    self.unpublished.add(revision)
                    if self.ops is not None:
                        self.ops.publication_ready.set()
                    raise
                self.unpublished.discard(revision)
        if self.kind == "redaction" and self.ops is not None:
            from . import deletion
            deletion.finish(self.ops, result.result["control_id"])
        else:
            release.wait_for_senders(self.committer, cutoff)


def _payload(data, position):
    if "checkpoint" in data:
        return checkpoint.prefix(data["checkpoint"]) + checkpoint.suffix(position)
    return data["payload"].encode()


def _generation(conn, tenant, target, span):
    row = conn.execute(
        "SELECT analysis_generation FROM canonical.span"
        " WHERE tenant_id=%s AND revision_id=%s AND span_no=%s", (tenant, target, span)).fetchone()
    return None if row is None else row[0]


def _apply_language_tag(txn, state, *, replay=False):
    tag = state["language_tag"]
    if replay:
        if getattr(txn._committer, "opening_schema", True):
            opening.replay_tag(txn, state["target"], tag)
    else:
        status = opening.state(txn.conn, txn.tenant_id, state["target"])
        if opening.waiting(status):
            raise opening.unavailable(state["target"])
    txn.conn.execute(
        "UPDATE canonical.span SET language_detection = coalesce(language_detection,"
        " jsonb_build_object('tag', language, 'script', script, 'confidence', language_confidence::text)),"
        " language=%s, script=coalesce(%s, script), language_confidence=NULL, language_corrected=true,"
        " language_deferred=NULL, language_retry_at=NULL,"
        " analysis_generation=%s WHERE tenant_id=%s AND revision_id=%s AND span_no=%s"
        " AND analysis_generation < %s",
        (tag["tag"], tag.get("script"), tag["generation"], txn.tenant_id, state["target"], tag["span"], tag["generation"]))


def _row(txn, table, revision):
    with txn.conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute(f"SELECT * FROM canonical.{table} WHERE tenant_id = %s AND revision_id = %s",
                          (txn.tenant_id, revision)).fetchone()
    if row is None:
        raise UpmsError("payload_unavailable", reason=table)
    return {k: v for k, v in row.items() if k not in ("tenant_id", "commit_position", "committed_at")}


def _awaits_reissue(ops, entry, decided):
    """Whether the owner chose to re-issue the entry and the new request has no result yet (§14.4)."""
    disposition = decided[entry.position].body
    if disposition["kind"] != "disposition" or disposition["choice"] != "reissue":
        return False
    committer, principal = ops.committer, entry.body["request_binding"]["principal"]
    child = ops.log.entry(disposition["resolution"]).body["replayable_state"]["reissue_request"]
    ref = request_ref(committer.request_key, committer.tenant_id, principal, child).hex()
    with connect(committer.conninfo, autocommit=True) as conn:
        return committer.stored(conn, {"principal": principal, "request_ref": ref}) is None


def expire_stages(ops):
    """Keep preparation only for operations whose outcome the log still needs."""
    with ops._lock:
        decided = ops.log.resolved()
        entries = ops.log.entries()
        pending = [ref for e in entries if e.body["kind"] in ("correction", "redaction")
                   and (e.position not in decided or _awaits_reissue(ops, e, decided))
                   for ref in [e.body["replayable_state"].get("replacement")] if ref is not None]
        committer = ops.committer
        def expire(txn):
            txn.conn.execute("DELETE FROM upms_meta.lifecycle_stage WHERE tenant_id = %s"
                             " AND NOT (revision_id = ANY(%s))", (committer.tenant_id, pending))
        with connect(committer.conninfo, autocommit=True) as conn:
            present = conn.execute("SELECT 1 FROM upms_meta.lifecycle_stage WHERE tenant_id = %s"
                                   " AND NOT (revision_id = ANY(%s)) LIMIT 1",
                                   (committer.tenant_id, pending)).fetchone()
        if present:
            committer.internal(expire)
