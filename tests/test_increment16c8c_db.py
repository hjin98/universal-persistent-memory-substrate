"""Increment 16c-8c: accounting (T17, CM-1, V-60, X21, X24) and workload (X25, T155, T168, X6, T97, T159)
rows, through the real owners. Time is injected; no test sleeps."""
from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import time
import unittest
from collections import Counter
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from itertools import combinations_with_replacement, product
from threading import Barrier, Event, Lock
from types import SimpleNamespace
from unittest.mock import Mock, patch

import psycopg

from upms import (archive, authz, borders, capture, coordination, delivery, embedding, index_jobs, lang, overview, reads, release,
                  resources, search, tokens)
from upms.client import IndexClient
from upms.db.serving import connect
from upms.errors import UpmsError
from upms.ids import new_id

from . import base, sizing, test_increment11e_db, test_increment16c6a_db, test_restore_assembly, test_skeleton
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
                memory = sum(2 * case.sizer.count(json.dumps(text, ensure_ascii=False))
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
        # D4 §10.8 with Amendment 6 point 2 (D-216) and Amendment 9, A7 (D-220): explain_access gives its
        # answer inside the envelope and states its layer whenever that answer is there.
        layer = served_layer(operation, args.get("detail")) if operation in LAYERS else None
        answered = parts or operation == "explain_access" and env["result"] is not None
        case.assertEqual(env["detail"], layer if answered else None, (operation, args))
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
            setup = Tap(self, tap.server, tap.out, tap.conn, "setup-" + new_id(), tap.stamp)
            first = next(tagged)
            self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[%s] WHERE revision_id = %s", (tag, first))
            env, body = setup.call("delete_preview", {"targets": {"plan": {"tag": tag}}, "request_id": new_id()},
                                 known=RECALL)
            self.assertIsNone(env["error"])
            self.assertIsNotNone(body)
            self.assertIn("confirmation_token", body)
            self.assertEqual(setup.accounted(), (setup.spent, setup.envelopes))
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
                            args = make()
                            tap.leave(left)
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
                late = self.call(op="redact", event_revision=second, request_id=request, **removal)
                self.assertEqual(late["error"], "barrier_deadline_failed")   # bare: its own send is not awaited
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
        # Each preview below has a target of its own, so that its token can be confirmed beside the others.
        single = [self.own(f"Synthetic single preview {index}.", tap.conn) for index in range(5)]
        self.build()
        lanes = [self.mcp_server() for _ in range(4)]
        for _, _, peer in lanes:
            peer.session_id = tap.conn.session_id
        calls = [("search", {"query_text": stamp, "consequence_class": "recall", "page_size": 2}, 4000, "recall"),
                 ("expand", {"revision": revision}, RECALL, None),
                 ("get_evidence", {"item": revision}, RECALL, None),
                 ("discover", {}, 1500, None)]
        # A stale confirmation is itself a result producer. Race two exact retries and a first one with reads.
        # Everything the session writes is written before the reads: it descends from what the session was given.
        deletion = self.drop([self.own("Synthetic concurrent deletion status.", tap.conn)], tap.conn)["deletion_id"]
        effects, given, completed = {}, {}, {}
        stale, written = [], []                             # confirmations of a target set that has changed
        for index in range(8):
            target = self.own(f"Synthetic concurrent deletion preview {index}.", tap.conn)
            tap.leave(ALLOWANCE)
            _, preview = tap.call("delete_preview", {"targets": [target], "request_id": new_id()}, known=RECALL)
            copy = self.applied_rendering(target, tap.conn)
            stale.append({"confirmation_token": preview["confirmation_token"], "request_id": new_id()})
            # What the session writes after a target descends from it, so a deletion of one set changes only the
            # sets before it: they are used, and at the end confirmed, from the first one on.
            effects[stale[-1]["request_id"]] = {(target, "target"), (copy, "derived")}
            written.append((stale[-1]["request_id"], target, copy))
        for index, (request, *_) in enumerate(written):
            effects[request] |= {(ref, "authored_descendant") for _, *refs in written[index + 1:] for ref in refs}

        def own_answer(operation, args, env, data):
            """The producer answered, and with what this very call asked for. Each token it completed is kept."""
            self.assertNotEqual(env["status"], "budget_limited", operation)
            confirms = operation == "delete_confirm"
            self.assertEqual(env["error"], {"error": "preview_changed"} if confirms else None, operation)
            shown = env["result"] if operation == "explain_access" else data
            self.assertIsNotNone(shown, operation)
            if operation in own:
                self.assertIn(own[operation], json.dumps(shown), operation)
            if operation in ("delete_confirm", "delete_preview"):
                request = args["request_id"]
                self.assertEqual(shown["status"], "preview_changed" if confirms else "preview")
                self.assertCountEqual([(item["revision_id"], item["effect"]) for item in shown["items"]],
                                      effects[request])
                self.assertEqual(shown["total"], len(effects[request]))
                # The same request gets its own result again, and no other request gets it.
                self.assertEqual(given.setdefault(request, shown["result_id"]), shown["result_id"])
                self.assertEqual(len(set(given.values())), len(given))
                self.assertTrue(shown.get("confirmation_token"), operation)     # the page completes the preview
                completed.setdefault(request, []).append(shown["confirmation_token"])

        def preview():
            asked = {"targets": [single.pop()], "request_id": new_id()}
            effects[asked["request_id"]] = {(asked["targets"][0], "target")}
            return asked

        pair = []

        def repeated():
            """Two calls in a row make one request. In a batch they race, and neither had an answer before."""
            pair.extend([] if pair else [stale.pop(0)] * 2)
            return pair.pop()

        calls.extend([("delete_confirm", repeated, RECALL, None)] * 2 + [
            ("delete_confirm", lambda: stale.pop(0), RECALL, None)])
        for _ in range(3):
            lane = self.mcp_server()
            lane[2].session_id = tap.conn.session_id
            lanes.append(lane)
        # The other result producers of T17: the remaining reads, a key offer, a preview, the state of a
        # deletion and a result returned on retry.
        kept = preview()
        others = [("get_context", {}, 1500, None),
                  ("get_overview", {}, 1500, None),
                  ("get_history", {"logical_id": self.logical(revision)}, RECALL, None),
                  ("explain_access", {"target": revision}, 0, None),
                  ("record_coordination", lambda: {"kind": "commitment", "key": "offer " + word(), "value": stamp,
                                                   "declarations": NONE, "request_id": new_id()}, RECALL, None),
                  ("delete_preview", preview, RECALL, None),
                  ("delete_preview", kept, RECALL, None),
                  ("deletion_status", {"deletion_id": deletion}, RECALL, None)]
        own = {"search": stamp, "expand": revision, "get_evidence": self.logical(revision), "get_history": revision,
               "discover": '"result_kind": "discover"', "get_context": '"lines"', "get_overview": '"lines"',
               "explain_access": "own_record", "record_coordination": '"offer_id"', "deletion_status": deletion}
        self.enterContext(patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK))
        while len(lanes) < len(others):
            lane = self.mcp_server()
            lane[2].session_id = tap.conn.session_id
            lanes.append(lane)
        before = self.sql("SELECT count(*) FROM canonical.deletion")
        sizes = {}
        for operation, args, known, cls in calls + others:
            args = args() if callable(args) else args
            tap.leave(ALLOWANCE)
            env, data = tap.call(operation, args, known=known, consequence=cls)
            own_answer(operation, args, env, data)
            size = env["sizes"]["content_ref"] + env["sizes"].get("structure_ref", 0)
            sizes[operation] = max(size, sizes.get(operation, 0))       # the confirmations show sets of several sizes
            (self.assertGreater if known else self.assertEqual)(sizes[operation], 0)
        for batch in (calls[:4], calls, others):
            total = sum(sizes[operation] for operation, *_ in batch)
            # get_context and get_overview fit themselves to what is left, so among the others only an amount
            # below every fixed answer is sure to limit one.
            low = sizes["get_history"] // 2 if batch is others else max(sizes.values()) - 1
            for left in (total + 200, total // 2, low):
                with self.subTest(width=len(batch), left=left):
                    asked = [args() if callable(args) else args for _, args, *_ in batch]
                    tap.leave(left)
                    spent = tap.spent
                    barrier = Barrier(len(batch))

                    def run(lane, call, args):
                        operation, _, known, cls = call
                        barrier.wait(timeout=10)
                        return tap.call(operation, args, known=known, consequence=cls, server=lane[:2], concurrent=True)

                    with ThreadPoolExecutor(max_workers=len(batch)) as pool:
                        futures = [pool.submit(run, lane, call, args) for lane, call, args in zip(lanes, batch, asked)]
                        answers = [future.result(timeout=60) for future in futures]
                    results = [env for env, _ in answers]
                    self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion"), before)
                    released = tap.spent - spent
                    self.assertLessEqual(released, left)
                    limited = [env for env in results if env["status"] == "budget_limited"]
                    for (operation, *_), args, (env, data) in zip(batch, asked, answers):
                        if left > total or env["status"] == "complete" or (data or {}).get("confirmation_token"):
                            own_answer(operation, args, env, data)
                    if left <= total:
                        if batch is not others or left == low:
                            self.assertTrue(limited)
                        for (operation, *_), (env, data) in zip(batch, answers):
                            if env["status"] == "budget_limited" and env["content_parts"]:
                                # A view or an offer: the notice alone, without a row (Amendment 16, Text C).
                                self.assertIn(operation, ("get_context", "get_overview", "record_coordination"))
                                page = data.get("key_offer", data)
                                self.assertEqual(page.get("lines", page.get("similar_open_records")), [])
                                self.assertIn(coordination.STATUS_NOTICE, page["notice"])
        # D4 §12.6: every token confirms what its own preview showed, here with nothing beside it. The first token of a
        # preview deletes. Another one of the same preview is still judged, and answers with that same deletion.
        self.assertGreaterEqual(len(completed), 7)          # a pair, a first one and a preview, alone and in a batch; `kept`
        deletions = {}
        for request in sorted(completed, key=list(effects).index):
            for token in completed[request]:
                tap.leave(ALLOWANCE)
                # A receipt: the envelope alone (D4 §10.10).
                env, _ = tap.call("delete_confirm", {"confirmation_token": token, "request_id": new_id()}, known=0)
                self.assertIsNone(env["error"])
                deletion = env["result"]["deletion_id"]
                self.assertEqual((env["result"]["status"], deletions.setdefault(request, deletion)),
                                 ("serving_blocked", deletion))
            self.assertEqual({ref for ref, in self.sql("SELECT revision_id FROM canonical.deletion_unit WHERE"
                                                       " deletion_id = %s", (deletion,))},
                             {ref for ref, effect in effects[request] if effect != "authored_descendant"})
        self.assertEqual(len(set(deletions.values())), len(completed))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion"), [(before[0][0] + len(completed),)])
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
        hub_text, hit_text = self.split_rendering(rendering)
        self.assertEqual((len(hub_text), len(hit_text)), (len(body["lines"]), len(body["retrieval"]["items"])))
        hub = [_json_size(self.sizer, line) + self.sizer.count(text) for line, text in zip(body["lines"], hub_text)]
        hits = [_json_size(self.sizer, item) + self.sizer.count(text)
                for item, text in zip(body["retrieval"]["items"], hit_text)]
        # What the two components share: the bound less the response's fixed part, by this count.
        room = bound - (env["sizes"]["content_ref"] - sum(hub) - sum(hits))
        return body, hub, hits, room

    @staticmethod
    def split_rendering(rendering):
        lines = rendering.splitlines()
        cut = next(i for i, line in enumerate(lines) if line.startswith("Retrieval:"))
        return ([line for line in lines[:cut] if line.startswith("[")],
                [line for line in lines[cut + 1:] if line != borders.NOTICE])

    @staticmethod
    def note(measured, size, parts):
        """Keep a request's measurements from its fixed part on: the page without a hub line or a hit. The
        packer first tries whether its first rows need a shorter form; those trials are not packed pages."""
        if parts is not None:
            page = json.loads(parts[0])
            if not page["lines"] and not page["retrieval"]["items"]:
                measured.clear()
        measured.append((size, parts))

    def task(self, conn, objective, *, task_ref=None):
        task = task_ref or "context-" + word()
        values = {**fields(task), "objective": objective, "decision_refs": [], "obligation_refs": [],
                  "artifact_refs": [], "confirmed_work": [], "blockers": [], "open_questions": [], "next_steps": []}
        self.assertIsNone(self.checkpoint(values, conn, declarations=NONE)["error"])
        return task

    def compact_hub_handles(self, *namespaces):
        # Use legal, distinct examples of the opaque identifiers whose spelling
        # costs less under the pinned tokenizer. The test still counts both wire forms.
        original = overview.Projection.token

        def token(state, namespace, identity):
            value = original(state, namespace, identity)
            return "a" * 24 + value[-8:] if namespace in namespaces else value

        return patch.object(overview.Projection, "token", token)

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
        self.build()                    # a note that waits can add the sentence on open borders: room for a line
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
                # The hit that no longer fits can be some tokens larger than those shown: ids and words are random.
                self.assertGreater(min(hits), 64)
                self.assertGreater(sum(hits), min(room * 3 // 4, room - hub[0]) - max(hits) - 16)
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
        one hit longer than the shortest excerpt (a packer that shortens it differs; F-S16CM-05).
        The two-hit case uses token-cheap handle values. The long-hit case uses ordinary handles."""
        import math
        from upms import backup, reads
        from upms.search import EXCERPT_TOKENS

        # An instance whose backups are in order has no warning (D4 §14.5). With that line two hits, a
        # checkpoint and one more hub line fill the page to within a few tokens of random identities.
        quiet = patch.object(backup, "protection", return_value={"l0_line": None})
        quiet.start()
        self.addCleanup(quiet.stop)
        server, out, conn = self.mcp_server()
        single, tail = word(), word()
        self.put(f"Synthetic {single} retrieval source, " + " ".join(
            f"with clause {i} about the fixture" for i in range(5)) + f" and a closing {tail}.")
        owner = self.connection("cli")
        long = self.task(owner, single)
        for attempt in range(12):
            # Short, so that a reused line fits beside both. The tokens of the random identities can still
            # take its room; then other notes are tried.
            pair = word("q")[:6]
            for _ in range(2):
                self.put(pair)
            self.build()
            self.build(tier="A")    # so that the page need not name this scope as unbuilt: room for the line below
            short = self.task(owner, pair, task_ref=pair)
            for index in range(40):
                self.put(f"Synthetic hub change {index} {word()} recorded after the checkpoints.")
            self.build()                # as above: no sentence on open borders
            # The grant change supplies a short, authorized row with no record span.
            grant = self.revise(session=conn.session_id, current=attempt, read=True)
            self.assertEqual(grant["result"]["outcome"], "committed")
            with self.compact_hub_handles("Change", "grant-change", "Task checkpoint"):
                tried = [self.context(server, out, short, layer) for layer in ("index", "excerpt")]
            # Two requests of one task differ by a few tokens: the line must fit with that to spare.
            if all(sum(hub) > max(room // 4, hub[0]) and room - sum(hub) - sum(hits) > 16
                   for _, hub, hits, room in tried):
                break
        tasks = {"two short hits": (short, 2), "one long hit": (long, 1)}
        native, measured, surplus = reads.page_size, [], [0]

        def inflated(sizer, parts):
            # Every page measured after the fixed part carries the surplus.
            size = native(sizer, parts)
            self.note(measured, size, parts)
            page = json.loads(measured[0][1][0])
            if len(measured) > 1 and not page["lines"] and not page["retrieval"]["items"]:
                size += surplus[0]
                measured[-1] = size, parts
            return size

        def split(parts):
            return self.split_rendering(parts[1])

        for case, (task, count) in tasks.items():
            for layer in ("index", "excerpt"):
                handles = (self.compact_hub_handles("Change", "grant-change", "Task checkpoint")
                           if count == 2 else nullcontext())
                with self.subTest(case=case, layer=layer), handles:
                    surplus[0] = 0
                    measured.clear()
                    with patch.object(reads, "page_size", inflated):
                        plain, plain_hub, plain_hits, plain_room = self.context(server, out, task, layer)
                    self.assertNotIn("starting_checkpoint", json.loads(measured[0][1][0]),
                                     "the fixed part names a start whose own row the page carries")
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
        """Sol's second merged-tip review, run list 2: the pinned tokenizer, no injected size. The
        change rows use token-cheap handle values so one can fit beside both hits. A row's
        estimate leaves out its separators in the page, so a packed page can measure over the bound
        when the hub has reused retrieval's unused share. The sweep finds such a request; within it
        only reused hub lines leave, the hits stay as first packed, and the sent hub is a prefix of
        the first packed one. The continuation then starts with the first line that left."""
        from upms import backup, reads

        # The sweep below makes many get_context calls on one task; the task's returned-content
        # allowance (a fixture value, reset by setUp) must not end it before an overflow is found.
        self.inst.delivery.initial_allowance = 10 ** 9
        quiet = patch.object(backup, "protection", return_value={"l0_line": None})
        quiet.start()
        self.addCleanup(quiet.stop)
        handles = self.compact_hub_handles("Change", "grant-change")
        handles.start()
        self.addCleanup(handles.stop)
        server, out, conn = self.mcp_server()
        native, measured = reads.page_size, []

        def recorded(sizer, parts):
            size = native(sizer, parts)
            self.note(measured, size, parts)
            return size

        def split(parts):
            return self.split_rendering(parts[1])

        found, tried = None, []
        # A page overflows by a few tokens where one more line just fits its estimate. Whether it does
        # depends on the random words, so a sweep that finds nothing starts again with other words.
        for attempt in range(8):
            needle = word("q")[:6]                      # short: a reused line needs the room
            for index in range(2):
                self.put(f"{needle} {index}.")
            self.build()
            self.build(tier="A")
            task = self.task(self.connection("cli"), needle, task_ref=needle)
            for index in range(60):
                self.put(f"Synthetic hub change {index} {word()} recorded after the checkpoint.")
            grant = self.revise(session=conn.session_id, current=attempt, read=True)    # a short row
            self.assertEqual(grant["result"]["outcome"], "committed")
            for bound in range(1500, 1300, -1):         # more than a line: the last reused one leaves within it
                measured.clear()
                with patch.object(reads, "page_size", recorded):
                    body, hub, hits, room = self.context(server, out, task, "index", bound)
                sizes = [size for size, _parts in measured[1:]]
                tried.append((bound, sizes[:3]))
                if not sizes or sizes[0] <= bound:
                    continue
                first = measured[1][1]
                first_hub, first_hits = split(first)
                first_lines = json.loads(first[0])["lines"]
                first_sizes = [_json_size(self.sizer, line) + self.sizer.count(text)
                               for line, text in zip(first_lines, first_hub)]
                if first_hits and len(first_sizes) > 1 and sum(first_sizes) > max(room // 4, first_sizes[0]):
                    found = bound, body, hub, hits, room, list(measured)
                    break
            if found:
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
        following_hub, _ = self.split_rendering(rendering)
        self.assertEqual(following_hub[0], first_hub[len(sent_hub)])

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
        # With the recorded author in its index fields, the checkpoint exceeds one quarter
        # of the default page's remaining room at both layers. Assert that precondition below.
        for layer in ("excerpt", "index"):
            with self.subTest(layer=layer):
                measured = []
                page_size = overview.reads.page_size

                def measure(sizer, parts):
                    size = page_size(sizer, parts)
                    self.note(measured, size, parts)
                    return size

                with patch.object(overview.reads, "page_size", measure):
                    body, hub, hits, room = self.context(server, out, task, layer)
                self.assertEqual(body["lines"][0]["kind"], "task_checkpoint")
                self.assertGreater(hub[0], room // 4)              # the oversized checkpoint
                self.assertEqual(len(hits), 1)                      # every hit placed
                self.assertEqual(body["retrieval"]["omitted"], 0)
                self.assertLessEqual(sum(hub) + sum(hits), room)
                self.assertIsNotNone(body["continuation_token"])   # hub lines remain
                # Further hub lines came in and the continuation starts with the waiting row.
                self.assertGreater(len(hub), 1, (room, hub, hits))
                waiting, waiting_hub, waiting_hits, _ = self.context(
                    server, out, task, layer, continuation=body["continuation_token"])
                self.assertEqual(waiting_hits, [])
                self.assertGreater(len(waiting_hub), 0)
                measured = [(json.loads(parts[0]), size) for size, parts in measured if parts is not None]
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

    def test_X21_a_large_hub_takes_its_quarter_and_no_more_in_the_packer(self):
        rows = [overview.Line(f"line-{i}", "Hub fixture", "scope", {"value": "small hub"}, ()) for i in range(80)]
        hit = {"revision_ref": "target", "selected_span": {"span": ["target", 0]},
               "source_classes": ["A"], "attribution": {"channel": "direct_entry", "witness": "owner"},
               "excerpt": "short", "exact_facts": {"eligible_at": 1}}
        view = overview.Page([], None, None, lambda kind, *_: kind, "selection",
                             position=1, retrieval_position=1)
        result = overview.pack(
            rows, None, None, view, "excerpt", "L0", "get_context", "release", 3000, self.sizer,
            retrieval=([(hit, hit, []) for _ in range(80)], {"status": "complete"}, None))
        answer = json.loads(result.result)
        self.assertGreater(answer["retrieval"]["omitted"], 0)
        texts = result.text.split("\n")
        cut = next(i for i, line in enumerate(texts) if line.startswith("Retrieval:"))
        shown = [text for text in texts[:cut] if "[line-" in text]
        hub = [_json_size(self.sizer, line) + self.sizer.count(text)
               for line, text in zip(answer["lines"], shown, strict=True)]
        hits = sum(_json_size(self.sizer, item) for item in answer["retrieval"]["items"]) + sum(
            self.sizer.count(text) for text in texts[cut + 1:])
        room = 3000 - (self.sizer.count(result.text) + self.sizer.count(result.result) - sum(hub) - hits)
        # No checkpoint and more hits than fit: the hub has its 25 %, to within one line, and retrieval the rest.
        self.assertLessEqual(sum(hub), room // 4)
        self.assertGreater(sum(hub), room // 4 - 2 * max(hub))
        self.assertGreater(hits, room - sum(hub) - 2 * hits // len(answer["retrieval"]["items"]))

    def test_X21_retrieval_reuses_a_small_hub_share_in_the_packer(self):
        rows = [overview.Line("line-0", "Hub fixture", "scope", {"value": "small hub"}, ())]
        hit = {"revision_ref": "target", "selected_span": {"span": ["target", 0]},
               "source_classes": ["A"], "attribution": {"channel": "direct_entry", "witness": "owner"},
               "excerpt": "short", "exact_facts": {"eligible_at": 1}}
        view = overview.Page([], None, None, lambda kind, *_: kind, "selection",
                             position=1, retrieval_position=1)
        result = overview.pack(
            rows, None, None, view, "excerpt", "L0", "get_context", "release", 1500, self.sizer,
            retrieval=([(hit, hit, []) for _ in range(80)], {"status": "complete"}, None))
        answer = json.loads(result.result)
        self.assertEqual(len(answer["lines"]), 1)
        self.assertGreater(answer["retrieval"]["omitted"], 0)
        texts = result.text.split("\n")
        cut = next(i for i, line in enumerate(texts) if line.startswith("Retrieval:"))
        hub_text, = [line for line in texts if "[line-0]" in line]
        hub = _json_size(self.sizer, answer["lines"][0]) + self.sizer.count(hub_text)
        hits = sum(_json_size(self.sizer, item) for item in answer["retrieval"]["items"]) + sum(
            self.sizer.count(text) for text in texts[cut + 1:])
        room = 1500 - (self.sizer.count(result.text) + self.sizer.count(result.result) - hub - hits)
        self.assertLess(hub, room // 4)
        self.assertGreater(hits, room * 3 // 4)

    @staticmethod

    def fixed_context_rows():
        headings = ["objective", "confirmed_work", "decision_refs", "open_questions",
                    "obligation_refs", "blockers", "artifact_refs", "next_steps"]
        doc = {**{field: [] for field in headings[1:]}, "task_state": "open", "author": "owner",
               "objective": "Resume the synthetic task", "next_steps": ["Verify the last result"]}
        source = overview.Source("checkpoint-source-246813579", ("A",), ())
        checkpoint = overview.Line("checkpoint", "Task checkpoint", "scope",
                                   {"kind": "task_checkpoint", "status": "open", "time": "2026-01-01T00:00:00+00:00",
                                    "checkpoint": doc, "revision_id": source.revision, "author": doc["author"]},
                                   (source,))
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
            view = overview.Page([], None, None, opaque, "selection", position=1, retrieval_position=1,
                                 start=cursor.get("n", 0), expected=cursor.get("f"),
                                 hit_start=cursor.get("h", 0), hit_expected="h" in cursor)
            result = overview.pack(
                [checkpoint, change], None, 1, view, layer, "L0", "get_context", "release", bound, self.sizer,
                retrieval=(hits, {"status": "complete"}, None))
            self.assertLessEqual(self.sizer.count(result.result) + self.sizer.count(result.text), bound)
            return json.loads(result.result), result.text.splitlines()

        # Keep the original row margins while charging for the newly required page marks,
        # start identity and attribution. These lengths are from the fixed fixture, not the packer.
        count = self.sizer.count
        marks = count("As of: null\nPosition: snapshot\n")
        name = count(',"revision_id":"checkpoint-source-246813579"') + count(" record checkpoint-source-246813579")
        author = count(',"author":"owner"')
        for layer, bound, projection, whole in (
                ("index", 463 + marks + name + 2 * author, "headings", headings),
                ("excerpt", 530 + marks + name + author, "checkpoint", doc)):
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

    def test_p32r3_X21_other_hub_lines_wait_while_a_hit_waits(self):
        """F-B32-06, Amendment 2: beside an oversized checkpoint and one hit there is room for the other hub line,
        and not for the second hit. The same bound serves that line once no hit waits."""
        _, _, checkpoint, change, hits = self.fixed_context_rows()

        def page(layer, bound, rows, found):
            view = overview.Page([], None, None, lambda kind, *_: kind, "selection",
                                 position=1, retrieval_position=1)
            result = overview.pack(
                rows, None, 1, view, layer, "L0", "get_context", "release", bound, self.sizer,
                retrieval=(found, {"status": "complete"}, None))
            answer = json.loads(result.result)
            return (self.sizer.count(result.result) + self.sizer.count(result.text),
                    [row["handle"] for row in answer["lines"]],
                    [row["revision_ref"] for row in answer["retrieval"]["items"]])

        for layer in ("index", "excerpt"):
            with self.subTest(layer=layer):
                least = [(item, item, refs) for item, _, refs in hits]      # no hit can give room by a shorter form
                both, *_ = page(layer, 5000, [checkpoint, change], least[:1])
                self.assertGreater(page(layer, 5000, [checkpoint], least)[0], both + 40)
                bound = both + 40                                           # for the continuation token
                self.assertEqual(page(layer, bound, [checkpoint, change], least[:1])[1:],
                                 (["checkpoint", "change"], ["first-hit"]))
                self.assertEqual(page(layer, bound, [checkpoint, change], least)[1:], (["checkpoint"], ["first-hit"]))

    def test_CM6_context_serves_whole_index_hit_at_excerpt(self):
        _, _, checkpoint, _, hits = self.fixed_context_rows()
        # The checkpoint is a synthetic packer row; a record that can be released stands for its source.
        checkpoint = replace(checkpoint, sources=(overview.Source(self.put("checkpoint source"), ("A",), ()),))
        index = {**hits[0][0], "support": "unassessed"}
        shortest_excerpt = {**index, "excerpt": "Synthetic result" + " detail" * 38}
        excerpt = {**shortest_excerpt, "excerpt": shortest_excerpt["excerpt"] + " detail" * 39}

        view = overview.Page([], None, None, lambda kind, *_: kind, "selection", position=1, retrieval_position=1)

        def page(bound, candidate):
            return overview.pack(
                [checkpoint], None, 1, view, "excerpt", "L0", "get_context", "release", bound, self.sizer,
                retrieval=([(index, candidate, [])], {"status": "complete"}, None))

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
                      "direct_entry by owner; support unassessed] " + json.dumps(index["excerpt"]), out.content)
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
            expected = sum(2 * self.sizer.count(json.dumps(text, ensure_ascii=False))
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

    def test_F_M_01_the_status_says_when_work_waits_and_no_worker_asks_for_any(self):
        queue, watcher, engine = self.both_queues(), self.connection("cli"), self.d.processing
        now, clock = engine.clock(), engine.clock
        self.addCleanup(setattr, engine, "clock", clock)

        def silent(at):
            engine.clock = lambda: now + at
            return self.ok(watcher, "status")["processing"]["waiting_without_worker_seconds"]

        engine.clock = lambda: now
        with self.indexer() as client:
            client.call("index_schedule", lane="sweep")
            self.assertEqual((silent(59), silent(75)), (0, 75))
            client.call("index_schedule", lane="ordinary")          # refused or not, a worker is there
            self.assertEqual((silent(134), silent(136)), (0, 61))
            job = queue[0]
            self.assertTrue(client.call("index_begin", scope=job["scope"], mode=job["mode"], tier=job.get("tier", "E1"),
                                        lane="ordinary", scheduled=True))
            self.assertEqual(silent(900), 0, "a job at work was taken for a missing worker")
            client.call("index_abort")
            self.assertEqual((silent(959), silent(961)), (0, 61))
        with patch.object(self.inst.index_jobs, "work", return_value=[]):
            self.assertEqual(silent(5000), 0, "nothing waits")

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


def sealed_tables(case):
    """The canonical tables with a sealed column, from the database's own catalogue. A new binary column under
    another name must be placed here: is it protected content, or a keyed digest, or a wrapped key?"""
    columns = case.sql("SELECT c.table_name, c.column_name FROM information_schema.columns c"
                       " JOIN information_schema.tables t USING (table_schema, table_name)"
                       " WHERE table_schema = 'canonical' AND data_type = 'bytea' AND table_type = 'BASE TABLE'")
    case.assertEqual({(table, name) for table, name in columns if name != "sealed"}, NOT_CONTENT)
    return [table for table, name in columns if name == "sealed"]


def sealed_bytes(case):
    # v1 envelopes have a version byte, a 12-byte nonce and a 16-byte tag.
    return {table: sum(len(body) - 29 for body, in case.sql(
        f"SELECT sealed FROM canonical.{table} WHERE tenant_id = %s AND sealed IS NOT NULL", (case.tenant,)))
        for table in sealed_tables(case)}


# Keyed digests, wrapped keys and the packed plan of the spans, whose rows are not sealed either (D4 §5.2),
# each by its own place: the same name in a new table is another column.
NOT_CONTENT = {("declaration", "mention_key"), ("deletion", "target_set_digest"), ("event", "checkpoint_task_key"),
               ("event", "content_hmac"), ("idempotency", "request_digest"), ("idempotency", "request_ref"),
               ("key_inventory", "wrapped_key"), ("key_registry_entry", "identifier_hmac"),
               ("opening", "span_plan"),
               ("principal", "credential_hmac"), ("retrieval_escalation", "binding"), ("session", "session_key_hmac"),
               ("tombstone", "ingestion_identity")}


class StatusEvidence(InjectedClock, QueueFixture):
    def test_p33_W52_owner_status_inventory_includes_protected_columns_and_pending_purge(self):
        prior = self.direct("Synthetic correction source.")
        prior_rendered = self.own("He updated it yesterday.")
        purged = self.direct("Synthetic erased note.")
        pending = self.direct("Synthetic note retained until purge.")
        checkpoint_reply = self.send(self.mcp, "save_checkpoint", request_id=new_id(), declarations=NONE,
                                     **fields("inventory"))
        self.assertIsNone(self.envelope(checkpoint_reply)["error"])
        self.create(key="inventory coordination key", value="Synthetic commitment for the inventory.")
        self.applied("correct", prior, conn=self.owner, replacement="Synthetic correction body.")
        rendered = self.envelope(self.send(
            self.mcp, "add_rendering", request_id=new_id(), of_revision=prior_rendered, of_span=0, declarations=NONE,
            edits=[{"insert_at": 2, "text": " [the inventory]", "link_ref": prior_rendered, "basis": "author context"}]))
        self.assertIsNone(rendered["error"])
        self.assertIsNone(self.envelope(self.send(self.mcp, "search", query_text="inventory"))["error"])
        self.finish_purge(self.drop([purged], self.owner)["deletion_id"])
        deletion_id = self.drop([pending], self.owner)["deletion_id"]
        self.assertNotIn(self.state_of(deletion_id), ("purged_live", "managed_complete", "complete"))
        self.assertFalse(self.inst.store.exists(purged))
        self.assertTrue(self.inst.store.exists(pending))

        # No operation of this version seals anything in a control row.
        self.sql("UPDATE canonical.control SET sealed = %s WHERE revision_id = (SELECT min(revision_id)"
                 " FROM canonical.control)", (bytes(29 + 17),))

        # Independent fixture census: inspect the individual sealed values and object files.
        # v1 envelopes have a version byte, a 12-byte nonce and a 16-byte tag.
        stored = dict(self.sql("SELECT revision_id, payload_ref FROM canonical.event WHERE tenant_id = %s",
                               (self.tenant,)))
        self.assertIn(pending, stored)
        self.assertNotIn(purged, stored)
        self.assertIn(prior, stored)
        bytes_in_store = 0
        for ref in stored.values():
            unit, digest, _ = capture.parse_payload_ref(ref)
            bytes_in_store += len(self.inst.store.get(unit, digest)) - 29
        in_columns = sealed_bytes(self)
        self.assertEqual([table for table, size in in_columns.items() if not size], [])     # every class has content

        data, _ = self.direct_cli(["status"], operation="status")
        (records,), = self.sql("SELECT count(*) FROM canonical.record r WHERE r.tenant_id = %s"
                               " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = r.tenant_id"
                               " AND t.logical_or_revision_id IN (r.logical_id, r.revision_id))", (self.tenant,))
        self.assertEqual(json.loads(data)["live_inventory"], {
            "live_event_revisions": {"count": len(stored) - 1, "limit": 100_000},
            "live_canonical_records": {"count": records, "limit": 1_000_000},
            "protected_payload_bytes": {"bytes": bytes_in_store + sum(in_columns.values()), "limit": 10 << 30},
        })
        refusal = json.loads(self.call(self.mcp, "status")["result"]["envelope"])
        self.assertEqual((refusal["error"]["error"], refusal.get("result")), ("forbidden", None))

        # A tombstone of the logical record bars every revision of it (D4 §12.6), here the source and its correction.
        logical = self.logical(prior)
        barred = self.sql("SELECT count(*) FROM canonical.event e JOIN canonical.record r USING (tenant_id, revision_id)"
                          " WHERE r.logical_id = %s", (logical,))[0][0]
        self.assertGreater(barred, 1)
        self.sql("INSERT INTO canonical.tombstone (tenant_id, logical_or_revision_id, commit_position, committed_at,"
                 " unit_kind, deleted_at, request_id) SELECT tenant_id, logical_id, commit_position, committed_at, 'event',"
                 " committed_at, 'fixture' FROM canonical.record WHERE revision_id = %s", (prior,))
        data, _ = self.direct_cli(["status"], operation="status")
        self.assertEqual(json.loads(data)["live_inventory"]["live_event_revisions"]["count"], len(stored) - 1 - barred)

    def test_p33r_W52_every_sealed_column_of_the_canonical_store_is_counted(self):
        """The catalogue names the protected columns (D4 §15), whatever the fixture fills."""
        self.assertEqual(sorted(resources.PROTECTED_COLUMNS), sorted(sealed_tables(self)))


class Truth:
    """The reference of W-53: what the harness did, and when. It knows every true time and reads nothing of the
    service. By D4 §16 the sweep takes the job with the oldest text, and the ordinary lane has the others."""
    def __init__(self, first):
        self.first, self.started, self.work, self.asked, self.seen = first, 0, [], {}, {}

    def wait(self, now, tier, mode="append", *, text=None, known=True, cause=None):
        """Work since ``now``. If no record proves that, ``cause`` is the recorded one that is still unserved."""
        self.work.append(SimpleNamespace(tier=tier, mode=mode, text=text, since=now, until=None, known=known, cause=cause,
                                         paused=False))

    def open(self, tier=None, mode=None):
        return [part for part in self.work if part.until is None and tier in (None, part.tier) and mode in (None, part.mode)]

    def end(self, now, *which):
        for part in self.open(*which):
            part.until = now

    def lanes(self, at):
        jobs = {}
        for part in self.work:
            if part.since <= at and (part.until is None or at < part.until):
                jobs.setdefault((part.tier, part.mode), []).append(part)
        texts = {key: min(part.text for part in parts if part.text is not None)
                 for key, parts in jobs.items() if any(part.text is not None for part in parts)}
        sweep = min(texts, key=lambda key: (texts[key], key), default=None)
        lanes = {}
        for key, parts in jobs.items():
            lanes.setdefault("sweep" if key == sweep else "ordinary", []).append(parts)
        return lanes

    def busy_since(self, lane, now):
        since = now
        for at in sorted({at for part in self.work for at in (part.since, part.until) if at is not None and at <= now},
                         reverse=True):
            if lane not in self.lanes(at):
                break
            since = at
        return since


class DueSince(InjectedClock, QueueFixture):
    """D4 §20, W-53: a job is due from what made it necessary. Each case starts with an empty queue
    and with an ``upmsd`` that nobody has asked."""
    def setUp(self):
        super().setUp()
        self.now = [1000.0]
        self.owner = self.connection("cli")
        self.model_directory = self.inst.index_jobs.model_directory
        self.enterContext(patch.object(self.inst.index_jobs, "model_directory", None))
        self.truth = Truth(first=False)
        self.start_again()
        self.sql("DELETE FROM serving.index_retry")
        self.index()
        self.first = self.sql("SELECT clock_timestamp()")[0][0] + timedelta(seconds=1)      # after all of the past

    def new_instance(self):
        """The first ``upmsd`` of an instance: `upms init` took one generation, and this start the second."""
        self.start_again(generation=2)
        self.truth.first = True

    def second(self):
        return int(self.now[0] - 1000)

    def note(self, text, *tiers):
        note = self.put(text)
        for tier in tiers or ("E1", "E2"):
            self.truth.wait(self.second(), tier, text=self.second())
        return note

    def done(self, mode, *tiers):
        for tier in tiers or ("E1", "E2"):
            self.build(mode, tier=tier)
            self.truth.end(self.second(), tier, None if mode == "rebuild" else mode)

    def poll(self, *lanes):
        self.ask(*lanes)
        for lane in lanes or ("ordinary", "sweep"):
            self.truth.asked[lane] = self.second()

    def another_upmsd(self):
        self.start_again()
        self.truth.started, self.truth.seen, self.truth.first = self.second(), {}, False

    def check(self, *, bounds=()):
        """The status in data and in text against the reference: what a record proves is exact, everything else is the
        greatest bound that a record or an earlier reading of this run supports, and no bound exceeds the truth.
        ``bounds``: the lanes where work has ended, so that no record says since when they are busy."""
        now, truth = self.second(), self.truth
        told = self.ok(self.owner, "status")["processing"]
        self.assertEqual(json.loads(self.direct_cli(["status"], operation="status")[0])["processing"], told)
        lanes = truth.lanes(now)
        self.assertEqual(set(told["due_work"]), set(lanes), told)
        self.assertEqual(told["observed_seconds"], now - truth.started)
        for lane, jobs in lanes.items():
            parts, line = [part for job in jobs for part in job], dict(told["due_work"][lane])
            expected = {}
            supported = [part.since if part.known else truth.seen.setdefault(id(part), now) for part in parts]
            supported += [part.cause for part in parts if part.cause is not None]
            age = now - min(part.since for part in parts)
            if all(part.known for part in parts):
                expected["oldest_due_seconds"] = age
            elif now - min(supported):
                self.assertLessEqual(now - min(supported), age)
                expected.update(oldest_due_seconds=now - min(supported), oldest_due_at_least=True)
            else:
                expected["oldest_due_seconds"] = None
            if paused := sum(any(part.paused for part in job) for job in jobs):
                expected["paused_jobs"] = paused
            asked = truth.asked.get(lane, -1)
            if asked >= truth.started:
                silent, known = now - asked, True
            elif truth.first:
                silent, known = now - truth.busy_since(lane, now), lane not in bounds
                if lane in bounds and line.get("last_asked_seconds") is not None:
                    self.assertLessEqual(line["last_asked_seconds"], silent)
                    silent = line["last_asked_seconds"]
            else:
                silent, known = now - truth.started, False
            if silent >= 60:
                expected.update(last_asked_seconds=silent, **({} if known else {"last_asked_at_least": True}))
            elif not known:
                expected["last_asked_seconds"] = None
            self.assertEqual(line, expected, (now, lane))
        return told["due_work"]

    def test_p33_W53_status_ages_due_jobs_and_polls_each_lane_individually(self):
        """W-53, Basic, on a new instance."""
        self.new_instance()
        self.at(0)
        self.note("Synthetic oldest due note.")
        self.at(10)
        self.note("Synthetic second due note.")
        for second in (59, 60):
            self.at(second)
            self.check()
        self.poll("ordinary")
        self.at(61)
        self.assertEqual(self.check(), {"ordinary": {"oldest_due_seconds": 61},
                                        "sweep": {"oldest_due_seconds": 61, "last_asked_seconds": 61}})
        with patch.object(self.inst.index_jobs, "batch_spans", 1):
            self.build("append", tier="E1")
        self.truth.open("E1")[0].until = 61
        # Work has ended, and no record says what the sweep did before.
        self.assertEqual(self.check(bounds=["sweep"])["ordinary"], {"oldest_due_seconds": 51})
        self.poll("ordinary")                       # nothing finishes here
        for second in (120, 121):
            self.at(second)
            self.check(bounds=["sweep"])
        self.done("append")
        self.assertEqual(self.check(), {})

    def test_p33r3_W53_silence_begins_with_the_work_if_nobody_ever_asked(self):
        """F-B43-04: a paused job loses its only input, the lane is idle, and new work comes later."""
        self.new_instance()
        self.at(0)
        note = self.note("Synthetic note that nobody indexed.")
        self.pause(1000)
        for part in self.truth.open():
            part.paused = True
        self.at(30)
        self.check()
        self.drop([note], self.owner)
        self.truth.end(30)
        self.at(100)
        self.note("Synthetic later note.")          # without a reading of the empty lanes before it
        for second in (159, 160):
            self.at(second)
            self.check()
        # A job ends while younger work of its lane waits: the lane was busy for longer than the work left in it.
        self.at(170)
        self.note("Synthetic younger note.")
        with patch.object(self.inst.index_jobs, "batch_spans", 1):
            self.build("append", tier="E1")
            self.build("append", tier="E2")
        for tier in ("E1", "E2"):
            self.truth.open(tier)[0].until = 170
        self.at(240)
        self.assertEqual(self.check(bounds=["ordinary", "sweep"])["sweep"], {
            "oldest_due_seconds": 70, "last_asked_seconds": 70, "last_asked_at_least": True})
        self.done("append")

    def test_p33r3_W53_the_ordinary_lane_is_busy_since_its_second_job(self):
        """F-B43-04: a job can come into the ordinary lane long after its own beginning."""
        self.new_instance()
        self.at(0)
        old = self.note("Synthetic note that only the first tier has.", "E2")
        self.build("append", tier="E1")
        self.at(100)
        self.tag(old, "de")                         # the sweep takes this: its text is as old, and its tier comes first
        self.truth.wait(100, "E1", text=0)
        self.at(170)
        self.assertEqual(self.check(bounds=["sweep"])["ordinary"], {
            "oldest_due_seconds": 170, "last_asked_seconds": 70})
        self.done("append")

    def start_again(self, generation=3):
        self.sql("UPDATE upms_meta.committer SET generation = %s", (generation,))       # as the next start takes it
        self.inst.committer.generation = generation
        self.enterContext(patch.object(self.d, "processing", resources.Processing(clock=lambda: self.now[0])))

    def index(self):
        self.build(tier="E1")
        self.build(tier="E2")

    def at(self, second):
        self.now[0] = 1000.0 + second
        self.hold(self.first + timedelta(seconds=second))

    def due(self):
        return self.ok(self.owner, "status")["processing"]["due_work"]

    def ages(self):
        """The age of each lane's oldest work, ``(at least)`` where that is all that is known."""
        return {lane: (told["oldest_due_seconds"],) if told.get("oldest_due_at_least") else told["oldest_due_seconds"]
                for lane, told in self.due().items()}

    def ask(self, *lanes):
        with self.indexer() as client:
            for lane in lanes or ("ordinary", "sweep"):
                client.call("index_schedule", lane=lane)

    def test_p33r_a_lost_attempt_leaves_the_job_due_since_the_same_time(self):
        self.at(0)
        self.put("Synthetic overdue note.")
        self.at(100)
        for lane in ("ordinary", "sweep"):
            with self.indexer() as client:          # its process has exited when the connection closes
                job, = client.call("index_schedule", lane=lane)["work"]
                client.call("index_begin", **job, lane=lane, scheduled=True)
        self.assertEqual(sorted(self.sql("SELECT tier, reason FROM serving.index_retry")),
                         [("E1", "worker_lost"), ("E2", "worker_lost")])
        self.at(3700)
        self.assertEqual(self.due(), {lane: {"oldest_due_seconds": 3700, "last_asked_seconds": 3600}
                                      for lane in ("ordinary", "sweep")})
        # The ordinary retry after a failure of the input, once its pause is over.
        self.sql("UPDATE serving.index_retry SET attempts = 3, reason = 'index_input', isolated = true")
        self.assertEqual(self.ages(), {"ordinary": 3700, "sweep": 3700})
        self.sql("DELETE FROM serving.index_retry")
        self.index()

    def test_p33r_a_key_rotation_is_due_since_its_request(self):
        self.at(0)
        self.put("Synthetic note under the first key.")
        self.index()
        self.at(5)
        self.inst.index_jobs.rotate(self.scope, new_id())
        self.at(4000)
        self.assertEqual(self.ages(), {"ordinary": 3995})
        self.build("rebuild", tier="E1")
        self.build("rebuild", tier="E2")

    def request(self, tier):
        self.inst.index_jobs.queue(self.scope, request := new_id(), tier)
        # The column's default reads the machine's clock, not the injected one.
        self.sql(f"UPDATE serving.{tier.lower()}_rebuild SET requested_at = clock_timestamp() WHERE request_id = %s", (request,))

    def pause(self, seconds, tier=None):
        """A failure of every span holds its work back for so long."""
        for tier, program in self.inst_programs(tier):
            self.sql("INSERT INTO serving.index_retry SELECT s.tenant_id, %s, %s, %s, s.revision_id, s.span_no, 3,"
                     " statement_timestamp() + %s * interval '1 second', 'index_input', true FROM canonical.span s"
                     " ON CONFLICT (tenant_id, scope_id, tier, program, revision_id, span_no)"
                     " DO UPDATE SET retry_at = excluded.retry_at", (self.scope, tier, program, seconds))

    def inst_programs(self, tier):
        from upms.index_jobs import VERSIONS

        return [(name, VERSIONS[name]) for name in ([tier] if tier else ["E1", "E2"])]

    def paused(self, seconds, tier, mode):
        self.pause(seconds, tier)
        for part in self.truth.open(tier, mode):
            part.paused = True

    def test_p33r3_W53_paused_work_is_shown_alone_and_beside_younger_work(self):
        """F-B43-01, F-B37-01: a pause hides no work, does not change its age and does not move it to another lane."""
        self.at(0)
        self.note("Synthetic note that failed.")
        self.poll()
        self.paused(1000, "E1", "append")
        self.paused(1000, "E2", "append")
        self.at(70)
        self.assertEqual(self.inst.index_jobs.work(), [])
        self.check()
        self.sql("DELETE FROM serving.index_retry WHERE tier = 'E2'")
        self.done("append", "E2")
        self.at(80)
        self.note("Synthetic younger note that can be indexed.")
        self.at(90)                                 # a runnable job beside the older one that pauses
        self.assertEqual(self.check(), {
            "sweep": {"oldest_due_seconds": 90, "paused_jobs": 1, "last_asked_seconds": 90},
            "ordinary": {"oldest_due_seconds": 10, "last_asked_seconds": 90}})
        self.paused(1000, "E1", "append")
        self.at(95)
        self.check()
        self.sql("DELETE FROM serving.index_retry")
        self.done("append")

        self.at(100)
        self.request("E1")
        self.truth.wait(100, "E1", "rebuild")
        self.paused(1000, "E1", "rebuild")
        self.at(130)
        self.assertEqual(self.inst.index_jobs.work(), [])
        self.check()
        self.at(140)
        self.note("Synthetic younger note beside the rebuild.")     # it can run, and so can the rebuild with it
        self.at(160)
        self.assertEqual(self.check()["ordinary"], {"oldest_due_seconds": 60, "paused_jobs": 1, "last_asked_seconds": 160})
        self.sql("DELETE FROM serving.index_retry")
        self.done("rebuild")
        self.assertEqual(self.check(), {})

    def test_p33r3_W53_a_merge_is_shown_since_it_was_first_seen(self):
        """No record says when a merge became due."""
        self.at(0)
        with patch.object(self.inst.index_jobs, "batch_spans", 1):
            for number in range(16):
                self.note(f"Synthetic note {number}.")
                self.done("append", "E1")
        self.done("append", "E2")
        self.truth.wait(0, "E1", "merge", known=False)
        self.at(50)
        self.check()
        self.paused(1000, "E1", "merge")
        self.at(120)
        self.assertEqual(self.check(), {"ordinary": {"oldest_due_seconds": 70, "oldest_due_at_least": True,
                                                     "paused_jobs": 1, "last_asked_seconds": 120,
                                                     "last_asked_at_least": True}})
        self.note("Synthetic younger note beside the merge.")
        self.at(125)
        self.check()
        self.done("append")
        self.another_upmsd()                        # a new upmsd has not seen it before
        self.check()
        self.sql("DELETE FROM serving.index_retry")
        self.truth.open()[0].paused = False
        self.at(135)
        self.assertEqual(self.check()["ordinary"]["oldest_due_seconds"], 10)
        self.request("E1")
        self.truth.end(135)
        self.truth.wait(135, "E1", "rebuild")
        self.check()
        self.done("rebuild", "E1")

    def lose(self, tier, note=None):
        self.sql(f"DELETE FROM serving.{tier.lower()}_body b USING canonical.segment p WHERE p.segment_id = b.segment_id"
                 " AND (%s::text IS NULL OR p.span_ranges ? %s)", (note, note))
        self.truth.wait(self.second(), tier, "rebuild", known=False)

    def test_p33r3_W53_a_known_cause_does_not_hide_an_unknown_one(self):
        """F-B37-03, F-B43-02: a lost part beside a rebuild request, and beside a corrected language."""
        self.at(0)
        note = self.note("Synthetic note whose index part is lost.")
        self.done("append")
        self.at(10)
        self.lose("E2")
        self.at(100)
        self.request("E2")
        self.truth.wait(100, "E2", "rebuild")
        self.at(160)
        self.assertEqual(self.check()["ordinary"]["oldest_due_seconds"], 60)
        self.at(200)
        self.check()
        self.done("rebuild", "E2")
        self.request("E2")                          # the same request without the loss is dated exactly
        self.truth.wait(200, "E2", "rebuild")
        self.at(230)
        self.assertEqual(self.check()["ordinary"]["oldest_due_seconds"], 30)
        self.note("Synthetic waiting note.")        # another job, which does not date the rebuild
        self.at(240)
        self.check()
        self.done("append")
        self.done("rebuild", "E2")
        self.at(250)
        self.note("Synthetic note that an append takes.", "E2")
        self.build("append", tier="E1")
        self.at(260)
        self.request("E2")
        self.truth.wait(260, "E2", "rebuild")
        self.at(270)
        self.assertEqual(self.check()["ordinary"]["oldest_due_seconds"], 10)
        self.done("append", "E2")
        self.done("rebuild", "E2")

        # The part is lost at 300, a reading at 310 sees it, and at 400 the note's language is corrected.
        for at, seen in ((300, True), (800, False)):
            with self.subTest(seen=seen):
                self.at(at)
                self.lose("E1")
                if seen:
                    self.at(at + 10)
                    self.check()
                self.at(at + 100)
                self.tag(note, "fr" if seen else "de")
                self.truth.wait(at, "E1", text=0, known=False, cause=at + 100)
                if seen:
                    self.truth.seen[id(self.truth.work[-1])] = at + 10      # the same note waits since the same loss
                self.truth.wait(at + 100, "E2", text=0)
                self.at(at + 160)
                self.check()
                self.done("rebuild")

    def test_p33r3_W53_a_stage_left_behind_served_nothing(self):
        """F-B43-02: a second request drops the parts of the first one's rebuild. They hold a correction that still
        waits, and a note that was never searchable."""
        self.at(0)
        old = self.note("Synthetic note to correct.")
        self.done("rebuild")
        self.at(10)
        self.tag(old, "de")
        self.truth.wait(10, "E1", text=0)
        self.truth.wait(10, "E2", text=0)
        self.at(20)
        self.note("Synthetic note that was never searchable.")
        self.note("Synthetic last note.")
        self.request("E1")
        self.truth.wait(20, "E1", "rebuild")
        spans, = self.sql("SELECT count(*) FROM canonical.span")[0]
        with patch.object(self.inst.index_jobs, "batch_spans", spans - 1):
            self.build("rebuild", tier="E1")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.segment WHERE state = 'building'"), [(1,)])
        self.at(30)
        self.check()
        last, = self.sql("SELECT revision_id FROM canonical.span ORDER BY commit_position DESC LIMIT 1")[0]
        self.pause(1000, "E1")                      # the stage already holds all but the last note
        self.sql("DELETE FROM serving.index_retry WHERE revision_id = %s", (last,))
        for part in self.truth.open("E1", "append"):
            part.paused = True
        self.check()
        self.sql("DELETE FROM serving.index_retry")
        for part in self.truth.open():
            part.paused = False
        self.at(40)
        self.request("E1")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.segment WHERE state = 'building'"), [(0,)])
        self.at(80)
        self.assertEqual(self.check()["sweep"]["oldest_due_seconds"], 70)
        self.done("append")                         # the correction and both notes; the rebuild still waits
        self.at(90)
        self.check()
        self.done("rebuild")

    def test_p33r4_W53_a_dropped_stage_and_a_purge_leave_a_correction_its_age(self):
        """F-B52-06: the stage held the corrected note, and was dropped before or after a neighbour's purge took the
        part with its earlier language out of the index."""
        def stage(tier):
            self.request(tier)
            spans, = self.sql("SELECT count(*) FROM canonical.span s WHERE NOT EXISTS (SELECT 1 FROM canonical.tombstone t"
                              " WHERE t.logical_or_revision_id = s.revision_id)")[0]       # but the younger note
            with patch.object(self.inst.index_jobs, "batch_spans", spans - 1):
                self.build("rebuild", tier=tier)
            self.assertEqual(self.sql("SELECT analysis_generations->%s->>'0' FROM canonical.segment WHERE state = 'building'",
                                      (corrected,)), [("1",)])
            self.request(tier)
            self.assertEqual(self.sql("SELECT 1 FROM canonical.segment WHERE state = 'building'"), [])

        for start, purge_first in ((0, False), (1000, True)):
            with self.subTest(purge_first=purge_first):
                self.at(start)
                corrected, other = self.note("Synthetic note to correct."), self.note("Synthetic neighbour to delete.")
                self.done("rebuild")                # one part has everything, so the purge leaves none from before
                self.at(start + 10)
                self.tag(corrected, "de")
                for tier in ("E1", "E2"):
                    self.truth.wait(start + 10, tier, text=start)
                self.at(start + 20)
                self.note("Synthetic younger note.")
                for step in ((self.purge, other), *((stage, tier) for tier in ("E1", "E2")))[::1 if purge_first else -1]:
                    if step[0] is self.purge:
                        self.check()                # exact while a part still serves the earlier language
                    step[0](step[1])
                for tier in ("E1", "E2"):
                    self.truth.wait(start + 20, tier, "rebuild")
                for part in self.truth.open():
                    if part.since == start + 10:
                        part.known, part.cause = False, start + 10
                for second in (30, 80):
                    self.at(start + second)
                    self.assertEqual(self.check()["sweep"]["oldest_due_seconds"], second - 10 or None)
                self.done("append")
                self.done("rebuild")

    def test_p33r4_W53_many_later_losses_do_not_hide_the_first(self):
        """F-B52-06: a loss seen at 10 s, and at 20 s 120 others whose parts all come before its part by name."""
        self.at(0)
        self.put("Synthetic note whose part is lost first.")
        self.index()
        self.at(5)
        self.sql("DELETE FROM serving.e1_body b USING canonical.segment p WHERE p.segment_id = b.segment_id AND state = 'published'")
        self.sql("UPDATE canonical.segment SET state = 'retired' WHERE tier = 'E1'")
        self.at(10)
        self.assertEqual(self.ages(), {"sweep": None})
        self.at(20)
        text = "Synthetic span of many.\n"
        capture.capture_direct(
            self.inst.committer, self.inst.store, principal=self.owner.owner, scope=self.scope, request_id=new_id(),
            text=(text * 120).encode(), input_modes=[capture.ClassRun(number * len(text), (number + 1) * len(text),
                                                                      "AR"[number % 2]) for number in range(120)])
        self.sql("INSERT INTO canonical.segment SELECT (jsonb_populate_record(p, jsonb_build_object('segment_id',"
                 " '-' || lpad(s.span_no::text, 3, '0'), 'commit_position', p.commit_position + 1, 'covered_watermark',"
                 " 1000000, 'span_ranges', jsonb_build_object(s.revision_id, jsonb_build_array(jsonb_build_array(s.span_no,"
                 " s.span_no + 1)))))).* FROM canonical.span s, canonical.segment p WHERE p.segment_id = (SELECT min(segment_id)"
                 " FROM canonical.segment WHERE tier = 'E1') AND s.commit_position = (SELECT max(commit_position) FROM canonical.span)")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.segment WHERE left(segment_id, 1) = '-'"), [(120,)])
        self.build("append", tier="E2")
        for second in (25, 80):
            self.at(second)
            self.assertEqual(self.ages(), {"sweep": (second - 10,)})
        self.sql("DELETE FROM canonical.segment WHERE left(segment_id, 1) = '-'")
        self.index()

    def test_p33r4_W53_the_first_text_begins_the_silence_of_the_sweep(self):
        """F-B52-07: a key rotation at 0 s gives only the ordinary lane work, and the first text comes at 100 s."""
        self.new_instance()
        self.at(-10)
        for note, in self.sql("SELECT revision_id FROM canonical.event"):
            deletion = self.drop([note], self.owner)["deletion_id"]
            self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() - interval '1 second'"
                     " WHERE deletion_id = %s AND state = 'scheduled'", (deletion,))
            self.finish_purge(deletion)
        self.sql("UPDATE canonical.segment SET state = 'retired' WHERE state = 'published'")
        self.at(0)
        self.inst.index_jobs.rotate(self.scope, new_id())
        for tier in ("E1", "E2"):
            self.truth.wait(0, tier, "rebuild")
        self.at(70)
        self.assertNotIn("sweep", self.check())
        self.at(100)
        self.put("Synthetic first text.")
        for tier in ("E1", "E2"):
            self.truth.wait(100, tier, "rebuild", text=100)
        for second in (110, 159, 160):
            self.at(second)
            self.assertEqual(self.check()["ordinary"]["last_asked_seconds"], second)
        self.done("rebuild")

    def late(self, name, seconds):
        """The statements of a status run ``seconds`` later from the call of ``IndexJobs.name`` on."""
        self.sql("CREATE OR REPLACE FUNCTION upms_testclock.statement_timestamp() RETURNS timestamptz LANGUAGE sql STABLE"
                 " AS $$ SELECT coalesce(held, pg_catalog.statement_timestamp() + by) + make_interval(secs =>"
                 " coalesce(nullif(current_setting('fixture.late', true), ''), '0')::int) FROM upms_testclock.shift $$")
        real = getattr(self.inst.index_jobs, name)

        def later(*args, **options):
            (options.get("conn") or args[0]).execute("SELECT set_config('fixture.late', %s, true)", (str(seconds),))
            return real(*args, **options)

        return patch.object(self.inst.index_jobs, name, later)

    def test_p33r4_W53_a_pause_that_ends_during_the_reading_is_shown(self):
        """F-B52-08: the status is of 30 s. The pauses end at 60 s, and its later statements run at 90 s."""
        def read(mode):
            self.at(self.second() + 30)
            for part in self.truth.open(None, mode):
                part.paused = True
            for name in ("work", "outstanding"):
                with self.subTest(mode=mode, late=name), self.late(name, 60):
                    self.check()
                    self.assertEqual(self.ok(self.owner, "status")["queue_depth"]["index"], int(mode == "merge"))
            self.sql("DELETE FROM serving.index_retry")

        self.at(0)
        self.note("Synthetic note with a pause.")
        self.pause(60)
        read("append")
        self.done("append")
        self.at(100)
        for tier in ("E1", "E2"):
            self.request(tier)
            self.truth.wait(100, tier, "rebuild")
        self.pause(60)
        read("rebuild")
        self.done("rebuild")
        self.at(200)
        with patch.object(self.inst.index_jobs, "batch_spans", 1):
            for number in range(16):
                self.note(f"Synthetic note {number} to merge.")
                self.done("append", "E1")
        self.done("append", "E2")
        self.truth.wait(200, "E1", "merge", known=False)
        self.check()
        self.pause(60, "E1")
        read("merge")
        self.request("E1")
        self.build("rebuild", tier="E1")

    def test_p33r4_W53_everything_this_process_knows_is_of_the_cut(self):
        """F-B52-08: a worker asks, and reports an end, directly after the cut of a status."""
        self.at(0)
        self.note("Synthetic note.")
        self.at(100)
        processing, cut = self.d.processing, self.d.processing.cut

        def busy():
            found = cut()
            self.now[0] += 20
            processing.asked("ordinary", [(1105, "lease_deadline", new_id())], 1101, 1110)
            return found

        with patch.object(processing, "cut", busy):
            told = self.ok(self.owner, "status")["processing"]
        unknown = {"count": None, "last": None, "covered_seconds": 0}
        self.assertEqual((told["worker_ends"], told["waiting_without_worker_seconds"], told["observed_seconds"]),
                         ({"ordinary": unknown, "sweep": unknown}, 100, 100))
        self.assertEqual({line["last_asked_seconds"] for line in told["due_work"].values()}, {100})
        self.done("append")

    def test_p33r3_W53_one_cut_for_all_times(self):
        """F-B43-03: the reading is of 30 s. Its answer comes at 200 s, after the work was done, a worker had asked and
        another reading had seen another loss."""
        self.at(0)
        self.note("Synthetic note whose parts are lost.")
        self.done("rebuild")
        self.at(10)
        self.lose("E2")
        self.at(20)
        self.check()
        outstanding = self.inst.index_jobs.outstanding

        def slow(conn, *cut):
            self.at(200)
            if self.truth.open("E2"):
                self.done("rebuild", "E2")
                self.poll()
            else:
                self.lose("E1")
                with patch.object(self.inst.index_jobs, "outstanding", outstanding):
                    self.check()
            return outstanding(conn, *cut)

        def late():
            with patch.object(self.inst.index_jobs, "outstanding", slow):
                told = self.ok(self.owner, "status")["processing"]
            return told["due_work"], told["observed_seconds"]

        self.at(30)
        self.assertEqual(late(), ({"ordinary": {"oldest_due_seconds": 10, "oldest_due_at_least": True,
                                                "last_asked_seconds": None}}, 30))
        self.at(190)
        self.assertEqual(late(), ({}, 190))
        self.at(230)
        self.assertEqual(self.check()["ordinary"]["oldest_due_seconds"], 30)
        self.done("rebuild")

    def test_p33r3_what_the_purge_gate_refuses_is_shown_as_paused(self):
        """F-B43-01: the purge holds back what it covers, except a rebuild of vectors that the owner asked for."""
        self.enterContext(patch.object(self.inst.index_jobs, "model_directory", self.model_directory))
        self.build(tier="A")
        self.at(0)
        self.start_again()
        self.put("Synthetic note that waits for a purge.")
        self.inst.index_jobs.queue(self.scope, new_id(), "A")
        for hold, release, held in (
                (("INSERT INTO serving.a_cleanup (tenant_id, scope_id) VALUES (%s, %s)",
                  (self.tenant, self.scope)), "DELETE FROM serving.a_cleanup", {("A", "append")}),
                (("INSERT INTO canonical.deletion (deletion_id, tenant_id, commit_position, committed_at, request_ref,"
                  " target_set_digest, target_revisions, bulk, state, barrier_cutoff) VALUES ('fixture', %s, 1, now(),"
                  " 'fixture', '', '[]', false, 'purging', jsonb_build_object(%s::text, 1))", (self.tenant, self.scope)),
                 "DELETE FROM canonical.deletion WHERE deletion_id = 'fixture'",
                 {("A", "append"), ("A", "rebuild"), ("E1", "append"), ("E2", "append")})):
            self.sql(*hold)
            with reads.read_snapshot(self.core_dsn) as conn:
                jobs = [job for lane in self.inst.index_jobs.outstanding(conn, self.first)["lanes"].values() for job in lane]
            self.assertEqual({(job.get("tier", "E1"), job["mode"]) for job in jobs if job["paused"]}, held)
            refused = set()
            for job in jobs:
                with self.indexer() as client:
                    try:
                        client.call("index_begin", scope=job["scope"], mode=job["mode"], tier=job.get("tier", "E1"),
                                    lane="ordinary")
                    except UpmsError as error:
                        self.assertEqual(error.fields["reason"], "purge_priority")
                        refused.add((job.get("tier", "E1"), job["mode"]))
            self.assertEqual(refused, held)
            self.assertEqual(sum(line.get("paused_jobs", 0) for line in self.due().values()), len(held))
            if ("A", "rebuild") in held:            # the lanes prefer what no purge holds back, and so does the status
                self.at(20)
                jobs = [{"scope": scope, "mode": "append", "oldest": due, "causes": ((due, []), (None, [])), "requested": False,
                         "paused": paused} for scope, due, paused in (
                             (self.scope, self.first, True), ("another", self.first + timedelta(seconds=10), False))]
                with patch.object(self.inst.index_jobs, "schedule", lambda *, tier, **_: jobs if tier == "E1" else []):
                    self.assertEqual(self.ages(), {"sweep": 10, "ordinary": 20})
                    self.assertEqual([self.inst.index_jobs.lane(jobs, lane, held={self.scope})[0]["scope"]
                                      for lane in ("sweep", "ordinary")], ["another", self.scope])
            self.sql(release)
        self.assertNotIn("paused_jobs", str(self.due()))
        self.build("rebuild", tier="A")

    def test_p33r3_outdated_vectors_count_since_they_were_seen(self):
        self.enterContext(patch.object(self.inst.index_jobs, "model_directory", self.model_directory))
        self.at(0)
        self.put("Synthetic note under the earlier vectors.")
        self.index()
        self.build(tier="A")
        self.assertEqual(self.due(), {})
        self.at(100)
        with patch.object(self.inst.index_jobs, "served", embedding.VERSIONS[2]):
            self.assertEqual(set(self.ages().values()), {None})
            self.at(160)
            self.assertEqual(set(self.ages().values()), {(60,)})
        self.assertEqual(self.due(), {})
        self.at(200)                                # the same cause again, after a reading without it
        with patch.object(self.inst.index_jobs, "served", embedding.VERSIONS[2]):
            self.assertEqual(set(self.ages().values()), {None})

    def test_p33r2_work_lost_later_is_not_taken_for_work_seen_before(self):
        """Two notes that one abandoned stage held too. The first waits, is seen and is indexed; then the second is lost."""
        def lose(revision):
            self.sql("DELETE FROM serving.e1_body b USING canonical.segment p WHERE p.segment_id = b.segment_id"
                     " AND p.span_ranges ? %s", (revision,))
            self.sql("UPDATE canonical.segment SET state = 'retired' WHERE tier = 'E1' AND state = 'published'"
                     " AND span_ranges ? %s", (revision,))
            self.sql("UPDATE canonical.segment SET scan = NULL")

        self.at(0)
        with patch.object(self.inst.index_jobs, "batch_spans", 1):
            first, second = (self.put(f"Synthetic {name} of two.") for name in ("first", "second"))
            self.build("append", tier="E1")
            self.build("append", tier="E1")
        self.build("append", tier="E2")
        self.sql("INSERT INTO canonical.segment SELECT (jsonb_populate_record(p, jsonb_build_object('segment_id', 'zz',"
                 " 'state', 'retired', 'commit_position', p.commit_position + 1, 'rebuild_cut', 1, 'first_position', 1, 'span_ranges',"
                 " jsonb_build_object(%s::text, '[[0, 1]]'::jsonb, %s::text, '[[0, 1]]'::jsonb)))).*"
                 " FROM canonical.segment p WHERE tier = 'E1' AND state = 'published' AND span_ranges ? %s",
                 (first, second, second))
        lose(first)
        self.at(10)
        self.assertEqual(self.ages(), {"sweep": None})
        self.at(40)
        self.assertEqual(self.ages(), {"sweep": (30,)})
        self.build("append", tier="E1")
        self.at(50)
        lose(second)
        self.at(60)
        self.assertEqual(self.ages(), {"sweep": None})
        self.build("append", tier="E1")

    def test_p33r2_a_rebuild_that_takes_new_text_has_waited_as_long_as_the_text(self):
        """While a new key waits for its first parts, no append can take the text (§9.3)."""
        self.at(0)
        self.sql("DELETE FROM serving.e1_body")
        self.sql("DELETE FROM serving.e2_body")
        self.sql("UPDATE canonical.segment SET state = 'retired'")
        self.put("Synthetic note that was never indexed.")
        self.at(70)
        self.inst.index_jobs.rotate(self.scope, new_id())
        self.at(100)
        self.assertEqual({job["mode"] for job in self.inst.index_jobs.work()}, {"rebuild"})
        self.assertEqual({age[0] if type(age) is tuple else age for age in self.ages().values()}, {100})
        self.build("rebuild", tier="E1")
        self.build("rebuild", tier="E2")

    def test_p33r2_the_oldest_time_counts_not_the_first_position(self):
        """F-B37-04: the clock was set back between two notes."""
        self.at(100)
        self.put("Synthetic first note, by a clock that is fast.")
        self.hold(self.first + timedelta(seconds=1))
        self.put("Synthetic second note.")
        self.at(200)
        self.assertEqual(self.ages(), {"ordinary": 199, "sweep": 199})
        # Work from the future shows that the clock was set back. Its age is not zero, it is unknown.
        self.build("append", tier="E1")
        self.build("append", tier="E2")
        self.put("Synthetic third note.")
        self.hold(self.first + timedelta(seconds=150))
        self.assertEqual(self.ages(), {"ordinary": None, "sweep": None})
        self.index()

    def purge(self, revision):
        self.finish_purge(self.drop([revision], self.owner)["deletion_id"])

    def test_p33r3_W53_after_a_purge_no_age_is_taken_from_the_note(self):
        """F-B37-02: the purge of another note rewrites a whole part and drops a damaged one."""
        self.at(0)
        kept, corrected, first, second = (self.note(f"Synthetic {name} note.") for name in (
            "kept", "corrected", "first deleted", "second deleted"))
        self.done("append")
        self.at(100)
        self.tag(corrected, "de")
        for tier in ("E1", "E2"):
            self.truth.wait(100, tier, text=0)
        self.at(110)
        self.check()
        self.purge(first)                           # the new part does not hold the corrected note in its older language
        for part in self.truth.open():
            part.known, part.cause = False, 100
        self.at(120)
        self.check()
        self.done("append")

        self.at(200)
        self.lose("E1", kept)
        self.lose("E2", kept)
        self.at(205)
        self.check()
        self.at(207)
        self.purge(second)
        self.assertEqual({job["mode"] for job in self.inst.index_jobs.work()}, {"append"})
        for part in self.truth.open():              # the same loss, and now an append repairs it
            part.mode, part.text = "append", 0
        self.at(240)
        self.assertEqual(self.check()["sweep"]["oldest_due_seconds"], 35)
        self.note("Synthetic note after the purge.")
        self.at(250)
        self.check()
        self.done("append")
        self.assertEqual(self.check(), {})

    def tag(self, revision, tag):
        self.applied("correct", revision, conn=self.owner, language_tag={"span": 0, "tag": tag})

    def test_p33r_a_language_correction_is_due_since_itself(self):
        self.at(0)
        old = self.put("Synthetic old note.")
        self.index()
        day = 86400
        self.at(100 * day)
        self.tag(old, "de")
        self.assertEqual(self.ages(), {"ordinary": 0, "sweep": 0})
        self.at(100 * day + 50)
        self.tag(old, "fr")                         # the same span still waits, since the first change
        self.at(100 * day + 70)
        self.assertEqual(self.ages(), {"ordinary": 70, "sweep": 70})
        self.index()
        self.assertEqual(self.ages(), {})
        self.tag(old, "nl")                         # now only this change waits
        self.at(100 * day + 75)
        self.assertEqual(self.ages(), {"ordinary": 5, "sweep": 5})
        self.index()

        # A note that was never indexed waits since it was written, and a later correction of an older one hides nothing.
        new = self.put("Synthetic waiting note.")
        self.at(101 * day)
        self.tag(new, "de")
        self.tag(old, "de")
        self.assertEqual(self.ages(), {"ordinary": day - 75, "sweep": day - 75})
        self.index()

    def test_p33r_a_language_found_later_is_due_since_it_was_found(self):
        from psycopg.types.json import Jsonb
        from upms import deferred_language

        self.at(0)
        old = self.put("The synthetic note was written in plain English for this fixture.", None)
        self.sql("UPDATE canonical.span SET language = 'und', language_confidence = NULL, language_deferred = 'fixture'"
                 " WHERE revision_id = %s", (old,))
        # A language is found later only after a restore's review.
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": "fixture", "fault_class": "machine_loss", "log_position_applied": 0, "proof": "proven"}))
        self.sql("UPDATE canonical.scope_config SET reviewed_language_binding = %s, restore_ref = 'fixture',"
                 " eligible_processors = eligible_processors || %s", (Jsonb(lang.binding()), Jsonb(["upms.lang"])))
        self.index()
        self.at(5000)
        self.assertTrue(deferred_language.run_once(self.inst.index_jobs, self.d.processing, lambda _: None))
        self.assertEqual(self.sql("SELECT language, analysis_generation FROM canonical.span WHERE revision_id = %s",
                                  (old,)), [("en", 1)])
        self.at(5030)
        self.assertEqual(self.ages(), {"ordinary": 30, "sweep": 30})
        self.index()

    def test_p33r2_nothing_is_claimed_of_the_time_before_upmsd_started(self):
        self.at(0)
        self.put("Synthetic note.")
        self.at(170)
        self.ask()
        self.at(171)
        self.assertEqual(self.due(), {lane: {"oldest_due_seconds": 171} for lane in ("ordinary", "sweep")})
        self.start_again()
        for second, silence in ((172, {"last_asked_seconds": None}), (400, {"last_asked_seconds": 229,
                                                                            "last_asked_at_least": True})):
            self.at(second)
            told = self.ok(self.owner, "status")["processing"]
            self.assertEqual(told["observed_seconds"], second - 171)
            self.assertEqual(told["due_work"], {lane: {"oldest_due_seconds": second, **silence}
                                                for lane in ("ordinary", "sweep")})
            unknown = {"count": None, "last": None, "covered_seconds": 0}
            self.assertEqual(told["worker_ends"], {"ordinary": unknown, "sweep": unknown})
        self.ask("sweep")
        self.assertEqual(self.due()["sweep"], {"oldest_due_seconds": 400})
        # A restore from an earlier backup: nothing says whether the note was searchable until then.
        self.at(500)
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id = 'earlier'")
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": "earlier", "fault_class": "machine_loss", "log_position_applied": 0, "proof": "proven"}))
        self.at(530)
        self.assertEqual(self.ages(), {"ordinary": (30,), "sweep": (30,)})
        self.put("Synthetic note after the restore.")
        self.index()

    def restored(self):
        identity = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": identity, "fault_class": "machine_loss", "log_position_applied": 0, "proof": "proven"}))
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id = %s", (identity,))

    def test_p33r5_W53_a_restore_leaves_a_request_and_a_rotation_their_time(self):
        """F-B57-05: each still waits in the restored store, with the time of its own commit. Only what an index part from
        after the backup may have served counts from the restore."""
        for start, begin in ((0, lambda: self.request("E1")), (1000, lambda: self.inst.index_jobs.rotate(self.scope, new_id()))):
            with self.subTest(start=start):
                self.at(start)
                begin()
                self.at(start + 100)
                self.restored()
                self.at(start + 150)
                self.assertEqual(self.ages(), {"ordinary": 150})
                self.note("Synthetic note after the restore.")
                self.at(start + 160)
                self.assertEqual(self.ages(), {"ordinary": 160, "sweep": 10})
                self.at(start + 200)
                self.restored()
                self.at(start + 230)
                self.assertEqual(self.ages(), {"ordinary": (230,), "sweep": (30,)})
                self.done("rebuild")

    def test_p33r5_W53_an_attempt_that_changed_nothing_ends_no_silence(self):
        """F-B57-05: one attempt is abandoned and one fails. Nobody ever asked, and the work is as old as before."""
        self.new_instance()
        self.at(100)
        self.request("E1")
        self.truth.wait(100, "E1", "rebuild")
        self.at(130)
        self.note("Synthetic note beside the rebuild.")
        self.at(140)
        jobs = self.inst.index_jobs
        jobs.abandoned(jobs.begin(self.scope, "rebuild", "E1"))
        self.at(150)
        job = jobs.begin(self.scope, "append", "E2")
        self.assertEqual(jobs.publish(job, failed=[(*ref, "index_input") for ref in job.selected]), "failed")
        self.at(210)
        self.assertEqual(self.check(), {"ordinary": {"oldest_due_seconds": 110, "last_asked_seconds": 110},
                                        "sweep": {"oldest_due_seconds": 80, "last_asked_seconds": 80}})
        self.sql("DELETE FROM serving.index_retry")
        self.done("rebuild")

    def test_p33r5_W53_a_failed_batch_that_completes_a_rebuild_ends_work(self):
        """The last batch fails for the second time, and the rebuild is published without its note. No record says any
        more that the ordinary lane had work before the second request. No older part is there that it could replace."""
        for number in range(2):
            self.put(f"Synthetic indexed note {number}.")
        self.index()
        self.sql("DELETE FROM serving.e1_body")
        self.sql("DELETE FROM canonical.segment WHERE tier = 'E1'")
        self.new_instance()
        self.at(0)
        lost = self.note("Synthetic note whose payload fails to open.")
        self.done("append", "E2")
        self.request("E1")
        self.truth.wait(0, "E1", "rebuild")
        spans, = self.sql("SELECT count(*) FROM canonical.span")[0]
        jobs = self.inst.index_jobs
        with patch.object(jobs, "batch_spans", spans - 1):
            self.build("rebuild", tier="E1")
        self.at(50)
        self.request("E2")
        self.truth.wait(50, "E2", "rebuild")
        payload = Path(self.inst.store.objects) / lost[:2] / lost
        held = payload.with_name(payload.name + ".held")
        payload.rename(held)
        try:
            for second, outcome in ((90, "failed"), (100, "published")):
                self.at(second)
                job = jobs.begin(self.scope, "rebuild", "E1")
                self.assertEqual(jobs.publish(job, failed=[(*ref, "payload_io") for ref in job.selected]), outcome)
        finally:
            held.rename(payload)
        self.truth.end(100, "E1", "rebuild")
        self.at(200)
        self.assertEqual(self.due()["ordinary"], {
            "oldest_due_seconds": 150, "last_asked_seconds": 150, "last_asked_at_least": True})
        self.sql("DELETE FROM serving.index_retry")
        self.done("rebuild")
        self.index()

    def test_p33r6_W53_a_stage_that_an_attempt_takes_away_ends_work(self):
        """F-B60-04: a stage that no worker can go on with is the only reason for a rebuild. An attempt removes it and is
        abandoned. No record says any more that the lane had work before the request."""
        for number in range(2):
            self.put(f"Synthetic indexed note {number}.")
        self.index()
        self.new_instance()
        self.at(10)
        with patch.object(self.inst.index_jobs, "batch_spans", 1):
            self.build("rebuild", tier="E1")
        self.sql("UPDATE canonical.segment SET analyzer_version = 'earlier' WHERE state = 'building'")
        self.truth.wait(10, "E1", "rebuild", known=False)
        self.at(50)
        self.request("E2")
        self.truth.wait(50, "E2", "rebuild")
        self.check(bounds=["ordinary"])
        self.at(100)
        self.inst.index_jobs.abandoned(self.inst.index_jobs.begin(self.scope, "rebuild", "E1"))
        self.truth.end(100, "E1")
        self.at(200)
        self.assertEqual(self.check(bounds=["ordinary"])["ordinary"], {
            "oldest_due_seconds": 150, "last_asked_seconds": 100, "last_asked_at_least": True})
        self.done("rebuild", "E2")

    def test_p33r3_W53_new_work_does_not_say_when_a_worker_last_asked(self):
        """W-53, Restart: asked at 0, started again at 50, new work at 60, and later one lane asks."""
        self.at(0)
        self.poll()
        self.at(50)
        self.another_upmsd()
        self.at(60)
        self.note("Synthetic note after the start.")
        for second in (100, 109, 110, 200):
            self.at(second)
            self.check()
        self.poll("sweep")
        for second in (259, 260):
            self.at(second)
            self.check()
        self.poll("ordinary")
        self.at(330)
        self.check()
        self.done("append")

    def test_p33r2_embedding_waits_since_it_was_allowed_and_a_model_was_there(self):
        """F-B37-03: no record says whether an earlier upmsd had the model."""
        def revise(processors):
            self.sql("INSERT INTO canonical.scope_config SELECT * FROM jsonb_populate_record(NULL::canonical.scope_config,"
                     " (SELECT to_jsonb(c) || jsonb_build_object('revision_no', revision_no + 1, 'eligible_processors',"
                     " %s::jsonb, 'committed_at', clock_timestamp()) FROM canonical.scope_config c WHERE scope_id = %s"
                     " ORDER BY revision_no DESC LIMIT 1))", (json.dumps(processors), self.scope))
            self.sql("UPDATE canonical.scope SET config_revision = config_revision + 1 WHERE scope_id = %s", (self.scope,))

        held = self.sql("SELECT eligible_processors FROM canonical.scope_config ORDER BY revision_no DESC LIMIT 1")[0][0]
        # Everything before this case counts as embedded.
        self.enterContext(patch.object(self.inst.index_jobs, "model_directory", self.model_directory))
        self.build(tier="A")
        self.at(0)
        self.start_again()
        self.assertEqual(self.ages(), {})
        self.at(10)
        self.put("Synthetic note to embed.")
        self.index()
        self.at(40)
        self.assertEqual(self.ages(), {"sweep": 30})
        self.start_again()
        self.at(100)
        self.assertEqual(self.ages(), {"sweep": (60,)})
        revise([])
        self.assertEqual(self.ages(), {})
        self.at(120)
        revise(held)
        self.at(150)
        self.assertEqual(self.ages(), {"sweep": 30})


    def reports(self, start, *turns):
        """What the lane's processes tell ``upmsd``, each when it begins, and when each ended. The real supervisor runs
        with a clock of its own from ``start``, and each process ends after ``ran`` seconds and is noticed ``late``.
        An end that leaves no time of its own is the one that was noticed."""
        ran = subprocess.run([sys.executable, "-W", "ignore", "-c", SUPERVISED, json.dumps([start, *turns])],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(ran.returncode, 0, ran.stderr)
        told = [json.loads(line) for line in ran.stdout.splitlines()]
        self.assertEqual(len(told), len(turns))
        self.assertTrue(all(report["since"] <= end[0] <= report["until"] for _, report in told for end in report["ends"]))
        return told, [(at + turn[0] + (turn[1] == "unstamped") * turn[2], ENDED_BY.get(turn[1], turn[1])) for (at, _), turn in zip(told, turns) if turn[1]]

    def test_p33r3_W54_a_count_of_ends_from_the_exit_to_the_status(self):
        """F-B43-05: each process ends at a known second. The reference counts the seconds that a delivered report covers
        and the ends in them, and the status must say the same in data and in text."""
        delivered, caused = [], []

        def check(second, **known):
            self.at(second)
            now = 1000 + second
            covered = {at for since, until in delivered for at in range(since, until)} & set(range(now - 300, now))
            ends = [reason for at, reason in sorted(caused) if now - 300 < at <= now
                    and any(since <= at <= until for since, until in delivered)]
            expected = {"count": len(ends) if covered else None, "last": ends[-1] if ends and covered else None,
                        **({} if len(covered) == 300 else {"covered_seconds": len(covered)})}
            told = self.ok(self.owner, "status")["processing"]["worker_ends"]
            self.assertEqual(told, json.loads(self.direct_cli(["status"], operation="status")[0])["processing"]["worker_ends"])
            self.assertEqual(told["ordinary"], expected, second)
            self.assertEqual(told["sweep"], {"count": None, "last": None, "covered_seconds": 0})
            self.assertEqual({name: expected.get(name) for name in known}, known, second)

        def deliver(report, late=0):
            at, told = report
            self.at(at - 1000 + late)
            with self.indexer() as client:
                client.call("index_schedule", lane="ordinary", **told)
            delivered.append((told["since"], told["until"]))
            check(at - 1000 + late)

        self.at(0)
        self.start_again()
        check(0, count=None)
        # Ended at 1 s and noticed at 305 s; ended at 316 s; by its watcher at 327 s; then one that leaves no time.
        told, ended = self.reports(1000, (1, "held", 304), (10, "revoked_lease_held", 0), (10, "watched", 0),
                                   (10, "unstamped", 5), (0, "", 0))
        caused += ended
        deliver(told[0])
        deliver(told[1])
        check(306, count=0, last=None, covered_seconds=None)
        deliver(told[2], late=3)
        check(330, count=1, last="revoked_lease_held", covered_seconds=286)
        deliver(told[3])
        check(told[3][0] - 1000, count=2, last="lease_deadline", covered_seconds=None)
        deliver(told[4])                            # the lost time leaves a gap, and every end counts (F-B60-06)
        check(told[4][0] - 1000, count=3, last="lease_deadline", covered_seconds=285)
        check(616, count=2, last="lease_deadline")  # each end leaves after 300 s, also without another report
        check(640, count=1, last="lease_deadline")
        # Only the worker starts anew, 3 s after the last report of the one before.
        first, ended = self.reports(1700, (20, "revoked_lease_held", 0), (0, "", 0))
        caused += ended
        for report in first:
            deliver(report)
        again = first[-1][0] + 3
        second, ended = self.reports(again, (270, "lease_drop_unconfirmed", 0), (0, "", 0))
        caused += ended
        for report in second:
            deliver(report)
        check(second[-1][0] - 1000, count=2, last="lease_drop_unconfirmed", covered_seconds=290)
        # Only upmsd starts anew: the worker still knows its own whole history.
        self.start_again()
        delivered.clear()
        deliver(second[-1])
        check(second[-1][0] - 1000, count=1, last="lease_drop_unconfirmed", covered_seconds=270)

    def test_p33r3_a_report_of_ends_says_which_time_it_covers(self):
        self.at(100)
        for told in ({"ends": [[1000, "lease_deadline", new_id()]]}, {"since": 1000}, {"until": 1000}, {"since": 1050, "until": 1040},
                     {"since": 1000, "until": 1101}, {"since": 1000, "until": 1100, "ends": [[999, "lease_deadline", new_id()]]},
                     {"since": 1000, "until": 1050, "ends": [[1051, "lease_deadline", new_id()]]},
                     {"since": 1000, "until": 1050, "ends": [[1020, "lease_deadline"]]},
                     {"since": 1000, "until": 1050, "ends": [[1020, "lease_deadline", "no ID"]]}):
            with self.subTest(told=told), self.indexer() as client, self.assertRaises(UpmsError) as refused:
                client.call("index_schedule", lane="ordinary", **told)
            self.assertEqual(refused.exception.fields["reason"], "index_trigger")


# The supervisor of the worker's processes, with a clock of its own. Each process tells ``upmsd`` what the real lane tells
# it, runs for so long, and ends as it is told: over a lease that it holds, by the watcher of its leases, without a time
# of its own, or for the named reason. The parent notices that end only later.
ENDED_BY = {"held": "lease_deadline", "watched": "lease_deadline", "unstamped": "lease_deadline"}
SUPERVISED = r'''
import json, os, select, sys
from contextlib import nullcontext
from types import SimpleNamespace
from upms import worker

(start, *turns), turn = json.loads(sys.argv[1]), 0
now = [start]


class Exits:
    def __init__(self):
        self.real = select.poll()
        self.register, self.unregister = self.real.register, self.real.unregister

    def poll(self, wait=None):
        global turn
        if wait is not None:
            now[0] += round(wait / 1000)
            return []
        found = self.real.poll()
        now[0] += turns[turn][0] + turns[turn][2]
        turn += 1
        return found


def schedule(operation, lane, **told):
    print(json.dumps([now[0], told]), flush=True)
    return {"work": []}


def serve(lane, ends, since):
    cfg = SimpleNamespace(owner_dir="", service_dir="", objects="", socket="", tenant="", worker_conninfo=str)
    if not worker._serve_lane(cfg, lane, ends=ends, since=since):
        return 9
    ran, how, _ = turns[turn]
    watchdog = worker._LeaseWatchdog(lambda: now[0])
    if how:
        watchdog.limit(now[0] + ran)
    now[0] += ran
    if how == "held":
        watchdog.limit(now[0] + 60)
    if how == "watched":
        watchdog._watch()
    if how == "unstamped":
        os._exit(worker.DEADLINE_EXIT)
    if how:
        worker._end(how.encode())
    return 0


worker.time = SimpleNamespace(monotonic=lambda: now[0])
worker.select = SimpleNamespace(poll=Exits, POLLIN=select.POLLIN)
worker.gateb_entry = SimpleNamespace(admit=lambda cfg: nullcontext())
worker.ObjectStore = lambda path: SimpleNamespace(close=lambda: None)
worker.IndexClient = lambda *_: nullcontext(SimpleNamespace(call=schedule))
raise SystemExit(worker._lasting(serve, ["ordinary"]))
'''


class LaneSilence(unittest.TestCase):
    """D4 §20, *Last asking*, on a new instance that no worker asked: ``Processing`` against a reference that plays every
    second. Each job of the fixture has text since a second, another cause since a second, or both."""
    NOW = 200

    def told(self, jobs, ended=-1000, texts=0):
        def day(second):
            return datetime(2026, 1, 1, tzinfo=UTC) + timedelta(seconds=second)

        work = [{"scope": scope, "tier": tier, "paused": False, "requested": rest is not None,
                 "oldest": day(text or 0) if text is not None and not hidden or marks and texts else None, "causes": (
                     (None if text is None else day(text), [] if hidden else marks),
                     (None if rest is None else day(rest), marks if hidden else []))}
                for scope, tier, text, rest, hidden, marks in jobs]
        processing = resources.Processing(clock=lambda: self.NOW + 1000)
        processing.started, processing.seen, processing.seen_at = 0, {"loss": 1150}, 1150
        lanes = {lane: found for lane in ("ordinary", "sweep") if (found := index_jobs.IndexJobs.lane(work, lane))}
        lines = processing.due_work({"lanes": lanes, "ended": day(ended), "first": True}, day(self.NOW), processing.cut())
        return {lane: (line.get("last_asked_seconds", "short"), line.get("last_asked_at_least", False))
                for lane, line in lines["due_work"].items()}

    def test_p33r4_W53_each_lane_since_it_had_work_without_a_break(self):
        """F-B52-07: every order of up to three jobs with their text and their other cause."""
        def lanes(jobs, second):
            present = [text is not None and text <= second for _, _, text, rest, *_ in jobs
                       if min(at for at in (text, rest) if at is not None) <= second]
            return {"sweep"} & {"sweep" for has in present if has} | (
                {"ordinary"} if len(present) > 1 or present == [False] else set())

        kinds = [kind for kind in product((None, 20, 60, 110), repeat=2) if kind != (None, None)]
        for number in (1, 2, 3):
            for causes in combinations_with_replacement(kinds, number):
                jobs = [("scope", str(tier), *cause, False, []) for tier, cause in enumerate(causes)]
                expected = {}
                for lane in lanes(jobs, self.NOW):
                    since = next((second + 1 for second in range(self.NOW, -1, -1) if lane not in lanes(jobs, second)), 0)
                    expected[lane] = (self.NOW - since, False)
                self.assertEqual(self.told(jobs), expected, causes)
                for lane, (seconds, bound) in self.told(jobs, ended=80).items():       # and work ended at 80 s
                    if seconds is not None:
                        self.assertLessEqual(seconds, expected[lane][0], causes)
                    self.assertEqual(bound or seconds is None, expected[lane][0] >= 120, causes)

    def test_p33r4_W53_a_job_in_another_lane_before(self):
        """The text waits since 20 s. At a time that nobody knows, and seen at 150 s, a loss left only a rebuild without
        text. Before that the job was the sweep's."""
        lost = ("scope", "A", 20, None, True, ["loss"])
        self.assertEqual(self.told([lost]), {"ordinary": (None, False)})
        self.assertEqual(self.told([lost, ("other", "E1", None, 70, False, [])]), {"ordinary": (130, True)})

    def test_p33r4_W53_two_jobs_of_one_tier_can_have_been_one(self):
        """Text since 20 s and a rotation since 20 s. An index result at 90 s made an append of the text possible."""
        text, rest = ("scope", "E1", 20, None, False, []), ("scope", "E1", None, 20, False, [])
        self.assertEqual(self.told([text, rest], ended=90), {"sweep": (180, True), "ordinary": (110, True)})
        self.assertEqual(self.told([("scope", "A", 20, None, False, [])], ended=90), {"sweep": (110, True)})
        # Two tiers were two jobs all the time.
        self.assertEqual(self.told([text, ("scope", "E2", 20, None, False, [])], ended=190),
                         {"sweep": (180, True), "ordinary": (180, True)})

    def test_p33r4_W53_text_of_an_unknown_time_ends_no_silence(self):
        """A rotation since 10 s, and since a time that nobody knows, seen at 150 s, the same job has text. The second
        job came at 100 s. Whether the first was still without text then is not known."""
        self.assertEqual(self.told([("scope", "E1", None, 10, False, ["loss"]) , ("scope", "E2", None, 100, False, [])],
                                   texts=1), {"sweep": (None, False), "ordinary": (100, True)})

    def test_p33r4_W53_readings_that_end_in_another_order(self):
        """F-B52-08: the reading of 10 s ends after that of 20 s. Both saw the first loss. What the late one saw is not
        kept: a cause that was gone by 20 s must not come back, and for the first loss a bound from 20 s is true too."""
        def read(at, *marks):
            job = {"scope": "scope", "paused": False, "requested": True, "oldest": None, "causes": ((None, []), (None, marks))}
            work = {"lanes": {"ordinary": [job]}, "ended": datetime.now(UTC), "first": False}
            return processing.due_work(work, datetime.now(UTC), (at, {"ordinary": at}, {}))["due_work"]["ordinary"]

        unknown = {"oldest_due_seconds": None}
        for later, told in (("first", {"oldest_due_seconds": 10, "oldest_due_at_least": True}), ("ended by 20", unknown)):
            processing = resources.Processing(clock=lambda: 0)
            self.assertEqual(read(20, "first"), unknown)
            self.assertEqual(read(10, "first", "ended by 20"), unknown)
            self.assertEqual(read(30, later), told)


class StatusForAnother(QueueFixture):
    def test_p33r_somebody_who_is_not_the_owner_reads_no_owner_line(self):
        """D4 §20: ``upms`` is the owner's. Another person's status holds nothing of the owner's workload or store."""
        self.sql("DROP INDEX canonical.principal_one_human")    # the pilot provisions one person
        other = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("principal", {
            "principal_id": other, "principal_kind": "human", "credential_hmac": bytes(32)}))
        self.put("Synthetic note of the owner.")
        owner, peer = self.connection("cli"), self.connection("cli")
        peer.owner = other                          # as ``hello`` sets it from the person's credential
        lines = []
        for conn in (owner, peer):
            told = self.ok(conn, "status")
            lines.append([name in part for name, part in (
                ("live_inventory", told), ("hostcheck", told), ("due_work", told["processing"]),
                ("worker_ends", told["processing"]), ("observed_seconds", told["processing"]),
                ("deferred_language", told["coverage"]))])
        self.assertEqual(lines, [[False] + [True] * 5, [False] * 6])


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

        with ThreadPoolExecutor(max_workers=1) as lane, patch.object(worker, "IndexClient", recorded):
            try:
                with self.capture_at_work("Synthetic capture that the worker's lane has to wait for."):
                    done = lane.submit(worker._serve_lane, self.worker_settings(), "ordinary", stop, self.model_binding)
                    self.assertTrue(refused.wait(60))
                    # Capture can end the pass at the first refusal.
                    self.assertIn(asked[0], waiting)
                    self.assertNotEqual(asked[0][1], "A")
                    self.assertEqual(started, [])
                with self.indexer() as client:
                    queue = [self.named(job) for job in client.call("index_schedule", lane="ordinary")["work"]]
                released.set()
                self.assertTrue(embedding.wait(120))
            finally:
                stop.set()
                released.set()
            done.result(60)
        self.assertCountEqual(queue, waiting)
        self.assert_indexing_first(started, waiting)

    def assert_indexing_first(self, started, waiting):
        tiers = [tier for _, tier, _ in started]
        self.assertIn("A", tiers, "no embedding started after capture")
        first = tiers.index("A")
        self.assertCountEqual(started[:first], [job for job in waiting if job[1] != "A"])
        self.assertIn(started[first], waiting)

    def test_X25_no_embedding_starts_before_the_indexing_that_a_capture_held_back(self):
        """End capture at the embedding request or at pass completion, whichever comes first."""
        from upms import worker

        waiting = [self.named(job) for job in self.both_queues()]
        refused = []
        started, reached, released = [], Event(), Event()

        @contextmanager
        def recorded(*_):
            with self.indexer() as client:
                call = client.call

                def record(operation, **args):
                    if operation == "index_begin" and args.get("tier") == "A" and not released.is_set():
                        reached.set()
                        self.assertTrue(released.wait(60))
                    try:
                        reply = call(operation, **args)
                    except UpmsError as error:
                        if operation == "index_begin":
                            refused.append((self.named(args), error.code, error.fields.get("reason")))
                        raise
                    if operation == "index_begin":
                        started.append(self.named(args))
                    return reply

                client.call = record
                yield client

        with ThreadPoolExecutor(max_workers=1) as lane, patch.object(worker, "IndexClient", recorded):
            try:
                with self.capture_at_work("Synthetic capture that ends in the middle of a pass."):
                    done = lane.submit(worker._serve_lane, self.worker_settings(), "ordinary", None, self.model_binding)
                    done.add_done_callback(lambda _: reached.set())
                    self.assertTrue(reached.wait(60))
                    self.assertEqual(started, [])
            finally:
                released.set()
            done.result(120)                    # the pass ended; how it reports a refusal is not stated in §16
            self.assertTrue(refused)
            self.assertIn(refused[0][0], waiting)
            self.assertNotEqual(refused[0][0][1], "A")
            for _, code, reason in refused:
                self.assertEqual((code, reason), ("processing_deferred", "capture_priority"))
            if not any(tier == "A" for _, tier, _ in started):
                self.assertTrue(worker._serve_lane(self.worker_settings(), "ordinary", None, self.model_binding))
        self.assert_indexing_first(started, waiting)

    def worker_settings(self):
        return SimpleNamespace(data_dir=self.cfg.data_dir, owner_dir=self.cfg.owner_dir, service_dir=self.cfg.service_dir,
                               objects=self.cfg.objects, socket=self.cfg.socket, tenant=self.tenant,
                               worker_conninfo=lambda: self.worker_dsn)

    @staticmethod
    def named(job):
        return job["scope"], job.get("tier", "E1"), job["mode"]


# upmsd as it is started, except that the host volume reports no free space while the named file exists.
VOLUME_REPORT = """
import os, runpy, sys
from types import SimpleNamespace
full, reported = sys.argv.pop(1), os.statvfs
os.statvfs = lambda path: SimpleNamespace(f_bavail=0, f_frsize=1) if os.path.exists(full) else reported(path)
runpy.run_module("upms.daemon", run_name="__main__", alter_sys=True)
"""


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN and test_restore_assembly.MODEL_DIR,
                     "requires local daemon processes and the pinned embedding model")
class QueueProcesses(test_restore_assembly.ServedProcess, unittest.TestCase):
    """X25 on a running upmsd: captures by `upms add`, indexing and embedding by `upms-worker --once`. One pass
    covers both lanes. The age sweep has its own capacity (§16)."""

    def setUp(self):
        super().setUp()
        self.full_volume = Path(self.root) / "volume-is-full"
        self.daemon_program = "-c", VOLUME_REPORT, str(self.full_volume)
        self.restart(None)

    def whole_pass(self):
        with self.index_worker("--once") as process:
            lines = process.stderr.read().decode().splitlines()
            return process.wait(60), lines

    def drain_queues(self):
        self.assertEqual(self.whole_pass(), (0, []))
        # Sweep first can leave a newly oldest job reserved for the next sweep.
        ordinary, sweep = self.queue()
        self.assertEqual(ordinary, [])
        if sweep:
            self.assertEqual(len(sweep), 1)
            self.assertEqual(self.whole_pass(), (0, []))
            self.assertEqual(self.queue(), [[], []])

    def status(self):
        return self.result(self.front("status"))

    def add(self, text):
        return self.front("add", text)

    def starts(self):
        """The kind of each processing attempt of the index worker, in the order in which they began."""
        return [kind for kind, in self.sql_target(
            "SELECT processing_kind FROM canonical.processing WHERE invoker='indexer' AND outcome='uncertain'"
            " ORDER BY commit_position")]

    def queue(self):
        """The kinds of work that wait: the ordinary lane's in its order, and the sweep's."""
        kinds = {"E1": "e1_segment", "E2": "e2_rule_extraction", "A": "embedding"}
        with IndexClient(self.product_cfg.socket, self.places()) as client:
            return [[kinds[job.get("tier", "E1")] for job in client.call("index_schedule", lane=lane)["work"]]
                    for lane in ("ordinary", "sweep")]

    def records(self):
        """Each record, and the bytes of each stored object."""
        objects = Path(self.product_cfg.objects)
        return (self.sql_target("SELECT revision_id FROM canonical.record ORDER BY 1"),
                {str(path.relative_to(objects)): path.read_bytes() for path in objects.rglob("*") if path.is_file()})

    def test_X25_capture_then_indexing_then_embedding_in_a_running_instance_and_nothing_at_the_reserve(self):
        with self.client() as client:
            oldest = self.capture(client, "Synthetic oldest text that waits.")
        (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (oldest,))
        with self.worker(scope) as process:                     # the oldest text is embedded, but not indexed
            self.assertEqual(process.wait(60), 0)
        with self.client() as client:
            for n in range(3):
                self.capture(client, f"Synthetic text {n} that waits for every tier.")
        self.assertEqual(self.starts(), ["embedding"])
        ordinary, sweep = self.queue()
        self.assertCountEqual(ordinary, ["e2_rule_extraction", "embedding"])
        self.assertEqual(sweep, ["e1_segment"])
        self.assertFalse(self.status()["processing"]["deferred"])

        # A real capture is at work: its commit waits for a table that the test holds.
        count = "SELECT count(*) FROM canonical.record WHERE home_scope=%s"
        (before,), = self.sql_target(count, (scope,))
        with (psycopg.connect(self.product_cfg.core_conninfo()) as holder, ThreadPoolExecutor(1) as pool,
              self.index_worker("--once") as worker):
            holder.execute("LOCK TABLE canonical.event IN EXCLUSIVE MODE")
            captured = pool.submit(self.add, "Synthetic capture that competes with both queues.")
            try:
                deadline = time.monotonic() + 30
                while not self.sql_target("SELECT 1 FROM pg_locks WHERE NOT granted"
                                          " AND relation='canonical.event'::regclass"):
                    self.assertLess(time.monotonic(), deadline, "the capture never reached its commit")
                    time.sleep(0.02)
                refusal = b"upms-worker: index_job_refused processing_deferred\n"
                self.assertEqual(self.await_line(worker, (b"upms-worker: ",)), refusal)
                during = self.status()
                self.assertFalse(captured.done())
                # Only the separately reserved age sweep may start beside capture.
                self.assertIn(self.starts(), (["embedding"], ["embedding", "e1_segment"]))
            finally:
                holder.rollback()
            self.assertEqual(captured.result(60).returncode, 0)
            self.assertEqual(worker.wait(120), 1)       # as built today: §16 orders the work, not this code
            self.assertIn(worker.stderr.readlines(), ([], [refusal]))
        self.assertEqual((during["processing"]["capture_in_flight"], during["processing"]["deferred"]), (1, True))
        self.assertGreater(during["queue_depth"]["index"], 0)
        prior = self.starts()
        self.assertIn(prior, (["embedding"], ["embedding", "e1_segment"]))
        (after,), = self.sql_target(count, (scope,))
        self.assertGreater(after, before)
        # Then indexing, then embedding, as they wait now. The new text waits for every kind.
        ordinary, sweep = self.queue()
        # A sweep that covered the latest capture can move the oldest job to E2.
        indexing = ["e1_segment", "e2_rule_extraction"]
        self.assertEqual(len(sweep), 1)
        self.assertIn(sweep[0], indexing)
        ordinary_index = next(kind for kind in indexing if kind != sweep[0])
        self.assertCountEqual(ordinary, [ordinary_index, "embedding"])
        self.drain_queues()
        starts = self.starts()[len(prior):]
        self.assertCountEqual(starts, [*indexing, "embedding"])
        self.assertLess(starts.index(ordinary_index), starts.index("embedding"))
        self.assertFalse(self.status()["processing"]["deferred"])

        # A capture does not wait for a job that is running.
        with self.client() as client:
            self.capture(client, "Synthetic text for one more round.")
        with self.index_worker("--once", failpoint="index.mid_build") as worker:
            self.await_line(worker, (b"failpoint index.mid_build",))
            self.assertEqual(self.status()["processing"]["index_in_flight"], 1)
            self.assertEqual(self.add("Synthetic capture beside a running index job.").returncode, 0)
            self.assertIsNone(worker.poll())

        # Only the host volume is full: capture, indexing and embedding stop, and nothing is deleted.
        before, started = self.records(), self.starts()
        self.full_volume.touch()
        full = self.status()
        self.assertEqual((full["disk"]["state"], full["processing"]["deferred"]), ("disk_reserve", True))
        self.assertEqual(full["queue_depth"]["index"], 3)
        late = self.add("Synthetic late capture.")
        self.assertEqual((late.returncode, "disk_reserve" in late.stderr), (1, True))
        self.assertEqual(self.whole_pass(), (1, ["upms-worker: index_job_refused disk_reserve"] * 3))
        self.assertEqual((self.records(), self.starts()), (before, started))
        self.full_volume.unlink()
        self.assertEqual(self.status()["disk"]["state"], "available")
        self.assertEqual(self.add("Synthetic capture once there is room.").returncode, 0)
        self.drain_queues()
        self.assertEqual(self.status()["queue_depth"]["index"], 0)


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN and test_restore_assembly.MODEL_DIR,
                     "requires local daemon processes and the pinned embedding model")
