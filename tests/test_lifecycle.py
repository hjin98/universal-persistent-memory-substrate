"""Increment 13b branches through the daemon, the scripted MCP owner and canonical reads."""
from __future__ import annotations

import concurrent.futures
import io
import itertools
import json
import os
import select
import socket
import subprocess
import sys
import threading
import time
import unittest
from contextlib import ExitStack
from types import SimpleNamespace
from unittest import mock

from upms import authz, capture, cli, crypto, daemon, deletion, delivery, history, lifecycle, mcp, overview, reads, recovery_log, refsize, release
from upms.authz import Caller
from upms.committer import request_ref
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore

from . import test_skeleton as skeleton
from .test_coordination import CoordinationCase
from .test_overview import SCAN_CLOCK
from .test_recovery_log import Unavailable
from .test_session_capture import NONE, fields


class PureLifecycle(unittest.TestCase):
    def test_T04_X23_utf8_retained_bytes_and_offsets(self):
        raw = "Aé中🙂B".encode()
        kept, offsets = lifecycle.retain(raw, [[1, 3], [6, 10]])
        self.assertEqual(kept, "A中B".encode())
        self.assertEqual(offsets, [[0, 1, 0], [1, 4, 3], [4, 5, 10]])
        self.assertEqual(lifecycle.retain(raw, [[0, len(raw)]]), (b"", []))
        for ranges in ([[2, 3]], [[1, 5]], [[-1, 1]], [[1, len(raw) + 1]], [[1, 6], [3, 6]]):
            with self.subTest(ranges=ranges), self.assertRaises(UpmsError) as refusal:
                lifecycle.retain(raw, ranges)
            self.assertEqual(refusal.exception.to_dict(),
                             {"error": "capture_rejected", "reason": "redaction_boundary"})

    def test_HIST1_excerpt_preserves_changed_spelling(self):
        self.assertEqual(history._changed("Ship naïve v1 now.", "Ship naïve v2 now."),
                         {"offset": 12, "old": "1", "new": "2"})

    def test_X23_V66_new_tool_routes_and_cli_history_send_order(self):
        for operation in (*lifecycle.WRITE_OPERATIONS, "get_history", "get_evidence"):
            tool = "upms_" + operation
            self.assertEqual(mcp.TOOL_OPERATIONS[tool], operation)
            self.assertEqual(len([t for t in mcp.TOOLS if t["name"] == tool]), 1)
            if operation in lifecycle.WRITE_OPERATIONS:
                self.assertIn("request_id", mcp.tool_args(tool, {}))
        defs = json.dumps(mcp.TOOLS, separators=(",", ":"))
        # The binding 2,000-token bound is the pinned tokenizer's (test_skeleton.Tokenizer, 11a SRCH-1);
        # the stand-in overcounts this text by about a fifth, so its proxy bound is 2,400 (as in 11a).
        self.assertLessEqual(refsize.StandInTokens().count(defs), 2400)
        client = mock.MagicMock()
        client.__enter__.return_value = client
        client.call.side_effect = [
            {"envelope": '{"error":null}', "result": '{"revisions":[]}', "content": "revision history",
             "right_id": "right"}, {}, {}]
        logical = new_id()
        with mock.patch.object(cli, "disable_dumps"), mock.patch.object(cli.config, "load"), \
                mock.patch.object(cli, "_client", return_value=client), mock.patch("sys.stdout", io.StringIO()):
            self.assertEqual(cli.main(["history", logical]), 0)
        self.assertEqual(client.call.call_args_list, [mock.call("get_history", logical_id=logical),
                                                     mock.call("begin_send", right_id="right"),
                                                     mock.call("end_send", right_id="right")])


class LifecycleCase(CoordinationCase):
    def setUp(self):
        super().setUp()
        self.inst.failpoints = delivery.Failpoints()

    def mutate(self, op, target, *, conn=None, **args):
        field = "event_revision" if op == "redact" else "target_revision"
        args.setdefault("request_id", new_id())
        return self.envelope(self.ok(conn or self.mcp, op, **{field: target}, **args))

    def applied(self, op, target, **args):
        answer = self.mutate(op, target, **args)
        self.assertIsNone(answer["error"], answer)
        return answer["result"]

    def inspect(self, op, conn=None, **args):
        reply = self.send(conn or self.mcp, op, **args)
        self.assertIsNone(self.envelope(reply)["error"])
        self.assertIsNotNone(reply["result"], self.envelope(reply))
        return json.loads(reply["result"])

    def own(self, text, conn=None, **args):
        return self.note(conn=conn, text=text, **args)["result"]["revision_id"]

    def logical(self, revision):
        return self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))[0][0]

    def revisions(self, revision, **args):
        return self.inspect("get_history", logical_id=self.logical(revision), **args)["revisions"]

    def applied_rendering(self, revision, conn=None, link=None):
        out = self.ok(conn or self.mcp, "add_rendering", request_id=new_id(), of_revision=revision, of_span=0,
                      edits=[{"insert_at": 0, "text": "Topic ", "link_ref": link or revision,
                              "basis": "author context"}], declarations=NONE)
        return self.envelope(out)["result"]["revision_id"]

    def state(self, right):
        return self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,))[0][0]

    def hub(self, op="get_overview", conn=None, **args):
        lines, continuation = [], None
        for _ in range(30):
            body = self.inspect(op, conn, **args, **({"continuation_token": continuation} if continuation else {}))
            lines.extend(body["lines"])
            continuation = body["continuation_token"]
            if continuation is None:
                return lines
        self.fail("overview did not finish paging")


class RenderingAfterRemoval(LifecycleCase):
    def test_p94_sealed_rendering_yields_and_rechecks_current_source(self):
        for change in ("unrelated_correction", "source_correction", "source_tag", "source_read_grant"):
            with self.subTest(change=change):
                source = self.direct("Rendering source fixture")
                other = self.direct("Separate live record")
                opened, resume = threading.Event(), threading.Event()
                stage = ObjectStore.stage
                owner, request = self.connection("cli"), new_id()

                def pause(store, *args):
                    if threading.current_thread().name.startswith("p94-render"):
                        opened.set()
                        if not resume.wait(15):
                            raise AssertionError("rendering stage was not released")
                    return stage(store, *args)

                def render_source():
                    return self.call(self.mcp, "add_rendering", request_id=new_id(), of_revision=source, of_span=0,
                                     edits=[{"insert_at": 0, "text": "Topic ", "link_ref": source, "basis": "fixture"}],
                                     declarations=NONE)

                with (mock.patch.object(ObjectStore, "stage", pause),
                      concurrent.futures.ThreadPoolExecutor(1, thread_name_prefix="p94-render") as executor):
                    future = executor.submit(render_source)
                    try:
                        self.assertTrue(opened.wait(15))
                        if change == "source_tag":
                            removal = self.call(owner, "add_restriction_tag", request_id=request,
                                                target=source, tag="health")
                        elif change == "source_read_grant":
                            removal = self.revise(conn=owner, read=False)
                        else:
                            target = other if change == "unrelated_correction" else source
                            removal = self.call(owner, "correct", request_id=request, target_revision=target,
                                                replacement="Replacement text")
                        self.assertNotIn("error", removal, "the removal must acknowledge while sealed staging waits")
                        if change in ("source_tag", "source_read_grant"):
                            self.assertEqual(removal["result"]["outcome"], "committed")
                        else:
                            self.assertIsNone(self.envelope(removal["result"])["error"])
                    finally:
                        resume.set()
                    answer = future.result(timeout=15)
                committed = change == "unrelated_correction"
                error = answer.get("error") or self.envelope(answer["result"])["error"]
                self.assertEqual(error, None if committed else {"error": "not_found_or_unauthorized"})
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.rendering WHERE of_revision = %s", (source,)),
                                 [(int(committed),)])


