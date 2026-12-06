"""Canonical correction, suppression and redaction (D4 §§7.1, 12.3–12.5)."""
from __future__ import annotations

import json
import os

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from . import authz, bcp47, canonical, capture, checkpoint, coordination, crypto, lang, reads, release, rendering
from . import mirror
from .committer import request_ref
from .errors import UpmsError
from .objectstore import ObjectUnavailable
from .ids import is_id, new_id
from .logged import Prepared

WRITE_OPERATIONS = ("correct", "suppress", "lift_suppression", "redact")


def suppressed(conn, tenant, revision):
    row = conn.execute(
        "SELECT state FROM canonical.control"
        " WHERE tenant_id = %s AND control_kind = 'suppression' AND target_refs @> jsonb_build_array(%s::text)"
        " ORDER BY commit_position DESC LIMIT 1", (tenant, revision)).fetchone()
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

    with psycopg.connect(committer.conninfo, autocommit=True) as conn:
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

    def validate(self, args):
        redaction = self.kind == "redaction"
        field = "event_revision" if redaction else "target_revision"
        modes = {"remove_spans"} if redaction else {"replacement", "retraction", "language_tag"}
        if set(args) - {field, "expected_revision", "actor_session", *modes}:
            raise _invalid("argument")
        return {**args, "target": args.get(field)}

    def authorize(self, conn, principal, state):
        _authorized(conn, self.tenant, principal, state)

    def prepare(self, conn, principal, state):
        target = state["target"]
        logical, scope, kind, _, _ = _authorized(conn, self.tenant, principal, state)
        expected = state.get("expected_revision", target)
        caller = authz.Caller(principal, state.get("actor_session"), route="inspection")
        _current(conn, self.tenant, target, logical, expected, caller)
        replay = {"target": target, "scope_id": scope, "actor_session": caller.session_id,
                  "mode": "replacement"}
        reserved_bytes = None
        if "language_tag" in state:
            requested = state["language_tag"]
            if ("retraction" in state or "replacement" in state or kind != "event"
                    or not isinstance(requested, dict) or set(requested) != {"span", "tag"}
                    or type(requested["span"]) is not int or not 0 <= requested["span"] <= 2**31 - 1
                    or not bcp47.is_well_formed(requested["tag"])):
                raise _invalid("language_tag")
            generation = _generation(conn, self.tenant, target, requested["span"])
            if generation is None:
                raise _invalid("language_span")
            replay.update(mode="language_tag", language_tag={**requested, "generation": generation + 1})
            if requested["tag"].lower() == "zh":
                script = self._chinese_script(conn, caller, target, requested["span"])
                if script is not None:
                    replay["language_tag"]["script"] = script
            stage = None
        elif self.kind == "redaction":
            if kind != "event":
                raise _invalid("redaction_target")
            selected = reads.target(conn, caller, self.tenant, target)
            if selected.channel == "task_checkpoint":
                raise _invalid("redaction_target")
            ranges = _ranges(state.get("remove_spans"))
            if any(a >= b for a, b in ranges):
                raise _invalid("redaction_ranges")
            raw = reads._text(self.committer, self.store, selected)
            payload, offsets = retain(raw, ranges)
            from . import deletion
            replay["purge_units"] = deletion.units(conn, self.committer, [target])
            replay["remove_spans"] = ranges
            stage = {"payload": payload.decode("utf-8"), "offsets": offsets}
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
        if stage is not None:
            replay["replacement"] = new_id()
            ids.append(replay["replacement"])
            refs.append(replay["replacement"])
        return Prepared(replay, ids, refs, {"current_revision": expected}, scope, stage, reserved_bytes)

    def _chinese_script(self, conn, caller, revision, span):
        start, end, script = conn.execute(
            "SELECT byte_start, byte_end, script FROM canonical.span"
            " WHERE tenant_id=%s AND revision_id=%s AND span_no=%s",
            (self.tenant, revision, span)).fetchone()
        if script not in (None, "Zyyy", "Zzzz", "Hani") or self.store is None:
            return None
        target = reads.target(conn, caller, self.tenant, revision)
        try:
            raw = reads._text(self.committer, self.store, target)
        except UpmsError as error:
            if error.code != "payload_unavailable":
                raise
            return None
        except OSError:
            return None
        classified = lang.chinese_script(raw[start:end].decode("utf-8"))
        return classified if classified in ("Hans", "Hant") else None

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
            start, end = edit.authorize(conn, self.tenant, caller)
            original = reads._text(self.committer, self.store, reads.target(conn, caller, self.tenant, source))
            raw = rendering.apply(original[start:end], edit.edits)
            for insertion in edit.edits:
                capture._never_store(insertion["basis"])
            data = {"rendering": edit.logical(), "payload": raw.decode("utf-8")}
        elif kind in ("event", "coordination") and isinstance(value, str):
            data = {"payload": value}
        else:
            raise _invalid("replacement")
        try:
            payload = data["payload"].encode("utf-8")
            capture._never_store(capture._limits(payload))
        except UnicodeEncodeError:
            raise _invalid("invalid_utf8") from None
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
        scope = prepared.result_scope
        revision = prepared.replayable_state["replacement"]
        def write(txn):
            if prepared.reserved_bytes is not None:
                capture._quota(txn.conn, scope, prepared.reserved_bytes)
            key_id = new_id()
            scope_key = self.committer.scope_key_ref(txn.conn, scope)
            key = os.urandom(crypto.KEY_BYTES)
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
        revision = state.get("replacement")
        if revision is not None:
            self._publish(txn, state, principal, kind)
        if self.kind == "redaction" and self.hook is not None:
            self.hook("commit.mid_canonical_transaction")
        control = entry["allocated_ids"][0]
        if state["mode"] == "language_tag":
            if not self.preconditions_hold(txn.conn, entry):
                raise UpmsError("revision_conflict", reason="analysis_generation")
            _apply_language_tag(txn, state)
        _control(txn, state, principal, control, self.kind)
        if self.kind == "redaction":
            from . import deletion
            targets = deletion.units(txn.conn, self.committer, [target])
            if targets != state.get("purge_units", targets):
                raise UpmsError("revision_conflict", reason="redaction_dependencies")
            deletion.redaction_barrier(txn, entry, targets)
            cutoff, = txn.conn.execute("SELECT barrier_cutoff FROM canonical.deletion WHERE deletion_id = %s",
                                       (control,)).fetchone()
        else:
            txn._committer.key_cache.drop_subject(target)
            cutoff = release.fence(txn, [scope], principal, hub_revisions=[target]).cutoff
        return {"status": "applied", "control_id": control, "revision_id": revision or control,
                "barrier_cutoff": cutoff}

    def apply_decided(self, txn, entry):
        state = entry["replayable_state"]
        control = entry["allocated_ids"][0]
        if txn.conn.execute("SELECT 1 FROM canonical.control WHERE tenant_id = %s AND revision_id = %s",
                            (txn.tenant_id, control)).fetchone() is None:
            principal = entry["request_binding"]["principal"]
            if state["mode"] == "language_tag":
                _apply_language_tag(txn, state)
            _control(txn, state, principal, control, self.kind)
            if self.kind != "redaction":
                txn._committer.key_cache.drop_subject(state["target"])
                release.fence(txn, [state["scope_id"]], principal, hub_revisions=[state["target"]])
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
        control = entry["allocated_ids"][0]
        # During upgrade, a previously committed redaction can have no deletion.
        with psycopg.connect(ops.committer.conninfo, autocommit=True) as conn:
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
        return key_id, wrapper, wrapped, key, data

    def replacement_for_reissue(self, conn, revision):
        *_, data = self._open_stage(conn, revision)
        if "checkpoint" in data:
            return data["checkpoint"]
        if "rendering" in data:
            edit = data["rendering"]
            return {field: edit[field] for field in ("edits", "context_drawn_on")}
        return data["payload"]

    def _publish(self, txn, state, principal, kind):
        revision, scope, target = (state[f] for f in ("replacement", "scope_id", "target"))
        key_id, wrapper, wrapped, key, data = self._open_stage(txn.conn, revision)
        current = self.committer.scope_key_ref(txn.conn, scope)
        if current != wrapper:
            wrapped = self.committer.kms.wrap(
                current, key, crypto.wrap_context(self.tenant, key_id, 1, revision))
        txn.insert("key_inventory", {"key_id": key_id, "key_version": 1, "key_kind": "unit_data",
                                     "subject_ref": revision, "wrapped_key": bytes(wrapped),
                                     "scope_key_ref": current, "copies": [{"wrapper": "kms", "identity": current}],
                                     "state": "live"})
        txn._unit_keys[revision] = (key, self.committer.key_cache.clock())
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
            self._event(txn, state, principal, key, data)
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

    def _event(self, txn, state, principal, key, data):
        revision, scope, target = (state[f] for f in ("replacement", "scope_id", "target"))
        session = state.get("actor_session")
        old = _row(txn, "event", target)
        cp = data.get("checkpoint")
        copied = "offsets" in data
        raw = checkpoint.prefix(cp) + checkpoint.suffix(txn.position) if cp is not None else data["payload"].encode()
        if cp is not None:
            capture._limits(raw)
        run = new_id()
        sealed = crypto.seal(key, txn.tenant_id, revision, "payload", raw)
        staged = self.store.stage(run, revision, sealed)
        mirror.stage(self.store, mirror.pending_copy(txn._committer), staged)
        try:
            self.store.require_staged(staged)
        except ObjectUnavailable:
            raise UpmsError("payload_unavailable", reason="stage") from None
        txn.insert("event", {**old, "revision_id": revision,
                             "witness_principal": old["witness_principal"] if copied else principal,
                             "session_id": old["session_id"] if copied else session,
                             "source_message_id": None, "source_revision": None, "content_hmac": None,
                             "observed_at": old["observed_at"] if copied else txn.committed_at,
                             "observed_precision": old["observed_precision"] if copied else "exact",
                             "declarations_state": old["declarations_state"] if copied else "not_required",
                             "checkpoint_task_key": checkpoint.task_key(self.committer, scope, cp["task_ref"])
                             if cp is not None else None,
                             "redaction_offsets": data.get("offsets"),
                             "payload_ref": f"{revision}:{staged.digest}:{run}", "payload_bytes": len(raw)})
        if cp is not None:
            checkpoint.record_references(txn, revision, cp)
        if copied:
            _copy_spans(txn, target, revision, data["offsets"])
            txn.insert("ancestry_edge", {"child_revision": revision, "parent_ref": target, "edge_kind": "redaction_of"})
        elif raw:
            txn.insert("span", {"revision_id": revision, "span_no": 0, "byte_start": 0, "byte_end": len(raw),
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

    def finish(self, result):
        cutoff = result.result.get("barrier_cutoff")
        if cutoff is None:
            return
        revision = result.result["revision_id"]
        if revision != result.result["control_id"]:
            with reads.read_snapshot(self.committer.conninfo) as conn:
                event = conn.execute("SELECT 1 FROM canonical.event WHERE tenant_id = %s AND revision_id = %s",
                                     (self.tenant, revision)).fetchone()
            if event is not None:
                capture.ensure_published(self.committer, self.store, revision)
        if self.kind == "redaction" and self.ops is not None:
            from . import deletion
            deletion.finish(self.ops, result.result["control_id"])
        else:
            release.wait_for_senders(self.committer, cutoff)


def _generation(conn, tenant, target, span):
    row = conn.execute(
        "SELECT analysis_generation FROM canonical.span"
        " WHERE tenant_id=%s AND revision_id=%s AND span_no=%s", (tenant, target, span)).fetchone()
    return None if row is None else row[0]


def _apply_language_tag(txn, state):
    tag = state["language_tag"]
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


def _copy_spans(txn, target, revision, offsets):
    number = 0
    for start, end, cls, language, script, confidence, notation, span, deferred in txn.conn.execute(
            "SELECT byte_start, byte_end, source_class, language, script, language_confidence, notation, span_no,"
            " language_deferred"
            " FROM canonical.span WHERE tenant_id = %s AND revision_id = %s ORDER BY span_no",
            (txn.tenant_id, target)):
        for new, new_end, old in offsets:
            lo, hi = max(start, old), min(end, old + new_end - new)
            if lo < hi:
                txn.insert("span", {"revision_id": revision, "span_no": number, "byte_start": new + lo - old,
                                    "byte_end": new + hi - old, "source_class": cls, "language": language,
                                    "script": script, "language_confidence": confidence, "notation": notation,
                                    "origin_ref": f"{target}:{span}", "language_deferred": deferred})
                number += 1


def _awaits_reissue(ops, entry, decided):
    """Whether the owner chose to re-issue the entry and the new request has no result yet (§14.4)."""
    disposition = decided[entry.position].body
    if disposition["kind"] != "disposition" or disposition["choice"] != "reissue":
        return False
    committer, principal = ops.committer, entry.body["request_binding"]["principal"]
    child = ops.log.entry(disposition["resolution"]).body["replayable_state"]["reissue_request"]
    ref = request_ref(committer.request_key, committer.tenant_id, principal, child).hex()
    with psycopg.connect(committer.conninfo, autocommit=True) as conn:
        return committer.stored(conn, {"principal": principal, "request_ref": ref}) is None


def expire_stages(ops):
    """Keep preparation only for operations whose outcome the log still needs."""
    with ops._lock:
        decided = ops.log.resolved()
        pending = [ref for e in ops.log.entries() if e.body["kind"] in ("correction", "redaction")
                   and (e.position not in decided or _awaits_reissue(ops, e, decided))
                   for ref in [e.body["replayable_state"].get("replacement")] if ref is not None]
        committer = ops.committer
        def expire(txn):
            txn.conn.execute("DELETE FROM upms_meta.lifecycle_stage WHERE tenant_id = %s"
                             " AND NOT (revision_id = ANY(%s))", (committer.tenant_id, pending))
        with psycopg.connect(committer.conninfo, autocommit=True) as conn:
            present = conn.execute("SELECT 1 FROM upms_meta.lifecycle_stage WHERE tenant_id = %s"
                                   " AND NOT (revision_id = ANY(%s)) LIMIT 1",
                                   (committer.tenant_id, pending)).fetchone()
        if present:
            committer.internal(expire)
