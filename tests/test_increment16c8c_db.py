"""Increment 16c-8c: accounting (T17, CM-1, V-60, X21, X24) and workload (X25, T155, T168, X6, T97, T159)
rows, through the real owners. Time is injected; no test sleeps."""
from __future__ import annotations

import io
import json
import tempfile
import time
import unittest
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from threading import Barrier, Event, Lock
from types import SimpleNamespace
from unittest.mock import Mock, patch

import psycopg

from upms import archive, authz, capture, delivery, overview, release, search, tokens
from upms.errors import UpmsError
from upms.ids import new_id

from . import base, sizing, test_increment11e_db, test_increment16c6a_db, test_skeleton
from .dbclock import InjectedClock
from .test_increment11a_db import word
from .test_overview import SCAN_CLOCK
from .test_session_capture import NONE, fields
from tools.study import __main__ as study

# Independent statements of the bounds, written from the texts rather than from the code.
# D2 §7.3 per-response limits as D4 §10.6/§10.10 bind them (decision basis 8,000).
SEARCH_CLASS = {"orientation": 1500, "recall": 4000, "explanation": 8000, "decision_basis": 8000}
# D4 §10.10 structure limits (initial defaults), one scope.
STRUCTURE = {"orientation": 2500, "recall": 6000, "explanation": 12000, "decision_basis": 12000}
# D4 §10.7 (discover: orientation), §11.1 (L0 1,500; L1 3,000), §10.10 (key offer and preview: recall).
# Amendment 6 point 1 (D-216): expand, get_evidence, get_history and deletion_status count as recall.
RECALL = 4000
ENVELOPE = 256
ALLOWANCE = 50_000              # D4 §10.6 initial task allowance
# D4 §10.8's layer table: (layers served, default).
LAYERS = {"search": (("index",), "index"), "discover": (("index",), "index"),
          "expand": (("excerpt", "full"), "excerpt"), "get_evidence": (("full",), "full"),
          "get_context": (("index", "excerpt"), "excerpt"), "get_overview": (("index", "excerpt"), "excerpt"),
          "get_history": (("index", "excerpt", "full"), "index"),
          "explain_access": (("index", "full"), "index")}
ORDER = ("index", "excerpt", "full")


def served_layer(operation, requested):
    """D4 §10.8: the requested layer where served, else the largest smaller one, else the smallest."""
    layers, default = LAYERS[operation]
    if requested is None:
        return default
    if requested in layers:
        return requested
    smaller = [layer for layer in layers if ORDER.index(layer) < ORDER.index(requested)]
    return max(smaller, key=ORDER.index) if smaller else min(layers, key=ORDER.index)


class Tap:
    """An MCP transport tap with an independent oracle: it re-tokenizes every released text with the
    pinned tokenizer and keeps its own account of the task's allowance."""

    def __init__(self, case, server, out, conn, task, stamp):
        self.case, self.server, self.out, self.conn = case, server, out, conn
        self.task, self.stamp = task, stamp
        self.cap = ALLOWANCE
        self.spent = 0            # content and structure released to the task, by the oracle's count
        self.envelopes = 0
        self.caller = authz.Caller(case.ids["owner"], conn.session_id)
        self.key = case.inst.delivery.allowance(self.caller, task).task_key
        self.lock = Lock()

    def remaining(self):
        return max(0, self.cap - self.spent)

    def leave(self, amount):
        """Set the task's grant so that ``amount`` remains, by the oracle's own count. A session write
        here would add an exposed descendant and change every recorded preview, so none is made."""
        self.cap = self.spent + amount
        self.case.sql("UPDATE canonical.task_allowance SET content_ref_tokens = %s"
                      " WHERE tenant_id = %s AND session_id = %s AND task_key = %s",
                      (self.cap, self.case.tenant, self.conn.session_id, self.key))

    def call(self, operation, args, *, known, consequence=None, server=None, concurrent=False):
        case = self.case
        before = self.remaining()
        server, out = server or (self.server, self.out)
        reply = case.rpc(server, out, "tools/call",
                         {"name": "upms_" + operation, "arguments": {"task_ref": self.task, **args}})
        wire, *parts = [block["text"] for block in reply["result"]["content"]]
        env = json.loads(wire)
        # D4 §13.2, C-13.2-11: the write is its content, its structure and its envelope, and no more.
        case.assertIn(len(parts), (0, 2), operation)
        case.assertIn("sizes", env, wire)
        case.assertNotIn(self.stamp, wire)
        e_ref = case.sizer.count(wire)
        case.assertTrue(1 <= e_ref <= ENVELOPE, e_ref)
        case.assertEqual(env["sizes"]["envelope_ref"], e_ref)
        memory = structure = 0
        data = None
        if parts:
            payload, rendering = parts
            data = json.loads(payload)
            whole = case.sizer.count(payload) + case.sizer.count(rendering)
            memory = whole
            if operation == "search":
                excerpts = [text for item in data["items"]
                            for text in (item["excerpt"], item.get("original_excerpt")) if text is not None]
                memory = sum(case.sizer.count(text) + case.sizer.count(json.dumps(text, ensure_ascii=False))
                             for text in excerpts)
                structure = whole - memory
        # Counted before anything is judged, so that one wrong answer does not spoil the next account.
        with self.lock:
            self.spent += memory + structure
            self.envelopes += e_ref
            case.assertLessEqual(self.spent, self.cap)
        maximum = args.get("max_content")
        if concurrent:
            # Under concurrency the remaining allowance a call saw depends on the order of commits;
            # it is never more than what was left when the calls started.
            case.assertLessEqual(env["bounds"]["task_remaining"], before)
            before = env["bounds"]["task_remaining"]
        bounds = {"class_limit": known, "requested_limit": maximum, "task_remaining": before}
        if operation == "search" and env["error"] is None:
            bounds["structure_limit"] = STRUCTURE[consequence]
            case.assertEqual(env["sizes"]["structure_ref"], structure)
            case.assertLessEqual(structure, STRUCTURE[consequence])
        if env["error"] is None:
            case.assertEqual(env["bounds"], bounds, operation)
        case.assertEqual(env["sizes"]["content_ref"], memory, operation)
        case.assertLessEqual(memory, known)
        if maximum is not None:
            case.assertLessEqual(memory, maximum)
        case.assertLessEqual(memory + structure, before)
        allowance = min(x for x in (known, maximum, before) if x is not None)
        if allowance <= 0 and known > 0:
            # CM-1: at a zero allowance the response is the envelope alone.
            case.assertEqual((env["status"], parts, env["content_parts"]), ("budget_limited", [], []), operation)
            case.assertIn("counts", env)
            case.assertIn("next_calls", env)
        # D4 §10.8 with Amendment 6 point 2 (D-216).
        layer = served_layer(operation, args.get("detail")) if operation in LAYERS else None
        if operation == "explain_access" and env["result"] is not None:
            # Its layer travels inside the envelope. CM-6 names that layer for it, and the amendment gives
            # null to every envelope alone. Which holds without allowance is open; no case decides it here.
            case.assertIn(env["detail"], (layer,) if min(before, 1 if maximum is None else maximum) else (layer, None))
        else:
            case.assertEqual(env["detail"], layer if parts else None, (operation, args))
        if operation in delivery.READ_OPERATIONS:
            case.assertEqual(env["scope_note"], "results cover only records you may read")
        stored = case.sql("SELECT coalesce(c_ref, 0) + g_ref, e_ref, task_key FROM canonical.release"
                          " WHERE release_id = %s", (env["release_record_ref"],))
        case.assertEqual(stored, [(memory + structure, e_ref, self.key)], operation)
        return env, data

    def accounted(self):
        """CM-1: the release accounting equals the sum of every content part and envelope."""
        return self.case.sql("SELECT coalesce(sum(coalesce(c_ref, 0) + g_ref), 0), coalesce(sum(e_ref), 0)"
                             " FROM canonical.release WHERE session_id = %s AND task_key = %s",
                             (self.conn.session_id, self.key))[0]