class HistoryAndVisibility(LifecycleCase):
    def setUp(self):
        super().setUp()
        # An overview stops collecting after 0.2 s of real time. These cases are about what it shows (F-P37R2-06).
        self.enterContext(mock.patch.object(overview, "time", SCAN_CLOCK))

    @staticmethod
    def recent_event_revisions(lines):
        return {source["revision_id"] for line in lines if line["title"] == "Recent event"
                for source in line["sources"]}

    def test_HIST1_V44_V47_revisions_and_private_evidence(self):
        first = self.own("prior version")
        cited = self.own("note citing a readable source", declarations=[
            {"kind": "referent", "referent_ref": first, "mention": "source"}])
        interpretation = self.applied_rendering(cited)
        second = self.applied("correct", first, replacement="second version")["revision_id"]
        third = self.applied("correct", second, replacement="Keep private Tail.")["revision_id"]
        fourth = self.applied("redact", third, remove_spans=[{"byte_start": 5, "byte_end": 13}])["revision_id"]
        self.assertEqual(self.sql("SELECT prior_revision FROM canonical.record WHERE revision_id = %s",
                                  (second,)), [(first,)])
        rows = self.revisions(first)
        self.assertEqual([r["revision_id"] for r in rows], [first, second, third, fourth])
        self.assertEqual([r["controls"][0]["replacement"] for r in rows[:-1]], [second, third, fourth])
        whole = self.revisions(first, detail="full")
        self.assertEqual([r.get("text") for r in whole], ["prior version", "second version", None, "Keep Tail."])
        self.assertEqual(whole[2]["status"], "redacted")
        self.assertNotIn("availability", whole[2])
        excerpt = self.revisions(first, detail="excerpt")[0]["controls"][0]["changes"]
        self.assertIn("prior", excerpt["old"])
        self.assertIn("second", excerpt["new"])
        self.assertIn("note citing a readable source", self.expand(revision=cited)["content"])
        evidence = self.inspect("get_evidence", item=cited)["evidence"]
        self.assertTrue(any(row.get("endpoint") == interpretation and row["kind"] == "rendering" for row in evidence))
        self.assertTrue(any(row.get("referent") == first for row in evidence))
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['opaque'] WHERE revision_id = %s", (first,))
        hidden = self.inspect("get_evidence", item=cited)["evidence"]
        self.assertTrue(any(row.get("referent") == "private source" for row in hidden))
        self.assertNotIn(first, json.dumps(hidden))

    def test_SUPP1_context_overview_history_expand_lift_and_retry(self):
        # Seven walks of the hub on one task; its allowance is not this case's subject.
        self.enterContext(mock.patch.object(self.inst.delivery, "initial_allowance", 400_000))
        task = new_id()
        values = {**fields(task), "objective": "unique checkpoint objective"}
        rev = self.checkpoint(values, declarations=NONE)["result"]["revision_id"]
        checkpoint_ids = lambda: {x.get("revision_id") for x in self.hub("get_context", task_ref=task)}
        overview_ids = lambda: {x.get("revision_id") for x in self.hub(level="L0")}
        before = self.expand(revision=rev, detail="full")
        self.assertIn(rev, checkpoint_ids())
        self.assertIn(rev, overview_ids())
        request = new_id()
        first = self.applied("suppress", rev, request_id=request)
        retry = self.applied("suppress", rev, request_id=request, max_content=1, task_ref="delivery only")
        self.assertEqual(first["control_id"], retry["control_id"])
        self.assertTrue(retry["replayed"])
        self.assertNotIn(rev, checkpoint_ids())
        self.assertNotIn(rev, overview_ids())
        while_suppressed = self.expand(revision=rev, detail="full")
        original, recalled = (json.loads(out["result"])["items"][0] for out in (before, while_suppressed))
        self.assertEqual(recalled["checkpoint"], original["checkpoint"])
        self.assertEqual(recalled["status"], "suppressed")
        self.assertEqual(self.revisions(rev)[0]["status"], "suppressed")
        lifted = self.applied("lift_suppression", rev)
        self.assertIn(rev, checkpoint_ids())
        self.assertIn(rev, overview_ids())
        self.assertEqual([c["state"] for c in self.revisions(rev)[0]["controls"]], ["active", "lifted"])
        shown = {line.get("revision_id") for line in self.hub(level="L1") if line.get("kind") == "suppression"}
        self.assertTrue({first["control_id"], lifted["control_id"]} <= shown)
        coord = self.create(value="retained coordination value")["revision_id"]
        self.applied("suppress", coord)
        line = self.line(coord)
        self.assertEqual((line["status"], line["coordination_status"], line["value"]),
                         ("suppressed", "open", "retained coordination value"))

    def test_p81_a_suppression_holds_for_every_later_revision_until_it_is_lifted(self):
        """Core §6.6, D4 §12.4 (F-CC-02): only a lift ends it. A correction and a redaction are none."""
        self.enterContext(mock.patch.object(self.inst.delivery, "initial_allowance", 4_000_000))
        task, coordination_key = new_id(), "put away " + new_id()

        def proactive(revision):
            overview_ = {source["revision_id"] for line in self.hub(level="L1") for source in line.get("sources", ())
                         if line.get("kind") not in overview.CONTROL_KINDS}
            context = {line.get("revision_id") for line in self.hub("get_context", task_ref=task)}
            caller = Caller(self.ids["owner"], route="proactive")
            with reads.read_snapshot(self.core_dsn) as conn:
                one, many = authz.readable(conn, caller, revision), authz.readable_revisions(conn, caller, [revision])
            self.assertEqual({revision} if one else set(), many)
            self.assertEqual(one, revision in overview_ | context)
            return one

        def shown(revision):
            if self.sql("SELECT 1 FROM canonical.coordination WHERE revision_id = %s", (revision,)):
                return self.line(revision)["status"]
            return json.loads(self.expand(revision=revision, detail="full")["result"])["items"][0].get("status")

        checkpoint = {**fields(task), "objective": "objective put away"}
        cases = (("note, corrected", lambda: self.own("a note"), "correct", {"replacement": "a mended note"}),
                 ("note, redacted", lambda: self.own("SECRET a note"), "redact",
                  {"remove_spans": [{"byte_start": 0, "byte_end": 7}]}),
                 ("checkpoint", lambda: self.checkpoint(checkpoint, declarations=NONE)["result"]["revision_id"],
                  "correct", {"replacement": {**checkpoint, "objective": "mended objective"}}),
                 ("coordination", lambda: self.create(key=coordination_key)["revision_id"], "correct",
                  {"replacement": "mended words"}))
        for name, make, change, args in cases:
            with self.subTest(name):
                first = make()
                self.assertTrue(proactive(first))
                self.applied("suppress", first)
                self.assertFalse(proactive(first))
                second = self.applied(change, first, **args)["revision_id"]
                self.assertFalse(proactive(second))
                self.assertEqual(shown(second), "suppressed")
                third = second
                if name != "checkpoint":                    # and through a second change
                    third = self.applied("correct", second, replacement="mended again")["revision_id"]
                    self.assertFalse(proactive(third))
                rows = {row["revision_id"]: row for row in self.revisions(third)}
                self.assertEqual(rows[third]["status"], "suppressed")
                self.assertEqual(rows[third]["controls"], [])
                self.assertEqual([c["state"] for c in rows[first]["controls"] if c["kind"] == "suppression"]
                                 if change == "correct" else ["active"], ["active"])
                self.applied("lift_suppression", third)
                self.assertTrue(proactive(third))
                self.assertNotEqual(shown(third), "suppressed")
                rows = {row["revision_id"]: row["status"] for row in self.revisions(third)}
                self.assertEqual((rows[third], rows[first]), ("active", "corrected" if change == "correct" else "redacted"))
                self.applied("suppress", third)             # deliberately, after the change
                self.assertFalse(proactive(third))
                self.applied("lift_suppression", third)
                self.assertTrue(proactive(third))

    def test_SUPP1_explicit_committed_release_keeps_its_send_right(self):
        target = self.own("checkpoint reading remains explicit")
        recalled = self.ok(self.mcp, "expand", revision=target)
        proactive = self.ok(self.mcp, "get_overview", level="L1")
        self.assertIsNone(self.envelope(proactive)["error"])
        self.assertIsNotNone(proactive["right_id"], self.envelope(proactive))
        self.applied("suppress", target)
        self.assertEqual(self.state(proactive["right_id"]), "fenced")
        self.assertEqual(self.state(recalled["right_id"]), "committed")
        self.ok(self.mcp, "begin_send", right_id=recalled["right_id"])
        self.ok(self.mcp, "end_send", right_id=recalled["right_id"])

    def test_OV2_T36_advances_current_event_and_coordination_lines(self):
        first = self.own("before correction")
        rendering = self.applied_rendering(first)
        self.assertIn("r", self.explain(rendering)["rights"])
        old_coord = self.create(value="old coordination")["revision_id"]
        snapshot = self.recent_event_revisions(self.hub(level="L1", max_content=3000))
        self.assertIn(first, snapshot)
        self.assertNotIn(rendering, snapshot)
        current = self.applied("correct", first, replacement="after correction")["revision_id"]
        coord = self.applied("correct", old_coord, replacement="new coordination")["revision_id"]
        self.assertEqual(self.line(coord)["value"], "new coordination")
        visible = self.recent_event_revisions(self.hub(level="L1", max_content=3000))
        self.assertNotIn(first, visible)
        self.assertIn(current, visible)
        self.assertEqual(self.logical(old_coord), self.logical(coord))
        self.assertEqual(self.sql("SELECT supersedes FROM canonical.coordination WHERE revision_id = %s", (coord,)),
                         [(old_coord,)])
        redacted = self.applied("redact", current, remove_spans=[{"byte_start": 0, "byte_end": 6}])["revision_id"]
        visible = self.recent_event_revisions(self.hub(level="L1", max_content=3000))
        self.assertNotIn(current, visible)
        self.assertIn(redacted, visible)

    def test_OV2_grant_narrowing_fences_held_overview(self):
        rev = self.own("grant-visible note")
        reader = self.session()
        args = {"level": "L1"}
        for _ in range(30):
            old = self.ok(reader, "get_overview", **args)
            envelope = self.envelope(old)
            self.assertIsNone(envelope["error"])
            self.assertIsNotNone(old["right_id"], envelope)
            page = json.loads(old["result"])
            if rev in self.recent_event_revisions(page["lines"]):
                self.assertIn(rev, self.release_row(page["release_record_ref"])[5])
                break  # Leave the target-bearing page committed but unsent.
            self.ok(reader, "begin_send", right_id=old["right_id"])
            self.ok(reader, "end_send", right_id=old["right_id"])
            continuation = page["continuation_token"]
            self.assertIsNotNone(continuation, "Overview ended before showing the target event")
            args["continuation_token"] = continuation
        else:
            self.fail("Overview did not finish paging")
        self.assertEqual(self.revise(session=reader.session_id, read=False)["result"]["outcome"], "committed")
        self.assertEqual(self.call(reader, "begin_send", right_id=old["right_id"])["error"], "release_revoked")
        after = self.ok(reader, "get_overview", level="L1")
        self.assertIsNone(after["result"], self.envelope(after))
        self.assertIsNone(after["right_id"])

    def test_DEC1_W15_R4_3_retraction_and_retired_interpretation_labels(self):
        source = self.own("decision basis")
        rendering = self.applied_rendering(source)
        def decision(ref):
            return self.create(kind="decision", decision={
                "status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
                "authority_basis_ref": new_id(), "purpose": "report",
                "effective_interval": [None, None], "basis_records": [ref]})["revision_id"]

        earlier, interpreted = decision(source), decision(rendering)
        self.applied("correct", source, retraction=True)
        later = decision(source)
        for chosen in (earlier, later):
            self.assertIn("cites a withdrawn record", self.line(chosen)["decision"]["labels"])
        self.assertIn("cites an interpretation", self.line(interpreted)["decision"]["labels"])
        self.assertEqual(self.envelope(self.expand(revision=source))["error"]["error"],
                         "not_found_or_unauthorized")
        self.assertEqual(self.revisions(source, detail="full")[0]["text"], "decision basis")

    def test_T55_T150_correction_versions_coordination_and_checkpoint(self):
        ref = self.own("readable wrong referent")
        declared = [{"kind": "referent", "mention": "someone else", "referent_ref": ref}]
        coord = self.create(kind="ownership_claim", declarations=declared)["revision_id"]
        revised = self.applied("correct", coord, replacement="revised attribution")["revision_id"]
        self.assertEqual(self.line(revised)["author"], "session:" + self.mcp.session_id)
        self.assertEqual(self.line(revised)["value"], "revised attribution")
        v = fields()
        cp = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        new = self.applied("correct", cp, replacement={**v, "objective": "superseding objective"})["revision_id"]
        self.assertEqual(self.envelope(self.expand(revision=cp))["error"]["error"], "not_found_or_unauthorized")
        self.assertIn("superseding objective", self.expand(revision=new, detail="full")["content"])


