"""Increment 12 branch tests under D4 0.51 and evidence 1.53 (workplan §4.1)."""
from __future__ import annotations

import contextlib
import errno
from concurrent.futures import ThreadPoolExecutor
import io
from itertools import product
import json
import os
from pathlib import Path
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest import mock

import psycopg

from upms import authz, bootstrap, capture, checkpoint, cli, config, crypto, daemon, deferred_language, delivery, mcp, reads
from upms import keys, recovery_log, release, restore, tokens
from upms.client import Client
from upms.committer import request_ref
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore, STAGING_EXPIRY_SECONDS
from upms.protocol import write_frame

from . import test_skeleton as skeleton
from .test_daemon import use_synchronous_disk_sample

NONE = [{"kind": "none"}]


def fields(task=None):
    return {"task_ref": task or new_id(), "objective": "ckpt objective example",
            "confirmed_work": [{"text": "reported progress"}, {"text": "referenced progress", "evidence_refs": ["r1"]}],
            "decision_refs": ["d1"], "open_questions": ["which interface"], "obligation_refs": ["o1"],
            "blockers": ["waiting for review"], "artifact_refs": ["a1"], "next_steps": ["repeat"],
            "task_state": "open"}


class CaptureCase(skeleton.SessionCase):
    adapter = False

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if cls.adapter:
            cfg = cls.cfg
            raw = config.render(tenant=cfg.tenant, data_dir=cfg.data_dir, socket=cfg.socket,
                                pg_socket_dir=cfg.pg_socket_dir, database=cfg.database, pg_bin=cfg.pg_bin,
                                owner_dir=cfg.owner_dir, service_dir=cfg.service_dir,
                                capture_adapter_principal=cls.ids["services"]["capture"])
            cls.cfg = config.parse(raw)
            config.apply(cls.inst.committer, cls.cfg, owner=cls.ids["owner"],
                         transmitter=cls.ids["services"]["cli"], request_id=new_id())
        cls.restart()

    @classmethod
    def restart(cls, clock=None):
        if getattr(cls, "inst", None):
            cls.inst.close()
            cls.inst.store.close()
        cls.inst = daemon.Instance(cls.cfg, core_conninfo=cls.core_dsn, kms=cls.kms, sizer=cls.sizer)
        use_synchronous_disk_sample(cls.inst)
        if clock is not None:
            cls.inst.store.clock = clock
        cls.inst.start()
        cls.d = daemon.Daemon(cls.inst)
        cls.d.recheck_configuration()

    @classmethod
    def tearDownClass(cls):
        cls.inst.store.close()
        super().tearDownClass()

    def checkpoint(self, values=None, conn=None, **args):
        values = fields() if values is None else values
        args.setdefault("request_id", new_id())
        return self.envelope(self.ok(conn or self.mcp, "save_checkpoint", **values, **args))

    def latest(self, task):
        owner, scope = self.ids["owner"], self.ids["scope"]
        caller = authz.Caller(owner)
        committer = self.inst.committer
        key = checkpoint.task_key(committer, scope, task)
        with reads.read_snapshot(self.core_dsn) as conn:
            rows, _ = checkpoint.latest_rows(
                conn, self.tenant, [scope], 2**63 - 1, lambda _: None,
                lambda rev: authz.readable(conn, caller, rev), key, principal=owner, check=lambda: None)
            row = rows.get((scope, key))
            if row is None:
                return None
            target = reads.target(conn, caller, self.tenant, row.revision)
            position, payload, _ = checkpoint.project(
                conn, committer, self.inst.store, caller, row.revision, target=target, check=lambda: None)
            payload["watermark_position"] = position
            return {"revision_id": row.revision, "payload": payload}

    def turn(self, role="agent", **args):
        args.setdefault("session_id", self.mcp.session_id)
        args.setdefault("text", "an observed turn")
        args.setdefault("request_id", new_id())
        return self.ok(self.connection("capture"), "capture_turn", role=role, **args)["result"]

    def open_field(self, revision, purpose, sealed):
        with reads.read_snapshot(self.core_dsn) as conn:
            key_id, version, wrapped, ref = conn.execute(
                "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                " WHERE subject_ref = %s AND key_kind = 'unit_data'", (revision,)).fetchone()
        key = self.inst.committer.unwrap(key_id, version, revision, bytes(wrapped), ref)
        return json.loads(crypto.open_sealed(key, self.tenant, revision, purpose, bytes(sealed)))

    def crash(self, point, transmitter="cli", op="capture_direct", **args):
        self.inst.failpoints = delivery.Failpoints({point: "fail"})
        r, w = io.BytesIO(), io.BytesIO()
        write_frame(r, {"op": "hello", "owner_credential": self.secret["owner"].hex(),
                        "transmitter_credential": self.secret[transmitter].hex()})
        write_frame(r, {"id": 1, "op": op, "args": args})
        r.seek(0)
        c = daemon.Connection(self.d, daemon.Peer(1, os.geteuid(), os.getegid()))
        self.d.serve(c, r, w)
        self.assertEqual([list(json.loads(line)) for line in w.getvalue().splitlines()], [["result"]])
        self.assertEqual(self.inst.failpoints.fired, [point])

    def explain(self, target=None, conn=None, detail="full"):
        conn = conn or self.mcp
        out = self.ok(conn, "explain_access", target=target, detail=detail)
        self.assertIsNone(out["right_id"])
        return self.envelope(out)["result"]

    def revise(self, session=None, current=0, conn=None, **changes):
        grant = {**bootstrap.DEFAULT_SESSION_GRANT, **changes}
        return self.call(conn or self.connection("cli"), "set_session_grant", session_id=session or self.mcp.session_id,
                         expected_revision=current, grant=grant, request_id=new_id())


class Checkpoints(CaptureCase):
    def test_X1_DECL_M_checkpoint_required_explicit_empty_and_equal_refusals(self):
        v = fields()
        self.assertEqual(self.checkpoint(v)["error"], {"error": "declarations_required"})
        self.assertEqual(self.checkpoint(v, declarations=[])["error"], {"error": "declarations_required"})
        tagged = self.direct("the tagged source")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['opaque'] WHERE revision_id = %s", (tagged,))
        for target in (tagged, new_id()):
            declared = [{"kind": "referent", "mention": "source", "referent_ref": target}]
            self.assertEqual(self.checkpoint(v, declarations=declared)["error"],
                             {"error": "declaration_referent_unreadable"})
        self.assertIsNone(self.latest(v["task_ref"]))
        self.assertIsNone(self.checkpoint(v, declarations=NONE)["error"])

    def test_checkpoint_position_latest_claims_and_encryption(self):
        v = fields()
        evidence = self.direct("a readable source for confirmed work")
        v["confirmed_work"][1]["evidence_refs"] = [evidence]
        first = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        v.update(objective="new objective to protect", task_state="closed")
        self.checkpoint(fields(), declarations=NONE)              # a different task
        second = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        result = self.latest(v["task_ref"])
        self.assertNotEqual(first, second)
        self.assertEqual(result["revision_id"], second)
        pos, ref, payload_bytes, state = self.sql(
            "SELECT commit_position, payload_ref, payload_bytes, declarations_state FROM canonical.event"
            " WHERE revision_id = %s", (second,))[0]
        payload = result["payload"]
        self.assertEqual(payload["watermark_position"], pos)
        self.assertEqual(payload["confirmed_work"], [
            {"text": "reported progress", "evidence_refs": [], "claimed_by": "session:" + self.mcp.session_id,
             "status": "claimed by session:" + self.mcp.session_id},
            {"text": "referenced progress", "evidence_refs": [evidence]}])
        for key in checkpoint.FIELDS - {"confirmed_work"}:
            self.assertEqual(payload[key], v[key])
        self.assertEqual(state, "present")
        unit, digest, _ = capture.parse_payload_ref(ref)
        self.assertNotIn(v["objective"].encode(), self.inst.store.get(unit, digest))
        self.assertNotIn(v["task_ref"], self.sql("SELECT e::text FROM canonical.event e WHERE revision_id = %s",
                                                 (second,))[0][0])
        spans = self.sql("SELECT byte_start, byte_end FROM canonical.span WHERE revision_id = %s ORDER BY span_no",
                         (second,))
        self.assertEqual([a for a, _ in spans], [0] + [b for _, b in spans[:-1]])
        self.assertEqual(spans[-1][1], payload_bytes)

    def exchange(self, requests, transmitter="mcp", begin=lambda number: None, after=lambda number: None):
        """The replies to ``requests`` on one connection of the daemon's own frame loop, without what differs each time;
        a refusal in an envelope is accounted. ``begin`` and ``after`` run around the work for each request."""
        frames, replies, dispatch = io.BytesIO(), io.BytesIO(), self.d.dispatch

        def dispatched(conn, frame):
            if frame["op"] != "session_open":
                begin(frame["id"])
            args = frame["args"]
            if transmitter == "cli" and frame["op"] == "add_restriction_tag" and {"target", "tag"} <= args.keys():
                question = dispatch(conn, {"id": frame["id"], "op": "restriction_tag_question",
                                           "args": {key: args[key] for key in ("target", "tag")}})
                if "result" in question:
                    args["confirmation_token"] = question["result"]["confirmation_token"]
                else:
                    after(frame["id"])
                    return question
            reply = dispatch(conn, frame)
            if frame["op"] != "session_open":
                after(frame["id"])
            return reply

        write_frame(frames, {"op": "hello", "owner_credential": self.secret["owner"].hex(),
                             "transmitter_credential": self.secret[transmitter].hex()})
        if transmitter == "mcp":
            write_frame(frames, {"id": len(requests), "op": "session_open", "args": {
                "request_id": new_id(), "integration": {"name": "codex", "build": "t"}}})
        for number, (op, args) in enumerate(requests):
            write_frame(frames, {"id": number, "op": op, "args": args})
        frames.seek(0)
        with mock.patch.object(self.d, "dispatch", dispatched):
            self.d.serve(daemon.Connection(self.d, daemon.Peer(1, os.geteuid(), os.getegid())), frames, replies)
        answers = [json.loads(line) for line in replies.getvalue().splitlines()][-len(requests):]
        self.assertEqual([answer.pop("id", None) for answer in answers], [*range(len(requests))], "the connection was closed")
        for number, answer in enumerate(answers):
            if "envelope" in answer.get("result", ()):
                answers[number] = answer = json.loads(answer["result"]["envelope"])
                self.assertEqual(self.release_row(answer["release_record_ref"])[:2], ("size_only", 0))
        return answers

    @contextlib.contextmanager
    def store_away(self, fails):
        """While ``fails(n)`` holds for the KMS call number ``n``, that call finds the key store's file gone (F-B26-01)."""
        kms, calls = self.inst.committer.kms, []

        def reading(act):
            def called(*args):
                calls.append(act.__name__)
                if not fails(len(calls) - 1):
                    return act(*args)
                os.rename(kms._path, kms._path + ".away")
                try:
                    return act(*args)
                finally:
                    os.rename(kms._path + ".away", kms._path)
            return called

        with mock.patch.object(kms, "wrap", reading(kms.wrap)), mock.patch.object(kms, "unwrap", reading(kms.unwrap)):
            yield calls

    def durable(self):
        """How many events, stored requests and results there are, and the log's last position."""
        return *self.sql("SELECT (SELECT count(*) FROM canonical.event), (SELECT count(*) FROM canonical.idempotency),"
                         " (SELECT count(*) FROM canonical.result_record)")[0], self.inst.logged.log.head

    def test_p37r_a_save_that_the_kms_or_a_rotation_stops_is_refused_and_can_be_sent_again(self):
        """D4 §15 (F-B23-02, F-B26-06). Each call to the KMS during a save fails in turn, with and without a rotation
        just before the commit; then the old scope key is destroyed too. The agent gets its envelope, nothing is stored,
        and the same request on the same connection commits once."""
        kms, committer, scope = self.inst.committer.kms, self.inst.committer, self.ids["scope"]
        commit, saves = committer.commit_bound, {"save_note": lambda: {"text": "A note beside a rotation.", "marks": []},
                                                 "save_checkpoint": fields}

        def run(op, fail=None, rotate=False, destroy=False):
            """The replies to one save sent three times, and whether its KMS call number ``fail`` came."""
            saving, came, states = False, 0, []

            def fails(_):
                nonlocal came
                came += saving
                return saving and came - 1 == fail

            def committing(**args):
                nonlocal rotate, saving
                if rotate and saving:
                    rotate = saving = False
                    out = keys.rotate_scope_key(committer, scope)
                    if destroy:
                        kms.destroy_scope_key(out["retired"])
                    saving = True
                return commit(**args)

            def begin(number):
                nonlocal saving
                saving = number == 0                        # only the first save is disturbed
                states.append(self.durable())

            args = {**saves[op](), "declarations": NONE, "request_id": new_id()}
            with self.store_away(fails), mock.patch.object(committer, "commit_bound", committing):
                answers = self.exchange([(op, args)] * 3, begin=begin)
            states.append(self.durable())
            self.assertEqual(states[-1][0], states[0][0] + 1)
            return answers, came > fail if fail is not None else None, states

        def refused(outcome, reason):
            (first, second, third), _, states = outcome
            self.assertEqual(first["error"], {"error": "payload_unavailable", "reason": reason})
            self.assertEqual(states[1], states[0], "a refused save left something behind")
            self.assertEqual(second["result"]["revision_id"], third["result"]["revision_id"])

        for op, rotate in ((op, rotate) for op in saves for rotate in (False, True)):
            fail, came = 0, True
            while came:
                with self.subTest(op=op, rotate=rotate, fail=fail):
                    came = False
                    outcome = run(op, fail, rotate)
                    came = outcome[1]
                    if came:
                        refused(outcome, "kms")
                fail += 1
            # The key of the text, the same for the fields, the key of the result; a note's key is wrapped again.
            self.assertGreaterEqual(fail - 1, 5 if rotate and op == "save_note" else 3)
        with self.subTest("the scope key is gone"):
            refused(run("save_note", rotate=True, destroy=True), "key")
        with self.subTest("a checkpoint takes the current one"):
            answers, *_ = run("save_checkpoint", rotate=True, destroy=True)
            self.assertEqual([answer["error"] for answer in answers], [None] * 3)
            self.assertEqual(len({answer["result"]["revision_id"] for answer in answers}), 1)

    def test_p37r2_a_change_that_the_kms_stops_says_how_far_it_came(self):
        """D4 §§14.2, 15 (F-B26-02). Each call to the KMS during a change fails in turn. Before its entry is in the log
        nothing has happened; after it the request is pending, its repeat too, until one gets the outcome. Then only
        the result can be missing."""
        committer, log = self.inst.committer, self.inst.logged.log

        def note():
            return self.direct("old words")

        def grant():
            (current,), = self.sql("SELECT coalesce(max(revision_no), 0) FROM canonical.session_grant WHERE session_id = %s",
                                   (self.mcp.session_id,))
            return {"session_id": self.mcp.session_id, "expected_revision": current,
                    "grant": {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}}

        changes = {"correct": lambda: {"target_revision": note(), "replacement": "new words"},
                   "redact": lambda: {"event_revision": note(), "remove_spans": [{"byte_start": 0, "byte_end": 3}]},
                   "add_restriction_tag": lambda: {"target": note(), "tag": "health"},
                   "set_session_grant": grant}

        def run(op, fail):
            """One change sent five times: its call ``fail`` fails, then all do, then none twice, then all again."""
            args, sending, came, heads = {**make(), "request_id": new_id()}, None, 0, [log.head]
            ref = request_ref(committer.request_key, self.tenant, self.ids["owner"], args["request_id"])
            stored = []

            def fails(_):
                nonlocal came
                came += sending == 0
                return sending in (1, 4) or sending == 0 and came - 1 == fail

            def begin(number):
                nonlocal sending
                sending = number
                if number == 4:                             # the result is opened again
                    committer.key_cache.drop_subject(stored[-1][0][0])

            def after(number):
                heads.append(log.head)
                stored.append(self.sql("SELECT result_ref, outcome FROM canonical.idempotency WHERE request_ref = %s", (ref,)))

            with self.store_away(fails):
                answers = self.exchange([(op, args)] * 5, "cli", begin, after)
            if came <= fail:
                return False
            outage = {"error": "payload_unavailable", "reason": "kms"}
            for number in (0, 1):
                self.assertEqual(stored[number], [])
                logged = heads[number + 1] > heads[0]
                expected = {**outage, "pending": True, "request_id": args["request_id"]} if logged else outage
                error = answers[number]["error"]
                self.assertEqual(error if isinstance(error, dict) else answers[number], expected)
            entries = [e.position for e in log.entries() if e.body.get("request_binding", {}).get("request_ref") == ref.hex()]
            self.assertEqual(len(entries), 1, "the change is in the log more than once")
            self.assertEqual(log.resolved()[entries[0]].body["kind"], "commit")
            again, replay = (answer["result"] for answer in answers[2:4])
            self.assertEqual(again, {**replay, "replayed": False})
            self.assertTrue(replay["replayed"])
            error = answers[4]["error"]
            self.assertEqual(error if isinstance(error, dict) else answers[4],
                             {**outage, "outcome": "committed", "request_id": args["request_id"],
                              "result_available": False})
            self.assertEqual(heads[3:], heads[3:4] * 3)
            pending.append(heads[1] > heads[0])
            return True

        for op, make in changes.items():
            pending, fail, came = [], 0, True
            while came:
                with self.subTest(op, fail=fail):
                    came = False
                    came = run(op, fail)
                fail += 1
            self.assertIn(True, pending, op)
            self.assertEqual(False in pending, op in ("correct", "redact"), op)     # their text is staged first

    @contextlib.contextmanager
    def standby_away(self, committed=()):
        """The standby does not answer. A canonical transaction of the operations in ``committed`` is done by then."""
        committer = self.inst.committer
        real, commit, now = committer._transaction, committer.commit_bound, []

        @contextlib.contextmanager
        def transaction(conn, **options):
            if not now:                       # this cut leaves reply accounting usable
                with real(conn, **options):
                    yield
                return
            if now and now[-1] in committed:
                with real(conn, **options):
                    yield
            raise UpmsError("replica_unavailable")

        def commit_bound(**args):
            now.append(args["operation"])
            try:
                return commit(**args)
            finally:
                now.pop()

        with mock.patch.object(committer, "_transaction", transaction), \
                mock.patch.object(committer, "commit_bound", commit_bound):
            yield

    def refusal(self, answer):
        return answer["error"] if isinstance(answer.get("error"), dict) else answer

    def test_p39_a_change_that_the_standby_stops_says_how_far_it_came(self):
        """D4 §§14.2, 14.5 (F-P37R2-04, F-B29-05). The standby is lost after the canonical commit, and is still away at
        the repeat. The first answer is that the change is pending. The repeat completes the decision from the row, so it
        names the outcome, but only to this request. Then the result follows."""
        log, args = self.inst.logged.log, {"target": self.direct("old words"), "tag": "health", "request_id": new_id()}
        outage = {"error": "replica_unavailable"}
        with self.standby_away(committed=("restriction_tag",)):
            first, = self.exchange([("add_restriction_tag", args)], "cli")
        self.assertEqual(self.refusal(first), {**outage, "pending": True, "request_id": args["request_id"]})
        position = log.head
        self.assertNotIn(position, log.resolved())
        with self.standby_away():
            other, = self.exchange([("add_restriction_tag", {**args, "tag": "legal"})], "cli")
            self.assertEqual(self.refusal(other), {"error": "idempotency_conflict"})
            self.assertNotIn(position, log.resolved())      # nor does it act on the entry (F-GP39-01)
            second, other = self.exchange([("add_restriction_tag", args),
                                           ("add_restriction_tag", {**args, "tag": "legal"})], "cli")
            with mock.patch.object(self.inst.logged.handlers["restriction_tag"], "authorize",
                                   side_effect=UpmsError("forbidden")):
                revoked, = self.exchange([("add_restriction_tag", args)], "cli")
        self.assertEqual(log.resolved()[position].body["kind"], "commit")
        self.assertEqual(self.refusal(second), {**outage, "outcome": "committed",
                                                "result_available": False, "request_id": args["request_id"]})
        self.assertEqual(self.refusal(other), {"error": "idempotency_conflict"})
        self.assertEqual(self.refusal(revoked), {"error": "forbidden"})
        third, = self.exchange([("add_restriction_tag", args)], "cli")
        self.assertEqual((third["result"]["outcome"], third["result"]["replayed"]), ("committed", True))
        self.assertEqual(log.head, position + 1)

        # Amendment 14 §14.2, e: authorization also holds at selection of a
        # dependency refusal, after replay has already read the committed row.
        ops = self.inst.logged
        handler = ops.handlers["restriction_tag"]
        authorize = handler.authorize
        consent = log.entry(position).body["replayable_state"]["consent"]
        withdrawn = False

        def late_withdrawal(_):
            nonlocal withdrawn
            withdrawn = True
            raise UpmsError("replica_unavailable")

        def only_while_authorized(*given, **options):
            if withdrawn:
                raise UpmsError("forbidden")
            return authorize(*given, **options)

        with mock.patch.object(handler, "authorize", side_effect=only_while_authorized), \
                self.assertRaises(UpmsError) as stopped:
            ops.run(principal=self.ids["owner"], request_id=args["request_id"], operation="restriction_tag",
                    args={**{k: v for k, v in args.items() if k != "request_id"}, "consent": consent},
                    finish=late_withdrawal)
        self.assertTrue(withdrawn)
        self.assertEqual(stopped.exception.to_dict(), {"error": "forbidden"})

    def test_p39_a_committed_change_is_decided_while_its_result_cannot_be_opened(self):
        """D4 §14.2 (d) (F-B29-05): the committed row holds all that the decision states, so neither the change's own
        repeat nor a later change waits for the key of its result. The repeat says what it lacks."""
        committer, ops = self.inst.committer, self.inst.logged

        def stopped():
            """A change that is committed and has no decision, and its result's key is not in memory."""
            args = {"target_revision": self.direct("old words"), "replacement": "new words", "request_id": new_id()}
            failpoint = delivery.Failpoints({"commit.before_decision": "fail"})
            with mock.patch.object(ops, "hook", failpoint.hit):
                self.exchange([("correct", args)], "cli")
            position = ops.log.head
            self.assertNotIn(position, ops.log.resolved())
            (result,), = self.sql("SELECT result_ref FROM canonical.idempotency WHERE log_position = %s", (position,))
            committer.key_cache.drop_subject(result)
            return args, position

        for name in ("its repeat", "the start"):
            args, position = stopped()
            with self.subTest(name), self.store_away(lambda _: True):
                if name == "its repeat":
                    answer, = self.exchange([("correct", args)], "cli")
                    self.assertEqual(self.refusal(answer),
                                     {"error": "payload_unavailable", "reason": "kms", "outcome": "committed",
                                      "result_available": False, "request_id": args["request_id"]})
                else:
                    self.assertEqual(ops.resolve_unresolved(), [(position, "committed")])
                self.assertEqual(ops.log.resolved()[position].body["kind"], "commit")
            answer, = self.exchange([("correct", args)], "cli")
            self.assertTrue(answer["result"]["replayed"])

    def test_p39_an_outage_after_the_decision_says_what_stands(self):
        """D4 §§13.2, 15 (F-P37R2-04, F-B29-05): the change is in force while its end cannot be recorded."""
        def grant():
            return {"session_id": self.mcp.session_id, "expected_revision": self.sql(
                        "SELECT coalesce(max(revision_no), 0) FROM canonical.session_grant WHERE session_id = %s",
                        (self.mcp.session_id,))[0][0], "grant": bootstrap.DEFAULT_SESSION_GRANT}

        old = self.direct("old words")
        for op, args in (("correct", {"target_revision": old, "replacement": "new words"}),
                         ("redact", {"event_revision": self.direct("other words"),
                                     "remove_spans": [{"byte_start": 0, "byte_end": 3}]}),
                         ("add_restriction_tag", {"target": self.direct("more words"), "tag": "health"}),
                         ("set_session_grant", grant())):
            for code in ("replica_unavailable", "barrier_deadline_failed"):
                with self.subTest(op, code=code):
                    request = {**args, "request_id": args.setdefault("request_id", new_id())}
                    with mock.patch.object(release, "wait_for_senders", side_effect=UpmsError(code)):
                        answer, = self.exchange([(op, request)], "cli")
                    more = ({"outcome": "committed", "result_available": False, "request_id": request["request_id"]}
                            if code == "replica_unavailable" else {})
                    self.assertEqual(self.refusal(answer), {"error": code, **more})

    def test_p39_a_replacement_that_a_later_change_completes_is_published(self):
        """D4 §8.2 steps 5-7. The next change completes a pending correction and wakes the publication worker."""
        ops, store, committer = self.inst.logged, self.inst.store, self.inst.committer
        handler, publish = ops.handlers["correction"], store.publish

        def waiting():
            args = {"target_revision": self.direct("old words"), "replacement": "new words", "request_id": new_id()}
            with self.store_away(lambda n: n == 1):
                answer, = self.exchange([("correct", args)], "cli")
            self.assertTrue(self.refusal(answer)["pending"])
            return ops.log.entry(ops.log.head).body["replayable_state"]["replacement"]

        others = iter([self.direct(f"another note {n}") for n in range(3)])

        def another():
            answer, = self.exchange([("add_restriction_tag", {"target": next(others), "tag": "health",
                                                              "request_id": new_id()})], "cli")
            self.assertEqual(answer["result"]["outcome"], "committed")

        def staging_task():
            self.assertTrue(ops.publication_ready.is_set() or handler.unpublished)
            with mock.patch.object(self.d, "_stop", mock.Mock(is_set=mock.Mock(side_effect=[False, False, True]))):
                self.d._publish_payloads()

        held = []

        def publishing(staged, **options):
            held.append((committer._commit_lock._is_owned(), len(ops._lock._turns)))
            return publish(staged, **options)

        revision = waiting()
        self.assertFalse(store.exists(revision))
        with mock.patch.object(store, "publish", publishing):
            another()
            self.assertEqual(held, [])
            self.assertTrue(ops.publication_ready.is_set())
            staging_task()
        self.assertEqual(held, [(False, 0)], "the file is written under the commit lock or the operations' lock")
        self.assertTrue(store.exists(revision))
        self.assertEqual(handler.unpublished, set())
        for deleted in (False, True):
            with self.subTest(deleted=deleted):
                revision = waiting()
                with mock.patch.object(store, "publish", side_effect=OSError(5, "synthetic")):
                    another()
                    staging_task()
                self.assertEqual((store.exists(revision), handler.unpublished), (False, {revision}))
                if deleted:
                    self.sql("INSERT INTO canonical.tombstone SELECT %s, %s, 1, now(), 'event', now(), %s",
                             (self.tenant, revision, new_id()))
                staging_task()
                self.assertEqual((store.exists(revision), handler.unpublished), (not deleted, set()))
        with self.subTest("its own request is stopped at the file"):
            result = ops.run(principal=self.ids["owner"], request_id=new_id(), operation="correction", args={
                "target_revision": self.direct("old words"), "replacement": "new words", "actor_session": None})
            with mock.patch.object(store, "publish", side_effect=OSError(5, "synthetic")), \
                    self.assertRaises(UpmsError) as stopped:
                handler.finish(result)
            self.assertEqual(stopped.exception.to_dict(), {"error": "payload_unavailable", "reason": "payload_io"})
            staging_task()
            self.assertTrue(store.exists(result.result["revision_id"]))

    def test_p42r2_a_later_error_is_independent_of_earlier_publication(self):
        ops, store = self.inst.logged, self.inst.store
        args = {"target_revision": self.direct("old words"), "replacement": "new words", "request_id": new_id()}
        with self.store_away(lambda n: n == 1):
            answer, = self.exchange([("correct", args)], "cli")
        self.assertTrue(self.refusal(answer)["pending"])
        revision = ops.log.entry(ops.log.head).body["replayable_state"]["replacement"]
        original = UpmsError("forbidden")
        with mock.patch.object(ops, "publish_waiting", side_effect=RuntimeError("failed publisher")) as publish:
            with self.assertRaises(UpmsError) as later:
                with ops._operation_lock():
                    ops._resolve_before(ops.log.head + 1)
                    raise original
            self.assertIs(later.exception, original)
            publish.assert_not_called()
        self.assertFalse(store.exists(revision))
        self.assertTrue(ops.publication_ready.is_set())
        with mock.patch.object(self.d, "_stop", mock.Mock(is_set=mock.Mock(side_effect=[False, False, True]))):
            self.d._publish_payloads()
        self.assertTrue(store.exists(revision))

    def test_p42r3_publication_continues_after_one_bad_text_and_pauses(self):
        logged = self.inst.logged
        handler = logged.handlers["correction"]
        with mock.patch.object(handler, "unpublished", {new_id(), new_id()}):
            bad, good = list(handler.unpublished)
            attempted = []

            def publish(committer, store, revision):
                attempted.append(revision)
                if revision == bad:
                    raise RuntimeError("synthetic fault")

            stop = mock.Mock(is_set=mock.Mock(side_effect=[False, False, True]))
            stop.wait.return_value = False
            logged.publication_ready.set()
            with mock.patch.object(self.d, "_stop", stop), mock.patch.object(capture, "publish_live", publish):
                self.d._publish_payloads()
            self.assertEqual(attempted, [bad, good])
            self.assertEqual(handler.unpublished, {bad})
            stop.wait.assert_not_called()

    def test_p42r4_wake_publishes_new_text_while_only_old_failure_pauses(self):
        logged = self.inst.logged
        handler = logged.handlers["correction"]
        bad, fresh = new_id(), new_id()
        attempted = []
        now = 0
        times = iter((0, 1, 29, 30))

        def wake(timeout):
            nonlocal now
            now = next(times)
            if now == 1:
                handler.unpublished.add(fresh)

        def publish(committer, store, revision):
            attempted.append((now, revision))
            if revision == bad and now < 30:
                raise OSError("synthetic")

        stop = mock.Mock(is_set=mock.Mock(side_effect=[False, False] * 4 + [True]))
        stop.wait.return_value = False
        ready = mock.Mock(wait=wake)
        with mock.patch.object(handler, "unpublished", {bad}), mock.patch.object(logged, "publication_ready", ready), \
                mock.patch.object(self.d, "_stop", stop), mock.patch.object(capture, "publish_live", publish), \
                mock.patch.object(daemon, "time", mock.Mock(wraps=time, monotonic=lambda: now)):
            self.d._publish_payloads()
            self.assertEqual(handler.unpublished, set())
        self.assertEqual(attempted, [(0, bad), (1, fresh), (30, bad)])

    @contextlib.contextmanager
    def failing_log(self, kind):
        """The local log reports an error for its next entry of this kind, which it wrote; it cannot be synchronized
        until the context's list is empty."""
        local, key, held = self.inst.logged.log.local, self.inst.logged.log.key, [True]
        append, sync = local.append, local.sync

        def failing(position, framed):
            append(position, framed)
            if held and recovery_log.parse(key, framed).body["kind"] == kind:
                raise recovery_log.CopyUnavailable(copy="local", reason="io_error")

        def syncing():
            if held:
                raise recovery_log.CopyUnavailable(copy="local", reason="io_error")
            sync()

        with mock.patch.object(local, "append", failing), mock.patch.object(local, "sync", syncing):
            yield held

    def test_p43r2_no_processor_works_for_an_uncertain_identity(self):
        """D4 §6.2 with Amendment 13 (D-225; F-B40-01): every capture settles its identity before the text goes to the
        language processor. Another identity is captured meanwhile."""
        target = self.direct("a readable original")
        saves = {"capture_direct": ("cli", {"text": "own words", "scope": self.ids["scope"]}),
                 "save_note": ("mcp", {"text": "own words", "marks": [], "declarations": NONE}),
                 "save_checkpoint": ("mcp", {**fields(), "declarations": NONE}),
                 "add_rendering": ("mcp", {"of_revision": target, "of_span": 0, "declarations": NONE,
                                           "edits": [{"insert_at": 0, "text": "source: ", "basis": "speaker",
                                                      "link_ref": target}]})}
        for op, (transmitter, args) in saves.items():
            with self.subTest(op), self.failing_log("restriction_tag") as held:
                change = {"target": self.direct("old words"), "tag": "health", "request_id": new_id()}
                pending = {"error": "recovery_log_unavailable"}
                answer, = self.exchange([("add_restriction_tag", change)], "cli")
                self.assertEqual(self.refusal(answer), pending)
                save = op, {**args, "request_id": change["request_id"]}
                manifests = "SELECT count(*) FROM canonical.input_manifest"
                before = self.sql(manifests)
                with mock.patch.object(capture, "spans_for", wraps=capture.spans_for) as processor:
                    answer, = self.exchange([save], transmitter)
                    self.assertEqual((self.refusal(answer), processor.call_count), (pending, 0))
                    self.assertEqual(self.sql(manifests), before)
                    other, = self.exchange([(op, {**args, "request_id": new_id()})], transmitter)
                    self.assertGreater(processor.call_count, 0, other)
                    processor.reset_mock()
                    held.clear()                            # the entry is there: the identity is taken
                    answer, = self.exchange([save], transmitter)
                    self.assertEqual((self.refusal(answer), processor.call_count), ({"error": "idempotency_conflict"}, 0))
                answer, = self.exchange([("add_restriction_tag", change)], "cli")
                self.assertEqual(answer["result"]["outcome"], "committed")

    def test_p43r2_a_replacement_whose_decision_is_found_later_is_published(self):
        """D4 §8.2 (F-B40-07, F-RP42R2-03): another request completes a correction or redaction, and the log reports an
        error for the decision that it wrote. The next request finds the decision. The text is owed all the same."""
        ops, store = self.inst.logged, self.inst.store
        ops.resolve_unresolved()                # another test left a correction, whose text is not staged
        for handler in ("correction", "redaction"):
            ops.handlers[handler].unpublished.clear()
        commit = self.inst.committer.commit_bound

        def unanswered(**args):                 # the commit stands, and its answer is lost
            result = commit(**args)
            if args["operation"] in ("correction", "redaction"):
                raise UpmsError("replica_unavailable")
            return result

        for (op, args), known in product((("correct", {"replacement": "new words"}),
                                          ("redact", {"remove_spans": [{"byte_start": 0, "byte_end": 3}]})), (True, False)):
            with self.subTest(op, known=known):
                target = {"correct": "target_revision", "redact": "event_revision"}[op]
                request = {**args, target: self.direct("old words"), "request_id": new_id()}
                with mock.patch.object(ops.log, "flush_pending", side_effect=recovery_log.CopyUnavailable):
                    answer, = self.exchange([(op, request)], "cli")
                self.assertTrue(self.refusal(answer)["pending"])
                position = ops.log.head
                revision = ops.log.entry(position).body["replayable_state"]["replacement"]
                if not known:                       # so the next request finds the change in its row
                    with mock.patch.object(self.inst.committer, "commit_bound", unanswered):
                        answer, = self.exchange([(op, request)], "cli")
                    self.assertTrue(self.refusal(answer)["pending"])
                self.assertFalse(ops.handlers[{"correct": "correction", "redact": "redaction"}[op]].unpublished)
                with self.failing_log("commit") as held:
                    for found in (False, True):
                        self.assertEqual(position in ops.log.resolved(), found)
                        change = {"target": self.direct("another note"), "tag": "health", "request_id": new_id()}
                        answer, = self.exchange([("add_restriction_tag", change)], "cli")
                        if not found:
                            self.assertEqual(self.refusal(answer), {
                                "error": "recovery_log_unavailable", "pending": True, "request_id": change["request_id"]})
                            held.clear()
                            ops.log.settle()
                    self.assertEqual(answer["result"]["outcome"], "committed")
                self.assertFalse(store.exists(revision))
                self.assertTrue(ops.publication_ready.is_set())
                ops.publish_waiting()
                self.assertTrue(store.exists(revision))

    def test_p42r2_checkpoint_and_replacement_staging_io_is_typed(self):
        old = self.direct("old words")
        for operation, args in (
                ("save_checkpoint", fields()),
                ("correct", {"target_revision": old, "replacement": "replacement"})):
            with self.subTest(operation), mock.patch.object(self.inst.store, "stage",
                                                           side_effect=OSError(5, "synthetic")):
                response, = self.exchange([(operation, {**args, "request_id": new_id()})], "cli")
            error = self.refusal(response)
            self.assertEqual((error.get("error"), error.get("reason")), ("payload_unavailable", "payload_io"))

    def test_p37r_history_reads_a_checkpoint_once(self):
        """D4 §9.6 (F-B23-01): no opened copy waits for a second read of the same file."""
        saved = fields()
        revision = self.checkpoint(saved, conn=self.connection("cli"))["result"]["revision_id"]
        (logical,), = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))
        with mock.patch.object(self.inst.store, "get", wraps=self.inst.store.get) as get:
            out = self.ok(self.connection("cli"), "get_history", logical_id=logical, detail="full")
        row, = json.loads(out["result"])["revisions"]
        self.assertIn(saved["objective"], row["text"])
        self.assertEqual([call.args[0] for call in get.call_args_list], [revision])

    def test_checkpoint_direct_R_and_no_exposure(self):
        v = fields()
        conn = self.connection("cli")
        self.assertEqual(self.checkpoint(v, conn=conn, input_mode="typed")["error"]["error"], "plan_invalid")
        env = self.checkpoint(v, conn=conn)
        rev = env["result"]["revision_id"]
        self.assertEqual(env["result"]["source_classes"], ["R"])
        self.assertEqual(self.sql("SELECT DISTINCT source_class FROM canonical.span WHERE revision_id = %s", (rev,)),
                         [("R",)])
        self.assertEqual(self.sql("SELECT edge_kind FROM canonical.ancestry_edge WHERE child_revision = %s", (rev,)), [])
        self.assertEqual(self.latest(v["task_ref"])["payload"]["confirmed_work"][0]["claimed_by"], self.ids["owner"])
        self.assertEqual(self.release_row(env["release_record_ref"])[:2], ("size_only", 0))

    def test_checkpoint_refused_first_request_keeps_its_identity(self):
        original = fields()
        good = {**original, "objective": "legal replacement"}
        for changed, first_error in (({"objective": "-----BEGIN PRIVATE KEY-----"}, "never_store_match"),
                                     ({"confirmed_work": 1.5}, "capture_rejected"),
                                     ({"task_ref": "a\x00b"}, "plan_invalid")):       # F-B52-04
            rid = new_id()
            bad = {**original, **changed}
            args = {"request_id": rid, "declarations": NONE}
            first = self.checkpoint(bad, **args)
            self.assertEqual(first["error"]["error"], first_error)
            n = self.sql("SELECT count(*) FROM canonical.idempotency WHERE operation = 'save_checkpoint'"
                         " AND outcome = 'void'")[0][0]
            self.assertEqual(self.checkpoint(bad, **args)["error"], first["error"])
            self.assertEqual(self.checkpoint(good, **args)["error"], {"error": "idempotency_conflict"})
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency WHERE operation = 'save_checkpoint'"
                                      " AND outcome = 'void'"), [(n,)])
            self.assertIsNone(self.latest(original["task_ref"]))

    def test_checkpoint_success_conflicts_with_differently_refused_retry(self):
        v = fields()
        args = {"request_id": new_id(), "declarations": NONE}
        rev = self.checkpoint(v, **args)["result"]["revision_id"]
        for changed in ({"objective": "-----BEGIN PRIVATE KEY-----"}, {"task_ref": "a\x00b"}, {"task_ref": "\ud800"}):
            retry = self.checkpoint({**v, **changed}, **args)       # D4 6.1: the record first (F-B52-04)
            self.assertEqual(retry["error"], {"error": "idempotency_conflict"})
        self.assertEqual(self.checkpoint(v, **args)["result"]["revision_id"], rev)
        self.assertEqual(self.latest(v["task_ref"])["revision_id"], rev)

    def test_checkpoint_expand_all_layers_attribution_and_opaque_watermark(self):
        readable = self.direct("readable evidence")
        hidden = self.direct("hidden evidence")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['opaque'] WHERE revision_id = %s", (hidden,))
        v = fields()
        v["confirmed_work"] = [
            {"text": "first", "evidence_refs": []},
            {"text": "second", "evidence_refs": [readable]},
            {"text": "third", "evidence_refs": [readable, hidden]},
            {"text": "fourth", "evidence_refs": [new_id()]},
            {"text": "fifth", "evidence_refs": ["not a revision"]}]
        rev = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        author = "session:" + self.mcp.session_id
        pos = self.sql("SELECT commit_position FROM canonical.event WHERE revision_id = %s", (rev,))[0][0]
        for detail in ("index", "excerpt", "full"):
            got = self.expand(revision=rev, detail=detail)
            env = self.envelope(got)
            self.assertEqual((env["status"], env["detail"]), ("complete", detail))
            result = json.loads(got["result"])["items"][0]
            doc = result["checkpoint"]
            self.assertEqual({k: doc[k] for k in checkpoint.FIELDS - {"confirmed_work"}},
                             {k: v[k] for k in checkpoint.FIELDS - {"confirmed_work"}})
            self.assertEqual(result["attribution"]["author"], author)
            self.assertIn(f"claimed by {author}", got["content"])
            self.assertEqual([w.get("claimed_by") for w in doc["confirmed_work"]],
                             [author, None, None, author, author])
            self.assertNotIn("watermark_position", got["result"] + got["content"])
            token = tokens.verify(self.inst.server_key, result["watermark"], kind="watermark",
                                  tenant=self.tenant, principal=self.ids["owner"])
            self.assertEqual((token.position, token.scopes), (pos, (self.ids["scope"],)))
            self.assertEqual([w["evidence_refs"] for w in doc["confirmed_work"]],
                             [[], [readable], [readable], [], ["not a revision"]])      # D4 §7.2 (F-CJ-01)
            self.assertEqual(sorted(self.release_row(env["release_record_ref"])[5]), sorted([rev, readable]))

    def test_checkpoint_expand_continues_the_projected_document(self):
        v = {**fields(), "objective": "résumé " * 1300}
        rev = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        args = {"revision": rev, "detail": "index"}
        pieces = []
        for _ in range(40):   # about 19 pages: well inside one reading allowance
            out = self.expand(**args, max_content=1900)
            env = self.envelope(out)
            self.assertIn(env["status"], ("cut", "complete"))
            self.assertLessEqual(env["sizes"]["content_ref"], 1900)
            body = out["content"].split("\n", 2)[2].rsplit("\n", 1)[0]
            self.assertNotIn("watermark_position", body)
            pieces.append(json.loads(body))        # a part of a checkpoint is one quoted text
            if env["status"] == "complete":
                break
            args = {"continuation": json.loads(out["result"])["continuation_token"]}
            self.assertTrue(args["continuation"])
        self.assertEqual(env["status"], "complete")
        self.assertGreater(len(pieces), 1)
        self.assertEqual(json.loads("".join(pieces))["objective"], v["objective"])

    def test_checkpoint_MCP_ack_accounted_no_echo_and_retry(self):
        v = fields()
        out = io.BytesIO()
        client = skeleton.FakeClient(self, self.connection("mcp"))
        server = mcp.Server(client, out, exit=self.fail)
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                       "params": {"protocolVersion": "2025-06-18", "clientInfo": {"name": "codex", "version": "test"}}})
        rid = new_id()
        answers = []
        for maximum in (0, 12):
            out.seek(0)
            out.truncate()
            server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
                "name": "upms_save_checkpoint", "arguments": {**v, "declarations": NONE,
                                                               "request_id": rid, "max_content": maximum}}})
            reply = json.loads(out.getvalue())["result"]
            self.assertFalse(reply["isError"])
            self.assertEqual(len(reply["content"]), 1)
            self.assertNotIn(v["objective"], out.getvalue().decode())
            self.assertNotIn(v["task_ref"], out.getvalue().decode())
            env = json.loads(reply["content"][0]["text"])
            answers.append(env["result"])
            self.assertTrue(os.path.isfile(self.inst.store._committed_path(env["result"]["revision_id"])))
            row = self.release_row(env["release_record_ref"])
            self.assertEqual(row[:3], ("size_only", 0, env["sizes"]["envelope_ref"]))
            self.assertNotIn(v["task_ref"], row[4])
            self.assertEqual(row[4], "default", "the authored task must not select a release accounting bucket")
        self.assertEqual(answers[0]["revision_id"], answers[1]["revision_id"])
        self.assertTrue(answers[1]["replayed"])

    def test_C1_checkpoint_rejection_precedes_staging(self):
        before = set(os.listdir(self.inst.store.staging))
        for objective, code in (("x" * (1 << 20), "capture_rejected"),
                                ("-----BEGIN PRIVATE KEY-----", "never_store_match")):
            v = {**fields(), "objective": objective}
            self.assertEqual(self.checkpoint(v, declarations=NONE)["error"]["error"], code)
            self.assertIsNone(self.latest(v["task_ref"]))
        self.assertEqual(set(os.listdir(self.inst.store.staging)), before)
        scope = self.ids["scope"]
        self.sql("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                 " SELECT scope_id, 2, tenant_id, commit_position, committed_at, eligible_processors,"
                 " narrative_language, 1, default_session_grant FROM canonical.scope_config"
                 " WHERE scope_id = %s AND revision_no = 1", (scope,))
        try:
            self.assertEqual(self.checkpoint(declarations=NONE)["error"], {"error": "quota_exceeded"})
            self.assertEqual(set(os.listdir(self.inst.store.staging)), before)
        finally:
            self.sql("DELETE FROM canonical.scope_config WHERE scope_id = %s AND revision_no = 2", (scope,))


