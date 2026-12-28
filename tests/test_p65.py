"""W-66 and W-67 (Amendment 14, D-226): every named operation with the key store (K), the log copy (L) and the
data replica (R) down alone, in pairs and together, at every cut. The answers are written down in ``ANSWERS``;
they come from D4 §§13.1, 14.2, 14.3 and 15, not from the program."""
from __future__ import annotations

import base64
import contextlib
import json
import os
import signal
import subprocess
import sys
import threading
import time
import unittest
from types import SimpleNamespace
from unittest import mock

import psycopg

from upms import committer, credentials, crypto, daemon, delivery, process, recovery_log as rl, release, replica, tokens
from upms.bootstrap import DEFAULT_SESSION_GRANT
from upms.errors import UpmsError
from upms.ids import is_id, new_id
from upms.index_jobs import REBUILD
from upms.objectstore import ObjectStore

from .test_daemon import make_config
from .test_index import LocalIndexer
from .test_p47 import session_ended
from .test_p96 import SEARCH_WORDS
from .test_replica import ReplicaDeletionFixture

FAULTS = ("K", "L", "R", "KL", "KR", "LR", "KLR")
# Each letter names the first required step that is blocked, and so the whole answer:
#   k l r   the key store, the log or the replica blocks an admitted request: its code with the pending pair
#   .k .l .r   the same before the operation entry exists: the code alone
#   K R     the outcome is decided and its result cannot be opened or released: delivery details
#   D       a deletion's result still waits for its seal: the delivery details with its two result fields
#   b .b B  the same three for the primary database, which class ``Primary`` cuts
#   x       the reply's own record cannot commit: only release_unavailable
#   ok      nothing that is still needed is down
ANSWERS = {                       # K    L    R    KL   KR   LR   KLR
    # Steps after the entry: seal the result (K), confirm the commit (R), send the decision (L).
    "plain":   {"request": "       k    l    r    l    k    l    l",
                "entry": "         k    l    r    k    k    r    k",
                "commit": "        ok   l    x    l    x    l    l",
                "decided": "       K    ok   R    K    K    R    K"},
    # The new text is sealed (K) and stored (R) before the entry (§12.5).
    "staged":  {"request": "       .k   l    .r   .k   .k   .r   .k",
                "entry": "         k    l    r    k    k    r    k",
                "commit": "        ok   l    x    l    x    l    l",
                "decided": "       K    ok   R    K    K    R    K"},
    # An outage of the key store does not hold a barrier: its result is sealed later.
    "barrier": {"request": "       D    l    r    l    r    l    l",
                "entry": "         D    l    r    l    r    r    r",
                "commit": "        ok   l    x    l    x    l    l",
                "decided": "       K    ok   R    K    K    R    K"},
    # The controller's barrier is written in parts, and the copy must hold them before the entry (§14.2).
    "parts":   {"request": "       D    .l   r    .l   r    .l   .l",
                "entry": "         D    l    r    l    r    r    r",
                "commit": "        ok   l    x    l    x    l    l"},
}
CLASS = {"correct": "plain", "set_session_grant": "plain", "redact": "staged", "delete_confirm": "barrier",
         "controller": "parts"}
KIND = {"correct": "correction", "set_session_grant": "session_grant", "redact": "redaction",
        "delete_confirm": "deletion_barrier", "controller": "deletion_barrier"}


def answer(operation, cut, down):
    return ANSWERS[CLASS[operation]][cut].split()[FAULTS.index(down)] if down else "ok"


class FileService:
    """The log copy as a file. Its socket is the subject of ``test_replica``."""

    def __init__(self, root):
        self.path = os.path.join(root, "log", "secondary.log")
        self.up, self.hits, self.refuse = True, set(), lambda: None

    def client(self):
        return _Copy(self)

    def start(self):
        self.up = True

    def stop(self):
        self.up = False


class _Copy:
    def __init__(self, service):
        self.service, self.path, self.file = service, service.path, rl.FileLogCopy.open_local(service.path)

    def _reach(self):
        if not self.service.up:
            self.service.hits.add("L")
            self.service.refuse()
            raise rl.CopyUnavailable

    def append(self, position, framed):
        self._reach()
        self.file.append(position, framed)

    def append_until(self, position, framed, deadline):
        self.append(position, framed)

    def frames(self):
        self._reach()
        return self.file.frames()

    def sync(self):
        self._reach()