class CorrectedCoordination(LifecycleCase):
    """`correct` on a coordination record obeys the rules of its status (core §6.9; D4 §12.1 item 4)."""

    def record(self, revision):
        return self.sql("SELECT status, (SELECT count(*) FROM canonical.control c WHERE c.target_refs ? co.revision_id)"
                        " FROM canonical.coordination co WHERE revision_id = %s", (revision,))[0]

    def attempts(self, revision):
        return self.sql("SELECT a.requested_status, a.applied, a.session_id, r.restriction_tags"
                        " FROM canonical.coordination_action a JOIN canonical.record r USING (revision_id)"
                        " WHERE a.target_ref = %s ORDER BY a.commit_position", (revision,))

    def test_p81_a_new_text_does_not_reopen_a_closed_record(self):
        owner = self.connection("cli")
        for status in ("fulfilled", "released", "withdrawn", "superseded"):
            with self.subTest(status):
                first = self.create(value="done thing")["revision_id"]
                if status == "superseded":
                    args, offer = self.offer(key=self.line(first)["key"]["labels"]["en"], value="next thing")
                    closing = self.write(args, offer, {"supersede": first})["result"]["revision_id"]
                else:
                    closing = self.close_record(first, status)["result"]["revision_id"]
                head = self.inst.logged.log.head
                for conn in (self.mcp, owner):
                    self.assertEqual(self.mutate("correct", first, conn=conn, replacement="reopened words")["error"],
                                     {"error": "revision_conflict", "current_revision": closing})
                self.assertEqual(self.record(first), (status, 0))
                self.assertEqual(self.inst.logged.log.head, head)           # nothing was admitted
                self.applied("correct", first, retraction=True)             # core §6.3: it changes no status
                self.assertEqual(self.record(first)[0], status)

    def test_gb77_the_right_and_the_status_come_before_the_old_text(self):
        """D4 §12.3 (D-245 vote 8b): a closed record is `revision_conflict`, and an attempt without the right is a
        recorded conflict, also when the old text no longer opens."""
        self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")
        closed, foreign = (self.create(self.connection("cli") if n else None)["revision_id"] for n in range(2))
        closing = self.close_record(closed)["result"]["revision_id"]
        self.sql("UPDATE canonical.coordination SET sealed = %s WHERE revision_id = ANY(%s)",
                 (b"damaged", [closed, foreign]))
        self.assertEqual(self.mutate("correct", closed, replacement="new words")["error"],
                         {"error": "revision_conflict", "current_revision": closing})
        answer = self.mutate("correct", foreign, replacement="new words")
        self.assertEqual((answer["error"], answer["result"]["status"]), (None, "conflict"))
        self.assertEqual([row[:2] for row in self.attempts(foreign)], [("superseded", False)])

    def test_b79_a_correction_of_no_valid_form_records_no_conflict(self):
        """D4 §12.3: a conflict is an attempt to replace or to withdraw. A request with two forms, or none, is neither."""
        self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")
        foreign = self.create(self.connection("cli"))["revision_id"]
        tag = {"span": 0, "tag": "fr"}
        for args in ({"replacement": "words", "retraction": False}, {"replacement": "words", "retraction": True},
                     {"replacement": "words", "language_tag": tag}, {"retraction": True, "language_tag": tag},
                     {"retraction": True, "replacement": "words", "language_tag": tag}, {"retraction": False},
                     {"retraction": None}, {"retraction": 1}, {"replacement": None}, {"replacement": 7}, {}):
            with self.subTest(args=args):
                request = new_id()
                for _ in range(2):
                    self.assertEqual(self.mutate("correct", foreign, request_id=request, **args)["error"]["error"],
                                     "capture_rejected")
        self.assertEqual((self.attempts(foreign), self.record(foreign)[0]), ([], "open"))

    def test_b81_the_form_of_a_new_text_is_judged_before_its_author_and_the_old_text(self):
        """D4 §§8.2, 12.3 (F-B81-05): the author and another session get the same answer, and no attempt is recorded."""
        self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")
        owner = self.connection("cli")
        records = [self.create(owner)["revision_id"], self.own("words of a note"), self.applied_rendering(self.own("a source"))]
        self.sql("UPDATE canonical.coordination SET sealed = %s WHERE revision_id = %s", (b"damaged", records[0]))
        secret = "AKIA" + "IOSFODNN7EXAMPLE"
        cases = (("", {"error": "capture_rejected", "reason": "empty"}),
                 ("PK\x03\x04synthetic", {"error": "capture_rejected", "reason": "file_type"}),
                 ("half \ud800 of a pair", {"error": "capture_rejected", "reason": "invalid_utf8"}),
                 ("x" * (capture.MAX_INLINE_BYTES + 1), {"error": "capture_rejected", "reason": "too_large"}),
                 (secret, {"error": "never_store_match", "category": "aws_access_key_id"}))
        handler = self.inst.logged.handlers["correction"]
        with mock.patch.object(reads, "_text", side_effect=AssertionError("the old text was opened")):
            for (text, refusal), target, caller in itertools.product(cases, records, (owner, self.mcp)):
                rendering = target == records[2]
                if rendering and not (text == secret or "\ud800" in text):
                    continue                    # an insertion has no form of its own to break: it joins its source
                new = {"edits": [{"insert_at": 0, "text": text, "link_ref": target, "basis": "context"}]} if rendering else text
                with self.subTest(refusal=refusal, target=records.index(target), caller=caller.transmitter_name):
                    with reads.read_snapshot(self.inst.core_conninfo) as conn, self.assertRaises(UpmsError) as refused:
                        handler.prepare(conn, self.ids["owner"], {"target": target, "actor_session": caller.session_id,
                                                                  "replacement": new})
                    self.assertEqual(refused.exception.to_dict(), refusal)
                    if "\ud800" not in text and len(text) < 100:             # what a frame can carry
                        self.assertEqual(self.mutate("correct", target, conn=caller, replacement=new)["error"], refusal)
        self.assertEqual((self.attempts(records[0]), self.record(records[0])[0]), ([], "open"))

    def test_p81_a_closing_between_the_check_and_the_commit_wins(self):
        first = self.create(value="done meanwhile")["revision_id"]
        handler, closing, owner = self.inst.logged.handlers["correction"], [], self.connection("cli")
        stage = handler.stage

        def closes(prepared):
            stage(prepared)
            # A closing that had its turn before the correction waited for one.
            with mock.patch.object(self.inst.committer, "barrier_pending", return_value=False):
                closing.append(self.close_record(first, conn=owner)["result"]["revision_id"])

        request = new_id()
        with mock.patch.object(handler, "stage", closes):
            answers = [self.mutate("correct", first, request_id=request, replacement="reopened words")]
        answers.append(self.mutate("correct", first, request_id=request, replacement="reopened words"))
        for answer in answers:
            self.assertEqual(answer["error"], {"error": "revision_conflict", "current_revision": closing[0]})
        self.assertEqual(self.record(first), ("fulfilled", 0))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination WHERE supersedes = %s", (first,)), [(0,)])
        self.assertEqual(self.inst.logged.log.entries()[-1].body["reason_class"], "revision_changed")

    def test_p81_a_change_of_another_authors_record_without_curate_is_a_conflict(self):
        other = self.session()
        self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")
        for asked, args in (("superseded", {"replacement": "another session's words"}), ("withdrawn", {"retraction": True})):
            with self.subTest(asked):
                first = self.create(conn=other, value="author's own words")["revision_id"]
                self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['project'] WHERE revision_id = %s", (first,))
                self.enterContext(mock.patch.dict(authz.TAG_SEMANTICS, {"project": lambda caller: True}))
                head, request = self.inst.logged.log.head, new_id()
                answer = self.applied("correct", first, request_id=request, **args)
                self.assertEqual((answer["status"], answer["target_ref"], answer["replayed"]), ("conflict", first, False))
                again = self.applied("correct", first, request_id=request, **args)
                self.assertEqual((again["revision_id"], again["replayed"]), (answer["revision_id"], True))
                self.assertEqual(self.record(first), ("open", 0))
                self.assertEqual(self.attempts(first), [(asked, False, self.mcp.session_id, ["project"])])
                self.assertEqual(self.inst.logged.log.head, head)
                line = self.line(first)
                self.assertEqual((line["status"], line["value"]), ("open", "author's own words"))
                self.assertIn("unauthorized_" + asked, [c["reason"] for c in line["conflicts"]])
                # A closed record tells such a caller nothing more (D4 §12.1, Offers and changes).
                self.close_record(first, conn=other)
                self.assertEqual(self.applied("correct", first, **args)["status"], "conflict")
                self.assertEqual(self.record(first)[0], "fulfilled")

    def test_p81_a_holder_of_curate_corrects_another_authors_record_while_the_right_lasts(self):
        other = self.session()
        self.assertEqual(self.revise(write_others=True, curate=True)["result"]["outcome"], "committed")
        first, second = (self.create(conn=other, value="author's own words")["revision_id"] for _ in range(2))
        new = self.applied("correct", first, replacement="curated words")["revision_id"]
        self.assertEqual((self.record(first)[0], self.record(new)[0]), ("superseded", "open"))
        handler = self.inst.logged.handlers["correction"]
        stage = handler.stage

        def narrowed(prepared):
            stage(prepared)
            self.sql("UPDATE canonical.session_grant SET grant_rights = grant_rights || '{\"curate\": false}'"
                     " WHERE session_id = %s", (self.mcp.session_id,))

        with mock.patch.object(handler, "stage", narrowed):
            self.assertEqual(self.mutate("correct", second, replacement="late words")["error"], {"error": "forbidden"})
        self.assertEqual(self.record(second), ("open", 0))