class Turns(CaptureCase):
    adapter = True

    def test_T64_sum_note_checkpoint_rendering_and_turn_keep_release_union(self):
        relayed = self.direct("a readable original")
        external = self.turn("tool")["revision_id"]
        self.expand(revision=relayed, detail="full")
        self.expand(revision=external, detail="full")
        note = self.note(text="own words")["result"]
        checkpoint_ack = self.checkpoint(declarations=NONE)["result"]
        rendering = self.envelope(self.ok(
            self.mcp, "add_rendering", request_id=new_id(), of_revision=relayed, of_span=0,
            declarations=NONE, edits=[{"insert_at": 0, "text": "source: ", "basis": "speaker", "link_ref": relayed}]))
        turn = self.turn("agent", declarations=NONE)
        for result in (note, checkpoint_ack, rendering["result"], turn):
            self.assertEqual(result["source_classes"], ["M", "R", "X"])
            rev = result["revision_id"]
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.ancestry_edge WHERE child_revision = %s"
                                      " AND edge_kind = 'exposed_to_session_releases'", (rev,)), [(1,)])
            self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s",
                                      (rev,)), [([],)])

    def test_T150_captured_turn_frames_declarations_and_defects(self):
        cli_conn = self.connection("cli")
        before = self.ok(cli_conn, "status")["integration_defects"]["missing_declarations"]
        user = self.turn("user")
        tool = self.turn("tool")
        msg = new_id()
        missing = self.turn("agent", source_message_id=msg)
        self.assertEqual(self.turn("agent", source_message_id=msg)["revision_id"], missing["revision_id"])
        self.assertEqual(user["source_classes"], ["R"])
        self.assertEqual(tool["source_classes"], ["X"])
        self.assertEqual(missing["source_classes"], ["M"])
        self.assertEqual(self.ok(cli_conn, "status")["integration_defects"]["missing_declarations"], before + 1)
        for observed in (user, tool):
            self.assertEqual(self.sql("SELECT declarations_state FROM canonical.event WHERE revision_id = %s",
                                      (observed["revision_id"],)), [("not_required",)])
        prior = user["revision_id"]
        declared = self.turn(
            "agent", declarations=[{"kind": "referent", "mention": "my stated reference", "referent_ref": prior}],
            frame={"speaker": "test speaker", "addressees": ["test recipient"], "task_ref": "private task",
                   "time": "2026-11-23T09:00:00-06:00", "time_zone": "America/Chicago",
                   "preceding_turn_refs": [prior], "project_ref": "private project", "files_in_use": ["private file"]})
        rev = declared["revision_id"]
        event = self.sql("SELECT declarations_state, transmitter_identity FROM canonical.event WHERE revision_id = %s",
                         (rev,))
        self.assertEqual(event, [("present", self.ids["services"]["capture"])])
        self.assertEqual(self.sql("SELECT declarations_state FROM canonical.event WHERE revision_id = %s",
                                  (missing["revision_id"],)), [("missing",)])
        frame = self.sql("SELECT session_id, time_zone, preceding_turn_refs, frame_time IS NOT NULL, sealed"
                         " FROM canonical.context_frame WHERE revision_id = %s", (rev,))[0]
        self.assertEqual(frame[:4], (self.mcp.session_id, "America/Chicago", [prior], True))
        self.assertEqual(self.open_field(rev, "context_frame", frame[4]),
                         {"speaker": "test speaker", "addressees": ["test recipient"], "task_ref": "private task",
                          "project_ref": "private project", "files_in_use": ["private file"]})
        decl = self.sql("SELECT referent_ref, sealed FROM canonical.declaration WHERE revision_id = %s", (rev,))[0]
        self.assertEqual(decl[0], prior)
        self.assertEqual(self.open_field(rev, "declaration:0", decl[1])["mention"], "my stated reference")
        self.assertEqual(self.ok(cli_conn, "status")["integration_defects"]["missing_declarations"], before + 1)

    def test_T150_user_and_tool_declarations_are_malformed(self):
        before = self.sql("SELECT count(*) FROM canonical.event")
        conn = self.connection("capture")
        for role in ("user", "tool"):
            for declarations in (NONE, [], None):
                response = self.call(conn, "capture_turn", role=role, text="turn",
                                     request_id=new_id(), session_id=self.mcp.session_id, declarations=declarations)
                self.assertEqual({k: v for k, v in response.items() if k != "id"},
                                 {"error": "capture_rejected", "reason": "declaration_speaker"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), before)

    def test_capture_turn_refuses_missing_or_unreadable_referent_and_wrong_transmitter(self):
        private = self.direct("private object")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['opaque'] WHERE revision_id = %s", (private,))
        for ref in (private, new_id()):
            r = self.turn(declarations=[{"kind": "referent", "referent_ref": ref}])
            self.assertEqual(r, {"error": "declaration_referent_unreadable"})
        for c in (self.connection("cli"), self.mcp):
            wire = self.call(c, "capture_turn", role="agent", text="not accepted",
                             request_id=new_id(), session_id=self.mcp.session_id)
            refused = wire if "error" in wire else self.envelope(wire["result"])["error"]
            self.assertEqual(refused["error"], "forbidden")
        self.assertNotIn("capture_turn", mcp.TOOL_OPERATIONS.values())