class Request:
    """One named operation on material of its own, sent again and again under one identity."""

    def __init__(self, case, operation):
        self.case, self.operation, self.identity = case, operation, new_id()
        if operation != "set_session_grant":
            self.target = case.capture()["result"]["result"]["revision_id"]
        if operation == "correct":
            self.args = {"target_revision": self.target, "retraction": True}
        elif operation == "redact":
            self.args = {"event_revision": self.target, "remove_spans": [{"byte_start": 0, "byte_end": 1}]}
        elif operation == "set_session_grant":
            self.target = case.mcp_session().session_id
            self.args = {"session_id": self.target, "expected_revision": 0,
                         "grant": {**DEFAULT_SESSION_GRANT, "write_own": False}}
        elif operation == "delete_confirm":
            self.args = {"confirmation_token": case.deletion_preview(self.target)["confirmation_token"]}
        else:
            self.args = {"deletion_id": case.schedule(self.target)}
        self.args["request_id"] = self.identity
        self.head = case.inst.logged.log.head
        self.entry, self.row = None, None
        self.last_release, = case.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                      (case.tenant,))[0]
        self.part_frames = []
        self.interrupted_part = False
        scope, principal = case.ids["scope"], case.ids["owner"]
        logical = {k: v for k, v in self.args.items() if k != "request_id"}
        if operation in ("correct", "redact", "controller", "delete_confirm"):
            logical["actor_session"] = None
        if operation == "set_session_grant":
            logical["scope_id"] = scope
        if operation == "delete_confirm":
            preview = tokens.verify(case.inst.server_key, logical["confirmation_token"], kind="deletion_confirmation",
                                    tenant=case.tenant, principal=principal, bind=None)
            logical.update(preview_id=preview.extra["result"], bulk=False, scope_id=scope)
        self.binding = case.inst.committer.binding(principal, self.identity, KIND[operation], logical)

    def send(self):
        if self.operation == "controller":
            return self.case.execute(self.args["deletion_id"], self.identity)
        return self.case.call(self.operation, **self.args)

    def deletion(self):
        return self.case.sql("SELECT deletion_id FROM canonical.deletion WHERE target_revisions ? %s",
                             (self.target,))[0][0]

    def expected(self, code):
        pair = {"pending": True, "request_id": self.identity}
        details = {"request_id": self.identity, "outcome": "committed", "result_available": False}
        kms = {"error": "payload_unavailable", "reason": "kms"}
        errors = {"k": kms, "b": {**kms, "reason": "database"}, "l": {"error": "recovery_log_unavailable"}, "r": {"error": "replica_unavailable"}}
        if code == "ok":
            return {}
        if code == "x":
            return {"error": "release_unavailable"}
        if code == "D":
            return {**kms, **details, "deletion_id": self.deletion(), "status": "requested"}
        if code in "KRB":
            return {**errors[code.lower()], **details}
        return errors[code[1]] if code[0] == "." else {**errors[code], **pair}

    def receipt(self, replayed):
        state = self.entry["replayable_state"]
        if self.operation == "set_session_grant":
            cutoff, = self.case.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s",
                                    (state["scope_id"],))[0]
            return {"outcome": "committed", "replayed": replayed,
                    "result": {"session_id": self.target, "revision_no": self.args["expected_revision"] + 1,
                               "barrier_cutoff": {state["scope_id"]: cutoff}}}
        if self.operation == "delete_confirm":
            result = {"deletion_id": state["deletion_id"], "status": "serving_blocked"}
        else:
            control = self.entry["allocated_ids"][0]
            result = {"control_id": control, "status": "applied", "revision_id": state.get("replacement") or control}
        return {**result, "replayed": replayed}