class HistoryReview(LifecycleCase):
    def test_A01_history_qualifies_both_sides_and_accounts_for_decision_support(self):
        rendered = self.applied_rendering(self.own("source of interpretation"))
        withdrawn = self.own("source to retract")
        for basis, label in ((rendered, "cites an interpretation"), (withdrawn, "cites a withdrawn record")):
            with self.subTest(label=label):
                decision = {"status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
                            "authority_basis_ref": new_id(), "purpose": "record the decision",
                            "effective_interval": [None, None], "basis_records": [basis]}
                first = self.create(kind="decision", value="Use left route.", decision=decision)["revision_id"]
                support = {basis}
                if basis == withdrawn:
                    support.add(self.applied("correct", withdrawn, retraction=True)["control_id"])
                second = self.applied("correct", first, replacement="Use right route.")["revision_id"]
                logical = self.logical(first)

                def check_decision(fields):
                    for key in ("status", "decider", "purpose"):
                        self.assertEqual(fields[key], decision[key])
                    self.assertEqual(fields["authority_basis_ref"], "authority basis unavailable")
                    self.assertIn(label, fields["labels"])
                    self.assertIn("evidential routes: none recorded in Slice 1", fields["labels"])

                full = self.inspect("get_history", logical_id=logical, detail="full")
                self.assertEqual([row["revision_id"] for row in full["revisions"]], [first, second])
                self.assertEqual([row["text"] for row in full["revisions"]], ["Use left route.", "Use right route."])
                for row in full["revisions"]:
                    self.assertIn("decision", row)
                    check_decision(row["decision"])
                self.assertTrue(support <= set(self.release_row(full["release_record_ref"])[5]))

                excerpt = self.inspect("get_history", logical_id=logical, detail="excerpt")
                changes = excerpt["revisions"][0]["controls"][0]["changes"]
                self.assertIn("lef", changes["old"])
                self.assertIn("righ", changes["new"])
                check_decision(changes["old_decision"])
                check_decision(changes["new_decision"])
                self.assertTrue(support <= set(self.release_row(excerpt["release_record_ref"])[5]))

    def test_A02_history_marks_unavailable_body_and_comparison_sides(self):
        first = self.own("previous payload")
        second = self.applied("correct", first, replacement="current payload")["revision_id"]
        os.unlink(self.inst.store._committed_path(first))
        old, new = self.revisions(first, detail="full")
        self.assertEqual(old.get("availability"), "payload_unavailable")
        self.assertNotIn("text", old)
        self.assertEqual(new["text"], "current payload")
        old = self.revisions(first, detail="excerpt")[0]
        self.assertEqual(old["availability"], "payload_unavailable")
        changes = old["controls"][0]["changes"]
        self.assertEqual(changes, {"old": None, "new": "current payload", "old_availability": "payload_unavailable"})
        os.unlink(self.inst.store._committed_path(second))
        old, new = self.revisions(first, detail="excerpt")
        self.assertEqual(new["availability"], "payload_unavailable")
        self.assertEqual(old["controls"][0]["changes"]["new_availability"], "payload_unavailable")

    def test_N3_full_history_marks_withheld_bodies_and_checkpoint_refs(self):
        note = self.note(text="source for display markers")
        source = note["result"]["revision_id"]
        rendered = self.applied_rendering(source)
        control = self.applied("suppress", source)["control_id"]
        registry = self.create()["key_id"]
        (processing,), = self.sql("SELECT revision_id FROM canonical.processing WHERE output_ref = %s", (source,))
        for kind, revision in (("rendering", rendered), ("control", control), ("key_registry_entry", registry),
                               ("processing", processing), ("release", note["release_record_ref"])):
            with self.subTest(kind=kind):
                row, = self.revisions(revision, detail="full")
                self.assertEqual(row["kind"], kind)
                self.assertEqual(row["body"], "not_served_in_slice")
                self.assertNotIn("text", row)
                self.assertNotIn("availability", row)

        values = {**fields(), "artifact_refs": [source],
                  "confirmed_work": [{"text": "Referenced work", "evidence_refs": [source]}]}
        checkpoint = self.checkpoint(values, declarations=NONE)["result"]["revision_id"]
        row, = self.revisions(checkpoint, detail="full")
        self.assertEqual(row["refs"], "not_served_in_slice")
        document = json.loads(row["text"])
        self.assertEqual(document["objective"], values["objective"])
        self.assertNotIn("artifact_refs", document)
        for field in ("decision_refs", "obligation_refs"):          # no records, but the author's own words
            self.assertEqual(document[field], values[field])
        self.assertNotIn("evidence_refs", document["confirmed_work"][0])

        self.applied("correct", checkpoint, replacement={**values, "objective": "changed objective"})
        old, _ = self.revisions(checkpoint, detail="excerpt")
        changes = old["controls"][0]["changes"]
        self.assertEqual(changes["old_refs"], "not_served_in_slice")
        self.assertEqual(changes["new_refs"], "not_served_in_slice")


class QuotaBarrier(LifecycleCase):
    def test_C01_replacement_refused_unlogged_but_restrictions_apply_at_quota(self):
        redact = self.own("remove this prefix")
        correct = self.own("replace this event")
        rendered = self.applied_rendering(correct)
        coord = self.create(value="replace this commitment")["revision_id"]
        values = fields()
        checkpoint = self.checkpoint(values, declarations=NONE)["result"]["revision_id"]
        scope = self.ids["scope"]
        self.sql("UPDATE canonical.scope_config SET quota_bytes = (SELECT sum(payload_bytes) FROM ("
                 " SELECT e.payload_bytes FROM canonical.event e JOIN canonical.record r USING (revision_id)"
                 " WHERE r.home_scope = %s UNION ALL SELECT payload_bytes FROM canonical.coordination WHERE scope = %s"
                 " UNION ALL SELECT payload_bytes FROM canonical.key_registry_entry WHERE scope = %s) used)"
                 " WHERE scope_id = %s", (scope, scope, scope, scope))
        self.assertEqual(self.note(text="new capture at quota")["error"]["error"], "quota_exceeded")
        log = self.inst.logged.log.entries()
        new_rendering = {"edits": [{"insert_at": 0, "text": "Revised ", "link_ref": correct,
                                    "basis": "author context"}]}
        for kind, target, replacement in (
                ("event", correct, "corrected event"),
                ("coordination", coord, "corrected commitment"),
                ("rendering", rendered, new_rendering),
                ("checkpoint", checkpoint, {**values, "objective": "corrected checkpoint"})):
            with self.subTest(kind=kind):
                request_id = new_id()
                args = {"request_id": request_id, "replacement": replacement}
                # Step 1 refuses before any staging transaction (the stage re-check is defence in depth).
                staged = []
                original = lifecycle.Barrier.stage
                with mock.patch.object(lifecycle.Barrier, "stage", autospec=True,
                                       side_effect=lambda *a, **k: staged.append(1) or original(*a, **k)):
                    refusal = self.mutate("correct", target, **args)["error"]
                self.assertEqual(staged, [])
                self.assertEqual(refusal, {"error": "quota_exceeded"})
                self.assertEqual(self.mutate("correct", target, **args)["error"], refusal)
                self.assertEqual(self.mutate("correct", target, request_id=request_id, retraction=True)["error"],
                                 {"error": "idempotency_conflict"})
        self.assertEqual(self.inst.logged.log.entries(), log)
        self.assertEqual(self.sql(
            "SELECT i.outcome, r.error_code, i.log_position FROM canonical.idempotency i"
            " JOIN canonical.result_record r ON r.result_id = i.result_ref"
            " WHERE i.tenant_id = %s AND i.operation = 'correction'", (self.tenant,)),
            [("void", "quota_exceeded", None)] * 4)

        removed = self.applied("redact", redact, remove_spans=[{"byte_start": 0, "byte_end": 7}])
        self.assertEqual(removed["status"], "applied")
        withdrawn = self.applied("correct", correct, retraction=True)
        self.assertEqual(withdrawn["status"], "applied")
        self.assertEqual(withdrawn["revision_id"], withdrawn["control_id"])