class AccountingCases(test_increment11e_db.RetrievalFixture):
    def tap(self, task=None):
        server, out, conn = self.mcp_server()
        return Tap(self, server, out, conn, task or "accounting-" + word(), word())

    def test_T17_CM1_every_result_producer_under_each_bound_and_allowance(self):
        tap = self.tap()
        stamp = tap.stamp
        conn = tap.conn
        revision = self.own(f"{stamp} synthetic accounting body. " * 30, conn)
        for index in range(4):
            self.own(f"{stamp} synthetic sibling {index}.", conn)
        status_target = self.own("Synthetic deletion status target.", conn)
        self.build()
        deletion = self.drop([status_target], conn)["deletion_id"]
        tag = "accounting-fixture"
        tagged = iter(self.own(f"Synthetic tagged preview input {index}.", conn) for index in range(64))
        prior = {}

        def preview_args():
            prior["request"] = new_id()
            return {"targets": [revision], "request_id": prior["request"]}

        def fresh_preview():
            first = next(tagged)
            self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[%s] WHERE revision_id = %s", (tag, first))
            env, body = tap.call("delete_preview", {"targets": {"plan": {"tag": tag}}, "request_id": new_id()},
                                 known=RECALL)
            if body is None or "confirmation_token" not in body:
                return None
            self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[%s] WHERE revision_id = %s",
                     (tag, next(tagged)))
            return {"confirmation_token": body["confirmation_token"], "request_id": new_id()}

        producers = [("search", lambda cls=cls: {"query_text": stamp, "consequence_class": cls, "page_size": 2},
                      SEARCH_CLASS[cls], cls) for cls in SEARCH_CLASS]
        producers += [
            ("discover", lambda: {}, 1500, None),
            ("get_context", lambda: {}, 1500, None),
            ("get_overview", lambda: {}, 1500, None),
            ("get_overview", lambda: {"level": "L1"}, 3000, None),
            ("expand", lambda: {"revision": revision}, RECALL, None),
            ("get_evidence", lambda: {"item": revision}, RECALL, None),
            ("get_history", lambda: {"logical_id": self.logical(revision)}, RECALL, None),
            ("explain_access", lambda: {"target": revision}, 0, None),
            ("record_coordination", lambda: {"kind": "commitment", "key": "offer " + word(), "value": stamp,
                                             "declarations": NONE, "request_id": new_id()}, RECALL, None),
            ("delete_preview", preview_args, RECALL, None),
            ("delete_preview", lambda: {"targets": [revision], "request_id": prior["request"]}, RECALL, None),
            ("delete_confirm", fresh_preview, RECALL, None),
            ("deletion_status", lambda: {"deletion_id": deletion}, RECALL, None),
        ]
        short = self.own(f"{stamp} short.", conn)
        producers.append(("expand", lambda: {"revision": short}, RECALL, None))
        details = (None, "index", "excerpt", "full")
        released = {}
        pages = {}
        with patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}), \
                patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            # D4 §10.8: every read at every requested layer serves the mapped layer.
            for operation, make, known, cls in producers:
                if operation in LAYERS and operation != "explain_access":
                    for requested in details:
                        with self.subTest(layer=requested, operation=operation):
                            tap.leave(ALLOWANCE)
                            args = make()
                            if requested is not None:
                                args["detail"] = requested
                            served_cls, served_limit = cls, known
                            env, data = tap.call(operation, args, known=known, consequence=cls)
                            if operation == "search" and cls == "orientation" and data is None:
                                self.assertEqual(env["status"], "budget_limited")
                                recovery, = env["next_calls"]
                                follow_args = {k: v for k, v in recovery["args"].items() if k != "task_ref"}
                                larger = follow_args["consequence_class"]
                                served_cls, served_limit = larger, SEARCH_CLASS[larger]
                                env, data = tap.call("search", follow_args, known=served_limit, consequence=served_cls)
                            self.assertEqual(env["content_parts"], ["memory_result", "rendering"])
                            if data and data.get("continuation_token") and operation in ("search", "get_context"):
                                pages[operation] = data["continuation_token"], served_cls, served_limit
            for state, left in (("ample", ALLOWANCE), ("nearly", 1200), ("spent", 0)):
                for number, (operation, make, known, cls) in enumerate(producers):
                    for turn, maximum in enumerate((None, 200, 1)):
                        with self.subTest(state=state, operation=operation, number=number, maximum=maximum):
                            tap.leave(left)
                            args = make()
                            if args is None:
                                continue
                            if operation in LAYERS:
                                args["detail"] = details[(number + turn) % 4]
                            if maximum is not None:
                                args["max_content"] = maximum
                            before = self.sql("SELECT count(*) FROM canonical.deletion")
                            env, data = tap.call(operation, args, known=known, consequence=cls)
                            if data is not None:
                                released[state] = released.get(state, 0) + 1
                            if operation == "delete_confirm":
                                # A changed target set never confirms, also when its fresh preview does not fit.
                                self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion"), before)
                                self.assertNotEqual(env["status"], "refused")
            # CM-1: a continuation, a refetch and a retry at a zero allowance are the envelope alone,
            # taken with nothing changed in between, so that no earlier refusal decides them.
            tap.leave(ALLOWANCE)
            self.assertEqual(set(pages), {"search", "get_context"})
            follow = []
            for operation, (_, cls, known) in pages.items():
                args = {"query_text": stamp, "consequence_class": cls, "page_size": 1} if cls else {}
                _, data = tap.call(operation, args, known=known, consequence=cls)
                follow.append((operation, {"continuation_token": data["continuation_token"]}, known, cls))
            retry = new_id()
            tap.call("delete_preview", {"targets": [short], "request_id": retry}, known=RECALL)
            follow += [("expand", {"revision": short}, RECALL, None),
                       ("delete_preview", {"targets": [short], "request_id": retry}, RECALL, None)]
            tap.leave(0)
            for operation, args, known, cls in follow:
                with self.subTest(zero=operation):
                    env, _ = tap.call(operation, args, known=known, consequence=cls)
                    self.assertIsNone(env["error"])
            # An acknowledgement is an operation outside the layer table.
            for left in (ALLOWANCE, 0):
                tap.leave(left)
                tap.call("save_note", {"text": f"{stamp} synthetic last note.", "marks": [], "declarations": NONE,
                                       "request_id": new_id()}, known=0)
        # A nearly spent allowance released some results and refused others.
        self.assertGreater(released.get("nearly", 0), 0)
        self.assertLess(released.get("nearly", 0), released["ample"])
        self.assertNotIn("spent", released)
        self.assertEqual(tap.accounted(), (tap.spent, tap.envelopes))

    def test_T17_CM1_the_four_added_lookups_are_cut_at_the_recall_limit(self):
        """Amendment 6 point 1 (D-216): with an ample allowance and more to show than 4,000 tokens, it is
        the class that ends the page, and a continuation goes on."""
        tap = self.tap()
        many = self.own(("one part of a longer record " * 12 + "这是较长记录的一个部分。" * 12) * 20, tap.conn)
        changing = first = self.own("one version of a changing record " * 60, tap.conn)
        for number in range(8):
            changing = self.applied("correct", changing, conn=tap.conn,
                                    replacement=f"version {number} of a changing record " * 60)["revision_id"]
        read_often = self.own("A record that is read often.", tap.conn)
        for number in range(120):                           # each read is a line of the deletion's status
            self.expand(conn=tap.conn, revision=read_often, task_ref=f"reading {number // 20}")
        deletion = self.drop([read_often], tap.conn)["deletion_id"]
        for operation, args in (("expand", {"revision": many, "detail": "full"}), ("get_evidence", {"item": many}),
                                ("get_history", {"logical_id": self.logical(first), "detail": "full"}),
                                ("deletion_status", {"deletion_id": deletion})):
            with self.subTest(operation=operation):
                tap.leave(ALLOWANCE)
                env, data = tap.call(operation, args, known=RECALL)
                self.assertEqual(env["status"], "cut")
                self.assertGreater(env["sizes"]["content_ref"], RECALL // 2)
                name = "continuation" if operation == "expand" else "continuation_token"
                again, _ = tap.call(operation, {**args, name: data["continuation_token"]}, known=RECALL)
                self.assertGreater(again["sizes"]["content_ref"], 0)

    def test_V60_X15_a_write_is_content_structure_and_envelope_each_within_its_own_bound(self):
        """D4 §13.2 and C-13.2-11 with Amendment 6 point 7 (D-216). ``Tap.call`` counts the parts of every
        write below against the class limit, the requested limit, the structure limit, the allowance and
        the envelope's bound. This test makes each of them the one that decides."""
        tap = self.tap()
        revision = self.own(f"{tap.stamp} " + "synthetic body of a bounded answer " * 12, tap.conn)
        self.build()
        one = {"query_text": tap.stamp, "consequence_class": "recall", "page_size": 1}
        nothing = {"query_text": word(), "consequence_class": "recall", "filters": {"kinds": ["coordination"]}}

        def ask(args, left=ALLOWANCE):
            tap.leave(left)
            env, data = tap.call("search", args, known=RECALL, consequence="recall")
            self.assertIsNone(env["error"])
            return env, data, env["sizes"]["content_ref"], env["sizes"]["structure_ref"]

        _, data, content, structure = ask(one)
        self.assertEqual([item["revision_ref"] for item in data["items"]], [revision])
        with self.subTest("content exactly at the requested limit, with a structure larger than it"):
            env, data, *sizes = ask({**one, "max_content": content})
            self.assertEqual([item["revision_ref"] for item in data["items"]], [revision])
            self.assertEqual(sizes[0], content)
            # More than the old §13.2 allowed for the whole write.
            self.assertGreater(sizes[1], content + ENVELOPE)
        with self.subTest("one token less"):
            env, data, *_ = ask({**one, "max_content": content - 1})
            self.assertEqual((data, env["status"]), (None, "budget_limited"))
        with self.subTest("structure only"):
            for maximum in ({}, {"max_content": 1}):
                env, data, *sizes = ask({**nothing, **maximum})
                self.assertEqual((data["items"], sizes[0], env["detail"]), ([], 0, "index"))
                self.assertGreater(sizes[1], 0)
        with self.subTest("an allowance that holds either part and not both"):
            left = structure + content // 2
            self.assertLess(content, left)
            env, data, *_ = ask(one, left)
            self.assertEqual((data, env["status"]), (None, "budget_limited"))
            self.assertEqual(env["next_calls"][0]["call"], "escalate")
        with self.subTest("an allowance that just holds both"):
            # The tokens inside the structure vary a little in size from call to call.
            _, data, *sizes = ask(one, structure + content + 48)
            self.assertIsNotNone(data)
            self.assertLess(tap.remaining(), content)
        for limits, left in (({}, 0), ({"max_content": 0}, ALLOWANCE)):
            for args in (one, nothing):
                with self.subTest("zero allowance", limits=limits, args=args):
                    env, data, *_ = ask({**args, **limits}, left)
                    self.assertEqual((data, env["status"]), (None, "budget_limited"))
        self.assertEqual(tap.accounted(), (tap.spent, tap.envelopes))

    def test_V60_a_whole_content_result_exactly_at_its_bound_keeps_its_envelope(self):
        """Every other result counts both its texts as content, so its numbers count themselves: the limit
        stands in the text. Fixed identities keep the rest of the text the same between two calls."""
        tap = self.tap()
        revision = self.own("A synthetic accounting fixture with complete content.", tap.conn)
        identities = ("a" * 25 + letter for letter in "bcdefghijklmnopqrstuvwxyz")
        issue, snapshots = tokens.issue, []

        def fixed_snapshot(key, *, kind, **options):
            if kind != "snapshot":
                return issue(key, kind=kind, **options)
            if not snapshots:
                snapshots.append(issue(key, kind=kind, **options))
            return snapshots[0]

        def expand(maximum, left=ALLOWANCE):
            tap.leave(left)
            return tap.call("expand", {"revision": revision, "detail": "full", "max_content": maximum}, known=RECALL)

        with (patch.object(delivery, "new_id", side_effect=identities),
              patch.object(tokens, "issue", side_effect=fixed_snapshot)):
            bound = RECALL
            for _ in range(6):
                env, data = expand(bound)
                self.assertIsNotNone(data)
                if env["sizes"]["content_ref"] == bound:
                    break
                bound = env["sizes"]["content_ref"]
            self.assertEqual((env["sizes"]["content_ref"], env["status"]), (bound, "complete"))
            self.assertIn(revision, json.dumps(data))
            env, data = expand(bound - 1)
            self.assertLess(env["sizes"]["content_ref"], bound)
            for maximum, left in ((0, ALLOWANCE), (RECALL, 0)):
                self.assertIsNone(expand(maximum, left)[1])

    def test_V60_X15_writes_before_during_and_after_a_redaction_keep_their_bounds(self):
        """X15: T02's stalled writer under a redaction, with a search answer. A revoked right writes one
        bare error; a held write that goes on is whole and within its bounds; so is the next one."""
        class Gate(io.BytesIO):
            """The consumer's pipe: a write waits while ``closed`` is set."""
            closed, started, resume = False, Event(), Event()

            def write(self, data):
                if self.closed:
                    self.started.set()
                    if not self.resume.wait(8):
                        raise AssertionError("the test did not resume its stream")
                return super().write(data)

        tap = self.tap()
        tap.out = tap.server.out = pipe = Gate()
        tap.server.write_timeout = 10                       # the 1 s exit has its own X15 case
        text = f"{tap.stamp} secret release stimulus"
        first, second = (self.own(text, tap.conn) for _ in range(2))
        self.build()
        query = {"query_text": tap.stamp, "consequence_class": "recall"}
        direct, start = self.connection("cli"), text.index("secret")
        removal = {"conn": direct, "remove_spans": [{"byte_start": start, "byte_end": start + 6}]}

        point, reached = "release.after_commit_before_send", Event()
        self.inst.delivery.failpoints = held = delivery.Failpoints({point: "hold"}, log=lambda _: reached.set())
        with ThreadPoolExecutor(max_workers=1) as pool:
            call = pool.submit(self.rpc, tap.server, pipe, "tools/call",
                               {"name": "upms_search", "arguments": {**query, "task_ref": "revoked-" + word()}})
            try:
                self.assertTrue(reached.wait(10))
                self.assertIsNone(self.mutate("redact", first, **removal)["error"])
            finally:
                held.release(point)
            blocks = call.result(timeout=30)["result"]["content"]
        self.inst.delivery.failpoints = delivery.Failpoints()
        self.assertEqual([block["text"] for block in blocks], ['{"error":"release_revoked"}'])

        request = new_id()
        with ThreadPoolExecutor(max_workers=1) as pool:
            pipe.closed = True
            call = pool.submit(tap.call, "search", query, known=RECALL, consequence="recall")
            try:
                self.assertTrue(pipe.started.wait(10))
                self.assertEqual(self.mutate("redact", second, request_id=request, **removal)["error"],
                                 {"error": "barrier_deadline_failed"})
                self.assertEqual(pipe.getvalue(), b"")
            finally:
                pipe.closed = False
                pipe.resume.set()
            _, data = call.result(timeout=30)
        self.assertIn(second, [item["revision_ref"] for item in data["items"]])
        self.assertIsNone(self.mutate("redact", second, request_id=request, **removal)["error"])
        _, data = tap.call("search", query, known=RECALL, consequence="recall")
        self.assertEqual(len(data["items"]), 2)
        self.assertNotIn("secret", json.dumps(data))

    def test_T17_concurrent_calls_of_one_task_never_overspend_its_allowance(self):
        tap = self.tap()
        stamp = tap.stamp
        revision = self.own(f"{stamp} synthetic concurrent body. " * 6, tap.conn)
        for index in range(6):
            self.own(f"{stamp} concurrent sibling {index}.", tap.conn)
        self.build()
        lanes = [self.mcp_server() for _ in range(4)]
        for _, _, peer in lanes:
            peer.session_id = tap.conn.session_id        # four transports drawing on one session's task
        calls = [("search", {"query_text": stamp, "consequence_class": "recall", "page_size": 2}, 4000, "recall"),
                 ("expand", {"revision": revision}, RECALL, None),
                 ("get_evidence", {"item": revision}, RECALL, None),
                 ("discover", {}, 1500, None)]
        sizes = {}
        for operation, args, known, cls in calls:
            tap.leave(ALLOWANCE)
            env, _ = tap.call(operation, args, known=known, consequence=cls)
            sizes[operation] = env["sizes"]["content_ref"] + env["sizes"].get("structure_ref", 0)
            self.assertGreater(sizes[operation], 0)
        total = sum(sizes.values())
        for left in (total + 200, total // 2, max(sizes.values()) - 1):
            with self.subTest(left=left):
                tap.leave(left)
                spent = tap.spent
                barrier = Barrier(len(calls))

                def run(lane, call):
                    operation, args, known, cls = call
                    barrier.wait(timeout=10)
                    return tap.call(operation, args, known=known, consequence=cls, server=lane[:2], concurrent=True)

                with ThreadPoolExecutor(max_workers=len(calls)) as pool:
                    futures = [pool.submit(run, lane, call) for lane, call in zip(lanes, calls)]
                    results = [future.result(timeout=60)[0] for future in futures]
                released = tap.spent - spent
                self.assertLessEqual(released, left)
                limited = [env for env in results if env["status"] == "budget_limited"]
                if left > total:
                    self.assertEqual(limited, [])
                else:
                    self.assertTrue(limited)
                    self.assertTrue(all(env["content_parts"] == [] for env in limited))
        with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            self.assertEqual(tap.accounted(), (tap.spent, tap.envelopes))

    def test_T17_capture_flood_and_disk_reserve_refuse_before_acknowledgement(self):
        tap = self.tap()
        scope = self.ids["scope"]
        bodies = [f"{tap.stamp} flood {index:02d} synthetic body." for index in range(12)]
        size = len(bodies[0].encode())
        used, = self.sql("SELECT sum(payload_bytes) FROM (SELECT e.payload_bytes FROM canonical.event e"
                         " JOIN canonical.record r USING (revision_id) WHERE r.home_scope = %s"
                         " UNION ALL SELECT payload_bytes FROM canonical.coordination WHERE scope = %s"
                         " UNION ALL SELECT payload_bytes FROM canonical.key_registry_entry WHERE scope = %s) used",
                         (scope, scope, scope))[0]
        admitted = 3
        self.sql("UPDATE canonical.scope_config SET quota_bytes = %s WHERE scope_id = %s",
                 (used + admitted * size, scope))
        lanes = [self.mcp_server() for _ in bodies]
        for _, _, peer in lanes:
            peer.session_id = tap.conn.session_id
        barrier = Barrier(len(bodies))

        def note(lane, body):
            barrier.wait(timeout=10)
            return tap.call("save_note", {"text": body, "marks": [], "declarations": NONE, "request_id": new_id()},
                            known=0, server=lane[:2], concurrent=True)

        with ThreadPoolExecutor(max_workers=len(bodies)) as pool:
            replies = [future.result(timeout=60)[0]
                       for future in [pool.submit(note, lane, body) for lane, body in zip(lanes, bodies)]]
        acknowledged = [env["result"]["revision_id"] for env in replies if env["error"] is None]
        refused = [env for env in replies if env["error"] is not None]
        self.assertEqual(len(acknowledged), admitted)
        self.assertEqual({env["error"]["error"] for env in refused}, {"quota_exceeded"})
        # Refused before acknowledgement: nothing of a refused capture was stored.
        stored = self.sql("SELECT revision_id FROM canonical.event e JOIN canonical.record r USING (revision_id)"
                          " WHERE r.home_scope = %s AND e.payload_bytes = %s AND r.revision_id = ANY(%s)",
                          (scope, size, acknowledged))
        self.assertEqual(len(stored), admitted)
        total, = self.sql("SELECT sum(e.payload_bytes) FROM canonical.event e JOIN canonical.record r"
                          " USING (revision_id) WHERE r.home_scope = %s", (scope,))[0]
        self.assertLessEqual(total - used, admitted * size)
        self.sql("UPDATE canonical.scope_config SET quota_bytes = %s WHERE scope_id = %s", (1 << 40, scope))

        # Disk at the reserve: capture is refused before acknowledgement; reads, barriers and purge go on.
        victim = acknowledged[0]
        events = self.sql("SELECT count(*) FROM canonical.event")
        with patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=0, f_frsize=1)):
            env, _ = tap.call("save_note", {"text": tap.stamp + " at the reserve", "marks": [],
                                            "declarations": NONE, "request_id": new_id()}, known=0)
            self.assertEqual(env["error"]["error"], "disk_reserve")
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), events)
            env, data = tap.call("expand", {"revision": acknowledged[1]}, known=RECALL)
            self.assertIsNotNone(data)
            env, body = tap.call("delete_preview", {"targets": [victim], "request_id": new_id()}, known=RECALL)
            env, _ = tap.call("delete_confirm", {"confirmation_token": body["confirmation_token"],
                                                 "request_id": new_id()}, known=0)
            self.assertIsNone(env["error"])
            identity = env["result"]["deletion_id"]
            self.finish_purge(identity)
            self.assertEqual(self.ok(self.owner, "status")["disk"]["state"], "disk_reserve")
        env, _ = tap.call("expand", {"revision": victim}, known=RECALL)
        self.assertEqual(env["error"], {"error": "not_found_or_unauthorized"})
        self.assertEqual(tap.accounted(), (tap.spent, tap.envelopes))