class Recovery(CaptureCase):
    def test_profile_D141_capture_off_by_default(self):
        with self.assertRaises(UpmsError) as error:
            self.connection("capture")
        self.assertEqual(error.exception.to_dict(), {"error": "unauthenticated"})

    def test_C2_after_stage_no_ack_then_expiry_cleans_only_orphan(self):
        self.inst.store.clock = lambda: 1000
        existing = set(os.listdir(self.inst.store.staging))
        before = self.sql("SELECT count(*) FROM canonical.event")
        self.crash("capture.after_stage", request_id=new_id(), text="uncommitted stage")
        names = set(os.listdir(self.inst.store.staging)) - existing
        self.assertEqual(len(names), 1)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), before)
        type(self).restart(lambda: 1001)
        self.assertTrue(names <= set(os.listdir(self.inst.store.staging)))
        type(self).restart(lambda: 1000 + STAGING_EXPIRY_SECONDS)
        self.assertTrue(names.isdisjoint(os.listdir(self.inst.store.staging)))

    def test_C2_V29_after_commit_no_ack_until_startup_publish(self):
        v = fields()
        rid = new_id()
        self.inst.store.clock = lambda: 1000
        self.crash("capture.after_commit_before_rename", op="save_checkpoint", request_id=rid, **v)
        row = self.sql("SELECT revision_id, payload_ref FROM canonical.event WHERE channel = 'task_checkpoint'"
                       " ORDER BY commit_position DESC LIMIT 1")[0]
        unit, digest, run = capture.parse_payload_ref(row[1])
        self.assertFalse(os.path.exists(self.inst.store._committed_path(unit)))
        self.assertIsNotNone(self.inst.store.find_staged(run, unit, digest))
        self.inst.store.clock = lambda: 1000 + STAGING_EXPIRY_SECONDS + 1
        capture.expire_uncommitted(self.inst.committer, self.inst.store)
        self.assertIsNotNone(self.inst.store.find_staged(run, unit, digest))
        self.crash("capture.after_commit_before_rename", request_id=new_id(), text="recover this direct payload")
        direct = self.sql("SELECT revision_id FROM canonical.event WHERE channel = 'direct_entry'"
                          " ORDER BY commit_position DESC LIMIT 1")[0][0]
        self.assertFalse(os.path.exists(self.inst.store._committed_path(direct)))
        type(self).restart(lambda: 1000 + STAGING_EXPIRY_SECONDS + 1)
        self.assertTrue(os.path.isfile(self.inst.store._committed_path(unit)))
        self.assertEqual(self.latest(v["task_ref"])["revision_id"], row[0])
        self.assertNotIn(row[0], self.inst.payload_repairs)
        self.assertTrue(self.checkpoint(v, conn=self.connection("cli"), request_id=rid)["result"]["replayed"])
        self.assertIn("recover this direct payload", self.expand(self.session(), revision=direct, detail="full")["content"])

    def test_C2_lost_committed_payload_is_unavailable_and_listed_for_repair(self):
        revision = self.direct("must never create this text from metadata")
        self.assertTrue(self.inst.store.remove(revision))
        type(self).restart()
        self.mcp = self.session()
        conn = self.connection("cli")
        status = self.ok(conn, "status")
        self.assertIn({"revision_id": revision, "state": "payload_unavailable"}, status["payload_repairs"])
        response = self.expand(revision=revision)
        self.assertEqual(self.envelope(response)["error"]["error"], "payload_unavailable")
        self.assertIsNone(response["content"])

    def test_p42_the_status_reads_no_payload_and_a_later_look_takes_a_readable_text_off_the_list(self):
        """W-79: the scheduled check verifies bytes and status reads only its cached result."""
        revisions = [self.direct(f"Repair fixture {number}") for number in range(3)]
        expected = set(revisions)
        store = self.inst.store
        paths = [Path(store._committed_path(revision)) for revision in revisions]
        saved = [path.read_bytes() for path in paths]
        for path, data in zip(paths, saved):
            path.unlink()
            self.addCleanup(path.write_bytes, data)
        type(self).restart(lambda: 1000)
        self.mcp = self.session()
        store, conn = self.inst.store, self.connection("cli")
        self.assertIsNone(self.inst.replica)

        def check_status():
            client = skeleton.FakeClient(self, conn)
            stdout = io.StringIO()
            with (mock.patch.object(cli.config, "load", return_value=self.cfg),
                  mock.patch.object(cli, "_client", return_value=contextlib.nullcontext(client)),
                  mock.patch.object(cli, "disable_dumps"), contextlib.redirect_stdout(stdout)):
                self.assertEqual(cli.main(["--config", "test-config", "status"]), 0)
            rows = [{"revision_id": revision, "state": "payload_unavailable"} for revision in sorted(expected)]
            for status in (self.ok(conn, "status"), json.loads(stdout.getvalue())):
                self.assertEqual(status.get("payload_repairs_label"), "Last checked")
                self.assertEqual([row for row in status["payload_repairs"] if row["revision_id"] in revisions], rows)

        tick, get = [1000], store.get
        store.clock = lambda: tick[0]

        def five_minutes(fault=None):
            tick[0] += 300
            with (mock.patch.object(daemon.capture, "expire_uncommitted", side_effect=fault),
                  mock.patch.object(daemon.lifecycle, "expire_stages", side_effect=fault) as last):
                for loop in ((), (True,)):          # the clean-ups, and the check in a loop of its own
                    stop = mock.Mock(wait=mock.Mock(side_effect=(False, True)))
                    with mock.patch.object(self.d, "_stop", stop):
                        self.d._expire_staging(*loop)
                    self.assertEqual(stop.wait.call_args_list, [mock.call(300)] * 2)
                last.assert_called_once()           # it does not wait for the fault of the other clean-up

        for revision in revisions:
            answer = self.expand(revision=revision)
            self.assertEqual(self.envelope(answer)["error"]["error"], "payload_unavailable")
            self.assertIsNone(answer["content"])

        waiting, finish = threading.Event(), threading.Event()

        def read(unit, digest):
            self.assertTrue(threading.current_thread().name.startswith("repair-recheck"),
                            "status opened a listed payload")
            if unit == revisions[1] and tick[0] == 1900:
                waiting.set()
                self.assertTrue(finish.wait(15))
            return get(unit, digest)

        with (mock.patch.object(store, "get", read),
              ThreadPoolExecutor(max_workers=1, thread_name_prefix="repair-recheck") as pool):
            check_status()
            paths[0].write_bytes(saved[0])
            pool.submit(five_minutes, OSError(errno.EIO, "another folder")).result(10)
            expected.remove(revisions[0])       # the recheck does not wait for a clean-up that fails (F-RP52-01)
            check_status()
            paths[1].write_bytes(b"wrong bytes")
            pool.submit(five_minutes).result(10)
            check_status()
            paths[1].write_bytes(saved[1])
            worker = pool.submit(five_minutes, daemon.LogError("fixture"))
            try:
                self.assertTrue(waiting.wait(10))
                check_status()
            finally:
                finish.set()
            worker.result(15)
            expected.remove(revisions[1])
            check_status()

    def test_p54s_a_clean_up_that_hangs_does_not_hold_up_the_check_of_repaired_texts(self):
        """8.2, F-B48-10: the loops that the service starts, each with one turn after five minutes."""
        with mock.patch.object(daemon, "_start_thread") as started:
            self.d.start_workers()
        loops = [call.args for call in started.call_args_list if call.args[0] == self.d._expire_staging]
        for owner, name in ((daemon.capture, "expire_uncommitted"), (daemon.lifecycle, "expire_stages")):
            entered, release, checked, turn = threading.Event(), threading.Event(), threading.Event(), threading.local()

            def wait(seconds):
                self.assertEqual(seconds, 300)
                turn.taken, taken = True, getattr(turn, "taken", False)
                return taken

            def hang(*args):
                entered.set()
                self.assertTrue(release.wait(30))

            with (self.subTest(name), mock.patch.object(self.d, "_stop", mock.Mock(wait=wait)),
                  mock.patch.object(daemon.capture, "expire_uncommitted"),
                  mock.patch.object(daemon.lifecycle, "expire_stages"), mock.patch.object(owner, name, side_effect=hang),
                  mock.patch.object(self.inst, "recheck_repairs", side_effect=checked.set) as recheck):
                threads = [threading.Thread(target=loop, args=args) for loop, *args in loops]
                try:
                    for thread in threads:
                        thread.start()
                    self.assertTrue(entered.wait(10))
                    self.assertTrue(checked.wait(10), "the check waits for a clean-up that hangs")
                finally:
                    release.set()
                    for thread in threads:
                        thread.join(30)
                recheck.assert_called_once()        # one loop does it, so two checks never overlap

    def test_W79_owner_sees_only_abandoned_unfinished_deferred_reads(self):
        from upms import lexical

        limit = deferred_language.STALLED_READS
        revisions = [self.direct(f"Deferred read fixture {number}") for number in range(limit + 1)]
        refs = dict(self.sql("SELECT revision_id, payload_ref FROM canonical.event WHERE revision_id = ANY(%s)",
                             (revisions,)))
        started = {ref: threading.Event() for ref in revisions}
        finish = {ref: threading.Event() for ref in revisions}
        timeout = threading.Event()
        store = self.inst.store
        get = store.get
        owner = self.connection("cli")

        class ControlledRead(threading.Thread):
            def join(self, seconds=None):
                if seconds == deferred_language.READ_SECONDS:
                    if not timeout.wait(15):
                        raise AssertionError("controlled deadline was never released")
                else:
                    super().join(seconds)

        def held(unit, digest):
            started[unit].set()
            if not finish[unit].wait(30):
                raise AssertionError("fixture never released its read")
            return get(unit, digest)

        def visible(count):
            status = self.ok(owner, "status")
            reads = status["coverage"]["deferred_language"]
            self.assertEqual({key: value for key, value in reads.items() if key.startswith("stalled_reads")},
                             {"stalled_reads": count, "stalled_reads_limit": limit} if count else {})
            client = skeleton.FakeClient(self, owner)
            output = io.StringIO()
            with (mock.patch.object(cli.config, "load", return_value=self.cfg),
                  mock.patch.object(cli, "_client", return_value=contextlib.nullcontext(client)),
                  mock.patch.object(cli, "disable_dumps"), contextlib.redirect_stdout(output)):
                self.assertEqual(cli.main(["--config", "test-config", "status"]), 0)
            self.assertEqual(json.loads(output.getvalue())["coverage"]["deferred_language"], reads)

        def deferred(revision):
            with self.assertRaises(UpmsError) as error:
                deferred_language._sealed(store, refs[revision])
            self.assertEqual(error.exception.to_dict(), {"error": "payload_unavailable", "reason": "payload_io"})

        with (ThreadPoolExecutor(max_workers=1) as pool,
              ThreadPoolExecutor(max_workers=1, thread_name_prefix="ordinary-payload") as ordinary_pool,
              mock.patch.object(store, "get", held),
              mock.patch.object(deferred_language, "threading", SimpleNamespace(Thread=ControlledRead)),
              mock.patch.object(deferred_language, "_stalled", {}) as stalled):
            first = pool.submit(deferred, revisions[0])
            ordinary = ordinary_pool.submit(lexical.fetch, store, refs[revisions[-1]])
            try:
                self.assertTrue(started[revisions[0]].wait(10))
                self.assertTrue(started[revisions[-1]].wait(10))
                visible(0)
                timeout.set()
                first.result(10)
                for revision in revisions[1:limit]:
                    deferred(revision)
                    self.assertTrue(started[revision].wait(10))
                visible(limit)
                refused = self.envelope(self.call(self.mcp, "status")["result"])
                self.assertEqual(refused["error"], {"error": "forbidden", "reason": "transmitter"})
                finish[revisions[0]].set()
                stalled[refs[revisions[0]]].join(10)
                visible(limit - 1)
                for revision in revisions[1:limit]:
                    finish[revision].set()
                    stalled[refs[revision]].join(10)
                visible(0)
                self.assertFalse(ordinary.done())
            finally:
                timeout.set()
                for gate in finish.values():
                    gate.set()
                for thread in stalled.values():
                    thread.join(10)
            self.assertTrue(ordinary.result(10))

    def test_C2_loss_after_on_demand_publication_returns_object_unavailable(self):
        revision = self.direct("original committed payload")
        ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (revision,))[0]
        unit, digest, run = capture.parse_payload_ref(ref)
        store = self.inst.store
        store.stage(run, unit, store.get(unit, digest))
        self.assertTrue(store.remove(unit))
        publish = reads._publish_ref

        def lose_after_publication(committer, object_store, payload_ref):
            publish(committer, object_store, payload_ref)
            self.assertTrue(object_store.exists(unit))
            self.assertTrue(object_store.remove(unit))

        # The staged copy can be published, then lost before the reader retries.
        with mock.patch.object(reads, "_publish_ref", side_effect=lose_after_publication) as recover:
            response = self.expand(revision=revision, detail="full")
        recover.assert_called_once_with(self.inst.committer, store, ref)
        self.assertEqual(self.envelope(response)["error"], {"error": "payload_unavailable", "reason": "object"})
        self.assertIsNone(response["content"])
        self.assertIsNone(response["result"])

    def test_C2_startup_preserves_good_expired_stage_beside_conflicting_object(self):
        revision = self.direct("the only valid ciphertext must survive")
        ref = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (revision,))[0][0]
        unit, digest, run = capture.parse_payload_ref(ref)
        self.inst.store.clock = lambda: 1000
        staged = self.inst.store.stage(run, unit, self.inst.store.get(unit, digest))
        target = Path(self.inst.store._committed_path(unit))
        target.write_bytes(b"conflicting object")
        type(self).restart(lambda: staged.expiry + 1)
        self.assertEqual(self.inst.store.find_staged(run, unit, digest), staged)
        self.assertEqual(target.read_bytes(), b"conflicting object")
        status = self.ok(self.connection("cli"), "status")
        self.assertIn({"revision_id": revision, "state": "payload_unavailable"}, status["payload_repairs"])