class PendingQuota(LifecycleCase):
    def test_R2_A01_outage_reserves_replacement_bytes_until_replay(self):
        size = 1024
        first, second, third = (self.own(letter * size) for letter in "abc")
        scope = self.ids["scope"]

        def usage():
            (used,), = self.sql("SELECT sum(e.payload_bytes) FROM canonical.event e"
                                " JOIN canonical.record r USING (revision_id) WHERE r.home_scope = %s", (scope,))
            return used

        used = usage()
        quota = used + size
        self.sql("UPDATE canonical.scope_config SET quota_bytes = %s WHERE scope_id = %s", (quota, scope))
        logged = self.inst.logged
        offsite = Unavailable(recovery_log.FileLogCopy(os.path.join(self.root, "offsite.log")))
        offsite.up = True
        log = recovery_log.RecoveryLog(self.inst._log_key, logged.log.local, offsite)
        log.flush_pending()
        start = log.head
        offsite.up = False
        request_id = new_id()
        replacement = "x" * size
        capture_text = "captured during outage"
        capture_size = len(capture_text.encode("utf-8"))
        with mock.patch.object(logged, "log", log):
            self.assertEqual(self.mutate("correct", first, request_id=request_id, replacement=replacement)["error"],
                             {"error": "recovery_log_unavailable", "pending": True, "request_id": request_id})
            self.assertEqual(self.mutate("correct", second, replacement=replacement)["error"],
                             {"error": "quota_exceeded"})
            self.assertEqual(usage(), used)
            self.assertEqual(self.note(text=capture_text)["error"], {"error": "quota_exceeded"})

            # Make room for the intervening capture while preserving the reservation.
            self.sql("UPDATE canonical.scope_config SET quota_bytes = %s WHERE scope_id = %s",
                     (quota + capture_size, scope))
            self.own(capture_text)
            self.assertEqual(self.mutate("correct", third, replacement=replacement)["error"],
                             {"error": "quota_exceeded"})
            self.assertEqual(log.head, start + 1)
            offsite.up = True
            applied = self.applied("correct", first, request_id=request_id, replacement=replacement)
            self.assertEqual(applied["status"], "applied")
            self.assertEqual(usage(), used + size + capture_size)
            self.assertEqual([e.body["kind"] for e in log.entries()[start:]], ["correction", "commit"])
            self.assertEqual(log.local.raw(), offsite.inner.raw())
            self.assertEqual(self.sql("SELECT reserved_bytes FROM upms_meta.lifecycle_stage WHERE reserved_scope = %s",
                                      (scope,)), [])


class Grants(LifecycleCase):
    def test_GRANT1_X2_V18_checks_records_and_authorizes_before_revisions(self):
        cli_conn, other = self.connection("cli"), self.session()
        actions = {"correct": {"replacement": "amended"},
                   "redact": {"remove_spans": [{"byte_start": 0, "byte_end": 1}]},
                   "suppress": {}, "lift_suppression": {}}
        denied = []
        for operation, args in actions.items():
            own, direct, foreign = self.own("owned"), self.direct("direct"), self.own("foreign", conn=other)
            if operation == "lift_suppression":
                for record in (own, direct, foreign):
                    self.applied("suppress", record, conn=cli_conn)
            self.applied(operation, own, **args)
            for record in (direct, foreign):
                env = self.mutate(operation, record, expected_revision=new_id(), **args)
                self.assertEqual(env["error"], {"error": "forbidden"})
                self.assertNotIn("w", self.explain(record)["rights"])
                self.assertEqual(self.explain(record)["session_grant"]["source"], "default_session_grant")
                denied.append((operation, record, args))
        self.assertEqual(json.loads(self.call(self.mcp, "set_session_grant")["result"]["envelope"])["error"],
                         {"error": "forbidden", "reason": "transmitter"})   # an agent's refusal has its entry (§13.1, Amendment 28)
        self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")
        for operation, record, args in denied:
            self.assertIn("w", self.explain(record)["rights"])
            self.applied(operation, record, **args)

    def test_X31_lifecycle_retry_does_not_repeat_or_change_replacement(self):
        first = self.own("original revision")
        self.assertEqual(self.mutate("correct", first, expected_revision=new_id(), replacement="stale")["error"],
                         {"error": "revision_conflict", "current_revision": first})
        request = new_id()
        a = self.applied("correct", first, replacement="replacement", request_id=request)
        b = self.applied("correct", first, replacement="replacement", request_id=request, max_content=7)
        self.assertEqual(a["revision_id"], b["revision_id"])
        self.assertTrue(b["replayed"])
        self.assertEqual(self.mutate("correct", first, replacement="different", request_id=request)["error"],
                         {"error": "idempotency_conflict"})
        self.assertEqual(len(self.revisions(first)), 2)
        pertinent = [e.body for e in self.inst.logged.log.entries() if e.body["kind"] == "correction"
                     and e.body["replayable_state"]["target"] == first]
        self.assertEqual(len(pertinent), 1)
        self.assertEqual(pertinent[0]["replayable_state"]["replacement"], a["revision_id"])
        self.assertNotIn("payload", pertinent[0]["replayable_state"])