class Outages(ReplicaDeletionFixture):
    service_class = FileService

    def setUp(self):
        self.down, self.usable, self.hits = "", False, set()
        self.exempt = threading.local()
        self.patch_replica()
        super().setUp()
        self.enable()
        self.capture()                                       # stays outside every deletion
        self.watch_dependencies()

    def watch_dependencies(self):
        def available(_):
            if "K" in self.down:
                self.hits.add("K")
            return "K" not in self.down

        self.service.hits = self.hits
        self.kms.__class__ = type("Keys", (type(self.kms),), {"available": property(available, lambda *_: None)})
        log = self.inst.logged.log
        self.log_key, self.log_path = log.key, log.local.path

    def patch_replica(self):
        """The isolated durability fault: each commit stands locally and its confirmation does not come. With
        ``usable`` the size-only entry of a reply is confirmed all the same."""
        case, core, account = self, replica.Core, release.account
        transaction, confirm = core.transaction, core.confirm

        def fail():
            if "R" in case.down and not getattr(case.exempt, "on", False):
                case.hits.add("R")
                raise UpmsError("replica_unavailable")

        @contextlib.contextmanager
        def unconfirmed(this, conn, tenant, *, local_only=False):
            before = this.confirmed_position
            try:
                with transaction(this, conn, tenant, local_only=local_only):
                    yield
            except committer._Replay:                       # a stored result also waits for the standby (W-67)
                fail()
                raise
            try:
                if not local_only:
                    fail()
            except UpmsError:
                this.confirmed_position = before
                raise

        def reconfirm(this, conn, tenant, **options):
            fail()
            return confirm(this, conn, tenant, **options)

        def accounted(*args, **options):
            case.exempt.on = case.usable
            try:
                return account(*args, **options)
            finally:
                case.exempt.on = False

        for owner, name, change in ((core, "transaction", unconfirmed), (core, "confirm", reconfirm),
                                    (release, "account", accounted)):
            change = mock.patch.object(owner, name, change)
            change.start()
            self.addCleanup(change.stop)

    def outage(self, down, *, usable=True):
        self.down, self.usable = down, usable
        self.service.up = "L" not in down

    def schedule(self, target):
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (target,))[0]
        args, page = {"targets": {"plan": {"logical_id": logical}}, "request_id": new_id()}, {}
        while "confirmation_token" not in page:
            page = json.loads(self.send("delete_preview", **args)["result"])
            args["continuation_token"] = page.get("continuation_token")
        identity = self.confirm_preview(page)
        self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() - interval '1 second'"
                 " WHERE deletion_id = %s AND state = 'scheduled'", (identity,))
        return identity

    def execute(self, identity, request_id):
        """The controller has no client. A block shows as the error that its next round tries again; once the
        barrier stands, that is the round that looks for the replica."""
        state, = self.sql("SELECT state FROM canonical.deletion WHERE deletion_id = %s", (identity,))[0]
        try:
            with mock.patch.object(rl, "INLINE_OPERATION_BYTES", 64):
                self.inst.purge._attempts.setdefault((identity, "deletion_barrier"), request_id)
                self.inst.purge._execute(identity) if state == "scheduled" else self.inst.retry_replica()
        except UpmsError as error:
            return error.to_dict()
        except psycopg.OperationalError as error:           # raw, as its loop gets it
            return {"error": type(error).__name__}
        return {}

    @contextlib.contextmanager
    def cut(self, name, down, **options):
        """The outage starts at this step, once the steps before it are proved."""
        point = {"entry": "replica.before_canonical", "commit": "replica.before_decision"}.get(name)
        if point is None:
            self.outage(down, **options)
            yield
            return
        fired = []

        def hook(at):
            if at == point and not fired:
                fired.append(at)
                self.outage(down, **options)

        with mock.patch.object(self.inst.replica, "hook", hook):
            yield
        self.assertEqual(fired, [point])

    # ---- the durable state

    def log_state(self, request):
        """The authenticated suffix and copied prefix, including every part and its manifest."""
        here, copied = (rl.FileLogCopy(path).frames() for path in (self.log_path, self.service.path))
        self.assertGreaterEqual(len(copied), request.head)
        self.assertEqual(copied, here[:len(copied)])
        suffix = here[request.head:]
        bodies, previous = [], rl.parse(self.log_key, here[request.head - 1]).digest
        for position, framed in enumerate(suffix, request.head + 1):
            entry = rl.parse(self.log_key, framed)
            self.assertIsNotNone(entry)
            self.assertEqual((entry.position, entry.body["previous_digest"]), (position, previous))
            previous = entry.digest
            bodies.append(entry.body)
        parts = [entry for entry in bodies if entry["kind"] == rl.PART_KIND]
        operation = next((b for b in bodies if b["kind"] == KIND[request.operation]), None)
        request.entry = operation
        if parts:
            self.assertEqual(request.operation, "controller")
            result_id = operation["result_id"] if operation else parts[0]["operation"]
            self.assertTrue(is_id(result_id))
            self.assertEqual(bodies[:len(parts)], parts)
            frames = suffix[:len(parts)]
            self.assertEqual(frames[:len(request.part_frames)], request.part_frames)
            request.part_frames = frames
            if operation and request.interrupted_part:
                abandoned, *parts = parts
                self.assertNotEqual(abandoned["operation"], result_id)
                self.assertEqual(abandoned["number"], 0)
                old = json.loads(base64.b64decode(abandoned["piece"], validate=True))
                self.assertEqual((old["deletion_id"], old["targets"]), (request.args["deletion_id"], [request.target]))
            self.assertEqual([(p["operation"], p["number"]) for p in parts],
                             [(result_id, number) for number in range(len(parts))])
            if operation:
                positions = [p["position"] for p in parts]
                self.assertEqual(operation["state_parts"]["positions"], positions)
                state = rl._assemble(operation, operation["position"] - 1, lambda p: bodies[p - request.head - 1])
                request.entry = {**operation, "replayable_state": state}
            else:
                self.assertEqual(len(suffix), len(parts))
                for part in parts:
                    self.assertTrue(base64.b64decode(part["piece"], validate=True))
        elif operation:
            self.assertNotEqual(request.operation, "controller")
        if request.entry:
            state = request.entry["replayable_state"]
            self.assertEqual(operation["request_binding"], request.binding)
            self.assertEqual(operation["result_scope"], self.ids["scope"])
            if request.operation in ("correct", "redact"):
                self.assertEqual((state["target"], state["actor_session"]), (request.target, None))
                if request.operation == "redact":
                    self.assertEqual(state["remove_spans"], [[0, 1]])
            elif request.operation == "set_session_grant":
                self.assertEqual((state["session_id"], state["grant"]), (request.target, request.args["grant"]))
            else:
                self.assertEqual(state["targets"], [request.target])
                if request.operation == "controller":
                    self.assertEqual(state["deletion_id"], request.args["deletion_id"])
        local_kinds = [b["kind"] for b in bodies if b["kind"] != rl.PART_KIND]
        copied_kinds = [b["kind"] for b in bodies[:len(copied) - request.head] if b["kind"] != rl.PART_KIND]
        request.decisions = [b for b in bodies if b["kind"] in rl.DECISION_KINDS]
        return local_kinds, copied_kinds

    def rows(self, request, dsn=None):
        rows = self.sql("SELECT i.outcome, r.sealed IS NOT NULL, r.deletion_receipt, i.principal, i.request_ref,"
                        " i.request_digest, i.result_ref, i.log_position, i.commit_position, r.operation, r.outcome"
                        " FROM canonical.idempotency i"
                        " JOIN canonical.result_record r ON r.result_id = i.result_ref"
                        " WHERE i.tenant_id = %s AND (i.log_position > %s OR i.request_ref = %s)",
                        (self.tenant, request.head, bytes.fromhex(request.binding["request_ref"])), dsn=dsn)
        self.assertLessEqual(len(rows), 1)
        for outcome, sealed, marker, principal, ref, digest, result, position, commit, kind, recorded in rows:
            entry = request.entry
            self.assertIsNotNone(entry)
            self.assertEqual((principal, bytes(ref).hex(), bytes(digest).hex()), tuple(request.binding[k] for k in
                             ("principal", "request_ref", "request_digest")))
            self.assertEqual((result, position, kind, outcome, recorded),
                             (entry["result_id"], entry["position"], entry["kind"], "committed", "committed"))
            if request.decisions:
                decision, = request.decisions
                self.assertEqual((decision["decides"], decision["canonical_position"], decision["result_ref"],
                                  decision["created"]), (position, commit, result, entry["allocated_ids"]))
            if dsn is None:
                request.row = rows[0]
        return [row[:3] for row in rows]

    def effects(self, request, dsn=None, *, committed=None):
        committed = request.row is not None if committed is None else committed
        entry = request.entry
        operation = request.operation
        position = request.row[8] if committed else None
        if operation == "set_session_grant":
            rows = self.sql("SELECT scope_id, revision_no, grant_rights, commit_position FROM canonical.session_grant"
                            " WHERE session_id = %s", (request.target,), dsn=dsn)
            expected = (self.ids["scope"], 1, request.args["grant"], position)
        elif operation in ("correct", "redact"):
            rows = self.sql("SELECT revision_id, target_refs, state, replacement_ref, commit_position"
                            " FROM canonical.control WHERE control_kind = %s AND target_refs ? %s",
                            (KIND[operation], request.target), dsn=dsn)
            expected = (entry["allocated_ids"][0], [request.target], "applied",
                        entry["replayable_state"].get("replacement"), position) if committed else None
        else:
            rows = self.sql("SELECT deletion_id, target_revisions, barrier_position, log_position"
                            " FROM canonical.deletion WHERE target_revisions ? %s AND barrier_position IS NOT NULL",
                            (request.target,), dsn=dsn)
            expected = (entry["replayable_state"]["deletion_id"], [request.target], position,
                        entry["position"]) if committed else None
        self.assertEqual(rows, [expected] if committed else [])
        if operation in ("redact", "delete_confirm", "controller"):
            identity = expected[0] if committed else None
            marks = self.sql("SELECT logical_or_revision_id, unit_kind, request_id, commit_position"
                             " FROM canonical.tombstone WHERE logical_or_revision_id = %s OR request_id = %s"
                             " ORDER BY logical_or_revision_id", (request.target, identity), dsn=dsn)
            units = entry["replayable_state"]["purge_units" if operation == "redact" else "units"] if committed else []
            self.assertEqual(marks, sorted((unit["ref"], unit["kind"], identity, position) for unit in units))
        return len(rows)

    def check_reply(self, request, got, code, replayed, *, unconfirmed_account=False):
        if request.operation == "controller":
            expected = {} if code in ("ok", "D", "x") else request.expected(code)
            if code == "l" and replayed:                    # retry_replica has no connection or request to answer
                expected = {"error": "recovery_log_unavailable"}
            self.assertEqual(got, expected)
            return
        accounted = self.sql(
            "SELECT release_id, commit_position, principal, session_id, entry_kind, released_revisions, e_ref"
            " FROM canonical.release WHERE tenant_id = %s AND operation = %s AND commit_position > %s",
            (self.tenant, request.operation, request.last_release))
        self.assertEqual(len(accounted), int(code != "x" or unconfirmed_account))
        if accounted:
            (ref, position, principal, session, kind, released, size), = accounted
            self.assertEqual((principal, session, kind, released), (self.ids["owner"], None, "size_only", []))
            self.assertGreater(size, 0)
            request.last_release = position
        if code == "x":
            self.assertEqual(got, {"id": 1, "error": "release_unavailable"})
            return

        error = {"error": "barrier_deadline_failed"} if code == "deadline" else (
            None if code == "ok" else request.expected(code))
        result = request.receipt(replayed) if code == "ok" else None
        if result and request.operation == "redact":            # the reply says it, the stored result does not
            result["search_words_notice"] = SEARCH_WORDS
        if request.operation == "set_session_grant" or code == "deadline":
            self.assertEqual(got, {"id": 1, **(error or {"result": result})})
            self.assertEqual(size, self.inst.delivery.sizer.count(delivery.render(error or result)))
            return
        envelope = {"operation": request.operation, "status": "refused" if error else "complete", "detail": None,
                    "bounds": {"class_limit": 0, "requested_limit": None, "task_remaining": None},
                    "sizes": {"content_ref": 0, "envelope_ref": size}, "counts": {}, "next_calls": [],
                    "release_record_ref": ref, "content_parts": [], "result": result, "error": error}
        text = delivery.render(envelope)
        self.assertEqual(got, {"id": 1, "result": {"envelope": text, "content": None, "result": None, "right_id": None}})
        self.assertEqual(size, self.inst.delivery.sizer.count(text))

    def check_state(self, request, code, cut):
        """What this answer lets the caller conclude, against the log, its copy and the canonical rows."""
        code = code.replace("b", "k").replace("B", "K")     # nothing stands that the key store's block would not leave
        kind = [KIND[request.operation]]
        here, copied = self.log_state(request)
        earlier = request.row
        request.row = None
        rows, effects = self.rows(request), self.effects(request)
        self.assertEqual(effects, len(rows))
        if rows and code in ("r", "l"):
            unsealed = (CLASS[request.operation] in ("barrier", "parts") and "K" in self.down and cut != "commit")
            self.assertEqual(rows[0][1:], earlier[1:3] if earlier else (not unsealed, unsealed or None))
        if code[0] == ".":
            self.assertEqual((here, copied, rows), ([], [], []))
        elif code == "l" and cut == "request":
            self.assertEqual((here, copied, rows), (kind, [], []))
        elif code == "k":
            self.assertEqual((here, copied, rows), (kind, kind, []))
        elif code == "r":                                  # what is not confirmed may stand here, undecided
            self.assertEqual((here, copied), (kind, kind))
            self.assertEqual([r[0] for r in rows], ["committed"])
        elif code == "l":
            self.assertIn(here, (kind, [*kind, "commit"]))
            self.assertEqual((copied, [r[0] for r in rows]), (kind, ["committed"]))
            self.assertEqual(self.rows(request, self.secondary_dsn), rows)
        else:
            both = [*kind, "commit"]
            self.assertEqual((here, copied, [r[0] for r in rows]), (both, both, ["committed"]))
            self.assertEqual(rows[0][1:], (False, True) if code == "D" else (True, None))

    def settled(self, request, unsealed):
        """In the end one entry, one decision, one row, one effect and the original result."""
        if unsealed and request.operation == "controller":
            self.assertEqual(self.rows(request), [("committed", False, True)])
            for _ in range(3):                              # its walk over such results can have to begin again
                self.inst.purge.tick()
        self.check_state(request, "ok", "decided")
        self.assertEqual(self.effects(request), 1)
        self.assertEqual(self.rows(request, self.secondary_dsn), self.rows(request))
        with self.inst.committer._commit_lock:
            stored = self.inst.committer.open_result(self.inst.committer._connection(), self.result(request))
        stored.pop("barrier_cutoff", None)
        if KIND[request.operation] == "deletion_barrier":
            self.assertEqual(stored, {"deletion_id": request.deletion(), "status": "requested"})
            stored["status"] = "serving_blocked"            # acknowledged once decided and fenced (§12.6)
        if request.operation != "controller":
            expected = request.receipt(True)
            original = expected["result"] if request.operation == "set_session_grant" else expected
            self.assertEqual({k: v for k, v in original.items() if k not in ("replayed", "barrier_cutoff")}, stored)

    def result(self, request):
        return self.sql("SELECT result_ref FROM canonical.idempotency WHERE tenant_id = %s AND log_position > %s"
                        " AND operation = %s", (self.tenant, request.head, KIND[request.operation]))[0][0]

    def without_record(self, request, code, cut):
        """The same request while its reply cannot be recorded: one bare code, and the same state."""
        if request.operation != "controller":
            with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
                answered = request.send()
            self.check_reply(request, answered, "x", False)
            self.check_state(request, code, cut)

    def forget(self, request):
        """The key of its result has left memory, as after 60 s (§15)."""
        self.inst.committer.key_cache.drop_subject(self.result(request))