class Grants(CaptureCase):
    def test_GRANT1_V21_default_own_only_and_explain_names_grant(self):
        direct = self.direct("readable direct entry")
        own = self.note(text="own record")["result"]["revision_id"]
        other = self.note(conn=self.session(), text="another session record")["result"]["revision_id"]
        for ref, expected in ((own, "rw"), (other, "r"), (direct, "r")):
            info = self.explain(ref)
            self.assertEqual(info["rights"], expected)
            self.assertEqual(info["reason"], "default_session_grant")
        denied = self.explain(direct, detail="index")
        self.assertEqual(denied["right_reasons"]["w"], "default_session_grant")
        owner_view = self.envelope(self.ok(self.connection("cli"), "explain_access", target=direct,
                                            session_id=self.mcp.session_id, detail="full"))["result"]
        self.assertEqual(owner_view["session_grant"]["grant"], bootstrap.DEFAULT_SESSION_GRANT)

    def test_explain_access_size_only_and_recipient_distinct_from_inspected_session(self):
        target = self.direct("target whose payload stays private to this operation")
        for recipient in (self.mcp, self.connection("cli")):
            kwargs = {} if recipient is self.mcp else {"session_id": self.mcp.session_id}
            frame = self.ok(recipient, "explain_access", target=target, detail="full", **kwargs)
            env = self.envelope(frame)
            row = self.release_row(env["release_record_ref"])
            self.assertEqual((row[0], row[1], row[2], row[5], row[6]),
                             ("size_only", 0, self.sizer.count(frame["envelope"]), [], recipient.session_id))
            self.assertEqual(env["result"]["session_grant"]["grant"], bootstrap.DEFAULT_SESSION_GRANT)
            self.assertIsNone(frame["right_id"])
            self.assertIsNone(frame["content"])

    def test_direct_explain_release_failure_emits_no_evaluation(self):
        client = skeleton.FakeClient(self, self.connection("cli"))
        stdout, stderr = io.StringIO(), io.StringIO()
        before = self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'explain_access'")
        with (mock.patch.object(cli.config, "load", return_value=self.cfg),
              mock.patch.object(cli, "_client", return_value=contextlib.nullcontext(client)),
              mock.patch.object(cli, "disable_dumps"), contextlib.redirect_stdout(stdout),
              contextlib.redirect_stderr(stderr),
              mock.patch.object(release, "_release_row", side_effect=psycopg.OperationalError("synthetic failure"))):
            code = cli.main(["--config", "test-config", "explain-access", "--session", self.mcp.session_id])
        self.assertEqual(code, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual([line for line in stderr.getvalue().splitlines() if not line.startswith("upmsd: ")],
                         ["upms: release_unavailable"])     # this process is the server too
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'explain_access'"), before)

    def test_GRANT1_append_replay_and_session_isolation(self):
        direct = self.direct("explain this record")
        other = self.session()
        rid, sid = new_id(), self.mcp.session_id
        state = {"grant": {**bootstrap.DEFAULT_SESSION_GRANT, "write_others": True}, "expected_revision": 0,
                 "request_id": rid, "session_id": sid}
        conn = self.connection("cli")
        first = self.ok(conn, "set_session_grant", **state)
        self.assertEqual(first["outcome"], "committed")
        self.assertEqual(self.explain(direct)["rights"], "rw")
        self.assertEqual(self.explain(direct, conn=other)["rights"], "r")
        self.assertEqual(self.explain(direct)["reason"], "session_grant")
        self.assertTrue(self.ok(conn, "set_session_grant", **state)["replayed"])
        second = self.revise(current=1)
        self.assertEqual(second["result"]["result"]["revision_no"], 2)
        self.assertEqual(self.explain(direct)["rights"], "r")
        self.assertEqual(self.sql("SELECT revision_no FROM canonical.session_grant WHERE session_id = %s"
                                  " ORDER BY revision_no", (sid,)), [(1,), (2,)])
        entries = self.inst.logged.log.entries()
        grants = [e for e in entries if e.body["kind"] == "session_grant" and
                  e.body["replayable_state"]["session_id"] == sid]
        self.assertEqual([e.body["replayable_state"]["revision_no"] for e in grants], [1, 2])
        decisions = self.inst.logged.log.resolved()
        self.assertTrue(all(decisions[e.position].body["kind"] == "commit" for e in grants))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege) as error:
            self.sql("UPDATE canonical.session_grant SET grant_rights = grant_rights WHERE session_id = %s",
                     (sid,), dsn=self.core_dsn)
        self.assertEqual(error.exception.sqlstate, "42501")

    def test_GRANT1_narrowed_read_fences_held_response(self):
        direct = self.direct("revoked data")
        out = self.ok(self.mcp, "expand", revision=direct)
        self.assertTrue(out["right_id"])
        self.assertEqual(self.revise(read=False)["result"]["outcome"], "committed")
        self.assertEqual(self.call(self.mcp, "begin_send", right_id=out["right_id"])["error"], "release_revoked")
        self.assertEqual(self.envelope(self.expand(revision=direct))["error"]["error"], "not_found_or_unauthorized")

    def test_GRANT1_replay_recreates_a_decided_grant(self):
        ref = self.direct("a record covered by the revised grant")
        self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")
        sid = self.mcp.session_id
        entry = next(e.body for e in self.inst.logged.log.entries() if e.body["kind"] == "session_grant" and
                     e.body["replayable_state"]["session_id"] == sid)
        self.sql("DELETE FROM canonical.session_grant WHERE session_id = %s", (sid,))
        self.inst.close()
        committer, _, log, ops = restore.instance(self.core_dsn, self.cfg.data_dir, self.tenant, cfg=self.cfg)
        try:
            self.assertEqual(restore.Places(self.cfg.data_dir).log, self.cfg.local_log)
            self.assertEqual(log.local.path, self.cfg.local_log)
            self.assertIn(entry, [e.body for e in log.entries()])
            for _ in range(2):
                restore.replay(ops, new_id(), log.head)
            self.assertEqual(self.sql("SELECT revision_no FROM canonical.session_grant WHERE session_id = %s",
                                      (sid,)), [(1,)])
        finally:
            committer.close()
            type(self).restart()
        resumed = self.connection("cli")
        frame = self.ok(resumed, "explain_access", target=ref, session_id=sid)
        self.assertEqual(self.envelope(frame)["result"]["rights"], "rw")

    def test_GRANT1_scope_add_requires_write_own(self):
        target = self.direct("existing other record")
        self.assertEqual(self.revise(write_own=False, write_others=True)["result"]["outcome"], "committed")
        self.assertEqual(self.explain(target)["rights"], "rw")
        self.assertEqual(self.explain()["rights"], "r")
        self.assertEqual(self.checkpoint(declarations=NONE)["error"], {"error": "forbidden"})

    def test_GRANT1_post_review_grant_renews_session_access(self):
        direct = self.direct("text withheld during restore review")
        scope = self.ids["scope"]
        rid = skeleton.Containment.contain(self, scope)
        # This session opened while contained, after any pre-restore sessions were ended.
        self.mcp = self.session()
        self.assertEqual(self.revise()["result"]["outcome"], "committed")
        self.assertEqual(self.envelope(self.expand(revision=direct))["error"]["error"], "scope_contained")
        skeleton.Containment.review(self, scope, rid)
        self.assertEqual(self.envelope(self.expand(revision=direct))["error"]["error"], "scope_contained")
        self.assertEqual(self.revise(current=1)["result"]["outcome"], "committed")
        reply = self.expand(revision=direct)
        self.assertIsNone(self.envelope(reply)["error"])
        self.assertIn("text withheld during restore review", reply["content"])

    def test_GRANT1_W5_manage_and_MCP_change_refused(self):
        for expected in (0, 500):
            self.assertEqual(self.revise(current=expected, manage=True)["result"]["result"],
                             {"error": "forbidden", "reason": "session_manage"})
        with mock.patch.object(self.inst.logged, "run", wraps=self.inst.logged.run) as run:
            refused = self.envelope(self.revise(conn=self.mcp)["result"])
            self.assertEqual(refused["error"], {"error": "forbidden", "reason": "transmitter"})
            run.assert_not_called()
        self.assertNotIn("set_session_grant", mcp.TOOL_OPERATIONS.values())
        self.assertEqual(self.explain()["reason"], "default_session_grant")
        self.assertEqual(self.sql("SELECT revision_no FROM canonical.session_grant WHERE session_id = %s",
                                  (self.mcp.session_id,)), [])

    def test_GRANT1_handler_rejects_mcp_despite_daemon_route(self):
        allowed, fn = daemon.OPERATIONS["set_session_grant"]
        with mock.patch.dict(daemon.OPERATIONS, {"set_session_grant": ((*allowed, "mcp"), fn)}):
            refusal = self.revise(conn=self.mcp)
        self.assertEqual(self.envelope(refusal["result"])["error"], {"error": "forbidden", "reason": "transmitter"})

    def test_GRANT1_V18_authorization_precedes_stale_grant_revision(self):
        scope = self.ids["scope"]
        self.sql("INSERT INTO canonical.permission_revision"
                 " (scope_id, tenant_id, revision_no, commit_position, committed_at, entries)"
                 " VALUES (%s, %s, 2, 1, now(), '[{\"who\":\"owner\",\"rights\":\"rwc-\"}]')", (scope, self.tenant))
        try:
            self.assertEqual(self.revise(current=500)["result"]["result"], {"error": "forbidden"})
        finally:
            self.sql("DELETE FROM canonical.permission_revision WHERE scope_id = %s AND revision_no = 2", (scope,))
        self.assertEqual(self.revise(current=500)["result"]["result"],
                         {"error": "revision_conflict", "current_revision": "0"})

    def test_CLI_set_and_explain_grant_and_save_checkpoint(self):
        conn = self.connection("cli")
        client = skeleton.FakeClient(self, conn)
        stdout = io.StringIO()
        v = fields()
        common = ["--config", "test-config"]
        with (mock.patch.object(cli.config, "load", return_value=self.cfg),
              mock.patch.object(cli, "_client", return_value=contextlib.nullcontext(client)),
              mock.patch.object(cli, "disable_dumps"), contextlib.redirect_stdout(stdout),
              mock.patch("sys.stdin", io.StringIO(json.dumps(v)))):
            self.assertEqual(cli.main(common + ["set-session-grant", self.mcp.session_id,
                                               "--expected-revision", "0", "--allow", "read", "write_others"]), 0)
            self.assertEqual(cli.main(common + ["explain-access", "--session", self.mcp.session_id]), 0)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                cli.main(common + ["save-checkpoint", "--typed"])
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(cli.main(common + ["save-checkpoint"]), 0)
        number, explained, revision = stdout.getvalue().splitlines()
        self.assertEqual(number, "1")
        self.assertEqual(json.loads(explained)["session_grant"]["source"], "session_grant")
        self.assertEqual(self.latest(v["task_ref"])["revision_id"], revision)
        self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s",
                                  (revision,)), [(["R"],)])


