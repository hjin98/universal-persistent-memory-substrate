"""Increment 13a branches of COORD-1, T36, T46, T56, OVL-1, T63 and F-I12C-R1."""
from __future__ import annotations

import json
import unittest
from datetime import datetime, timezone
from unittest import mock

from upms import authz, delivery, overview, reads, refsize, release, tokens
from upms.ids import is_id, new_id

from .test_coordination import CoordinationCase
from .test_session_capture import NONE, fields


class OverviewCases(CoordinationCase):
    def read(self, operation="get_overview", conn=None, **args):
        out = self.send(conn or self.mcp, operation, **args)
        self.assertIsNone(self.envelope(out)["error"])
        self.assertIsNotNone(out["result"], self.envelope(out))
        return out, json.loads(out["result"])

    def test_T46_catches_up_same_result_before_and_after_outbox(self):
        self.inst.projection.run()
        first = self.create(key="sync " + new_id())["revision_id"]
        _, before = self.read(level="L1")
        self.assertFalse(before["stale"])
        self.assertIn(first, {line.get("revision_id") for line in before["lines"]})
        self.inst.projection.run()
        _, at_mark = self.read(level="L1")
        self.assertEqual(before["lines"], at_mark["lines"])
        self.assertEqual(self.inst.projection.run(), 0)
        self.assertEqual(self.sql(
            "SELECT count(*) FROM serving.hub_change h JOIN canonical.outbox o USING (outbox_position)"
            " WHERE o.refs ? %s", (first,)), [(1,)])
        self.assertIsNone(self.close_record(first, "released")["error"])
        _, after = self.read(level="L1")
        self.assertNotIn(first, {line.get("revision_id") for line in after["lines"]})

    def test_T56_gaps_over_commit_or_time_budget_are_stale(self):
        self.inst.projection.run()
        for _ in range(3):
            self.direct("outbox paused")
        with mock.patch.object(overview, "SCAN_COMMITS", 2):
            _, gap = self.read()
        self.assertTrue(gap["stale"])
        self.assertTrue(gap["partial"])
        self.assertIsNone(gap["consistency_token"])
        self.assertTrue(all(line["stale"] and line["partial"] for line in gap["lines"]))
        with mock.patch.object(overview.Scan, "check", side_effect=overview.ScanExpired):
            _, timeout = self.read()
        self.assertTrue(timeout["stale"])
        self.assertIsNone(timeout["consistency_token"])
        self.assertEqual((overview.SCAN_COMMITS, overview.SCAN_SECONDS), (1000, 0.2))

    def test_T36_regeneration_hook_with_existing_correction_metadata(self):
        first = self.create(key="projection correction " + new_id())["revision_id"]
        _, body = self.read(level="L1")
        self.assertIn(first, {line.get("revision_id") for line in body["lines"]})

        def correction(txn):
            # This is fixture data in the shape the existing dependency reader understands.
            ref = new_id()
            scope = self.ids["scope"]
            txn.insert("record", {"revision_id": ref, "logical_id": new_id(), "kind": "control",
                                  "schema_version": 1, "source_classes": ["A"], "home_scope": scope,
                                  "owner": self.ids["owner"]})
            txn.insert("control", {"revision_id": ref, "control_kind": "correction",
                                   "target_refs": [first], "state": "applied"})
            txn.advance_epoch(scope, barrier=True)
            txn.outbox("correction_applied", [ref])
            return ref

        change = self.inst.committer.internal(correction)
        _, after = self.read(level="L1")
        self.assertNotIn(first, {line.get("revision_id") for line in after["lines"]})
        self.assertIn(change, {line.get("revision_id") for line in after["lines"]})

    def test_COORD1_latest_checkpoint_changes_and_opaque_watermark(self):
        task = new_id()
        first = self.checkpoint(fields(task), declarations=NONE)["result"]["revision_id"]
        revised = {**fields(task), "objective": "latest objective"}
        second = self.checkpoint(revised, declarations=NONE)["result"]["revision_id"]
        change = self.direct("after checkpoint")
        _, body = self.read("get_context", task_ref=task)
        checkpoint = body["lines"][0]
        self.assertEqual(checkpoint["revision_id"], second)
        self.assertEqual(checkpoint["checkpoint"]["objective"], "latest objective")
        self.assertEqual(checkpoint["checkpoint"]["confirmed_work"][0]["status"],
                         "claimed by session:" + self.mcp.session_id)
        self.assertNotIn("watermark_position", json.dumps(body))
        refs = {source["revision_id"] for line in body["lines"] if line["kind"] == "change" for source in line["sources"]}
        self.assertIn(change, refs)
        self.assertNotIn(first, refs)
        cut = tokens.verify(self.inst.server_key, body["checkpoint_watermark"], kind="watermark",
                            tenant=self.tenant, principal=self.ids["owner"])
        self.assertEqual(self.sql("SELECT commit_position FROM canonical.event WHERE revision_id = %s", (second,)),
                         [(cut.position,)])
        closed = self.checkpoint({**revised, "task_state": "closed"}, declarations=NONE)["result"]["revision_id"]
        _, overview_result = self.read(level="L1")
        self.assertNotIn(closed, {line.get("revision_id") for line in overview_result["lines"]})
        _, context = self.read("get_context", task_ref=task, detail="index")
        self.assertEqual(context["lines"][0]["status"], "closed")
        self.assertNotIn("checkpoint", context["lines"][0])

    def test_X21_grant_change_appears_with_opaque_identity(self):
        change = self.revise(read=True)
        self.assertEqual(change["result"]["outcome"], "committed")
        _, result = self.read(level="L1")
        grants = [line for line in result["lines"] if line.get("kind") == "session_grant"]
        self.assertTrue(grants)
        self.assertEqual(grants[0]["sources"], [{"revision_id": grants[0]["revision_id"], "classes": ["A"]}])
        self.assertNotIn(self.mcp.session_id, json.dumps(grants))

    def test_checkpoint_task_ref_is_not_in_release_keys_and_legacy_spend_counts(self):
        task = "protected-" + new_id()
        self.checkpoint(fields(task), declarations=NONE)
        self.sql(
            "INSERT INTO canonical.task_allowance (tenant_id, session_id, task_key, commit_position,"
            " committed_at, content_ref_tokens) VALUES (%s, %s, %s, 1, now(), 999)",
            (self.tenant, self.mcp.session_id, "task:" + task))
        before, body = self.read("get_context", task_ref=task, detail="index")
        env = self.envelope(before)
        stored = self.release_row(env["release_record_ref"])
        self.assertNotIn(task, stored[4])
        self.assertEqual(env["bounds"]["task_remaining"], 999)
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        budget = self.inst.delivery.allowance(caller, task)
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertEqual(release.allowance_remaining(conn, self.tenant, self.mcp.session_id, budget),
                             999 - self.c_ref(before))

    def test_F_I12C_R1_checkpoint_is_not_a_rendering_source(self):
        rev = self.checkpoint(fields(), declarations=NONE)["result"]["revision_id"]
        out = self.send(self.mcp, "add_rendering", request_id=new_id(), of_revision=rev, of_span=0,
                        declarations=NONE, edits=[{"insert_at": 0, "text": "insertion",
                                                   "link_ref": rev, "basis": "synthetic"}])
        self.assertEqual(self.envelope(out)["error"], {"error": "not_found_or_unauthorized"})
        self.assertEqual(self.sql("SELECT revision_id FROM canonical.rendering WHERE of_revision = %s", (rev,)), [])

    def test_T63_overview_releases_exact_lines_and_revisions(self):
        conn = self.connection("cli")
        outcome = self.create(conn, key="release " + new_id())
        ref = outcome["revision_id"]
        out, data = self.read(level="L1", conn=conn)
        env = self.envelope(out)
        row = self.sql("SELECT released_revisions, released_hub_lines, c_ref FROM canonical.release WHERE release_id = %s",
                       (env["release_record_ref"],))[0]
        sources = list(dict.fromkeys(s["revision_id"] for line in data["lines"] for s in line["sources"]
                                     if is_id(s["revision_id"])))
        self.assertEqual(row, (sources, [line["handle"] for line in data["lines"]], self.c_ref(out)))
        self.assertIn(ref, row[0])
        self.inst.delivery.failpoints = delivery.Failpoints({"release.before_commit": "fail"})
        self.assertEqual(self.call(self.mcp, "get_overview")["error"], "release_unavailable")
        self.assertEqual(self.inst.delivery.failpoints.fired, ["release.before_commit"])

    def test_V13_line_union_withholds_when_older_source_is_restricted(self):
        own = self.create(key="union " + new_id(), value="first")
        label = self.line(own["revision_id"])["key"]["labels"]["en"]
        peer = self.create(key=label, value="second", choice={"reuse": own["key_id"]})
        tag = "only-direct"
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[%s] WHERE revision_id = %s",
                 (tag, own["revision_id"]))
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: caller.session_id is None}):
            direct, _ = self.read(level="L1", conn=self.connection("cli"))
            rows = json.loads(direct["result"])["lines"]
            paired = next(line for line in rows if line.get("revision_id") == peer["revision_id"])
            self.assertEqual(paired["tags"], [tag])
            self.assertIn(own["revision_id"], [c["revision_id"] for c in paired["conflicts"]])
            self.assertNotIn(own["revision_id"], json.dumps(self.line(peer["revision_id"])))