@unittest.skipUnless(os.environ.get("UPMS_PG_BIN"), "needs PostgreSQL")
class Table(Outages):
    def sent(self, request, code, cut):
        """One attempt: its answer, the state that it leaves, and no reach beyond the step that blocks."""
        self.hits.clear()
        replayed = request.row is not None
        got = request.send()
        controller = request.operation == "controller"      # it has no wire reply; the state is what counts
        self.check_state(request, code, cut)
        # At the simulated commit cut the accounting write lands, then its confirmation is lost too.
        unconfirmed_account = cut == "commit" and code == "x"
        self.check_reply(request, got, code, replayed, unconfirmed_account=unconfirmed_account)
        reached = {"x": "R", "D": "K", "ok": ""}.get(code, code[-1].upper())
        if controller and code in ("ok", "D", "x"):
            return
        self.assertLessEqual(set(reached), self.hits)
        if code not in ("ok", "x"):                         # a barrier passes the key store before its next block
            passed = "K" if CLASS[request.operation] in ("barrier", "parts") and code in "lr" else ""
            self.assertLessEqual(self.hits, set(reached + passed))

    def walk(self, request, cut, down):
        """From the first answer, repair the step that blocks until the request is through."""
        operation, code, unsealed = request.operation, answer(request.operation, cut, down), False
        with self.cut(cut, down, usable=code != "x"):
            self.sent(request, code, cut)
        while True:
            unsealed = unsealed or (CLASS[operation] in ("barrier", "parts") and "K" in self.down
                                    and cut != "commit" and code in "Dlr" and (code, cut) != ("l", "request"))
            self.usable = True
            if code != "x" and (code, cut) not in self.recorded:       # nothing else can change this answer
                self.recorded.add((code, cut))
                self.without_record(request, code, cut)
            if code == "ok" or operation == "controller" and code in "xD":
                break
            cut = "decided" if code in "xKRD" else "request" if code[0] == "." else (
                "commit" if code == "l" and cut != "request" else "entry")
            if code != "x":                                 # its accounting returns first
                self.outage(self.down.replace("K" if code == "D" else code[-1].upper(), ""))
            stored = cut == "commit" and "L" not in self.down      # a retry decides, then opens the stored result
            code = answer(operation, "decided" if stored and operation != "controller" else cut, self.down)
            if unsealed and "K" in self.down and code in ("K", "ok"):
                code = "D"
            self.sent(request, code, cut)
        self.outage("")
        self.settled(request, unsealed)

    def every_cut(self, operation):
        self.recorded = set()
        for cut in ("request", "entry", "commit"):
            for down in FAULTS:
                with self.subTest(operation=operation, cut=cut, down=down):
                    try:
                        self.walk(Request(self, operation), cut, down)
                    finally:
                        self.outage("")
                        self.inst.logged.resolve_unresolved()
        if operation == "controller":                       # nobody asks for its result again
            return
        request = Request(self, operation)
        self.sent(request, "ok", "decided")
        for down in FAULTS:
            code = answer(operation, "decided", down)
            with self.subTest(operation=operation, cut="decided", down=down):
                try:
                    self.outage(down)
                    self.forget(request)
                    self.sent(request, code, "decided")
                    self.without_record(request, code, "decided")
                finally:
                    self.outage("")
        self.sent(request, "ok", "decided")
        self.settled(request, False)

    def test_W66_W67_correct(self):
        self.every_cut("correct")

    def test_W66_W67_redact(self):
        self.every_cut("redact")

    def test_W66_W67_set_session_grant(self):
        self.every_cut("set_session_grant")

    def test_W66_W67_delete_confirm(self):
        self.every_cut("delete_confirm")

    def test_W66_W67_controller(self):
        self.every_cut("controller")