class Redaction(LifecycleCase):
    def epochs(self):
        return self.sql("SELECT evidence_epoch, barrier_epoch FROM canonical.epoch WHERE scope_id = %s",
                        (self.ids["scope"],))[0]

    def stage_count(self):
        return self.sql("SELECT count(*) FROM upms_meta.lifecycle_stage WHERE tenant_id = %s", (self.tenant,))[0][0]

    def test_T04_X23_boundaries_exact_bytes_map_and_lineage(self):
        target = self.own("Aésecret🙂Z")
        before = self.stage_count()
        ranges = [{"byte_start": 2, "byte_end": 3}]
        self.assertEqual(self.mutate("redact", target, remove_spans=ranges)["error"],
                         {"error": "capture_rejected", "reason": "redaction_boundary"})
        self.assertEqual(self.stage_count(), before)
        revision = self.applied("redact", target, conn=self.connection("cli"),
                                remove_spans=[{"byte_start": 3, "byte_end": 9}])["revision_id"]
        self.assertIn("Aé🙂Z", self.expand(revision=revision, detail="full")["content"])
        self.assertEqual(self.envelope(self.expand(revision=target))["error"]["error"], "not_found_or_unauthorized")
        self.assertEqual(self.sql("SELECT redaction_offsets FROM canonical.event WHERE revision_id = %s", (revision,)),
                         [([[0, 3, 0], [3, 8, 9]],)])
        self.assertEqual(self.sql("SELECT edge_kind FROM canonical.ancestry_edge WHERE child_revision = %s"
                                  " AND parent_ref = %s", (revision, target)), [("redaction_of",)])
        def frame(ref):
            *metadata, sealed = self.sql(
                "SELECT session_id, session_unknown, frame_time, time_zone, frame_scope, preceding_turn_refs, sealed"
                " FROM canonical.context_frame WHERE revision_id = %s", (ref,))[0]
            return metadata, self.open_field(ref, "context_frame", sealed)

        self.assertEqual(frame(revision), frame(target))
        original_exposure = self.sql(
            "SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision = %s"
            " AND edge_kind = 'exposed_to_session_releases' ORDER BY parent_ref", (target,))
        self.assertEqual(len(original_exposure), 1)
        self.assertEqual(self.sql(
            "SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision = %s"
            " AND edge_kind = 'exposed_to_session_releases' ORDER BY parent_ref", (revision,)), original_exposure)
        self.assertEqual(self.sql("SELECT declarations_state FROM canonical.event WHERE revision_id = %s",
                                  (revision,)), [("present",)])
        self.assertEqual(self.sql("SELECT declaration_no FROM canonical.declaration WHERE revision_id = %s",
                                  (revision,)), [])

    def test_T180_U1_a_redaction_is_refused_after_each_wait_that_took_its_time(self):
        """§15 (Amendment 15): the 60 s begin just before the first use of a key and are asked after each wait. A refusal
        before the entry binds nothing, so the same request goes on later. The sealed bytes are fetched before any key."""
        late = {"error": "payload_unavailable", "reason": "key_deadline"}
        for name, owner, wait_at in (("payload store", self.inst.store, "get"), ("key store", self.inst.kms, "unwrap"),
                                     ("database", deletion, "units"), ("key store again", self.inst.kms, "wrap")):
            for wait in (50, 61):
                with self.subTest(wait_at=name, seconds=wait):
                    target, request = self.own("keep redacted tail"), new_id()
                    args = {"request_id": request, "remove_spans": [{"byte_start": 5, "byte_end": 14}]}
                    before = self.epochs(), self.revisions(target), len(self.inst.logged.log.entries())
                    self.inst.committer.key_cache.drop_subject(target)
                    clock, slow = self.late(owner, wait_at, wait=wait)
                    with clock, slow:
                        out = self.mutate("redact", target, **args)
                    if wait == 61 and name != "payload store":
                        self.assertEqual({k: (out["error"] or {}).get(k) for k in late}, late, out)
                        self.assertEqual((self.epochs(), self.revisions(target), len(self.inst.logged.log.entries())), before)
                        self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency WHERE request_ref = %s", (
                            request_ref(self.inst.committer.request_key, self.tenant, self.ids["owner"], request),)), [(0,)])
                        out = self.mutate("redact", target, **args)
                    self.assertIsNone(out["error"], out)
                    self.assertEqual(len(self.revisions(target)), 2)

    def test_T180_U1_the_bound_of_a_redaction_is_exact_for_its_own_time_and_for_that_of_a_key_it_takes(self):
        """§15: refused at 60 s, not before it. The clock stands still but for the waits, and each wait is shown to be hit."""
        cache, kms = self.inst.committer.key_cache, self.inst.kms
        places = {"payload": (self.inst.store, "get"), "unwrap": (kms, "unwrap"), "database": (deletion, "units"),
                  "wrap": (kms, "wrap")}
        now, waits, hits = [cache.clock()], {}, []

        def waiting(name, call):
            def slow(*args, **options):
                if name not in hits:
                    now[0] += waits.get(name, 0)
                hits.append(name)
                return call(*args, **options)
            return slow

        def held(target):
            return [entry for entry, (subject, _) in cache._entries.items() if subject == target]

        for title, age, waits, refused in (
                ("before any key", None, {"payload": 60}, False),
                ("its first key", None, {"unwrap": 59.9}, False), ("its first key", None, {"unwrap": 60}, True),
                ("database", None, {"database": 59.9}, False), ("database", None, {"database": 60}, True),
                ("a new key", None, {"wrap": 59.9}, False), ("a new key", None, {"wrap": 60}, True),
                # Two waits, each short enough alone, add up.
                ("two waits", None, {"unwrap": 30, "wrap": 29.9}, False),
                ("two waits", None, {"unwrap": 30, "wrap": 30}, True),
                # The key that it takes is 30 s older than the work.
                ("the key's time", 30, {"database": 29.9}, False), ("the key's time", 30, {"database": 30}, True)):
            with self.subTest(title, waits=waits):
                target, request = self.own("keep redacted tail"), new_id()
                args = {"request_id": request, "remove_spans": [{"byte_start": 5, "byte_end": 14}]}
                cache._entries.clear()
                now[0] += 1000
                with mock.patch.object(cache, "clock", lambda: now[0]), ExitStack() as stack:
                    if age is not None:
                        with reads.read_snapshot(self.core_dsn) as conn, cache.attempt():
                            reads._text(self.inst.committer, self.inst.store, reads.target(
                                conn, Caller(self.ids["owner"]), self.tenant, target))
                        now[0] += age
                    for name, (owner, call) in places.items():
                        stack.enter_context(mock.patch.object(owner, call, waiting(name, getattr(owner, call))))
                    hits.clear()
                    out = self.mutate("redact", target, **args)
                    self.assertLessEqual(waits.keys(), set(hits), "a wait was not reached")
                    if refused:
                        self.assertEqual("unwrap" in hits, age is None, "whether it took the older key")
                        self.assertEqual({k: (out["error"] or {}).get(k) for k in ("error", "reason")},
                                         {"error": "payload_unavailable", "reason": "key_deadline"}, out)
                        self.assertEqual(len(self.revisions(target)), 1)
                        if "unwrap" in waits and len(waits) == 1:
                            self.assertEqual(held(target), [], "a late key was kept")
                        hits.clear()
                        waits = {}
                        out = self.mutate("redact", target, **args)
                        self.assertIn("unwrap", hits, "the next request did not ask for the key itself")
                    self.assertIsNone(out["error"], out)
                    self.assertEqual(len(self.revisions(target)), 2)

    def test_T04_V12_staging_and_atomic_interruption(self):
        for point in ("redact.after_stage", "commit.mid_canonical_transaction"):
            with self.subTest(point=point):
                target = self.own("keep redacted tail")
                request = new_id()
                args = {"request_id": request, "remove_spans": [{"byte_start": 5, "byte_end": 14}]}
                before = self.epochs()
                self.inst.failpoints = delivery.Failpoints({point: "fail"})
                self.assertEqual(self.mutate("redact", target, **args)["error"]["error"], "payload_unavailable")
                self.assertEqual(self.inst.failpoints.fired, [point])
                self.assertEqual(self.epochs(), before)
                rows = self.revisions(target)
                self.assertEqual([(r["revision_id"], r["controls"]) for r in rows], [(target, [])])
                self.assertEqual(self.stage_count(), 1)
                self.restart()
                self.mcp = self.session()
                rows = self.revisions(target)
                if point == "redact.after_stage":
                    self.assertEqual(len(rows), 1)
                else:
                    self.assertEqual(len(rows), 2)
                    self.assertEqual(rows[0]["controls"][0]["replacement"], rows[1]["revision_id"])
                    self.assertEqual(self.epochs(), tuple(x + 1 for x in before))
                self.assertEqual(self.stage_count(), 0)


class BarrierFixture(LifecycleCase):
    def prepare_delete(self, target):
        direct = self.connection("cli")
        fields = {"targets": [target], "request_id": new_id()}
        out = self.send(direct, "delete_preview", **fields)
        preview = json.loads(out["result"])
        if preview["bulk"]:
            self.direct("an unrelated retained record")
            out = self.send(direct, "delete_preview", **{**fields, "request_id": new_id()})
            preview = json.loads(out["result"])
        self.assertFalse(preview["bulk"])
        return preview["confirmation_token"]

    def change(self, operation, target, request=None, token=None):
        direct = self.connection("cli")
        if operation == "delete":
            operation, args = "delete_confirm", {"confirmation_token": token}
        elif operation == "correct":
            args = {"target_revision": target, "replacement": "replacement value"}
        else:
            args = {"event_revision": target, "remove_spans": [{"byte_start": 0, "byte_end": 6}]}
        reply = self.call(direct, operation, request_id=request or new_id(), **args)
        if "result" in reply:
            return self.envelope(reply["result"])
        self.assertEqual(set(reply), {"id", "error"})
        return {"error": {"error": reply["error"]}}

    def barriers(self):
        return self.sql("SELECT count(*) FROM (SELECT revision_id FROM canonical.control WHERE control_kind"
                        " IN ('correction', 'redaction') UNION SELECT deletion_id FROM canonical.deletion) b")[0][0]

    def result_of(self, request):
        """The result record of a request: its identity, outcome, error code and binding."""
        ref = request_ref(self.inst.committer.request_key, self.tenant, self.ids["owner"], request)
        return self.sql("SELECT r.result_id, r.outcome, r.error_code, i.request_digest FROM canonical.idempotency i"
                        " JOIN canonical.result_record r ON r.result_id = i.result_ref WHERE i.request_ref = %s", (ref,))

    def scripted(self, out):
        client = skeleton.FakeClient(self, self.connection("mcp"))
        server = mcp.Server(client, out, write_timeout=10)
        server.initialize({})
        return server, client

    def wait_until(self, condition):
        end = time.monotonic() + 5
        while not condition():
            if time.monotonic() > end:
                self.fail("timed out waiting for fixture state")
            time.sleep(0.01)