def _json_size(sizer, row):
    return sizer.count(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")))


class ContextShares(test_increment11e_db.RetrievalFixture):
    """X21: the 25%/75% split of get_context's content bound, with the unused share reused."""

    def context(self, server, out, task, detail, max_content=None, *, continuation=None):
        args = {} if max_content is None else {"max_content": max_content}
        if continuation is not None:
            args["continuation_token"] = continuation
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)), \
                patch.object(overview, "time", SCAN_CLOCK):
            env, body, rendering = self.tool(server, out, "get_context", task_ref=task, detail=detail, **args)
        self.assertIsNone(env["error"])
        self.assertEqual(env["detail"], detail, {k: env[k] for k in env if k not in ("next_calls",)})
        self.assertEqual(env["bounds"]["class_limit"], 1500)
        bound = 1500 if max_content is None else min(1500, max_content)
        # The rendering: the notice, the coverage line, one line per hub line, the retrieval
        # status, one line per hit.
        lines = rendering.split("\n")
        cut = next(i for i, line in enumerate(lines) if line.startswith("Retrieval:"))
        hub_text, hit_text = lines[2:cut], lines[cut + 1:]
        self.assertEqual((len(hub_text), len(hit_text)), (len(body["lines"]), len(body["retrieval"]["items"])))
        hub = [_json_size(self.sizer, line) + self.sizer.count(text) for line, text in zip(body["lines"], hub_text)]
        hits = [_json_size(self.sizer, item) + self.sizer.count(text)
                for item, text in zip(body["retrieval"]["items"], hit_text)]
        # What the two components share: the bound less the response's fixed part, by this count.
        room = bound - (env["sizes"]["content_ref"] - sum(hub) - sum(hits))
        return body, hub, hits, room

    def task(self, conn, objective):
        task = "context-" + word()
        values = {**fields(task), "objective": objective, "decision_refs": [], "obligation_refs": [],
                  "artifact_refs": [], "confirmed_work": [], "blockers": [], "open_questions": [], "next_steps": []}
        self.assertIsNone(self.checkpoint(values, conn, declarations=NONE)["error"])
        return task

    def test_X21_get_context_splits_its_bound_and_reuses_the_unused_share(self):
        server, out, conn = self.mcp_server()
        needle = word()
        for index in range(24):
            self.put(f"Synthetic {needle} retrieval source number {index} with a few more words.")
        self.build()
        busy = self.task(conn, needle)
        idle = self.task(conn, word())
        for index in range(40):
            self.put(f"Synthetic hub change {index} {word()} recorded after both checkpoints.")
        for layer in ("index", "excerpt"):
            with self.subTest(case="large hub, many hits", layer=layer):
                with patch.object(search, "_waiting_scope") as search_coverage:
                    body, hub, hits, room = self.context(server, out, busy, layer)
                search_coverage.assert_not_called()
                self.assertEqual(body["lines"][0]["kind"], "task_checkpoint")
                self.assertGreater(body["retrieval"]["omitted"], 0)
                self.assertIsNotNone(body["continuation_token"])
                self.assertLessEqual(sum(hub) + sum(hits), room)
                # Retrieval has its 75%, or what an indivisible checkpoint larger than the hub's 25%
                # leaves of it, to within one hit; the hub, beyond that checkpoint, only its 25% or
                # what retrieval could not use.
                self.assertGreater(sum(hits), min(room * 3 // 4, room - hub[0]) - max(hits))
                self.assertTrue(sum(hub) <= max(room // 4, hub[0]) or sum(hub) + sum(hits) + min(hits) > room)
            with self.subTest(case="large hub, no hits", layer=layer):
                body, hub, hits, room = self.context(server, out, idle, layer)
                self.assertEqual(hits, [])
                self.assertIsNotNone(body["continuation_token"])
                # The hub reuses retrieval's whole unused share, to within one line.
                self.assertGreater(sum(hub), room - max(hub))
                self.assertGreater(len(hub), 2)

    def test_X21_reused_hub_lines_yield_before_any_hit_when_the_measured_page_overflows(self):
        """The merged tip's line sizes left the measured page within the row estimates, so the
        overflow path went unexercised. Here the hits fit and the hub reuses retrieval's unused
        share. Every page measured after the response's fixed part then counts a surplus 32 tokens
        larger than the room the page without it left (the fixed part varies by a few tokens between
        requests; a hub line is far larger), so a packed page exceeds the bound and dropping a
        reused hub line is enough to fit. Those lines leave first (D4 §10.8; X21): the page keeps
        every hit, unshortened. Two cases: two short hits (a packer that drops a hit differs) and
        one hit longer than the shortest excerpt (a packer that shortens it differs; F-S16CM-05)."""
        import math
        from upms import reads
        from upms.search import EXCERPT_TOKENS

        server, out, conn = self.mcp_server()
        pair, single, tail = word(), word(), word()
        for index in range(2):
            self.put(f"Synthetic {pair} retrieval source number {index} with a few more words.")
        self.put(f"Synthetic {single} retrieval source, " + " ".join(
            f"with clause {i} about the fixture" for i in range(5)) + f" and a closing {tail}.")
        self.build()
        tasks = {"two short hits": (self.task(conn, pair), 2), "one long hit": (self.task(conn, single), 1)}
        for index in range(40):
            self.put(f"Synthetic hub change {index} {word()} recorded after the checkpoints.")
        native, measured, surplus = reads.page_size, [], [0]

        def inflated(sizer, parts):
            # The first measurement in a request is the fixed part; later ones carry the surplus.
            size = native(sizer, parts) + (surplus[0] if measured else 0)
            measured.append((size, parts))
            return size

        def split(parts):
            # A rendering: the notice, the coverage line, the hub lines, the retrieval status, the hits.
            lines = parts[1].split("\n")
            cut = next(i for i, line in enumerate(lines) if line.startswith("Retrieval:"))
            return lines[2:cut], lines[cut + 1:]

        for case, (task, count) in tasks.items():
            for layer in ("index", "excerpt"):
                with self.subTest(case=case, layer=layer):
                    surplus[0] = 0
                    measured.clear()
                    with patch.object(reads, "page_size", inflated):
                        plain, plain_hub, plain_hits, plain_room = self.context(server, out, task, layer)
                    sizes = [size for size, _parts in measured[1:]]
                    self.assertTrue(all(math.isfinite(size) for size in sizes) and sizes[-1] <= 1500, sizes)
                    # Without the surplus every hit fits, and is sent as first packed (the claim
                    # itself, should the page have overflowed natively).
                    self.assertEqual((len(plain_hits), plain["retrieval"]["omitted"]), (count, 0),
                                     "x21_reason=reused_hub_line_cost_a_hit")
                    self.assertEqual(split(measured[-1][1])[1], split(measured[1][1])[1],
                                     "x21_reason=reused_hub_line_cost_a_hit")
                    # Precondition: the hub reuses retrieval's unused share.
                    quarter = max(plain_room // 4, plain_hub[0])
                    self.assertGreater(sum(plain_hub), quarter, (plain_hub, plain_hits, plain_room))
                    if layer == "excerpt" and count == 1:
                        # Precondition: the long hit is sent whole, longer than the shortest excerpt.
                        long, = [item["excerpt"] for item in plain["retrieval"]["items"]]
                        self.assertIn(tail, long)
                        self.assertGreater(self.sizer.count(long), EXCERPT_TOKENS)
                    surplus[0] = 1500 - measured[-1][0] + 32
                    measured.clear()
                    with patch.object(reads, "page_size", inflated):
                        body, hub, hits, room = self.context(server, out, task, layer)
                    sizes = [size for size, _parts in measured[1:]]
                    # Preconditions, within this one request: every packed candidate was measured
                    # (none failed to render), the first overflowed and only the last, sent, fit.
                    self.assertTrue(all(math.isfinite(size) for size in sizes), sizes)
                    self.assertTrue(sizes[0] > 1500 and all(size > 1500 for size in sizes[:-1])
                                    and sizes[-1] <= 1500, sizes)
                    first_hub, first_hits = split(measured[1][1])
                    sent_hub, sent_hits = split(measured[-1][1])
                    self.assertEqual(len(first_hits), count)
                    # Only reused hub lines left: the hits unchanged, the hub a shorter prefix.
                    self.assertEqual(sent_hits, first_hits, "x21_reason=reused_hub_line_cost_a_hit")
                    self.assertLess(len(sent_hub), len(first_hub))
                    self.assertEqual(sent_hub, first_hub[:len(sent_hub)])
                    # The response is the page sent: the checkpoint first, the hits of the page
                    # without the surplus (identities and excerpts), none omitted, and a way on.
                    self.assertEqual(body["lines"][0]["kind"], "task_checkpoint")
                    self.assertEqual(hits, plain_hits, "x21_reason=reused_hub_line_cost_a_hit")
                    self.assertEqual(body["retrieval"]["items"], plain["retrieval"]["items"],
                                     "x21_reason=reused_hub_line_cost_a_hit")
                    self.assertEqual(body["retrieval"]["omitted"], 0)
                    self.assertEqual(len(hub), len(sent_hub))
                    self.assertIsNotNone(body["continuation_token"])

    def test_X21_native_overflow_drops_reused_hub_lines_and_the_continuation_resumes_them(self):
        """Sol's second merged-tip review, run list 2: the pinned tokenizer, no injected size. A row's
        estimate leaves out its separators in the page, so a packed page can measure over the bound
        when the hub has reused retrieval's unused share. The sweep finds such a request; within it
        only reused hub lines leave, the hits stay as first packed, and the sent hub is a prefix of
        the first packed one. The continuation then starts with the first line that left."""
        from upms import reads

        # The sweep below makes up to 900 get_context calls on one task; the task's returned-content
        # allowance (a fixture value, reset by setUp) must not end it before an overflow is found.
        self.inst.delivery.initial_allowance = 10 ** 9
        server, out, conn = self.mcp_server()
        needle = word()
        for index in range(2):
            self.put(f"Synthetic {needle} retrieval source number {index} with a few more words.")
        self.build()
        task = self.task(conn, needle)
        for index in range(60):
            self.put(f"Synthetic hub change {index} {word()} recorded after the checkpoint.")
        native, measured = reads.page_size, []

        def recorded(sizer, parts):
            size = native(sizer, parts)
            measured.append((size, parts))
            return size

        def split(parts):
            lines = parts[1].split("\n")
            cut = next(i for i, line in enumerate(lines) if line.startswith("Retrieval:"))
            return lines[2:cut], lines[cut + 1:]

        found, tried = None, []
        for bound in range(1500, 600, -1):
            measured.clear()
            with patch.object(reads, "page_size", recorded):
                body, hub, hits, room = self.context(server, out, task, "index", bound)
            sizes = [size for size, _parts in measured[1:]]
            tried.append((bound, sizes[:3]))
            if sizes and sizes[0] > bound:
                found = bound, body, hub, hits, room, list(measured)
                break
        self.assertIsNotNone(found, ("x21_reason=no_native_overflow", tried[-3:]))
        bound, body, hub, hits, room, measured = found
        sizes = [size for size, _parts in measured[1:]]
        self.assertTrue(all(size > bound for size in sizes[:-1]) and sizes[-1] <= bound, sizes)
        first_hub, first_hits = split(measured[1][1])
        sent_hub, sent_hits = split(measured[-1][1])
        self.assertGreater(len(first_hits), 0)
        # Precondition, in this request: the first packed hub used more than its quarter.
        first_lines = json.loads(measured[1][1][0])["lines"]
        first_sizes = [_json_size(self.sizer, line) + self.sizer.count(text)
                       for line, text in zip(first_lines, first_hub)]
        self.assertGreater(sum(first_sizes), max(room // 4, first_sizes[0]), (first_sizes, room))
        # Only reused hub lines left: the hits as first packed, the hub a shorter prefix.
        self.assertEqual(sent_hits, first_hits, "x21_reason=reused_hub_line_cost_a_hit")
        self.assertLess(len(sent_hub), len(first_hub))
        self.assertEqual(sent_hub, first_hub[:len(sent_hub)])
        self.assertEqual(len(hub), len(sent_hub))
        self.assertEqual(body["retrieval"]["omitted"], 0)
        # The continuation resumes the hub at the first line that left.
        token = body["continuation_token"]
        self.assertIsNotNone(token)
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)), \
                patch.object(overview, "time", SCAN_CLOCK):
            env, after, rendering = self.tool(server, out, "get_context", task_ref=task, detail="index",
                                              max_content=bound, continuation_token=token)
        self.assertIsNone(env["error"])
        # The rendering: the notice, the coverage line, then this page's hub lines.
        lines = rendering.split("\n")
        self.assertEqual(lines[2], first_hub[len(sent_hub)])

    def test_X21_hub_reuses_what_a_few_hits_leave_after_an_oversized_checkpoint(self):
        """F-A16C8-01: a mandatory checkpoint over the hub's quarter, then a small nonempty hit set
        that leaves room. Reuse follows the retrieval work left after packing, so further hub
        lines come in; the hits are all kept."""
        server, out, conn = self.mcp_server()
        needle = "kingfisher"
        self.put(f"Synthetic {needle} retrieval source.")      # one hit: a small nonempty set
        self.build()
        task = "context-checkpoint-reuse"
        steps = ["Synthetic next step inspect the baseline and record each measurement carefully."]
        values = {**fields(task), "objective": needle, "decision_refs": [], "obligation_refs": [],
                  "artifact_refs": [], "confirmed_work": [], "blockers": [], "open_questions": [],
                  "next_steps": steps}
        self.assertIsNone(self.checkpoint(values, conn, declarations=NONE)["error"])
        for index in range(40):
            self.put(f"Synthetic hub change {index} recorded after the checkpoint.")
        # The index layer projects the checkpoint as its headings; a requested bound of 1,300
        # makes them exceed the hub's quarter there too (each precondition is asserted below).
        for layer, maximum in (("excerpt", None), ("index", 1300)):
            with self.subTest(layer=layer):
                measured = []
                page_size = overview.reads.page_size

                def measure(sizer, parts):
                    size = page_size(sizer, parts)
                    if parts is not None:
                        measured.append((json.loads(parts[0]), size))
                    return size

                with patch.object(overview.reads, "page_size", measure):
                    body, hub, hits, room = self.context(server, out, task, layer, maximum)
                self.assertEqual(body["lines"][0]["kind"], "task_checkpoint")
                self.assertGreater(hub[0], room // 4)              # the oversized checkpoint
                self.assertEqual(len(hits), 1)                      # every hit placed
                self.assertEqual(body["retrieval"]["omitted"], 0)
                self.assertLessEqual(sum(hub) + sum(hits), room)
                self.assertIsNotNone(body["continuation_token"])   # hub lines remain
                # Further hub lines came in and the continuation starts with the waiting row.
                self.assertGreater(len(hub), 1, (room, hub, hits))
                waiting, waiting_hub, waiting_hits, _ = self.context(
                    server, out, task, layer, maximum, continuation=body["continuation_token"])
                self.assertEqual(waiting_hits, [])
                self.assertGreater(len(waiting_hub), 0)
                fixed, fixed_size = measured[0]
                served, served_size = measured[-1]
                self.assertEqual(fixed["lines"], [])
                self.assertEqual(fixed["retrieval"]["items"], [])
                self.assertEqual(served, body)
                next_size = waiting_hub[0]
                occupied = sum(hub) + sum(hits)
                # grow_hub used the empty page's fixed cost. If the whole-page check trimmed
                # the waiting row, use that probe's marginal cost instead. The difference
                # includes separators, tokenizer joins and the changed page fields.
                overhead = fixed_size - (served_size - occupied)
                for candidate, size in measured[1:-1]:
                    if (candidate["lines"] == body["lines"] + waiting["lines"][:1]
                            and candidate["retrieval"]["items"] == body["retrieval"]["items"]):
                        overhead = size - served_size - next_size
                        break
                margin = max(0, overhead)
                self.assertGreater(occupied + next_size + margin, room, (layer, next_size, margin, room - occupied))

    def test_X21_retrieval_reuses_a_small_hub_share_in_the_packer(self):
        rows = [overview.Line("line-0", "Hub fixture", "scope", {"value": "small hub"}, ())]
        hit = {"revision_ref": "target", "selected_span": {"span": ["target", 0]},
               "source_classes": ["A"], "attribution": {"channel": "direct_entry", "witness": "owner"},
               "excerpt": "short", "exact_facts": {"eligible_at": 1}}
        result = overview.pack(
            rows, None, None, 1, False, 0, None, "excerpt", "L0", "get_context", "selection",
            lambda kind, *_: kind, "release", 1500, self.sizer,
            retrieval=([(hit, hit, []) for _ in range(80)], {"status": "complete"}, None), retrieval_position=1)
        answer = json.loads(result.result)
        self.assertEqual(len(answer["lines"]), 1)
        self.assertGreater(answer["retrieval"]["omitted"], 0)
        texts = result.text.split("\n")
        cut = next(i for i, line in enumerate(texts) if line.startswith("Retrieval:"))
        hub = _json_size(self.sizer, answer["lines"][0]) + self.sizer.count(texts[2])
        hits = sum(_json_size(self.sizer, item) for item in answer["retrieval"]["items"]) + sum(
            self.sizer.count(text) for text in texts[cut + 1:])
        room = 1500 - (self.sizer.count(result.text) + self.sizer.count(result.result) - hub - hits)
        self.assertLess(hub, room // 4)
        self.assertGreater(hits, room * 3 // 4)

    @staticmethod
    def fixed_context_rows():
        headings = ["objective", "confirmed_work", "decision_refs", "open_questions",
                    "obligation_refs", "blockers", "artifact_refs", "next_steps"]
        doc = {**{field: [] for field in headings[1:]}, "task_state": "open",
               "objective": "Resume the synthetic task", "next_steps": ["Verify the last result"]}
        source = overview.Source("checkpoint-source-246813579", ("A",), ())
        checkpoint = overview.Line("checkpoint", "Task checkpoint", "scope",
                                   {"kind": "task_checkpoint", "status": "open", "checkpoint": doc}, (source,))
        change = overview.Line("change", "Change", "scope", {"kind": "overlay", "value": "Updated"}, ())
        hits = []
        for ref in ("first-hit", "second-hit"):
            item = {"revision_ref": ref, "selected_span": {"span": [ref, 0]}, "source_classes": ["A"],
                    "attribution": {"channel": "direct_entry", "witness": "owner"},
                    "excerpt": "Synthetic result" + " detail" * 28}
            hits.append((item, {**item, "excerpt": item["excerpt"] + " in its section"}, []))
        return headings, doc, checkpoint, change, hits

    def test_X21_oversized_checkpoint_first_and_whole(self):
        """Amendment 2: pack a checkpoint, one other hub line and two hits with fixed identities."""
        headings, doc, checkpoint, change, hits = self.fixed_context_rows()
        continuations = {}

        def opaque(kind, position, extra=None):
            if kind != "continuation":
                return kind
            token = f"page-{extra['n']}-{extra.get('h', 0)}"
            continuations[token] = extra
            return token

        def page(layer, bound, cursor=None):
            cursor = cursor or {}
            result = overview.pack(
                [checkpoint, change], None, 1, 1, False, cursor.get("n", 0), cursor.get("f"),
                layer, "L0", "get_context", "selection", opaque, "release", bound, self.sizer,
                retrieval=(hits, {"status": "complete"}, None), retrieval_position=1,
                hit_start=cursor.get("h", 0), hit_expected=cursor.get("g"))
            self.assertLessEqual(self.sizer.count(result.result) + self.sizer.count(result.text), bound)
            return json.loads(result.result), result.text.splitlines()

        for layer, bound, projection, whole in (("index", 463, "headings", headings),
                                                ("excerpt", 530, "checkpoint", doc)):
            with self.subTest(layer=layer):
                first, lines = page(layer, bound)
                self.assertEqual([row["handle"] for row in first["lines"]], ["checkpoint"],
                                 "only the checkpoint belongs on the first hub page")
                self.assertEqual(first["lines"][0][projection], whole, "checkpoint projection must be whole")
                checkpoint_line = next(i for i, line in enumerate(lines) if "Task checkpoint [checkpoint]" in line)
                self.assertLess(checkpoint_line, lines.index("Retrieval: complete."), "checkpoint must precede hits")
                if layer == "excerpt":
                    self.assertIn(doc["next_steps"][0], lines[checkpoint_line])
                cost = _json_size(self.sizer, first["lines"][0]) + self.sizer.count(lines[checkpoint_line])
                self.assertGreater(cost, bound // 4)
                self.assertEqual([row["revision_ref"] for row in first["retrieval"]["items"]], ["first-hit"])
                self.assertEqual((first["remaining"], first["retrieval"]["omitted"]), (1, 1))
                second, _ = page(layer, bound, continuations[first["continuation_token"]])
                self.assertEqual([row["handle"] for row in second["lines"]], ["change"])
                self.assertEqual([row["revision_ref"] for row in second["retrieval"]["items"]], ["second-hit"])
                self.assertIsNone(second["continuation_token"])

    def test_CM6_context_serves_whole_index_hit_at_excerpt(self):
        _, _, checkpoint, _, hits = self.fixed_context_rows()
        # The checkpoint is a synthetic packer row, with no record to release.
        checkpoint = replace(checkpoint, sources=())
        index = {**hits[0][0], "support": "unassessed"}
        shortest_excerpt = {**index, "excerpt": "Synthetic result" + " detail" * 38}
        excerpt = {**shortest_excerpt, "excerpt": shortest_excerpt["excerpt"] + " detail" * 39}

        def page(bound, candidate):
            return overview.pack(
                [checkpoint], None, 1, 1, False, 0, None, "excerpt", "L0", "get_context",
                "selection", lambda kind, *_: kind, "release", bound, self.sizer,
                retrieval=([(index, candidate, [])], {"status": "complete"}, None), retrieval_position=1)

        def size(result):
            return self.sizer.count(result.result) + self.sizer.count(result.text)

        bound = size(page(1500, index))
        self.assertEqual(self.sizer.count(shortest_excerpt["excerpt"]), 40)
        self.assertGreater(size(page(1500, shortest_excerpt)), bound)

        conn = self.connection("mcp")
        scope = self.ids["scope"]
        out = self.inst.delivery.read(
            caller=authz.Caller(self.ids["owner"], conn.session_id), connection_id=conn.connection_id,
            process_id=str(conn.peer.pid), operation="get_context", class_limit=1500, max_content=bound,
            task_ref=None, scopes=[scope], home_scope=scope,
            build=lambda limit, _: page(limit, excerpt))
        if out.right_id is not None:
            self.addCleanup(release.cancel, self.inst.committer, out.right_id)
        self.assertEqual(json.loads(out.result)["retrieval"]["items"], [index])
        self.assertIn("[record first-hit span 0; exact match; source classes A; "
                      "direct_entry by owner; support unassessed] " + index["excerpt"], out.content)
        self.assertEqual(json.loads(out.envelope)["detail"], "excerpt")


# Core 6.34 §10.3's budget fields; the other lists are test_skeleton's, written from core §10.3 and R4.
CORE_BUDGET = ("requested_tokens", "selected_tokens", "omissions")
VIA = {"original", "extraction", "declaration", "tag", "rendering_insertion"}


class SchemaCases(test_increment11e_db.RetrievalFixture):
    def selected(self, result, *, operation, rendering=None):
        """X24: budget.selected_tokens is the page's memory text, recounted here from the released
        page: for search, each excerpt in the JSON (escaped) and in the rendering (D2 §2 C_ref); for
        expand, the selected rendering (reading I-82). Returns the recount."""
        if operation == "search":
            texts = [text for item in result["items"] for text in (item["excerpt"], item.get("original_excerpt"))
                     if text is not None]
            expected = sum(self.sizer.count(text) + self.sizer.count(json.dumps(text, ensure_ascii=False))
                           for text in texts)
        else:
            expected = self.sizer.count(rendering)
        self.assertEqual(result["budget"]["selected_tokens"]["value"], expected, operation)
        return expected

    def valid(self, result, *, operation):
        """X24: every field of the response schema present, null rather than omitted when empty."""
        from .test_skeleton import COVERAGE_R4, EXACT_FACTS, ITEM_FIELDS, MEMORY_RESULT_TOP

        self.assertEqual([k for k in MEMORY_RESULT_TOP if k not in result], [], operation)
        self.assertEqual([k for k in CORE_BUDGET if k not in result["budget"]], [], operation)
        for name, members in COVERAGE_R4.items():
            self.assertIn(name, result["coverage"], operation)
            self.assertEqual([m for m in members if m not in result["coverage"][name]], [], (operation, name))
        self.assertEqual(sorted(result["groups"]), ["exact", "similarity_only"])
        self.assertEqual(result["coverage"]["answer_support"],
                         {"assessed": 0, "unassessed": len(result["groups"]["exact"])})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE release_id = %s",
                                  (result["release_record_ref"],)), [(1,)])
        if operation == "search":
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.plan WHERE plan_id = %s",
                                      (result["plan_ref"],)), [(1,)])
        for item in result["items"]:
            self.assertEqual([k for k in ITEM_FIELDS if k not in item], [], operation)
            self.assertEqual([k for k in EXACT_FACTS if k not in item["exact_facts"]], [], operation)
            # A similarity proposal matched no exact route, so it has no ``via`` (null, not omitted).
            self.assertIn(item["via"], VIA if "proposal_ref" not in item else {None}, item)
            self.assertEqual(item["assessments"], [])
            self.assertTrue(item["exact_facts"]["eligible_at"])
            self.assertIn(item["exact_facts"]["source_integrity"], ("verified", "unavailable"))
            for match in item["exact_facts"]["route_matches"]:
                self.assertTrue(match["representation"])
                # An identifier read involves no analyzer: its versions are null, not omitted.
                if match["route"] == "identifier":
                    self.assertIn("versions", match)
                else:
                    self.assertTrue(match["versions"]["analyzer"])
            for key, value in item.items():
                self.assertNotEqual(value, "", (operation, key))
        return result

    def test_X24_every_result_producer_states_every_field_also_after_payload_loss(self):
        needle = word()
        plain = self.put(f"Synthetic {needle} schema event.")
        lost = self.put(f"Synthetic {needle} payload to lose.")
        mixed = self.own(f"Synthetic {needle} mixed text. 这是一个混合语言的句子。 More English words follow here.")
        coordination = self.create(value=f"{needle} commitment value")["revision_id"]
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        items = {}
        result, _ = self.visible_search(needle, consequence_class="explanation", page_size=2,
                                        semantic_text=f"Synthetic {needle} schema event.")
        pages = selected = 0
        while True:
            self.valid(result, operation="search")
            selected += self.selected(result, operation="search")
            items.update({item["revision_ref"]: item for item in result["items"]})
            pages += 1
            if result["continuation_token"] is None:
                break
            env, result, _ = self.search(continuation_token=result["continuation_token"])
            self.assertIsNone(env["error"])
        self.assertGreater(pages, 1)
        self.assertGreater(selected, 0)                     # a constant zero cannot pass
        self.assertTrue({plain, lost, mixed, coordination} <= set(items))
        self.assertEqual((items[coordination]["modality"], items[coordination]["act_state"]), ("commitment", "open"))
        for event in (plain, mixed):
            self.assertEqual((items[event]["modality"], items[event]["act_state"]), (None, None))
        for revision in (plain, mixed):
            reply = self.send(self.mcp, "expand", revision=revision)
            expanded = self.valid(json.loads(reply["result"]), operation="expand")
            self.assertGreater(self.selected(expanded, operation="expand", rendering=reply["content"]), 0)
        # The spans of one revision are disjoint and cover its payload.
        spans = self.sql("SELECT byte_start, byte_end FROM canonical.span WHERE revision_id = %s ORDER BY span_no",
                         (mixed,))
        size, = self.sql("SELECT payload_bytes FROM canonical.event WHERE revision_id = %s", (mixed,))[0]
        self.assertGreater(len(spans), 1)
        self.assertEqual([start for start, _ in spans], [0] + [end for _, end in spans[:-1]])
        self.assertEqual(spans[-1][1], size)
        # C-2's payload loss: the committed object removed by hand, no mirror copy.
        self.assertTrue(self.inst.store.remove(lost))
        result, text = self.visible_search(needle, consequence_class="explanation", page_size=30)
        self.valid(result, operation="search")
        self.selected(result, operation="search")
        item, = [item for item in result["items"] if item["revision_ref"] == lost]
        self.assertIn(lost, result["groups"]["exact"] + [ref.split(":")[0] for ref in result["groups"]["similarity_only"]])
        self.assertEqual(item["exact_facts"]["source_integrity"], "unavailable")
        self.assertIsNone(item["excerpt"])
        self.assertIn("(source unavailable)", text)


class QueueFixture(test_increment11e_db.RetrievalFixture):
    @contextmanager
    def capture_at_work(self, text):
        """A user's own capture_direct call, held while it writes its payload. The test never opens the
        scheduler's capture section itself."""
        writer, entered, resume = self.connection("cli"), Event(), Event()
        stage = self.inst.store.stage

        def hold_stage(*args):
            entered.set()
            self.assertTrue(resume.wait(60))
            return stage(*args)

        with ThreadPoolExecutor(max_workers=1) as executor:
            try:
                with patch.object(self.inst.store, "stage", hold_stage):
                    capture = executor.submit(self.ok, writer, "capture_direct", request_id=new_id(), text=text)
                    self.assertTrue(entered.wait(30))
                    yield
                    self.assertFalse(capture.done())
            finally:
                resume.set()
            # The capture did not wait for a worker, and it was not refused.
            self.assertEqual(capture.result(30)["outcome"], "committed")

    def both_queues(self):
        """Indexing and embedding wait in the ordinary lane, in that order."""
        self.put("Synthetic oldest queued span.")
        self.build(tier="A")
        for index in range(3):
            self.put(f"Synthetic queued span {index} for every tier.")
        with self.indexer() as client:
            queue = client.call("index_schedule", lane="ordinary")["work"]
        tiers = [job.get("tier", "E1") for job in queue]
        first_embedding = tiers.index("A")
        # Indexing before embedding, in the queue itself.
        self.assertGreater(first_embedding, 0)
        self.assertEqual(set(tiers[first_embedding:]), {"A"})
        return queue

    @contextmanager
    def indexer(self, *_):
        from .test_index import LocalIndexer

        client = LocalIndexer(self)
        try:
            yield client
        finally:
            client.connection.closed()


class QueueCases(QueueFixture):
    def test_X25_capture_before_indexing_before_embedding_and_saturation_is_deferred(self):
        from upms.errors import UpmsError
        from .test_index import LocalIndexer

        # The oldest waiting span is embedded already, so the age sweep takes an exact tier
        # and the ordinary lane holds both kinds of work.
        self.put("Synthetic oldest queued span.")
        self.build(tier="A")
        for index in range(3):
            self.put(f"Synthetic queued span {index} for every tier.")
        indexer = LocalIndexer(self)
        owner = self.connection("cli")
        processing = self.d.processing
        work = indexer.call("index_schedule", lane="ordinary")["work"]
        tiers = [job.get("tier", "E1") for job in work]
        # Indexing (E1, E2) before embedding (A): a first-in-first-out queue would interleave them.
        self.assertIn("A", tiers)
        self.assertTrue({"E1", "E2"} & set(tiers))
        self.assertEqual(tiers, sorted(tiers, key=lambda tier: tier == "A"))
        self.assertGreater(tiers.index("A"), max(i for i, tier in enumerate(tiers) if tier != "A"))
        sweep = indexer.call("index_schedule", lane="sweep")["work"]
        self.assertEqual(len(sweep), 1)
        self.assertNotEqual(sweep[0].get("tier"), "A")
        with processing.capture():
            # Capture before indexing: the ordinary lane defers while a capture is in flight,
            # and the capture itself never waits on a worker.
            with self.assertRaises(UpmsError) as deferred:
                indexer.call("index_begin", scope=self.scope, mode=work[0]["mode"],
                             tier=work[0].get("tier", "E1"), lane="ordinary", scheduled=True)
            self.assertEqual(deferred.exception.fields.get("reason"), "capture_priority")
            status = self.ok(owner, "status")
            self.assertEqual(status["processing"]["capture_in_flight"], 1)
            self.assertTrue(status["processing"]["deferred"])
            self.put("Synthetic capture admitted while indexing defers.")
        job = indexer.call("index_begin", scope=self.scope, mode=work[0]["mode"],
                           tier=work[0].get("tier", "E1"), lane="ordinary", scheduled=True)
        try:
            self.assertTrue(job)
            self.put("Synthetic capture admitted while an index job runs.")
            # Saturation: the lane is busy, so new work is refused as deferred, and reported.
            self.assertRaises(UpmsError, processing.enter, "ordinary")
            try:
                processing.enter("ordinary")
            except UpmsError as error:
                self.assertEqual((error.code, error.fields.get("reason")), ("processing_deferred", "worker_saturated"))
            self.assertEqual(self.ok(owner, "status")["processing"]["index_in_flight"], 1)
        finally:
            indexer.call("index_abort")
        events = self.sql("SELECT count(*) FROM canonical.event")
        self.assertGreaterEqual(events[0][0], 5)

    def test_X25_a_real_capture_goes_before_waiting_indexing_and_embedding(self):
        queue, watcher = self.both_queues(), self.connection("cli")

        def begin(client, job):
            return client.call("index_begin", scope=job["scope"], mode=job["mode"], tier=job.get("tier", "E1"),
                               lane="ordinary", scheduled=True)

        def report():
            return self.ok(watcher, "status")

        rows, = self.sql("SELECT count(*) FROM canonical.event")[0]
        self.assertFalse(report()["processing"]["deferred"])
        with self.capture_at_work("Synthetic capture that competes with both queues."):
            # Capture before indexing and before embedding. Each kind of job asks on its own connection, so
            # that one cannot be refused because of the other.
            for job in (queue[0], queue[-1]):
                with self.subTest(tier=job.get("tier", "E1")), self.indexer() as client:
                    with self.assertRaises(UpmsError) as deferred:
                        begin(client, job)
                    self.assertEqual((deferred.exception.code, deferred.exception.fields.get("reason")),
                                     ("processing_deferred", "capture_priority"))
            waiting = report()
        # Saturation is reported as deferred processing while the capture runs, and only then.
        self.assertEqual((waiting["processing"]["capture_in_flight"], waiting["processing"]["index_in_flight"]), (1, 0))
        self.assertTrue(waiting["processing"]["deferred"])
        self.assertGreater(waiting["queue_depth"]["index"], 0)
        after = report()["processing"]
        self.assertEqual((after["capture_in_flight"], after["deferred"]), (0, False))
        # One event more; the deferred work may now start, and does not hold a capture back.
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event")[0], (rows + 1,))
        with self.indexer() as client:
            self.assertTrue(begin(client, queue[0]))
            self.assertEqual(self.ok(self.connection("cli"), "capture_direct", request_id=new_id(),
                                     text="Synthetic capture beside a running index job.")["outcome"], "committed")
            self.assertEqual(report()["processing"]["index_in_flight"], 1)
            client.call("index_abort")

    def test_X25_a_full_host_volume_alone_stops_capture_indexing_and_embedding_and_deletes_nothing(self):
        queue, watcher = self.both_queues(), self.connection("cli")

        def records():
            """Each record by its identity, and the stored bytes of each payload."""
            return {(revision, ref): None if ref is None else self.inst.store.get(*ref.split(":")[:2])
                    for revision, ref in self.sql("SELECT r.revision_id, e.payload_ref FROM canonical.record r"
                                                  " LEFT JOIN canonical.event e USING (revision_id)")}

        # The allocation has room: nothing but the volume's free space changes below.
        self.assertEqual(self.ok(watcher, "status")["disk"]["state"], "available")
        before = records()
        self.assertGreater(len(before), 4)
        with patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=0, f_frsize=1)):
            self.assertEqual(self.ok(watcher, "status")["disk"]["state"], "disk_reserve")
            refused = self.call(self.connection("cli"), "capture_direct", request_id=new_id(), text="Synthetic late capture.")
            self.assertEqual(refused["error"], "disk_reserve")
            for job in queue:                       # indexing and embedding
                with self.subTest(tier=job.get("tier", "E1")), self.indexer() as client:
                    with self.assertRaises(UpmsError) as stopped:
                        client.call("index_begin", **job, lane="ordinary", scheduled=True)
                    self.assertEqual(stopped.exception.code, "disk_reserve")
            self.assertEqual(records(), before)
        self.assertEqual(self.ok(watcher, "status")["disk"]["state"], "available")


class QueueOrder(QueueFixture):
    """A class of its own: the second scope stays."""
    second_scope = test_increment16c6a_db.CrossScope.second_scope

    def test_X25_the_worker_starts_indexing_before_embedding_once_the_capture_is_done(self):
        """The worker's own ordinary lane runs from before the capture ends until the first embedding has
        started. Two scopes wait for the same kind of indexing, so that no job can be missed behind another
        of its kind. The record of its starts is taken at the daemon's answer to each index_begin."""
        from upms import worker

        other, peer = self.second_scope()
        self.assertEqual(capture.capture_direct(
            self.inst.committer, self.inst.store, principal=peer, scope=other, request_id=new_id(),
            text=b"Synthetic queued span of another scope.",
            input_modes=[capture.ClassRun(0, 39, "A")]).outcome, "committed")
        waiting = [self.named(job) for job in self.both_queues()]
        # The other lane has the oldest job, so one kind may wait for one scope only.
        self.assertIn({self.scope, other}, [{scope for scope, kind, _ in waiting if kind == tier} for tier in ("E1", "E2")])
        asked, started, passes = [], [], []
        refused, released, embedding, stop = Event(), Event(), Event(), Event()

        @contextmanager
        def recorded(*_):
            with self.indexer() as client:
                call = client.call

                def record(operation, **args):
                    if operation == "index_schedule":
                        passes.append(len(asked))
                        if len(passes) == 2:            # one whole pass met the capture; the next one waits
                            refused.set()
                            self.assertTrue(released.wait(60))
                    if operation == "index_begin":
                        asked.append(self.named(args))
                    reply = call(operation, **args)
                    if operation == "index_begin":
                        started.append(self.named(args))
                        if args.get("tier") == "A":
                            embedding.set()
                            stop.set()
                    return reply

                client.call = record
                yield client

        cfg = SimpleNamespace(data_dir=self.cfg.data_dir, owner_dir=self.cfg.owner_dir, service_dir=self.cfg.service_dir,
                              objects=self.cfg.objects, socket=self.cfg.socket, tenant=self.tenant,
                              worker_conninfo=lambda: self.worker_dsn)
        with ThreadPoolExecutor(max_workers=1) as lane, patch.object(worker, "IndexClient", recorded):
            try:
                with self.capture_at_work("Synthetic capture that the worker's lane has to wait for."):
                    done = lane.submit(worker._serve_lane, cfg, "ordinary", stop, self.model_binding)
                    self.assertTrue(refused.wait(60))
                    # The worker asked for every waiting job, and none was started.
                    self.assertEqual((asked, started), (waiting, []))
                with self.indexer() as client:
                    queue = [self.named(job) for job in client.call("index_schedule", lane="ordinary")["work"]]
                released.set()
                self.assertTrue(embedding.wait(120))
            finally:
                stop.set()
                released.set()
            done.result(60)
        # Capture first (above), then each indexing job that waited at the release, then embedding.
        first_embedding = [tier for _, tier, _ in queue].index("A")
        self.assertEqual(started, queue[:first_embedding + 1])
        self.assertCountEqual(queue[:first_embedding], [job for job in waiting if job[1] != "A"])

    @staticmethod
    def named(job):
        return job["scope"], job.get("tier", "E1"), job["mode"]


DONE = ("purged_live", "managed_complete", "complete")
TARGET = 24 * 3600


class EnvironmentFixture(test_increment11e_db.RetrievalFixture):
    quota_bytes = 64 << 30          # F-ENV holds 10 GiB

    def catch_up(self):
        """Run the indexer until no tier has work due (BATCH_SPANS spans per job); the time per tier."""
        from upms.index_jobs import APPEND

        due = {"E1", "E2", "A"}
        jobs, spent = Counter(), Counter()
        spans, = self.sql("SELECT count(*) FROM canonical.span WHERE tenant_id = %s", (self.tenant,))[0]
        for _ in range(60 + 2 * spans // self.jobs.batch_spans):
            if not due:
                return {tier: f"{jobs[tier]}jobs/{spent[tier]:.1f}s" for tier in sorted(jobs)}
            for tier in sorted(due):
                started = time.monotonic()
                try:
                    self.build(APPEND, tier=tier)
                    jobs[tier] += 1
                    spent[tier] += time.monotonic() - started
                except UpmsError as error:
                    reason = error.fields.get("reason")
                    self.assertIn(reason, ("purge_priority", "index_not_due"), error)
                    if reason == "index_not_due":
                        due.discard(tier)
                    else:
                        self.inst.purge.tick()            # an embargo's vector cleanup goes first
        self.fail(f"the indexer did not catch up: {due}")

    def environment(self, name, phase):
        """A store of F-ENV records beside the case's own (none by default), indexed in every tier."""
        from .fenv8c import f_env

        part = sizing.f_env_part(name, 0)
        if part["limit"]:
            with phase("build the store", records=part["limit"]):
                for _, payload in f_env(**part):
                    self.put(payload.decode())
            with phase("index the store") as facts:
                facts.update(self.catch_up())
        return part["limit"]


class PurgeWorkload(EnvironmentFixture):
    """T155, T168: purge under sustained ingestion with an accelerated clock. The controller's clock
    is the database's; a simulated interval is applied by moving every live barrier back by it, and
    the time a purge step takes is measured, never simulated."""

    def live_members(self):
        """Every revision with a posting or a vector in a published segment of each tier."""
        from upms import index, reads, similarity

        members = {}
        with reads.read_snapshot(self.core_dsn) as conn:
            for tier in ("E1", "E2"):
                found = set()
                for seg in index.published(conn, self.tenant, self.scope, tier):
                    lease = self.jobs.index_key(conn, seg.scope, seg.key_version)
                    packed, = conn.execute(f"SELECT postings FROM serving.{tier.lower()}_body WHERE segment_id = %s",
                                           (seg.identity,)).fetchone()
                    postings = index.decode(self.tenant, seg, index.POSTINGS, lease.use(self.jobs.clock), packed)
                    found |= {entry[0] for values in postings.values() for entry in values}
                members[tier] = found
            members["A"] = {loc.revision for seg in index.published(conn, self.tenant, self.scope, "A")
                            if seg.version == self.jobs.served.identity
                            for loc, _ in similarity.vectors(self.tenant, seg,
                                                             similarity.segment_body(conn, self.tenant, seg),
                                                             self.jobs.segment_key(conn, seg), self.jobs.clock)}
        return members

    def advance(self, seconds):
        self.sql("UPDATE canonical.deletion SET barrier_at = barrier_at - make_interval(secs => %s)"
                 " WHERE tenant_id = %s AND barrier_at IS NOT NULL AND state = ANY(%s)",
                 (seconds, self.tenant, ["requested", "serving_blocked", "purging", "purge_failed"]))

    def tick(self):
        from time import perf_counter

        started = perf_counter()
        self.inst.purge.tick()
        return perf_counter() - started

    def test_T155_term_leaves_every_live_tier_under_one_event_per_second(self):
        from upms.index_jobs import APPEND, REBUILD

        phase = sizing.Phases("T155", base.cluster(), self.root)
        store = self.environment("UPMS_T155_F_ENV_LIMIT", phase)
        term = word()
        # Issue numbers and paths are structural atoms, so E2 holds the term's records too.
        target = self.put(f"Synthetic {term} deletion target, issue #48151 in src/{term}.py.")
        keep = self.put(f"Synthetic {term} survivor, issue #62342 in src/{term}.py.")
        for tier in ("E1", "E2", "A"):
            self.build(APPEND if store else REBUILD, tier=tier)
        self.put(f"Synthetic {term} second segment.")
        for tier in ("E1", "E2", "A"):
            self.build(APPEND, tier=tier)
        with phase("read every segment"):
            before = self.live_members()
        self.assertTrue(all({target, keep} <= found for found in before.values()))
        owner = self.connection("cli")
        simulated, trajectory = 0.0, []
        with phase("delete and purge") as facts:
            identity = self.drop([target], self.owner)["deletion_id"]
            for second in range(900):
                self.put(f"Synthetic sustained capture {second}.")  # one event per simulated second
                if second % 60 == 59:
                    self.build(APPEND)                               # indexing keeps pace; no merge runs
                elapsed = max(1.0, self.tick())                      # the step's own time is measured
                simulated += elapsed
                self.advance(elapsed)
                state = self.state_of(identity)
                trajectory.append((state, self.ok(owner, "status")["purge_debt"]))
                if state in DONE:
                    break
            facts.update(steps=len(trajectory), simulated=round(simulated, 1))
        self.assertIn(trajectory[-1][0], DONE)
        self.assertLess(simulated, TARGET)
        # Purge debt is reported throughout: positive while work remains, zero once done.
        self.assertGreater(trajectory[0][1]["bytes"], 0)
        self.assertTrue(all(debt["bytes"] > 0 for state, debt in trajectory if state not in DONE))
        self.assertEqual(trajectory[-1][1], {"bytes": 0, "segments": 0, "mirror_objects": 0})
        after = self.live_members()
        for tier, found in after.items():
            self.assertNotIn(target, found, tier)
            self.assertIn(keep, found, tier)
        self.assertGreater(self.sql("SELECT count(*) FROM canonical.segment WHERE tenant_id = %s AND state ="
                                    " 'published' AND tier = 'E1'", (self.tenant,))[0][0], 1)

    def test_T168_many_deletions_during_ingestion_and_a_rebuild_each_reach_purged_live(self):
        from upms.index_jobs import APPEND, REBUILD

        phase = sizing.Phases("T168", base.cluster(), self.root)
        store = self.environment("UPMS_T168_F_ENV_LIMIT", phase)
        burst = sizing.size("UPMS_T168_BURST", 8, 1000)              # D-128, profile 0.60 §3.7
        targets, keep = [], []
        with phase("capture and index the targets", burst=burst):
            for batch in range(burst // 2):
                targets += [self.put(f"Synthetic workload target {batch}.{k} {word()} issue #{batch}{k}1.")
                            for k in range(2)]
                keep.append(self.put(f"Synthetic workload survivor {batch} {word()} issue #{batch}99."))
                for tier in ("E1", "E2", "A"):
                    self.build(APPEND if batch or store else REBUILD, tier=tier)
        segments = self.sql("SELECT count(*) FROM canonical.segment WHERE tenant_id = %s AND state = 'published'"
                            " AND tier = 'E1'", (self.tenant,))[0][0]
        self.assertGreater(segments, 1)
        self.jobs.batch_spans = min(self.jobs.batch_spans, max(2, burst // 4))
        request = new_id()
        self.jobs.queue(self.scope, request)          # a rebuild in progress until the last purge
        identities = {}
        with phase("request the burst"):
            asked = time.monotonic()
            for target in targets:                                   # a burst, one deletion per target
                identities[self.drop([target], self.owner)["deletion_id"]] = target
            self.assertLess(time.monotonic() - asked, 3600)          # within an hour
        simulated, reached, spent, rebuilt = 0.0, {}, Counter(), []
        with phase("purge") as facts:
            for second in range(75 * burst):
                began = time.monotonic()
                self.put(f"Synthetic ingestion during purge {second}.")     # one event per simulated second
                spent["ingestion"] += time.monotonic() - began
                began = time.monotonic()
                if self.jobs.request_status(self.scope, request) == "published":
                    request = new_id()
                    self.jobs.queue(self.scope, request)
                try:
                    if self.builder().run_scheduled(self.scope, REBUILD, tier="E1", lane="ordinary") is not None:
                        rebuilt.append(simulated)
                except UpmsError as error:                             # purge has priority over the rebuild
                    self.assertEqual(error.fields.get("reason"), "purge_priority", error)
                spent["rebuild"] += time.monotonic() - began
                step = self.tick()
                spent["purge"] += step
                elapsed = max(1.0, step)
                simulated += elapsed
                self.advance(elapsed)
                for identity, in self.sql("SELECT deletion_id FROM canonical.deletion WHERE tenant_id = %s"
                                          " AND deletion_id = ANY(%s) AND state = ANY(%s)",
                                          (self.tenant, list(identities), list(DONE))):
                    reached[identities.pop(identity)] = simulated
                if not identities:
                    break
            facts.update(steps=second + 1, rebuild_jobs=len(rebuilt), simulated=round(simulated, 1),
                         **{name: round(value, 1) for name, value in spent.items()})
        self.assertEqual(set(reached), set(targets))
        self.assertGreaterEqual(max(rebuilt), sorted(reached.values())[-2])   # rebuilding until the last purge
        self.assertTrue(all(when < TARGET for when in reached.values()), reached)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion WHERE tenant_id = %s"
                                  " AND missed_target", (self.tenant,)), [(0,)])
        with phase("read every segment"):
            found = self.live_members()
        for tier, members in found.items():
            self.assertFalse(members & set(targets), tier)
            self.assertTrue(set(keep) <= members, tier)

    def test_T168_overload_throttles_ingestion_first_then_reports_purge_failed_and_holds_barriers(self):
        from upms import purge

        target = self.put(f"Synthetic overloaded target {word()} issue #7781.")
        self.put("Synthetic kept record.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        owner = self.connection("cli")
        identity = self.drop([target], self.owner)["deletion_id"]
        throttled = failed = None
        simulated = 0.0
        # Overload: the rewrite makes no progress, so the target cannot be met.
        with patch.object(purge, "_step", lambda *args: None):
            for hour in range(30):
                reply = self.call(owner, "capture_direct", request_id=new_id(), text=f"Synthetic hour {hour}.")
                if reply["result"].get("result", {}).get("error") == "capture_rejected" and throttled is None:
                    self.assertEqual(reply["result"]["result"]["reason"], "purge_backpressure")
                    throttled = simulated
                self.tick()
                if self.state_of(identity) == "purge_failed" and failed is None:
                    failed = simulated
                simulated += 3600
                self.advance(3600)
        self.assertIsNotNone(throttled)
        self.assertIsNotNone(failed)
        # Ingestion is throttled first, within the last hour before the target; the miss is reported.
        self.assertLess(throttled, failed)
        self.assertGreaterEqual(throttled, TARGET - 2 * 3600)
        self.assertGreater(failed, TARGET - 3600)
        status = self.status(identity)
        self.assertEqual(status["state"], "purge_failed")
        self.assertTrue(self.sql("SELECT missed_target FROM canonical.deletion WHERE deletion_id = %s",
                                 (identity,))[0][0])
        # Barriers hold: the deleted content is never served.
        self.assertEqual(self.envelope(self.expand(revision=target))["error"]["error"], "not_found_or_unauthorized")
        # Capture resumes once the target is missed and reported; the purge then completes.
        self.assertIsNone(self.call(owner, "capture_direct", request_id=new_id(),
                                    text="Synthetic after the miss.")["result"].get("result", {}).get("error"))
        self.finish_purge(identity)
        self.assertNotIn(target, set().union(*self.live_members().values()))

    def test_T168_injected_rewrite_failure_reports_purge_failed_never_purging(self):
        from upms import purge

        target = self.put(f"Synthetic failing rewrite target {word()}.")
        self.put("Synthetic kept record.")
        self.build()
        identity = self.drop([target], self.owner)["deletion_id"]

        def broken(*args):
            raise OSError("injected rewrite failure")

        with patch.object(purge, "_step", broken):
            for _ in range(4):
                self.tick()
        self.assertEqual(self.state_of(identity), "purge_failed")
        self.assertEqual(self.status(identity)["state"], "purge_failed")
        self.assertEqual(self.envelope(self.expand(revision=target))["error"]["error"], "not_found_or_unauthorized")
        self.finish_purge(identity)


class SweepWindows(test_increment11e_db.RetrievalFixture):
    def test_X6_age_sweep_keeps_a_fifth_of_each_window_under_capture_indexing_and_purge(self):
        from upms import purge, resources
        from .test_index import LocalIndexer

        now = [0.0]
        captures = sizing.size("UPMS_X6_CAPTURES", 0, 60)    # real captures in a minute; core §14.2: 1 event/s
        phase = sizing.Phases("X6", base.cluster(), self.root)
        processing = resources.Processing(clock=lambda: now[0])
        for index in range(6):
            self.put(f"Synthetic aged unprocessed span {index}.")
        victim = self.put("Synthetic record to delete during the run.")
        self.build()
        for index in range(6):
            self.put(f"Synthetic later unprocessed span {index}.")

        def start(conn, lane):
            work = conn.call("index_schedule", lane=lane)["work"]
            if not work:
                return None
            try:
                return conn.call("index_begin", **work[0], lane=lane, scheduled=True)
            except UpmsError as error:
                return error.fields.get("reason")

        with patch.object(self.d, "processing", processing):
            ordinary, sweeper = LocalIndexer(self), LocalIndexer(self)
            windows, refused = [], []
            with phase("three windows", captures=captures):
                for window in range(3):
                    for minute in range(10):
                        purging = window == 1 and minute in (3, 4)
                        if window == 1 and minute == 3:
                            # A barrier commits while the age sweep runs; purge then holds the scope.
                            self.assertNotIn(start(sweeper, "sweep"), (None, "capture_priority"))
                            identity = self.drop([victim], self.owner)["deletion_id"]
                            sweeper.call("index_abort")
                            for _ in range(4):
                                self.inst.purge.tick()
                                if self.state_of(identity) == "purging":
                                    break
                            self.assertEqual(self.state_of(identity), "purging")
                        with processing.capture():                      # capture in flight for 20 s
                            for number in range(captures):
                                taken = self.call(self.owner, "capture_direct", request_id=new_id(),
                                                  text=f"Synthetic sustained capture {window}.{minute}.{number}.")
                                self.assertEqual(taken["result"]["outcome"], "committed")
                            swept = start(sweeper, "sweep")
                            busy = start(ordinary, "ordinary")
                            if not purging:
                                self.assertIsInstance(swept, dict)          # capture never defers the sweep
                                self.assertEqual(busy, "capture_priority")  # but defers ordinary indexing
                            now[0] += 20
                        busy = start(ordinary, "ordinary")                  # then ordinary indexing runs
                        if purging:
                            refused.append((swept, busy))
                        else:
                            self.assertIsInstance(busy, dict)
                        now[0] += 40
                        for conn, job in ((sweeper, swept), (ordinary, busy)):
                            if isinstance(job, dict):
                                conn.call("index_abort")
                        if window == 1 and minute == 4:
                            self.finish_purge(identity)
                            with psycopg.connect(self.core_dsn, autocommit=True) as conn:
                                processing.purge_scopes(purge.held_scopes(conn, self.tenant))
                    windows.append(processing.window(end=now[0]))
        self.assertEqual([w["end"] - w["start"] for w in windows], [600, 600, 600])
        for number, window in enumerate(windows):
            with self.subTest(window=number):
                self.assertGreater(window["ordinary"], 0)
                self.assertGreater(window["deferred"], 0)
                self.assertGreaterEqual(window["sweep_share"], 0.2)
        # Purge kept priority: both lanes were refused while it held the scope, and that time is
        # left out of the capacity the share is counted against.
        self.assertTrue(refused)
        self.assertTrue(all(reason == "purge_priority" for pair in refused for reason in pair), refused)
        self.assertGreater(windows[1]["purge_refused"], 0)
        capacity = sum(windows[1][phase] for phase in resources.Processing.PHASES) - windows[1]["purge_refused"]
        self.assertAlmostEqual(windows[1]["sweep_share"], windows[1]["sweep"] / capacity)


class PilotYear(InjectedClock, test_increment11e_db.RetrievalFixture):
    """T97 (H1, TE-12). Time is injected into the owners before they run: the database clock every
    UPMS session reads (commit times, scheduled deletions, hub windows, leases) and the object
    store's and archive owner's wall clocks. The year runs month by month at D-128's lifecycle ratios.
    Amendment 4 point 6 (D-214) sets its size: 100,000 new event revisions in the year (UPMS_T97_EVENTS)
    and, in month 7, a burst of 1,000 deletions in one simulated hour (UPMS_T97_BURST)."""

    quota_bytes = 64 << 30
    LEDGER = {
        "release": "SELECT release_id FROM canonical.release WHERE tenant_id = %s",
        "processing": "SELECT revision_id FROM canonical.processing WHERE tenant_id = %s",
        "ancestry": "SELECT child_revision, parent_ref, edge_kind FROM canonical.ancestry_edge WHERE tenant_id = %s",
        "tombstone": "SELECT logical_or_revision_id FROM canonical.tombstone WHERE tenant_id = %s",
    }

    def maintained(self, mode, **kwargs):
        """An index job through the real worker; purge keeps priority, so a deferred job runs after it."""
        for _ in range(16):
            try:
                segment = self.build(mode, **kwargs)
                if segment is not None:
                    self.built.add(segment.identity)
                return segment
            except UpmsError as error:
                if error.fields.get("reason") == "index_not_due":
                    return None                     # nothing new for this tier
                if error.fields.get("reason") != "purge_priority":
                    raise
                self.inst.purge.tick()
        self.fail("purge never released the scope")

    def keep_up(self):
        """Append until no tier has work due: one job takes at most BATCH_SPANS spans."""
        from upms.index_jobs import APPEND

        for tier in ("E1", "E2", "A"):
            while self.maintained(APPEND, tier=tier) is not None:
                pass

    def rebuilt(self, tier, **kwargs):
        """A whole rebuild: its parts wait in state ``building`` until the last one is ready."""
        from upms.index_jobs import REBUILD

        self.maintained(REBUILD, tier=tier, **kwargs)
        while self.sql("SELECT 1 FROM canonical.segment WHERE tenant_id = %s AND tier = %s AND state = 'building'"
                       " LIMIT 1", (self.tenant, tier)):
            self.assertIsNotNone(self.maintained(REBUILD, tier=tier, **kwargs), "the rebuild made no progress")

    def maintenance(self, month):
        """Every periodic owner the daemon runs, at the simulated time (daemon._purge_deletions,
        _project_hubs, _expire_staging, _maintenance), then the month's index work."""
        from upms import capture, lifecycle
        from upms.index_jobs import MERGE

        for _ in range(4):
            self.inst.purge.tick()
        self.inst.index_outbox.drain_ready(128)
        self.inst.projection.run(limit=128)
        capture.expire_uncommitted(self.inst.committer, self.inst.store)
        lifecycle.expire_stages(self.inst.logged)
        self.inst.archives.tick()
        self.keep_up()
        if month == 6:
            for tier in ("E1", "E2", "A"):
                self.rebuilt(tier)                                # the year's full re-index
        if month == 9:
            self.rebuilt("A", embedding_version=2)                # the year's embedding change
        try:
            self.maintained(MERGE)
        except UpmsError as error:
            self.assertEqual(error.code, "processing_deferred", error)

    def ledger(self):
        return {kind: set(self.sql(query, (self.tenant,))) for kind, query in self.LEDGER.items()}

    def retained(self, seen, expected, month):
        """No release, processing record, ancestry edge or tombstone is removed without a request:
        both what the test tracked itself and everything seen before must still be there."""
        current = self.ledger()
        for kind in self.LEDGER:
            self.assertTrue(seen[kind] <= current[kind], ("T97 retention", month, kind, len(seen[kind] - current[kind])))
        releases = {row[0] for row in current["release"]}
        outputs = {row[0] for row in self.sql("SELECT output_ref FROM canonical.processing WHERE tenant_id = %s",
                                                (self.tenant,))}
        edges = {(child, parent) for child, parent, _ in current["ancestry"]}
        blocked = {row[0] for row in self.sql("SELECT request_id FROM canonical.tombstone WHERE tenant_id = %s",
                                                (self.tenant,))}
        for kind, missing in (("release", expected["release"] - releases),
                              ("processing", expected["processing"] - outputs),
                              ("ancestry", expected["ancestry"] - edges),
                              ("tombstone", expected["tombstone"] - blocked)):
            self.assertEqual(len(missing), 0, ("T97 retention", month, kind))   # counts only: no identifiers in logs
        return current

    def test_T97_accelerated_pilot_year_removes_nothing_unrequested_and_reports_growth_by_month(self):
        """A year at an injected clock: each month's workload and maintenance run at that month's
        simulated time, so records made in January are eleven months old to every December owner.
        The default is a year of 2,400 events without the burst, so partial for T97."""
        from upms import backup

        year = sizing.size("UPMS_T97_EVENTS", 2_400, 100_000)
        burst = sizing.size("UPMS_T97_BURST", 0, 1_000)
        phase = sizing.Phases("T97", base.cluster(), self.root)
        self.built = set()
        expected = {"release": set(), "processing": self.built, "ancestry": set(), "tombstone": set()}
        owner = self.connection("cli")
        seen = self.ledger()
        growth = {}
        requested = 0
        store_clock = patch.object(self.inst.store, "clock", self.wall)
        archive_clock = patch.object(backup, "_now", lambda: datetime.fromtimestamp(self.wall(), timezone.utc))
        with store_clock, archive_clock:
            for month in range(1, 13):
                arrivals = year // 12 + (month <= year % 12)
                # D-128: 1% deleted, 0.5% corrected or redacted in turn, each rounded down. The first
                # three events serve the citing, reading and searching below.
                changed = range(3, 3 + arrivals // 200)
                deleted = range(changed.stop, changed.stop + arrivals // 100)
                burst_events = range(deleted.stop, deleted.stop + (burst if month == 7 else 0))
                self.assertLessEqual(burst_events.stop, arrivals, "the burst needs that many other events")
                requested += len(deleted) + len(burst_events)
                with phase(f"month {month}", arrivals=arrivals) as facts:
                    clock = time.monotonic()

                    def lap(name):
                        nonlocal clock
                        facts[name], clock = round(time.monotonic() - clock, 1), time.monotonic()

                    self.at(datetime(2031, month, 1, tzinfo=timezone.utc))
                    start = self.sql("SELECT coalesce(max(commit_position), 0) FROM canonical.record"
                                     " WHERE tenant_id = %s", (self.tenant,))[0][0]
                    texts = [f"Synthetic pilot month {month} event {k} {word()}." for k in range(arrivals)]
                    events = [self.put(text) for text in texts]
                    lap("capture")
                    self.keep_up()           # indexing and embedding keep up within the month (D4 §9.2)
                    lap("index")
                    rendering = self.applied_rendering(events[0])
                    expected["ancestry"].add((rendering, events[0]))      # its edit links the source
                    self.own(f"Synthetic month {month} note citing an event.",
                             declarations=[{"kind": "referent", "mention": "event", "referent_ref": events[1]}])
                    reply = self.send(self.mcp, "expand", revision=events[2], task_ref=f"pilot-{month}")
                    expected["release"].add(json.loads(reply["result"])["release_record_ref"])
                    envelope, result, _ = self.search(query_text=texts[2].split()[6].rstrip("."),
                                                      task_ref=f"pilot-{month}")
                    self.assertIsNotNone(result, (month, envelope["status"], envelope.get("recovery_unavailable"),
                                                  envelope["bounds"], envelope["error"]))
                    expected["release"].add(result["release_record_ref"])
                    lap("read")
                    self.at(datetime(2031, month, 8, tzinfo=timezone.utc))
                    for turn, k in enumerate(changed, month):
                        if turn % 2:
                            self.applied("correct", events[k], conn=self.owner,
                                         replacement=f"Synthetic correction {month}.")
                        else:
                            self.applied("redact", events[k], conn=self.owner,
                                         remove_spans=[{"byte_start": 0, "byte_end": 9}])
                    for number, k in enumerate(deleted, 1):       # spread over the days 8 to 20
                        self.at(datetime(2031, month, 8, tzinfo=timezone.utc)
                                + timedelta(days=12) * number / len(deleted))
                        identity = self.drop([events[k]], self.owner)["deletion_id"]
                        expected["tombstone"].add(identity)
                        self.finish_purge(identity)
                    lap("lifecycle")
                    if burst_events:
                        facts["burst"] = self.burst([events[k] for k in burst_events], expected)
                        lap("burst_total")
                    self.at(datetime(2031, month, 28, tzinfo=timezone.utc))
                    self.maintenance(month)
                    lap("maintenance")
                    end = self.sql("SELECT coalesce(max(commit_position), 0) FROM canonical.record"
                                   " WHERE tenant_id = %s", (self.tenant,))[0][0]
                    # Expected growth by commit position, not by the time the report groups on.
                    growth[f"2031-{month:02d}"] = self.sql(
                        "SELECT count(*), coalesce(sum(e.payload_bytes), 0) FROM canonical.record r"
                        " LEFT JOIN canonical.event e USING (tenant_id, revision_id)"
                        " WHERE r.tenant_id = %s AND r.commit_position > %s AND r.commit_position <= %s",
                        (self.tenant, start, end))[0]
                    gone = {*changed, *deleted, *burst_events}
                    live = sum(len(text.encode()) for k, text in enumerate(texts) if k not in gone)
                    self.assertGreaterEqual(growth[f"2031-{month:02d}"][1], live)
                    seen = self.retained(seen, expected, month)
                    lap("check")
            # The year has passed for every owner: one more round of maintenance in the next January.
            self.at(datetime(2032, 1, 15, tzinfo=timezone.utc))
            self.maintenance(13)
            seen = self.retained(seen, expected, 13)
        self.assertTrue(all(seen.values()))
        self.assertEqual(len(expected["tombstone"]), requested)
        reported = {row["month"]: (row["records"], row["retained_payload_bytes"])
                    for row in self.ok(owner, "status")["storage_growth_by_month"]}
        self.assertEqual({month: reported.get(month) for month in growth}, growth)

    def burst(self, targets, expected):
        """Deletion requests inside one simulated hour, of events indexed earlier that month; every one
        reaches purged_live."""
        started = time.monotonic()
        hour = datetime(2031, 7, 22, 9, tzinfo=timezone.utc)
        self.at(hour)
        identities = [self.drop([target], self.owner)["deletion_id"] for target in targets]
        requested = time.monotonic()
        first, last = self.sql("SELECT min(committed_at), max(committed_at) FROM canonical.deletion"
                               " WHERE tenant_id = %s AND deletion_id = ANY(%s)", (self.tenant, identities))[0]
        self.assertGreaterEqual(first, hour)
        self.assertLess(last - hour, timedelta(hours=1))
        for identity in identities:
            self.finish_purge(identity)
        expected["tombstone"].update(identities)
        return {"requests": round(requested - started, 1), "purge": round(time.monotonic() - requested, 1)}


class DiscoverEnvironment(EnvironmentFixture):
    PREFIX = 240

    def capture(self, payload):
        from upms import capture

        out = capture.capture_direct(self.inst.committer, self.inst.store, principal=self.ids["owner"],
                                     scope=self.scope, request_id=new_id(), text=payload)
        self.assertEqual(out.outcome, "committed")
        return out.result["revision_id"]

    def discover(self, **args):
        out = self.send(self.mcp, "discover", **args)
        env = self.envelope(out)
        self.assertIsNone(env["error"], env)
        return env, json.loads(out["result"]), out["content"]

    def test_T159_discover_over_the_seeded_environment_prefix_then_narrow_twice(self):
        """T159 over F-ENV (the seeded generator), each record placed in one of six months; every seventh
        is embargoed, so it must not be counted. The default takes the first 240 of the 100,000 records."""
        from datetime import datetime, timezone
        from .fenv8c import f_env

        part = sizing.f_env_part("UPMS_T159_F_ENV_LIMIT", self.PREFIX)
        phase = sizing.Phases("T159", base.cluster(), self.root)
        oracle = {}
        with phase("build the store", records=part["limit"]):
            for ordinal, payload in f_env(**part):
                revision = self.capture(payload)
                month = 1 + ordinal % 6
                for table in ("record", "span"):
                    self.sql(f"UPDATE canonical.{table} SET committed_at = %s WHERE revision_id = %s",
                             (datetime(2030, month, 10, tzinfo=timezone.utc), revision))
                if ordinal % 7 == 6:
                    self.embargo(revision)
                    continue
                key = f"2030-{month:02d}"
                oracle[key] = oracle.get(key, 0) + 1
        self.build()
        window = {"time": {"from": "2030-01-01T00:00:00+00:00", "to": "2030-12-31T00:00:00+00:00"}}
        with phase("discover") as facts:
            env, found, text = self.discover(filters=window)
            cells = list(found["counts"])
            page, facts["pages"] = found, 1
            while page["continuation_token"]:
                _, page, _ = self.discover(continuation_token=page["continuation_token"])
                cells.extend(page["counts"])
                facts["pages"] += 1
        self.assertEqual({cell["month"]: cell["count"]["value"] for cell in cells if cell["kind"] == "event"}, oracle)
        for cell in cells:
            self.assertEqual((cell["scope"], cell["count"]["unit"], cell["count"]["status"]),
                             (self.scope, "record", "exact"))
        self.assertTrue(found["snapshot"])
        self.assertEqual(found["unknown_structure"]["unit"], "span")
        self.assertGreater(found["unknown_structure"]["value"], 0)    # the mixed spans
        self.assertEqual(found["proposals"], [])
        self.assertEqual(found["similarity"], {"status": "not_evaluated", "reason": "no_query_text", "k": 0})
        self.assertEqual(found["hub_orientation"], {"served_by": "upms_get_overview"})
        self.assertIn("upms_get_overview", text)
        # Narrow twice: a topic, then its first quarter.
        with phase("index") as facts:
            facts.update(self.catch_up())
        with phase("narrow once"):
            env, first, _ = self.search(query_text="alpha", filters=window, refines_plan=found["plan_ref"])
        self.assertIsNone(env["error"])
        self.assertEqual(first["coverage"]["execution"]["refines_plan"], found["plan_ref"])
        quarter = {"time": {"from": "2030-01-01T00:00:00+00:00", "to": "2030-03-31T00:00:00+00:00"}}
        with phase("narrow twice"):
            _, second, _ = self.search(query_text="alpha", filters=quarter, refines_plan=first["plan_ref"])
        execution = second["coverage"]["execution"]
        self.assertEqual(execution["refines_plan"], first["plan_ref"])
        unexplored = execution["unexplored"]
        # The final answer lists the parts left unexplored, with their sizes, against the root plan.
        self.assertEqual(unexplored["root_plan"], found["plan_ref"])
        later = {month: count for month, count in oracle.items() if month > "2030-03"}
        self.assertEqual({cell["month"]: cell["size"]["value"] for cell in unexplored["cells"]}, later)
        self.assertTrue(all(cell["size"]["unit"] == "record" for cell in unexplored["cells"]))
        self.assertEqual(sum(part["size"]["value"] for part in unexplored["by_scope_kind"]), sum(later.values()))

    def test_T159_a_search_within_the_permitted_indexing_delta_is_answerable(self):
        from .fenv8c import f_env

        for _, payload in f_env(limit=self.PREFIX):
            self.capture(payload)
        self.build()                                    # one job: BATCH_SPANS spans, the rest in the delta
        pending = self.ok(self.connection("cli"), "status")["coverage"]["unindexed_spans"]["E1"]
        self.assertLess(pending, 10_000)
        self.assertGreater(pending, 0)
        env, result, _ = self.search(query_text="alpha", consequence_class="decision_basis", page_size=1)
        self.assertIsNone(env.get("recovery_unavailable"), env)
        self.assertIsNotNone(result)


class NodeLossEvidence(test_skeleton.SessionCase):
    """W-28 (evidence 1.79; D4 §24 R-10): on a one-node instance, `upms status` and the protection record that
    the study's `protection-evidence` program emits both leave the node-loss row unclaimed. The record's whole
    claim tuple is generated from the observed protection object; caller prose stays in `caller_input`."""

    CLAIM = ("subject", "property", "oracle", "result", "limitations")
    # The claim tuple generated for the one-node `upms status` protection object and a passing case.
    ONE_NODE = ("deployment protection, `upms status` would-lose row none",
                "Without a synchronized data replica, node-loss durability is not claimed (D4 §24 R-10)",
                "`upms status` protection object: would-lose row none, replica_synchronized false", "pass",
                ["Node-loss durability is not claimed: `upms status` reports the would-lose row none, with no "
                 "synchronized data replica."])

    def emit(self, root, name, **fields):
        """Run the protection record producer as its command line does; (exit code, emitted record or failure)."""
        packet = {"result": "pass", "build_hashes": {}, "profile_revision": "p", "configuration_revision": "c",
                  "fixture_seeds": [], "mutants": {"claim_shown": "killed"}, "executed": True,
                  "failpoint_fired": None, **fields}
        source, run = Path(root) / f"{name}.json", Path(root) / name
        source.write_text(json.dumps(packet))
        with patch("sys.stderr", io.StringIO()):
            code = study.main(["protection-evidence", str(source), str(run)])
        emitted = run / ("result.json" if code == 0 else "failure.json")
        self.assertFalse((run / ("failure.json" if code == 0 else "result.json")).exists())
        return code, json.loads(emitted.read_text())

    def claim(self, record):
        return tuple(record[field] for field in self.CLAIM)

    def one_node_protection(self):
        self.assertIsNone(self.inst.replica)                    # one node: no data replica is bound
        protection = self.ok(self.connection("cli"), "status")["protection"]
        self.assertEqual((protection["configured_replica"], protection["replica_synchronized"],
                          protection["would_lose"]["row"]), (False, False, "none"))
        return protection

    def test_W28_one_node_status_and_emitted_record_leave_node_loss_unclaimed(self):
        from tools.study.records import protection_claim

        protection = self.one_node_protection()
        with tempfile.TemporaryDirectory() as root:
            code, record = self.emit(root, "observed", protection=protection)
            self.assertEqual(code, 0)
            self.assertEqual((record["protection_row"], record["node_loss_durability"]),
                             (protection["would_lose"]["row"], "unclaimed"))
            self.assertEqual((record["kind"], self.claim(record)), ("protection", self.ONE_NODE))
            self.assertEqual(protection_claim(record), ("unclaimed", "none"))
            # Controls: a failed case keeps its failed result, a case whose mutant survived is a gap; both unclaimed.
            for name, change, result in (("failed", {"result": "fail"}, "fail"),
                                         ("gap", {"mutants": {"claim_shown": "survived"}}, "gap")):
                with self.subTest(control=name):
                    code, other = self.emit(root, name, protection=protection, **change)
                    self.assertEqual((code, other["result"], other["node_loss_durability"]), (0, result, "unclaimed"))
                    self.assertEqual(self.claim(other), (*self.ONE_NODE[:3], result, self.ONE_NODE[4]))

    def test_W28_paraphrased_claim_refused_and_truthful_limitation_kept(self):
        """Astra's third-round counterexamples (F-A16C8T-01), through the command line."""
        protection = self.one_node_protection()
        with tempfile.TemporaryDirectory() as root:
            # 1: an affirmative paraphrase as the property, result pass. The producer takes no subject or property.
            for field in ("property", "subject"):
                with self.subTest(field=field):
                    code, failure = self.emit(root, f"paraphrase-{field}", protection=protection, result="pass",
                                              **{field: "Acknowledged commits survive destruction of the primary machine"})
                    self.assertEqual((code, failure.get("error_type")), (1, "TypeError"), field)
            # 2: the truthful limitation is kept as written, attributed to its caller; the claim is unchanged.
            limitation = ["Node-loss durability is not claimed"]
            code, record = self.emit(root, "limitation", protection=protection, limitations=limitation)
            self.assertEqual((code, record.get("caller_input", {}).get("limitations"),
                              record.get("node_loss_durability"), record.get("result")),
                             (0, limitation, "unclaimed", "pass"))
            self.assertEqual(self.claim(record), self.ONE_NODE)

    def caller_text_outside_claim(self, root, field, text):
        """Astra's fourth-round counterexample through `field`: the passing one-node record's claim tuple is the
        generated one, and the caller's affirmative text appears only in `caller_input`, attributed."""
        code, record = self.emit(root, field, protection=self.one_node_protection(),
                                 **{field: [text] if field == "limitations" else text})
        self.assertEqual((code, record["result"], record["node_loss_durability"]), (0, "pass", "unclaimed"))
        self.assertEqual(record["caller_input"], {
            "attribution": "caller-supplied text, not validated and not part of this record's claim",
            "oracle": text if field == "oracle" else None, "limitations": [text] if field == "limitations" else None})
        return record

    def test_W28_caller_oracle_claim_stays_outside_the_claim_tuple(self):
        """F-A16C8Q-01, counterexample 1 (`oracle`), through the command line."""
        text = "The drill confirmed that every acknowledged commit survives destruction of the primary machine"
        with tempfile.TemporaryDirectory() as root:
            record = self.caller_text_outside_claim(root, "oracle", text)
            self.assertEqual(self.claim(record), self.ONE_NODE)
            self.assertNotIn(text, json.dumps(self.claim(record)))

    def test_W28_caller_limitation_claim_stays_outside_the_claim_tuple(self):
        """F-A16C8Q-01, counterexample 2 (`limitations`), through the command line."""
        text = "Protection covers destruction of the primary machine without losing acknowledged commits"
        with tempfile.TemporaryDirectory() as root:
            record = self.caller_text_outside_claim(root, "limitations", text)
            self.assertEqual(self.claim(record), self.ONE_NODE)
            self.assertNotIn(text, json.dumps(self.claim(record)))