@unittest.skipUnless(os.environ.get("UPMS_PG_BIN"), "needs PostgreSQL")
class Fence(Outages):
    """A send or a worker's lease that is still open when the barrier commits comes before every outage (§14.2,
    "The deadline"; §13.2)."""

    def timed(self, request):
        began = time.monotonic()
        return request.send(), time.monotonic() - began

    def test_W66_W67_an_open_send_is_answered_before_every_outage(self):
        cases = [("delete_confirm", down) for down in FAULTS]
        cases += [(operation, down) for operation in ("correct", "redact", "set_session_grant") for down in ("L", "KLR")]
        for operation, down in cases:
            with self.subTest(operation=operation, down=down):
                try:
                    self.held(Request(self, operation), down, self.sender)
                finally:
                    self.outage("")
                    self.inst.logged.resolve_unresolved()

    def test_W66_W67_a_workers_lease_is_answered_before_every_outage(self):
        """In separate runs from the send. A permission change revokes no lease (§13.2), so it is not here."""
        cases = [("delete_confirm", down) for down in FAULTS]
        cases += [(operation, down) for operation in ("correct", "redact") for down in ("L", "KLR")]
        for operation, down in cases:
            with self.subTest(operation=operation, down=down):
                try:
                    self.held(Request(self, operation), down, self.worker)
                finally:
                    self.outage("")
                    self.inst.logged.resolve_unresolved()

    @contextlib.contextmanager
    def every_watch_ended(self):
        """The server ends the session of each wait for the fence, at the first look of that wait."""
        execute, watching = psycopg.Cursor.execute, set()

        def cut(cursor, query, *args, **named):
            if "SELECT count(*) FROM canonical.release_right" in str(query) and threading.current_thread() not in watching:
                watching.add(threading.current_thread())
                self.sql("SELECT pg_terminate_backend(%s, 5000)", (cursor.connection.info.backend_pid,))
            return execute(cursor, query, *args, **named)

        with mock.patch.object(psycopg.Cursor, "execute", cut):
            yield
        self.assertTrue(watching, "nobody looked at the fence")

    def test_W66_the_loss_of_the_session_that_watches_the_fence_is_no_answer(self):
        """The primary database (Amendment 26, part C) after the barrier's commit: the fence keeps its precedence."""
        for operation in ("delete_confirm", "redact"):
            with self.subTest(operation=operation):
                request = Request(self, operation)
                clear = self.sender(request)
                with self.every_watch_ended():
                    answered, lasted = self.timed(request)
                self.check_reply(request, answered, "deadline", False)
                self.assertGreaterEqual(lasted, release.BARRIER_DEADLINE_SECONDS)
                self.check_state(request, "ok", "commit")
                self.without_record(request, "ok", "commit")
                clear()
                answered = request.send()
                self.settled(request, False)
                self.check_reply(request, answered, "ok", True)

    def sender(self, request):
        """A send that has begun, and what ends it."""
        reader = self.mcp_session()
        shown = self.capture()["result"]["result"]["revision_id"] if request.operation == "set_session_grant" \
            else request.target
        right = self.recall(reader, shown)["result"]["right_id"]
        self.assertIn("result", self.call("begin_send", conn=reader, right_id=right))
        return lambda: release.end_send(self.inst.committer, right)

    def indexer(self):
        secret = {"indexer": credentials.read_credential(self.inst.places.path("indexer"))}
        return LocalIndexer(SimpleNamespace(d=self.server, secret=secret), process_id=process.identity(os.getpid()))

    def worker(self, request):
        """An index worker with a key in hand, and its acknowledgement that it dropped it."""
        attempt, indexer = new_id(), self.indexer()
        indexer.call("index_begin", scope=self.ids["scope"], mode=REBUILD, attempt=attempt)
        self.addCleanup(indexer.connection._leave_index_lane)
        indexer.call("index_key")
        self.control = self.indexer()                       # another connection of the same process

        def clear():
            notice, = self.control.call("index_revoked")["attempts"]
            self.assertEqual((notice["attempt"], notice["leases"]), (attempt, 1))
            self.control.call("index_dropped", **notice)
            indexer.connection._leave_index_lane()

        return clear

    def held(self, request, down, hold):
        clear = hold(request)
        code = "l" if "L" in down else "ok"                 # the state, which no answer may tell yet
        with self.cut("commit", down):
            answered, lasted = self.timed(request)
        self.check_reply(request, answered, "deadline", False)
        self.assertGreaterEqual(lasted, release.BARRIER_DEADLINE_SECONDS)
        self.check_state(request, code, "commit")
        self.without_record(request, code, "commit")
        if down == "KLR":                                   # a restart gives no fresh deadline
            self.outage("")
            self.start_instance()
            self.control = self.indexer()
            answered, lasted = self.timed(request)
            self.check_reply(request, answered, "deadline", True)
            self.assertLess(lasted, release.BARRIER_DEADLINE_SECONDS)
            code = "ok"
            self.outage(down)
        self.exempt.on = True                               # it ends whatever is down
        clear()
        self.exempt.on = False
        self.forget(request)
        code = "l" if code == "l" else answer(request.operation, "decided", down)
        answered = request.send()
        self.check_state(request, code, "commit")
        self.check_reply(request, answered, code, True)
        self.outage("")
        answered = request.send()
        self.settled(request, False)
        self.check_reply(request, answered, "ok", True)