class StoppedDaemon(test_restore_assembly.ServedProcess, unittest.TestCase):
    """F-B2-04 with processes of their own: upmsd stops in order or is killed while a worker builds."""

    def test_F_B2_04_neither_stop_of_upmsd_counts_against_the_span_and_the_restart_settles_the_attempt(self):
        for name in ("terminate", "kill"):
            with self.subTest(name):
                with self.client() as client:
                    revision = self.capture(client, f"Synthetic text before a {name}.")
                with self.index_worker("--once", failpoint="index.mid_build") as worker:
                    self.await_line(worker, (b"failpoint index.mid_build",))
                    getattr(self.proc, name)()
                    self.proc.wait(60)
                self.stop()
                self.start()
                self.assertEqual(self.sql_target("SELECT revision_id, attempts, reason FROM serving.index_retry"), [])
                self.assertEqual(self.sql_target("SELECT state FROM canonical.release_right WHERE state = 'sending'"
                                                 " AND starts_with(send_owner_connection, 'worker:')"), [])
                for _ in range(4):
                    with self.index_worker("--once") as worker:
                        worker.stderr.read()
                self.assertEqual(self.sql_target("SELECT count(DISTINCT tier) FROM canonical.segment WHERE state ="
                                                 " 'published' AND span_ranges ? %s", (revision,)), [(3,)])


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
        # Only for this test: with this bound a later test of the class would index a part of its records.
        self.enterContext(patch.object(self.jobs, "batch_spans", min(self.jobs.batch_spans, max(2, burst // 4))))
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
        from upms.index_jobs import APPEND, REBUILD

        shared, targets, keep = word(), [], []
        for number in range(3):                              # each target in segments of its own
            targets.append(self.put(f"Synthetic {shared} overloaded target {number} issue #778{number}."))
            keep.append(self.put(f"Synthetic {shared} kept record {number}."))
            for tier in ("E1", "E2", "A"):
                self.build(APPEND if number else REBUILD, tier=tier)
        owner = self.connection("cli")
        identities = [self.drop([target], self.owner)["deletion_id"] for target in targets]
        throttled = failed = None
        simulated = 0.0
        # Overload: the rewrite makes no progress, so no target can be met.
        with patch.object(purge, "_step", lambda *args: None):
            for hour in range(30):
                reply = self.call(owner, "capture_direct", request_id=new_id(), text=f"Synthetic hour {hour}.")
                if reply["result"].get("result", {}).get("error") == "capture_rejected" and throttled is None:
                    self.assertEqual(reply["result"]["result"]["reason"], "purge_backpressure")
                    throttled = simulated
                self.tick()
                states = {self.state_of(identity) for identity in identities}
                if "purge_failed" in states and failed is None:
                    failed = simulated
                # The barriers are seconds apart: once one target is missed, every one is, and none is hidden.
                self.assertEqual(states == {"purge_failed"}, failed is not None, (hour, states))
                if failed is not None:
                    for identity in identities:
                        self.assertEqual(self.status(identity)["state"], "purge_failed", hour)
                # Purge debt is reported throughout, before and after the miss.
                debt = self.ok(owner, "status")["purge_debt"]
                self.assertGreater(debt["bytes"], 0, hour)
                self.assertGreaterEqual(debt["segments"], len(targets), hour)
                if hour % 6 == 0 or hour == 29:
                    # Nothing has been rewritten, so the barriers alone hide the targets.
                    self.assertEqual(set(self.visible_search(shared)[0]["groups"]["exact"]), set(keep), hour)
                    for target in targets:
                        self.assertEqual(self.envelope(self.expand(revision=target))["error"]["error"],
                                         "not_found_or_unauthorized")
                simulated += 3600
                self.advance(3600)
        self.assertIsNotNone(throttled)
        self.assertIsNotNone(failed)
        # Ingestion is throttled first, within the last hour before the target; the miss is reported.
        self.assertLess(throttled, failed)
        self.assertGreaterEqual(throttled, TARGET - 2 * 3600)
        self.assertGreater(failed, TARGET - 3600)
        for identity in identities:
            self.assertEqual(self.status(identity)["state"], "purge_failed")
            self.assertTrue(self.sql("SELECT missed_target FROM canonical.deletion WHERE deletion_id = %s",
                                     (identity,))[0][0])
        self.assertTrue(set(targets) <= self.live_members()["E1"])     # the overload rewrote nothing
        # Capture resumes once the target is missed and reported; the purge then completes.
        self.assertIsNone(self.call(owner, "capture_direct", request_id=new_id(),
                                    text="Synthetic after the miss.")["result"].get("result", {}).get("error"))
        for identity in identities:
            self.finish_purge(identity)
        self.assertFalse(set(targets) & set().union(*self.live_members().values()))
        self.assertEqual(self.ok(owner, "status")["purge_debt"], {"bytes": 0, "segments": 0, "mirror_objects": 0})

    def test_T168_a_crash_in_the_burst_serves_no_target_and_the_restarted_daemon_finishes_it(self):
        """T168, "in both, a crash during a rewrite leaves no deleted content served" (annex R16). The daemon's
        objects end inside the open rewrite of each tier in turn, and new ones start on the same store.
        CrashStorage.test_S9_* in test_increment16c8a_db kills a real process there."""
        from upms.index_jobs import APPEND, REBUILD

        shared, targets, keep = word(), {}, []
        markers = {}
        for batch in range(2):
            for k in range(2):
                number = f"5150{batch}{k}"
                markers[number] = word()
                targets[number] = self.put(f"Synthetic {shared} crash target {markers[number]}, issue #{number}.")
            keep.append(self.put(f"Synthetic {shared} crash survivor, issue #5250{batch}."))
            for tier in ("E1", "E2", "A"):
                self.build(APPEND if batch else REBUILD, tier=tier)

        def catalog():
            return dict(self.sql("SELECT segment_id, tier FROM canonical.segment WHERE tenant_id = %s"
                                 " AND state = 'published'", (self.tenant,)))

        def exact(text, **options):
            found, page = set(), {"continuation_token": None}
            while page is not None:
                page, _ = self.visible_search(text, task_ref=new_id(), **options)
                found |= set(page["groups"]["exact"])
                options = {"continuation_token": page["continuation_token"]}
                page = page if page["continuation_token"] else None
            return found

        def semantic_pages(query):
            options = {"semantic_text": f"Synthetic {shared} crash target"}
            seen = set()
            while True:
                answer, text = self.visible_search(query, task_ref=new_id(), **options)
                yield answer, text
                token = answer["continuation_token"]
                if not token:
                    return
                self.assertNotIn(token, seen)
                seen.add(token)
                options = {"continuation_token": token}

        def nothing_served(when):
            self.assertEqual(exact(shared), set(keep), when)
            for query in (shared, unrelated):
                for answer, text in semantic_pages(query):
                    wire = json.dumps(answer) + text
                    self.assertFalse(any(needle in wire for needle in (*targets.values(), *markers.values())), when)
            for number, target in targets.items():
                self.assertEqual(exact(word(), routes={"structural": [f"issue:#{number}"]}), set(), when)
                self.assertEqual(self.envelope(self.expand(revision=target, detail="full"))["error"],
                                 {"error": "not_found_or_unauthorized"}, when)

        self.assertEqual(exact(shared), {*targets.values(), *keep})
        unrelated = word()
        pages = list(semantic_pages(unrelated))
        served = {hit.split(":")[0] for page, _ in pages for hit in page["groups"]["similarity_only"]}
        self.assertTrue(served & set(targets.values()), "no positive semantic-only target")
        self.assertTrue(any(marker in text for _, text in pages for marker in markers.values()))
        for number, target in targets.items():
            self.assertEqual(exact(word(), routes={"structural": [f"issue:#{number}"]}), {target})
        identities = [self.drop([target], self.owner)["deletion_id"] for target in targets.values()]
        nothing_served("after the burst")
        crashed = set()
        while crashed != {"E1", "E2", "A"}:
            before = catalog()
            fault = self.inst.failpoints = delivery.Failpoints({"purge.mid_rewrite": "fail"})
            with self.assertRaises(delivery._Injected):
                for _ in range(8):
                    self.put("Synthetic ingestion during the purge.")
                    self.inst.purge.tick()
            self.assertEqual(fault.fired, ["purge.mid_rewrite"])
            self.assertEqual(catalog(), before)                         # the rewrite was rolled back whole
            pending, = self.sql("SELECT rewrite_segments->>0 FROM canonical.deletion WHERE deletion_id = ANY(%s)"
                                " AND state = 'purging' AND rewrite_segments <> '[]' ORDER BY barrier_position"
                                " LIMIT 1", (identities,))[0]
            self.assertIn(pending, before, "a rewrite that was published is still waiting")
            crashed.add(before[pending])
            self.restart()
            self.mcp, self.owner = self.session(), self.connection("cli")
            nothing_served(f"after a crash in {before[pending]}")
            self.inst.purge.tick()                                       # this rewrite passes; the next one crashes
        for identity in identities:
            self.finish_purge(identity)
        self.assertFalse(set(targets.values()) & set().union(*self.live_members().values()))
        nothing_served("after the purge")
        for identity in identities:
            self.assertFalse(self.sql("SELECT missed_target FROM canonical.deletion WHERE deletion_id = %s",
                                      (identity,))[0][0])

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

    def at(self, when):
        # A day's work that outlasts its time would turn the clock back (F-RT4-03).
        if getattr(self, "origin", None):
            self.assertLessEqual(self.wall(), when.timestamp(), "the simulated year ran past this time")
        super().at(when)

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
        from calendar import monthrange
        from upms import backup

        year = sizing.size("UPMS_T97_EVENTS", 2_400, 100_000)
        burst = sizing.size("UPMS_T97_BURST", 0, 1_000)
        phase = sizing.Phases("T97", base.cluster(), self.root)
        self.built = set()
        inventory = {ref for ref, in self.sql("SELECT revision_id FROM canonical.event WHERE tenant_id = %s",
                                              (self.tenant,))}
        self.corrections = {}
        removed = set()           # event revisions still live; those deleted or redacted
        witness = None                              # a release record that no delivery right refers to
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

                    beginning = datetime(2031, month, 1, tzinfo=timezone.utc)
                    days = monthrange(2031, month)[1]
                    self.at(beginning)
                    start = self.sql("SELECT coalesce(max(commit_position), 0) FROM canonical.record"
                                     " WHERE tenant_id = %s", (self.tenant,))[0][0]
                    texts = [f"Synthetic pilot month {month} event {k} {word()}." for k in range(arrivals)]
                    events = []
                    for k, text in enumerate(texts):
                        if k and days * k // arrivals != days * (k - 1) // arrivals:
                            self.at(beginning + timedelta(days=days * k // arrivals))
                        events.append(self.put(text))
                    inventory |= set(events)
                    lap("capture")
                    self.keep_up()           # indexing and embedding keep up within the month (D4 §9.2)
                    lap("index")
                    rendering = self.applied_rendering(events[0])
                    expected["ancestry"].add((rendering, events[0]))      # its edit links the source
                    inventory.add(rendering)
                    note = self.own(f"Synthetic month {month} note citing an event.",
                             declarations=[{"kind": "referent", "mention": "event", "referent_ref": events[1]}])
                    inventory.add(note)
                    reply = self.send(self.mcp, "expand", revision=events[2], task_ref=f"pilot-{month}")
                    expected["release"].add(json.loads(reply["result"])["release_record_ref"])
                    envelope, result, _ = self.search(query_text=texts[2].split()[6].rstrip("."),
                                                      task_ref=f"pilot-{month}")
                    self.assertIsNotNone(result, (month, envelope["status"], envelope.get("recovery_unavailable"),
                                                  envelope["bounds"], envelope["error"]))
                    expected["release"].add(result["release_record_ref"])
                    lap("read")
                    self.at(beginning + timedelta(days=days - 1, hours=1))
                    for turn, k in enumerate(changed, month):
                        if turn % 2:
                            value = f"Synthetic correction {month} event {k}."
                            correction = self.applied("correct", events[k], conn=self.owner, replacement=value)
                            inventory.add(correction["revision_id"])
                            self.corrections[correction["revision_id"]] = value
                        else:
                            replacement = self.applied("redact", events[k], conn=self.owner,
                                                       remove_spans=[{"byte_start": 0, "byte_end": 9}])
                            # The original follows the deletion lifecycle and the replacement stands (D4 §12.5).
                            removed.add(events[k])
                            inventory.add(replacement["revision_id"])
                    for number, k in enumerate(deleted, 1):
                        self.at(beginning + timedelta(days=days - 1, hours=2)
                                + timedelta(hours=6) * number / len(deleted))
                        identity = self.drop([events[k]], self.owner)["deletion_id"]
                        expected["tombstone"].add(identity)
                        self.finish_purge(identity)
                    lap("lifecycle")
                    if burst_events:
                        facts["burst"] = self.burst([events[k] for k in burst_events], expected)
                        lap("burst_total")
                    # Purging the burst takes hours of real time, which the simulated clock follows.
                    self.at(beginning + timedelta(days=days - 1, hours=20 if burst_events else 12))
                    self.maintenance(month)
                    lap("maintenance")
                    removed |= {events[k] for k in (*deleted, *burst_events)}
                    facts["live"] = self.live(inventory - removed, removed, month)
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
                    if month == 1:
                        # A record that no delivery right refers to: a cleanup by age could remove it.
                        witness, = self.sql("SELECT release_id, committed_at FROM canonical.release r"
                                            " WHERE tenant_id = %s AND NOT EXISTS (SELECT 1 FROM canonical.release_right"
                                            " x WHERE x.release_id = r.release_id) ORDER BY commit_position LIMIT 1",
                                            (self.tenant,))
                        expected["release"].add(witness[0])
                    # Amendment 4 point 6: growth and the live inventory at the end of each month.
                    self.assertEqual(self.reported(owner, growth), growth, month)
                    lap("check")
            # The year has passed for every owner: one more round of maintenance in the next January.
            self.at(datetime(2032, 1, 15, tzinfo=timezone.utc))
            self.maintenance(13)
            seen = self.retained(seen, expected, 13)
            self.live(inventory - removed, removed, 13)
        # An ordinary processing commit came more than 90 days after the witness, which is still there.
        self.assertTrue(self.sql("SELECT 1 FROM canonical.processing WHERE tenant_id = %s AND committed_at > %s"
                                 " LIMIT 1", (self.tenant, witness[1] + timedelta(days=90))))
        self.assertFalse(self.sql("SELECT 1 FROM canonical.release_right WHERE release_id = %s", (witness[0],)))
        self.assertTrue(all(seen.values()))
        self.assertEqual(len(expected["tombstone"]), requested)
        self.assertEqual(self.reported(owner, growth), growth)

    def reported(self, owner, months):
        rows = {row["month"]: (row["records"], row["retained_payload_bytes"])
                for row in self.ok(owner, "status")["storage_growth_by_month"]}
        return {month: rows.get(month) for month in months}

    def live(self, inventory, removed, month):
        """The live inventory: an event that nobody deleted or redacted has its row and its stored payload,
        a corrected one too (D4 §12.3); a deleted or redacted one is live in neither."""
        kept = {row[0] for row in self.sql(
            "SELECT e.revision_id FROM canonical.event e WHERE e.tenant_id = %s AND NOT EXISTS (SELECT 1"
            " FROM canonical.tombstone t WHERE t.logical_or_revision_id = e.revision_id)", (self.tenant,))}
        self.assertEqual(len(kept ^ inventory), 0, ("T97 complete inventory", month))
        for ref, value in self.corrections.items():
            self.assertIn(value, self.expand(self.connection("cli"), revision=ref, detail="full")["content"])
        stored = {ref for ref in inventory | removed if self.inst.store.exists(ref)}
        self.assertEqual([len(inventory - kept), len(inventory - stored), len(removed & kept), len(removed & stored)],
                         [0, 0, 0, 0], ("T97 live inventory", month))
        began = time.monotonic()
        data, _ = self.direct_cli(["status"], operation="status")
        elapsed = time.monotonic() - began
        reported = json.loads(data)["live_inventory"]
        self.assertEqual(reported["live_event_revisions"], {"count": len(inventory), "limit": 100_000})
        # Independent census for this fixture, which contains no purges awaiting the next tick.
        expected_bytes = sum(size for size, in self.sql(
            "SELECT payload_bytes FROM canonical.event WHERE tenant_id = %s", (self.tenant,)))
        expected_bytes += sum(sealed_bytes(self).values())
        self.assertEqual(reported["protected_payload_bytes"], {"bytes": expected_bytes, "limit": 10 << 30})
        print(f"T97 status month={month} live_events={len(kept)} seconds={elapsed:.4f}", flush=True)
        return reported["live_event_revisions"]["count"]

    def burst(self, targets, expected):
        """Deletion requests inside one simulated hour, of events indexed earlier that month; every one
        reaches purged_live."""
        started = time.monotonic()
        hour = datetime(2031, 7, 31, 9, tzinfo=timezone.utc)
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
        oracle, eligible, hidden = {}, [], []
        with phase("build the store", records=part["limit"]):
            for ordinal, payload in f_env(**part):
                revision = self.capture(payload)
                month, day = 1 + ordinal % 6, 20 if ordinal % 7 == 6 else 10
                for table in ("record", "span"):
                    self.sql(f"UPDATE canonical.{table} SET committed_at = %s WHERE revision_id = %s",
                             (datetime(2030, month, day, tzinfo=timezone.utc), revision))
                if ordinal % 7 == 6:
                    self.embargo(revision)
                    hidden.append(revision)
                    continue
                eligible.append(revision)
                key = f"2030-{month:02d}"
                oracle[key] = oracle.get(key, 0) + 1
        window = {"time": {"from": "2030-01-01T00:00:00+00:00", "to": "2030-12-31T00:00:00+00:00"}}

        def spans(records, degraded=False):
            """The spans of these records; ``degraded``: those without an analyzer of their own, by D4 §9.1's
            list with D-221 (English, simplified and shared Chinese characters have one) and not by the product's rule."""
            return self.sql("SELECT count(*) FROM canonical.span WHERE revision_id = ANY(%s) AND NOT (%s AND"
                            " (language = 'en' OR language = 'zh-Hans' OR (language = 'zh' AND script IN ('Hans', 'Hani'))))",
                            (records, degraded))[0][0]

        # Nothing of the store is indexed: the structure of every eligible span is unknown, and hidden
        # spans are not counted.
        self.assertGreater(spans(hidden), 0)
        languages = self.sql("SELECT DISTINCT language FROM canonical.span WHERE revision_id = ANY(%s)",
                             (eligible + hidden,))
        self.assertTrue(languages)
        for language, in languages:
            for month in range(1, 7):
                subset = {"time": {"from": f"2030-{month:02d}-01T00:00:00+00:00",
                                   "to": f"2030-{month:02d}-28T00:00:00+00:00"},
                          "languages": [language]}
                total, = self.sql("SELECT count(*) FROM canonical.span WHERE revision_id = ANY(%s)"
                                  " AND language = %s AND extract(month from committed_at) = %s",
                                  (eligible, language, month))[0]
                self.assertEqual(self.discover(filters=subset)[1]["unknown_structure"],
                                 {"value": total, "unit": "span", "status": "exact"}, (language, month))
        for month in range(1, 7):           # only embargoed records carry a time in these days
            days = {"time": {"from": f"2030-{month:02d}-15T00:00:00+00:00", "to": f"2030-{month:02d}-28T00:00:00+00:00"}}
            self.assertEqual(self.discover(filters=days)[1]["unknown_structure"],
                             {"value": 0, "unit": "span", "status": "exact"}, month)
        self.assertEqual(self.discover(filters=window)[1]["unknown_structure"],
                         {"value": spans(eligible), "unit": "span", "status": "exact"})
        self.build()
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
        # Every tier has caught up: only what n-grams alone serve is still unknown.
        self.assertGreater(min(spans(hidden, True), spans(eligible) - spans(eligible, True)), 0)
        self.assertEqual(self.discover(filters=window)[1]["unknown_structure"],
                         {"value": spans(eligible, True), "unit": "span", "status": "exact"})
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


class CountCut(test_increment11e_db.RetrievalFixture):
    def test_p33_T159_one_cut_reports_all_four_scope_sizes(self):
        from upms import discover

        # 1a-core provisions one personal scope. Build the four-scope evidence
        # fixture in this disposable class database, through the real read path.
        self.sql("DROP INDEX canonical.scope_one_personal")
        additional = ["z" * 25 + tail for tail in "aei"]
        scopes = sorted([self.scope, *additional])
        for scope in additional:
            self.sql("INSERT INTO canonical.scope (scope_id, tenant_id, commit_position, committed_at,"
                     " scope_type, owner, config_revision, scope_key_ref)"
                     " SELECT %s, tenant_id, commit_position, committed_at, scope_type, owner,"
                     " config_revision, scope_key_ref FROM canonical.scope WHERE scope_id = %s",
                     (scope, self.scope))
            self.sql("INSERT INTO canonical.permission_revision SELECT %s, revision_no, tenant_id,"
                     " commit_position, committed_at, entries FROM canonical.permission_revision WHERE scope_id = %s",
                     (scope, self.scope))
            self.sql("INSERT INTO canonical.epoch (scope_id, tenant_id, commit_position, committed_at)"
                     " SELECT %s, tenant_id, commit_position, committed_at FROM canonical.epoch WHERE scope_id = %s",
                     (scope, self.scope))

        cutoff = []
        for scope, n, language in zip(scopes, (3, 2, 19, 4), ("de", "en", "de", "de")):
            for serial in range(n):
                text = f"Synthetic discovery count fixture {serial}."
                tags = ((text, language, "Latn"),)
                if scope == scopes[2] and serial == 17:
                    suffix = " This span is pursued by the narrowing."
                    tags += ((suffix, "en", "Latn"),)
                    text += suffix
                ref = self.put(text, tags)
                self.sql("UPDATE canonical.record SET home_scope = %s WHERE revision_id = %s", (scope, ref))
                self.sql("UPDATE canonical.event SET committed_at = '2031-05-12' WHERE revision_id = %s", (ref,))
                self.sql("UPDATE canonical.span SET committed_at = '2031-05-12' WHERE revision_id = %s", (ref,))
                if scope == scopes[2]:
                    cutoff.append(ref)

        owner = self.connection("cli")
        owner._home = self.scope
        window = {"time": {"from": "2031-05-01T00:00:00+00:00", "to": "2031-06-01T00:00:00+00:00"}}
        root = json.loads(self.send(owner, "discover", filters=window)["result"])
        self.assertEqual({row["scope"]: row["count"]["value"] for row in root["counts"]},
                         dict(zip(scopes, (3, 2, 19, 4))))
        clock, filter_spans = search.accounting_clock, search._filter_spans
        offset = [0]
        touched = []
        batch_size = discover._CountConnection.batch_size

        def batch(db):
            return min(18, batch_size(db))

        def cut(db, tenant, spans, filters, **kwargs):
            accepted = filter_spans(db, tenant, spans, filters, **kwargs)
            if isinstance(db, discover._CountConnection) and "languages" in filters:
                refs = {span.revision for span in spans}
                if cutoff[16] in refs:
                    # The next record has a span on each side of the cap.
                    self.assertEqual(refs, set(cutoff[:18]))
                    self.assertEqual([span.number for span in spans if span.revision == cutoff[17]], [0])
                    touched.append(True)
                    offset[0] = 37
            return accepted

        with patch.object(search, "accounting_clock", lambda: clock() + offset[0]), \
                patch.object(search, "UNEXPLORED_SHARE", 0.6), \
                patch.object(search, "_filter_spans", side_effect=cut), \
                patch.object(discover._CountConnection, "batch_size", batch):
            env, result, rendering = self.search(conn=owner, query_text="unmatched sentinel",
                                                 refines_plan=root["plan_ref"], filters={"languages": ["en"]})
        self.assertEqual(touched, [True])
        self.assertIsNotNone(result, env)
        left = result["coverage"]["execution"]["unexplored"]
        self.assertEqual(left["status"], "budget_limited")
        self.assertEqual(left["by_scope"], [
            {"scope": scope, "size": {"value": value, "unit": "record", "status": status}}
            for scope, value, status in zip(scopes, (3, 0, 17, None),
                                           ("exact", "exact", "lower_bound", "unknown"))
        ])
        self.assertIn("17 record (lower_bound)", rendering)
        self.assertIn("null record (unknown)", rendering)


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