class Offline(unittest.TestCase):
    def test_local_log_fsyncs_parent_before_open_and_preserves_legacy_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = config.local_log_path(tmp)
            legacy = recovery_log.FileLogCopy(os.path.join(tmp, "recovery.log"))
            log = recovery_log.RecoveryLog(b"k" * 32, legacy, None)
            log.append({"kind": "commit", "decides": 1, "time": "synthetic"})
            raw = legacy.raw()
            with mock.patch.object(recovery_log, "_fsync_path", wraps=recovery_log._fsync_path) as sync:
                local = recovery_log.FileLogCopy.open_local(path)
            self.assertEqual(sync.call_args_list[0].args, (tmp,))
            self.assertEqual(local.raw(), raw)
            self.assertEqual(local.path, restore.Places(tmp).log)

    def test_adapter_principal_is_optional_and_validated(self):
        args = dict(tenant="pilot", data_dir="/data", socket="/run/upms.sock", pg_socket_dir="/run/pg",
                    pg_bin="/bin", owner_dir="/owner", service_dir="/services")
        disabled = config.parse(config.render(**args))
        self.assertIsNone(disabled.capture_adapter_principal)
        bound = new_id()
        enabled = config.parse(config.render(**args, capture_adapter_principal=bound))
        self.assertEqual(enabled.capture_adapter_principal, bound)
        self.assertEqual(enabled.settings()["sessions"]["capture_adapter_principal"], bound)
        with self.assertRaises(config.ConfigError):
            config.render(**args, capture_adapter_principal="capture")

    def test_session_manage_never_reaches_effective_grant(self):
        self.assertEqual(authz._grant_letters({"read": True, "manage": True}), {"r"})

    def test_C1_invalid_UTF8_and_ZIP_are_rejected_as_capture_errors(self):
        for text, reason in ((b"\xff", "invalid_utf8"), (b"PK\x03\x04", "file_type")):
            with self.assertRaises(UpmsError) as error:
                capture._limits(text)
            self.assertEqual(error.exception.to_dict(), {"error": "capture_rejected", "reason": reason})

    def test_W14_run_owned_names_and_independent_expiry(self):
        with tempfile.TemporaryDirectory() as tmp:
            now = [1000]
            store = ObjectStore(str(Path(tmp) / "objects"), clock=lambda: now[0])
            self.addCleanup(store.close)
            unit, first, second = new_id(), new_id(), new_id()
            a = store.stage(first, unit, b"first")
            now[0] += 1
            b = store.stage(second, unit, b"second")
            self.assertNotEqual(a.name, b.name)
            self.assertEqual(a.name.split(".")[:2], [first, unit])
            self.assertEqual(b.name.split(".")[:2], [second, unit])
            self.assertIsNone(store.find_staged(second, unit, a.digest))
            now[0] = a.expiry
            self.assertEqual(store.expire_staged(), [a.name])
            self.assertEqual(store.find_staged(second, unit, b.digest), b)

    def test_checkpoint_authored_prefix_and_numeric_suffix(self):
        v = fields()
        encoded = checkpoint.prefix(v) + checkpoint.suffix(123)
        self.assertEqual(json.loads(encoded)["watermark_position"], 123)
        self.assertEqual(json.loads(encoded)["confirmed_work"][0]["evidence_refs"], [])
        with self.assertRaises(UpmsError):
            checkpoint.prefix({**v, "watermark_position": 7})

    def test_frame_rejects_invalid_time_and_reference(self):
        for value in ({"time": "2026-11-23"}, {"preceding_turn_refs": ["outside-shape"]}, {"files_in_use": 7}):
            with self.assertRaises(UpmsError):
                capture.parse_frame(value)
        self.assertEqual(capture.parse_frame({"time": "unknown"}), {"time": "unknown"})