@unittest.skipUnless(os.environ.get("UPMS_PG_BIN"), "needs PostgreSQL")
class Primary(Outages):
    """The primary database as the fourth dependency (§18 with Amendment 26, part C; C-18-37): "Requests follow
    authorization, §14.2 fields and fence precedence, and §13.1 accounting." ``test_p47.DatabaseOutage`` has the read
    and the correction, ``test_contained_restore_db.BlockedReissue`` the reissue; here are the other operations."""

    # The step whose session ends, the answer, and what else is down: a later step, which must not be named.
    CUTS = {"entry": ("canonical.idempotency", ".b", "KLR"), "decision": ("INSERT INTO canonical.idempotency", "b", ""),
            "delivery": ("", "B", "")}
    RESULT = "SELECT r.sealed, r.outcome, r.error_code"     # of a request that is shown to be this caller's and decided

    def reached(self, request, cut):
        kinds = self.log_state(request)[1]
        return {"entry": True, "decision": kinds != [], "delivery": kinds[-1:] == ["commit"]}[cut]

    def test_C18_37_every_operation_names_the_primary_database(self):
        for operation in CLASS:
            if operation == "correct":
                continue
            for cut, (statement, code, later) in self.CUTS.items():
                if operation == "controller" and cut == "delivery":     # it reads no result and has no reply
                    continue
                with self.subTest(operation=operation, cut=cut):
                    try:
                        self.through(Request(self, operation), cut, statement, code, later)
                    finally:
                        self.outage("")
                        self.inst.logged.resolve_unresolved()

    def through(self, request, cut, statement, code, later):
        def ended():
            self.outage(later)
            return session_ended(self, statement, reached=lambda: self.reached(request, cut))

        controller = request.operation == "controller"
        attempts = ("the first",) if controller else ("the first", "without its record", "a retry")
        if cut == "delivery":                                       # the first has proved its rights when it commits
            attempts += ("a retry before its proof",)
        for attempt in attempts:
            recorded = {"account.before_commit": "fail"} if attempt == "without its record" else {}
            if cut == "delivery":
                statement = "" if attempt in ("the first", "a retry before its proof") else self.RESULT
            with self.subTest(attempt=attempt):
                with ended() as cuts, mock.patch.dict(self.inst.delivery.failpoints.armed, recorded):
                    answered = request.send()
                if controller:
                    self.assertTrue(answered)
                else:
                    unproved = (request.operation, attempt) == ("delete_confirm", "a retry before its proof")
                    if unproved:
                        # The look at an earlier confirmation ends before it shows who may hear of it: nothing is told (§14.2).
                        self.assertIn("i.operation IN ('deletion_barrier', 'deletion_schedule')", cuts[0])
                    if attempt == "a retry before its proof":
                        self.assertNotIn(self.RESULT, cuts[0])
                    self.check_reply(request, answered, "x" if recorded else ".b" if unproved else code, attempt != "the first")
                self.check_state(request, code, cut)
        self.outage("")
        answered = request.send()
        self.settled(request, False)
        self.check_reply(request, answered, "ok", cut == "delivery")     # before that cut nothing was committed