class OverflowIntegration(CoordinationCase):
    def test_OVL1_last_seven_days_and_exact_page_overflow(self):
        old = self.direct("old capture")
        self.sql("UPDATE canonical.outbox SET committed_at = now() - interval '10 days' WHERE refs ? %s", (old,))
        for _ in range(11):
            self.direct("recent capture")
        out = self.send(self.mcp, "get_overview", detail="index")
        body = json.loads(out["result"])
        self.assertEqual(body["earlier_changes"], 1)
        self.assertIn(overview.COVERAGE, out["content"])
        through = body["returned"]
        self.assertEqual(body["remaining"], body["total"] - through)
        self.assertIsNotNone(body["continuation_token"])
        while body["continuation_token"]:
            self.assertLessEqual(self.c_ref(out), overview.LEVEL_LIMITS["L0"])
            out = self.send(self.mcp, "get_overview", detail="index", continuation_token=body["continuation_token"])
            body = json.loads(out["result"])
            through += body["returned"]
        self.assertEqual(through, body["total"])
        self.assertEqual(body["remaining"], 0)


class LineLogic(unittest.TestCase):
    def test_T64_V39_event_locator_versus_eligible_class_quote(self):
        at = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for classes in (["R"], ["M", "R"], ["M", "X"]):
            fields = overview.event_fields("agent_note", at, "session", classes, "source text")
            self.assertEqual(fields, {"kind": "agent_note", "time": at.isoformat(), "author": "session"})
        for classes in (["A"], ["M"], ["A", "M"]):
            self.assertEqual(overview.event_fields("agent_note", at, "session", classes, "source text")["excerpt"],
                             "source text")

    def test_V13_line_build_unions_all_sources_and_marks_staleness(self):
        sources = (overview.Source("old", ("A",), ("embargo", "internal")),
                   overview.Source("new", ("M", "R"), ("internal",)))
        line = overview.Line("handle", "Coordination", "scope", {"status": "open", "value": "text"}, sources)
        partial = line.public("index", True)
        self.assertEqual(partial["tags"], ["embargo", "internal"])
        self.assertEqual(partial["source_classes"], ["A", "M", "R"])
        self.assertEqual(partial["sources"], [{"revision_id": "old", "classes": ["A"]},
                                             {"revision_id": "new", "classes": ["M", "R"]}])
        self.assertNotIn("value", partial)
        self.assertTrue(partial["stale"] and partial["partial"])
        self.assertEqual(line.public("excerpt", False)["value"], "text")

    def test_OVL1_line_page_exact_counts_and_stale_token(self):
        sizer = refsize.StandInTokens()
        lines = [overview.Line(str(i), "Coordination", "scope", {"value": "statement " * 30},
                               (overview.Source(str(i), ("A",), ()),)) for i in range(10)]
        page = overview.pack(lines, 0, None, 200, True, 0, None, "excerpt", "L0", "get_overview",
                             "selection", lambda kind, *_: kind, "release", 500, sizer)
        result = json.loads(page.result)
        returned = len(result["lines"])
        self.assertTrue(0 < returned < len(lines))
        self.assertEqual(result["remaining"], len(lines) - returned)
        self.assertEqual(result["continuation_token"], "continuation")
        self.assertIsNone(result["consistency_token"])
        self.assertLessEqual(sizer.count(page.result) + sizer.count(page.text), 500)