@unittest.skipUnless(skeleton.UNIX, "needs Unix-domain sockets")
class UnixSessionCapture(CaptureCase):
    adapter = True

    def test_session_capture_and_checkpoint_use_the_authenticated_socket(self):
        self.d.bind()
        worker = threading.Thread(target=self.d.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(worker.join, 2)
        self.addCleanup(self.d.shutdown)
        with (Client(self.cfg.socket, self.secret["owner"], self.secret["cli"]) as direct,
              Client(self.cfg.socket, self.secret["owner"], self.secret["mcp"]) as mcp_conn,
              Client(self.cfg.socket, self.secret["owner"], self.secret["capture"]) as adapter):
            opened = mcp_conn.call("session_open", request_id=new_id(), integration={"name": "codex", "build": "test"})
            sid = opened["result"]["session_id"]
            state = direct.call("set_session_grant", session_id=sid, request_id=new_id(), expected_revision=0,
                                grant=bootstrap.DEFAULT_SESSION_GRANT)
            self.assertEqual(state["outcome"], "committed")
            turn = adapter.call("capture_turn", session_id=sid, request_id=new_id(), role="user",
                                text="socket turn")
            self.assertEqual(turn["result"]["source_classes"], ["R"])
            result = mcp_conn.call("save_checkpoint", request_id=new_id(), declarations=NONE, **fields())
            self.assertIsNotNone(json.loads(result["envelope"])["result"]["revision_id"])