@unittest.skipUnless(os.environ.get("UPMS_PG_BIN"), "needs PostgreSQL")
class Standby(Outages):
    """W-67 on the real standby, which then blocks the reply's own record too."""

    def at(self, point, act):
        def hook(name):
            if name == point:
                self.inst.replica.hook = lambda _: None
                act()

        self.inst.replica.hook = hook

    def test_W67_a_commit_that_the_standby_has_not_replayed_stays_undecided(self):
        admin = self.secondary.conninfo(self.dbname)
        self.addCleanup(self.sql, "SELECT pg_wal_replay_resume()", dsn=admin)
        for operation in CLASS:
            with self.subTest(operation=operation):
                request = Request(self, operation)
                self.wait_standby()
                self.at("replica.before_canonical", lambda: self.sql("SELECT pg_wal_replay_pause()", dsn=admin))
                answered = request.send()
                if operation == "controller":
                    self.assertEqual(answered, request.expected("r"))
                else:
                    self.check_reply(request, answered, "x", False)
                self.check_state(request, "r", "entry")
                self.assertEqual((len(self.rows(request)), self.rows(request, self.secondary_dsn)), (1, []))
                self.effects(request, self.secondary_dsn, committed=False)
                self.sql("SELECT pg_wal_replay_resume()", dsn=admin)
                self.wait_standby()
                answered = request.send()
                self.settled(request, False)
                self.check_reply(request, answered, "ok", True)

    def test_W67_a_confirmed_commit_is_decided_without_the_standby_and_not_acknowledged(self):
        for operation in CLASS:
            with self.subTest(operation=operation):
                request = Request(self, operation)
                self.wait_standby()

                def confirm_and_lose():
                    self.log_state(request)
                    primary = self.rows(request)
                    self.assertEqual(len(primary), 1)
                    self.assertEqual(self.rows(request, self.secondary_dsn), primary)
                    self.effects(request, self.secondary_dsn)
                    self.halt_standby()

                self.at("replica.before_decision", confirm_and_lose)
                answered = request.send()
                self.check_reply(request, answered, "x", False)
                self.check_state(request, "x", "commit")
                self.resume_standby()
                self.wait_standby()
                if operation != "controller":
                    # On the same confirmed, decided binding, isolate delivery from its accounting.
                    for down, code in (("R", "R"), ("KR", "K")):
                        self.outage(down, usable=True)
                        self.forget(request)
                        answered = request.send()
                        self.check_state(request, code, "decided")
                        self.check_reply(request, answered, code, True)
                    self.outage("")
                answered = request.send()
                self.settled(request, False)
                self.check_reply(request, answered, "ok", True)


# A process that dies leaves only what is durable. Where it dies, with what is down then:
DEATHS = {"entry here": ("L", ""), "entry": ("", "replica.before_canonical"),
          "commit": ("K", "replica.before_decision"), "decision here": ("K", "replica.before_decision"),
          "decided": ("K", "decided")}
# What is down when the next process starts, and in which order it returns.
RESTARTS = (("KLR", "LR", "R"), ("KL", "L"), ("KR", "K"), ("LR", "L"), ("KLR", "KR", "R"))


def die(*_):
    os.kill(os.getpid(), signal.SIGKILL)