class RemovalCache(BarrierFixture):
    def test_p67_correction_fences_an_older_right_over_a_surviving_source(self):
        from .test_increment16c6a_db import CrossScope

        scope, peer = CrossScope.second_scope(self)
        committer = self.inst.committer
        committer.internal(lambda txn: txn.insert("permission_revision", {
            "scope_id": self.ids["scope"], "revision_no": 2,
            "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}]}))
        target = self.direct("fixture correction target")
        captured = capture.capture_direct(
            committer, self.inst.store, principal=peer, request_id=new_id(), scope=scope,
            text=b"still readable peer note", declarations=[{"kind": "referent", "referent_ref": target}])
        self.assertEqual(captured.outcome, "committed", captured.result)
        survivor = captured.result["revision_id"]
        segment = new_id()

        def publish_descriptor(txn):
            position, = txn.conn.execute("SELECT commit_position FROM canonical.record WHERE revision_id=%s",
                                         (survivor,)).fetchone()
            txn.insert("segment", {"segment_id": segment, "scope_id": scope, "tier": "E2",
                                   "extractor_version": "fixture", "state": "published", "index_key_version": 1,
                                   "first_position": position, "covered_watermark": position})

        committer.internal(publish_descriptor)
        caller = Caller(peer)
        held = release.hold(committer, scopes=[scope], connection_id=new_id(), process_id=new_id(), caller=caller)
        committed = release.hold(committer, scopes=[scope], connection_id=new_id(), process_id=new_id(), caller=caller)
        release.commit(committer, committed, caller=caller, operation="expand", items=[survivor])
        cache = committer.key_cache
        unwrap = mock.Mock(return_value=b"k" * 32)
        for key in ("fixture-index", "fixture-hub"):
            self.assertEqual(cache.get(key, 1, scope, unwrap), b"k" * 32)
            self.assertEqual(cache.get(key, 1, scope, unwrap), b"k" * 32)
        self.assertEqual(unwrap.call_count, 2)

        ack = self.change("correct", target)
        self.assertIsNone(ack["error"])
        self.assertEqual((self.state(held.right_id), self.state(committed.right_id)), ("fenced", "fenced"),
                         "both old peer-scope rights must be fenced")
        for right in (held, committed):
            with self.assertRaises(UpmsError) as refused:
                release.begin_send(committer, right.right_id)
            self.assertEqual(refused.exception.code, "release_revoked")
        for key in ("fixture-index", "fixture-hub"):
            self.assertFalse(cache.holds(key, 1))
            self.assertEqual(cache.get(key, 1, scope, unwrap), b"k" * 32)
        self.assertEqual(unwrap.call_count, 4)
        fresh = release.hold(committer, scopes=[scope], connection_id=new_id(), process_id=new_id(), caller=caller)
        release.commit(committer, fresh, caller=caller, operation="expand", items=[survivor])
        release.begin_send(committer, fresh.right_id)
        release.end_send(committer, fresh.right_id)
        self.assertEqual(self.state(fresh.right_id), "sent")


class ReaderRemoval(BarrierFixture):
    def test_p72_snapshot_registered_and_never_opened_after_removal(self):
        target = self.direct("removed source of a paused expand")
        self.direct("independent retained note")
        token = self.prepare_delete(target)
        request = new_id()
        paused, resume = threading.Event(), threading.Event()
        original, unwrap = reads._text, self.inst.kms.unwrap
        opened = []

        def wait(*args, **kwargs):
            if reads.parse_payload_ref(args[2].payload_ref)[0] == target:
                paused.set()
                self.assertTrue(resume.wait(10), "fixture did not release the reader")
            return original(*args, **kwargs)

        def observe(wrapper, wrapped, context):
            if context.endswith(b"|" + target.encode()):
                opened.append(target)
            return unwrap(wrapper, wrapped, context)

        cache = self.inst.committer.key_cache
        cache.drop_subject(target)
        with (mock.patch.object(reads, "_text", side_effect=wait),
              mock.patch.object(self.inst.kms, "unwrap", side_effect=observe),
              concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool):
            reader = pool.submit(self.call, self.mcp, "expand", revision=target, detail="full")
            try:
                self.assertTrue(paused.wait(5))
                first = pool.submit(self.change, "delete", target, request, token)
                self.wait_until(lambda: self.sql("SELECT 1 FROM canonical.tombstone"
                                                " WHERE logical_or_revision_id=%s", (target,)))
                self.assertEqual(first.result(6)["error"], {"error": "barrier_deadline_failed"},
                                 "durable removal cannot acknowledge while the reading holder is paused")
                retry = self.change("delete", target, request, token)
                self.assertEqual(retry["error"], {"error": "barrier_deadline_failed"})
            finally:
                resume.set()
            reply = reader.result(8)
        self.assertEqual(opened, [], "the old authorizing snapshot must never unwrap the withdrawn key")
        self.assertNotIn("removed source of a paused expand", json.dumps(reply))
        self.assertIsNone(self.change("delete", target, request, token)["error"])

    def test_p72_holder_only_fence_answers_while_the_decision_is_held(self):
        target = self.direct("source read before the decision")
        self.direct("independent page")
        token = self.prepare_delete(target)
        reading, deciding, resume = threading.Event(), threading.Event(), threading.Event()
        original = reads._text
        hook = self.inst.logged.hook

        def hold_read(*args, **kwargs):
            if reads.parse_payload_ref(args[2].payload_ref)[0] == target:
                reading.set()
                self.assertTrue(resume.wait(12))
            return original(*args, **kwargs)

        def hold_decision(point):
            if point == "commit.before_decision":
                deciding.set()
                self.assertTrue(resume.wait(12))
            hook(point)

        with (mock.patch.object(reads, "_text", side_effect=hold_read),
              mock.patch.object(self.inst.logged, "hook", side_effect=hold_decision),
              concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool):
            reader = pool.submit(self.call, self.mcp, "expand", revision=target, detail="full")
            try:
                self.assertTrue(reading.wait(5))
                confirmation = pool.submit(self.change, "delete", target, new_id(), token)
                self.assertTrue(deciding.wait(5))
                self.wait_until(lambda: self.sql("SELECT 1 FROM canonical.tombstone"
                                                " WHERE logical_or_revision_id=%s", (target,)))
                try:
                    reply = confirmation.result(5)
                except concurrent.futures.TimeoutError:
                    self.fail("the holder deadline must answer before the decision append resumes")
                self.assertEqual(reply["error"], {"error": "barrier_deadline_failed"})
            finally:
                resume.set()
            reader.result(8)

    def test_p72_rendering_and_revision_preparation_check_the_old_snapshot(self):
        for operation in ("add_rendering", "redact"):
            with self.subTest(operation=operation):
                target = self.direct("sample source of protected preparation")
                original = reads._text
                unwraps = []

                def cut(*args, **kwargs):
                    def fence(txn):
                        txn.insert("tombstone", {"logical_or_revision_id": target, "unit_kind": "event",
                                                 "deleted_at": txn.committed_at, "request_id": new_id()})
                        txn._committer.key_cache.drop_subject(target)
                        release.fence(txn, [self.ids["scope"]])
                    self.inst.committer.internal(fence)
                    return original(*args, **kwargs)

                native = self.inst.kms.unwrap

                def observe(wrapper, wrapped, context):
                    if context.endswith(b"|" + target.encode()):
                        unwraps.append(target)
                    return native(wrapper, wrapped, context)

                self.inst.committer.key_cache.drop_subject(target)
                with (mock.patch.object(reads, "_text", side_effect=cut) as opened,
                      mock.patch.object(self.inst.kms, "unwrap", side_effect=observe)):
                    if operation == "redact":
                        args = {"event_revision": target, "remove_spans": [{"byte_start": 0, "byte_end": 6}]}
                    else:
                        args = {"of_revision": target, "of_span": 0, "declarations": NONE,
                                "edits": [{"insert_at": 0, "text": "Topic ", "link_ref": target,
                                           "basis": "fixture context"}]}
                    conn = self.connection("cli") if operation == "redact" else self.mcp
                    reply = self.call(conn, operation, request_id=new_id(), **args)
                self.assertEqual(opened.call_count, 1, reply)
                self.assertEqual(unwraps, [], "preparation must keep the snapshot's removal check")
                failure = self.envelope(reply["result"])["error"] if "result" in reply else reply["error"]
                self.assertTrue(failure)


class ReleaseBarrier(BarrierFixture):
    def test_T02a_I2b_X15_unsent_release_revoked_and_bytes_absent(self):
        point = "release.after_commit_before_send"
        for operation in ("correct", "redact", "delete"):
            with self.subTest(operation=operation):
                output = io.BytesIO()
                server, client = self.scripted(output)
                marker = "secret release stimulus"
                target = self.direct(marker)
                token = self.prepare_delete(target) if operation == "delete" else None
                failpoint = delivery.Failpoints({point: "hold"})
                self.inst.delivery.failpoints = failpoint
                params = {"name": "upms_expand", "arguments": {"revision": target}}
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(server.tool_call, 7, params)
                    try:
                        self.wait_until(lambda: failpoint.fired == [point])
                        self.assertEqual(output.getvalue(), b"")
                        right, release_id, state = self.sql(
                            "SELECT rr.right_id, rr.release_id, rr.state FROM canonical.release_right rr"
                            " JOIN canonical.release r ON r.release_id = rr.release_id"
                            " WHERE r.tenant_id = %s AND r.session_id = %s AND r.released_revisions ? %s",
                            (self.tenant, client.conn.session_id, target))[0]
                        self.assertEqual(state, "committed")
                        ack = self.change(operation, target, token=token)
                        status = "serving_blocked" if operation == "delete" else "applied"
                        self.assertEqual((ack["error"], ack["result"]["status"]), (None, status))
                        self.assertEqual(self.state(right), "fenced")
                        self.assertEqual(self.sql(
                            "SELECT c.state, r.owner FROM canonical.control c JOIN canonical.record r USING (revision_id)"
                            " WHERE c.control_kind = 'release_revocation' AND c.target_refs ? %s", (release_id,)),
                            [("revoked", self.ids["owner"])])
                    finally:
                        failpoint.release(point)
                    future.result(5)
                oracle = json.dumps({"jsonrpc": "2.0", "id": 7, "result": {"content": [
                    {"type": "text", "text": '{"error":"release_revoked"}'}], "isError": True}},
                    separators=(",", ":")).encode() + b"\n"
                self.assertEqual(output.getvalue(), oracle)
                self.assertNotIn(marker.encode(), output.getvalue())

    def test_T02b_X15_sending_deadline_pending_retries_after_send(self):
        class GatedStream(io.BytesIO):
            def __init__(self):
                super().__init__()
                self.started, self.resume = threading.Event(), threading.Event()

            def write(self, data):
                self.started.set()
                if not self.resume.wait(8):
                    raise AssertionError("test did not resume its stream")
                return super().write(data)

        for operation in ("correct", "redact", "delete"):
            with self.subTest(operation=operation):
                stream = GatedStream()
                server, _ = self.scripted(stream)
                marker = "secret while sending"
                target = self.direct(marker)
                token = self.prepare_delete(target) if operation == "delete" else None
                request, before = new_id(), self.barriers()
                params = {"name": "upms_expand", "arguments": {"revision": target}}
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(server.tool_call, 1, params)
                    try:
                        self.assertTrue(stream.started.wait(5))
                        result = self.change(operation, target, request, token)
                        self.assertEqual(result["error"], {"error": "barrier_deadline_failed"})
                        self.assertEqual(stream.getvalue(), b"")
                        # The barrier stands while its fence waits, and its own result is stored, not the failed reply.
                        stored = self.result_of(request)
                        self.assertEqual([row[1:3] for row in stored], [("committed", None)])
                        self.assertEqual(self.barriers(), before + 1)
                        refused = self.envelope(self.send(self.connection("cli"), "expand", revision=target))
                        self.assertIsNotNone(refused["error"])
                    finally:
                        stream.resume.set()
                    future.result(5)
                prior = stream.getvalue()
                self.assertIn(marker.encode(), prior)
                retry = self.change(operation, target, request, token)
                status = "serving_blocked" if operation == "delete" else "applied"
                self.assertEqual((retry["error"], retry["result"]["status"]), (None, status))
                self.assertTrue(retry["result"]["replayed"])
                self.assertEqual(self.result_of(request), stored)
                self.assertEqual(self.barriers(), before + 1)
                self.assertEqual(stream.getvalue(), prior)

    def test_T02_V59_sent_and_X15_cancelled_rights_do_not_block(self):
        from upms import release

        target = self.direct("completed or cancelled view")
        sent = self.expand(revision=target)
        held = self.ok(self.mcp, "expand", revision=target)
        release.cancel(self.inst.committer, held["right_id"])
        self.assertEqual(self.state(sent["right_id"]), "sent")
        self.assertEqual(self.state(held["right_id"]), "cancelled")
        self.assertIsNone(self.change("correct", target)["error"])
        self.assertEqual(self.call(self.mcp, "begin_send", right_id=held["right_id"])["error"], "release_unavailable")


def _bound_peer_handle() -> bool:
    """Whether this host gives ``upmsd`` a kernel-bound peer handle (``SO_PEERPIDFD``, I-81).

    The barrier tests need the bound handle: only its exit aborts an ``uncertain`` right. The
    earlier condition, ``hasattr(os, "pidfd_open")``, tested the unbound fallback instead, so a
    Python built without ``pidfd_open`` skipped these tests on a kernel that supports the
    bound handle (found by the 12-to-14a mutant run, ``c13b_uncertain_nonblocking``)."""
    if not skeleton.UNIX:
        return False
    a, b = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        handle = daemon.ProcessHandle.of(a, os.getpid())
        if handle is None:
            return False
        handle.close()
        return handle.bound
    finally:
        a.close()
        b.close()


@unittest.skipUnless(_bound_peer_handle(), "requires Unix sockets and a kernel-bound peer process handle")
class SocketBarrier(BarrierFixture):
    # The child is deliberately adversarial: control loss does not close its
    # output stream. It writes only bytes handed over on a real release right.
    CHILD = r"""
import json, os, sys
from upms.client import Client
from upms.ids import new_id
path, owner, service, target, disconnect = json.loads(sys.stdin.buffer.readline())
c = Client(path, bytes.fromhex(owner), bytes.fromhex(service)).connect()
c.call("session_open", request_id=new_id(), integration={"name": "send owner fixture", "build": "1"})
out = c.call("expand", revision=target)
c.call("begin_send", right_id=out["right_id"])
data = out["content"].encode()
os.write(1, data[:8])
if disconnect:
    c.close()
if sys.stdin.buffer.read(1) == b"x":
    os.write(1, data[8:])
    sys.stdin.buffer.read(1)
os._exit(0)
"""

    def setUp(self):
        super().setUp()
        left, right = socket.socketpair()
        with left, right:
            handle = daemon.ProcessHandle.of(left, os.getpid())
            if handle is None:
                self.skipTest("peer process handle unavailable")
            handle.close()
            if not handle.bound:
                self.skipTest("kernel-bound peer process handle unavailable")
        self.d.bind()
        server = threading.Thread(target=self.d.serve_forever, daemon=True)
        server.start()
        self.addCleanup(self.stop_daemon, server)

    def stop_daemon(self, server):
        self.d.shutdown()
        server.join(5)
        self.d._stop.clear()

    def sender(self, target, *, disconnect):
        src = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
        env = {**os.environ, "PYTHONPATH": src}
        child = subprocess.Popen([sys.executable, "-B", "-c", self.CHILD], env=env,
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.addCleanup(self.finish_child, child)
        child.stdin.write((json.dumps([self.cfg.socket, self.secret["owner"].hex(),
                                       self.secret["mcp"].hex(), target, disconnect]) + "\n").encode())
        child.stdin.flush()
        return child

    @staticmethod
    def finish_child(child):
        if child.poll() is None:
            child.kill()
        child.wait(5)
        child.stdout.close()
        child.stdin.close()

    def receive(self, child, until):
        output = bytearray()
        deadline = time.monotonic() + 5
        while not until(output):
            ready, _, _ = select.select([child.stdout], [], [], max(0, deadline - time.monotonic()))
            self.assertTrue(ready, "send owner did not produce expected output")
            part = os.read(child.stdout.fileno(), 65536)
            self.assertTrue(part, "send owner closed output prematurely")
            output.extend(part)
        return bytes(output)

    def send_right(self, target, state):
        def find():
            return self.sql("SELECT rr.right_id, rr.release_id FROM canonical.release_right rr"
                            " JOIN canonical.release r USING (release_id)"
                            " WHERE rr.tenant_id = %s AND r.released_revisions ? %s AND rr.state = %s",
                            (self.tenant, target, state))
        self.wait_until(find)
        return find()[0]

    def test_T02c_X15_owner_exit_aborts_after_partial_write(self):
        for operation in ("correct", "redact", "delete"):
            with self.subTest(operation=operation):
                target = self.direct("secret prior exposure")
                token = self.prepare_delete(target) if operation == "delete" else None
                child = self.sender(target, disconnect=False)
                right, exposure = self.send_right(target, "sending")
                prefix = self.receive(child, lambda out: len(out) >= 8)
                self.assertEqual(prefix, delivery.DATA_NOTICE.encode()[:8])
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    mutation = pool.submit(self.change, operation, target, token=token)
                    try:
                        if operation == "delete":
                            self.wait_until(lambda: self.sql("SELECT 1 FROM canonical.tombstone"
                                                             " WHERE logical_or_revision_id = %s", (target,)))
                        else:
                            # The barrier can revoke a concurrent history reader's send right.
                            # Observe the committed replacement without releasing any content.
                            self.wait_until(lambda: self.sql("SELECT 1 FROM canonical.record WHERE tenant_id = %s"
                                                             " AND prior_revision = %s", (self.tenant, target)))
                        self.assertFalse(mutation.done())
                    finally:
                        child.kill()
                        child.wait(5)
                    ack = mutation.result(5)
                self.assertEqual(ack["error"], None)
                self.assertEqual(self.state(right), "aborted")
                self.assertEqual(self.release_row(exposure)[5], [target])
                self.assertEqual(child.stdout.read(), b"")

    def test_T02d_X15_control_loss_waits_through_resumed_output_until_exit(self):
        for operation in ("correct", "redact", "delete"):
            with self.subTest(operation=operation):
                marker = "secret prior exposure only"
                target = self.direct(marker)
                token = self.prepare_delete(target) if operation == "delete" else None
                child = self.sender(target, disconnect=True)
                right, exposure = self.send_right(target, "uncertain")
                request = new_id()
                result = self.change(operation, target, request, token)
                self.assertEqual(result["error"], {"error": "barrier_deadline_failed"})
                self.assertIsNone(child.poll())
                self.assertEqual(self.state(right), "uncertain")
                child.stdin.write(b"x")
                child.stdin.flush()
                prior = self.receive(child, lambda out: marker.encode() in out)
                self.assertTrue(prior.startswith(delivery.DATA_NOTICE.encode()))
                self.assertEqual(self.state(right), "uncertain")
                child.stdin.write(b"\n")
                child.stdin.flush()
                child.wait(5)
                self.wait_until(lambda: self.state(right) == "aborted")
                self.assertEqual(child.stdout.read(), b"")
                self.assertIsNone(self.change(operation, target, request, token)["error"])
                self.assertEqual(self.release_row(exposure)[5], [target])
                self.assertEqual(child.stdout.read(), b"")