@unittest.skipUnless(os.environ.get("UPMS_PG_BIN"), "needs PostgreSQL")
class Killed(Outages):
    """W-66: "separate killed runs for restart state". The process is killed; another one starts."""

    FIELDS = ("root", "tenant", "ids", "secrets", "dbname", "super_dsn", "core_dsn", "secondary_dsn", "log_key")

    def kill(self, request, death):
        spec = {name: getattr(self, name) for name in self.FIELDS}
        spec.update(log_key=self.log_key.hex(), second=self.second_kms._path, mirror=str(self.mirror.root), death=death,
                    request={k: v for k, v in vars(request).items() if k != "case"})
        self.close_instance()
        child = subprocess.run([sys.executable, "-W", "ignore", "-m", "tests.test_p65"], input=json.dumps(spec),
                               text=True, capture_output=True, timeout=60)
        self.assertEqual(child.returncode, -signal.SIGKILL, child.stdout + child.stderr)

    @classmethod
    def in_child(cls, spec):
        case = cls()
        request = Request.__new__(Request)
        vars(request).update(spec["request"], case=case)
        for name in cls.FIELDS:
            setattr(case, name, spec[name])
        case.cfg = make_config(case.root, case.tenant, binding=case.session_binding)
        case.kms, case.second_kms = (crypto.LocalKeyStore(path) for path in (case.cfg.key_store, spec["second"]))
        case.mirror, case.service, case.inst = ObjectStore(spec["mirror"]), FileService(case.root), None
        case.down, case.usable, case.hits, case.exempt = "", False, set(), threading.local()
        case.patch_replica()
        case.start_instance()
        case.watch_dependencies()
        barrier = KIND[request.operation] == "deletion_barrier"
        down, point = DEATHS[spec["death"]]
        case.outage(down if barrier or down == "L" else "")            # only a barrier passes the key store
        if spec["death"] in ("entry here", "decision here"):
            case.service.refuse = die
        if point == "decided":
            case.inst.logged._after_commit = die

        def hook(at):
            if at == point:
                if spec["death"] != "decision here":
                    die()
                case.outage(case.down + "L")

        case.inst.replica.hook = hook
        print("survived", request.send())

    def start(self, down):
        """A real start, or the next round of one that waits. Whether anything is served is asked, not assumed."""
        self.outage(down)
        with contextlib.suppress(UpmsError, OSError):
            if self.closed:
                self.start_instance()
                self.closed = False
            else:
                self.inst.retry_replica()

    def test_W66_killed_runs(self):
        for i, operation in enumerate(CLASS):
            for j, death in enumerate(DEATHS):
                restarts = RESTARTS[(i + j) % len(RESTARTS)]
                with self.subTest(operation=operation, death=death, restarts=restarts):
                    self.outage("")
                    request = Request(self, operation)
                    try:
                        self.kill(request, death)
                        self.survives(request, death, restarts)
                    finally:
                        self.outage("")
                        self.start_instance()

    def survives(self, request, death, restarts):
        kind, barrier = [KIND[request.operation]], KIND[request.operation] == "deletion_barrier"
        parts = request.operation == "controller" and death == "entry here"
        request.interrupted_part = parts
        here = [] if parts else kind + ["commit"] * (death in ("decision here", "decided"))
        copied = [] if death == "entry here" else kind + ["commit"] * (death == "decided")
        committed = death in ("commit", "decision here", "decided")
        left = [("committed", not barrier, barrier or None)] if committed else []
        self.assertEqual((*self.log_state(request), self.rows(request)), (here, copied, left))
        self.closed = True
        for down in restarts:
            with mock.patch.object(daemon, "_start_block", wraps=daemon._start_block) as blocked:
                self.start(down)
            _, peer = self.log_state(request)
            request.row = None
            landed = bool(self.rows(request))
            if self.closed:                                 # no process serves, so nothing is told or done
                self.assertIn("K", down)
            elif not parts:
                refused = request.send()
                if request.operation == "controller":
                    if "L" in down:
                        code = ".l" if landed else "l"
                    else:
                        code = "ok" if peer[-1:] == ["commit"] else ".r"
                    self.check_reply(request, refused, code, landed)
                elif self.inst.replica.startup_replay:
                    # The service refused admission. Observe the blocked startup step before it becomes a reply.
                    blocked.assert_called_once()
                    failure, = blocked.call_args.args
                    self.assertIsInstance(failure, UpmsError)
                    required = {"recovery_log_unavailable": "L", "payload_unavailable": "K",
                                "replica_unavailable": "R"}
                    self.assertIn(required[failure.code], down)
                    expected = {"id": 1, "error": failure.code}
                    if "reason" in failure.fields:
                        expected["reason"] = failure.fields["reason"]
                    self.assertEqual(refused, expected)
                    self.assertEqual(self.sql(
                        "SELECT 1 FROM canonical.release WHERE tenant_id = %s AND operation = %s AND commit_position > %s",
                        (self.tenant, request.operation, request.last_release)), [])
                else:
                    # The admitted operation keeps its §14.2 reply and accounting.
                    code = "R" if peer[-1:] == ["commit"] else ".r"
                    self.check_reply(request, refused, code, landed)
            # a decision that stands here is only copied, before the standby is asked (§14.2, "Existence", (a))
            if death != "decided" and set("L" if death == "decision here" else "LR") & set(down):
                self.assertNotEqual(self.log_state(request)[1], kind + ["commit"])
            self.log_state(request)
            request.row = None
            self.assertEqual(len(self.rows(request)), self.effects(request))
        self.start("")
        self.assertFalse(self.closed)
        self.log_state(request)
        replayed = bool(self.rows(request))
        answered = request.send()
        self.settled(request, committed and barrier)
        self.check_reply(request, answered, "ok", replayed)


if __name__ == "__main__":
    Killed.in_child(json.load(sys.stdin))
