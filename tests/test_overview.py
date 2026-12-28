"""Increment 13a branches of COORD-1, T36, T46, T56, OVL-1, T63 and F-I12C-R1."""
from __future__ import annotations

import json
import re
import time
import unittest
import weakref
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from threading import Event
from types import SimpleNamespace
from unittest import mock

from upms import (authz, backup, checkpoint, coordination, crypto, delivery, hub_storage, lexical, overview, reads, refsize,
                  release, restore_coverage, search, tokens)
from upms.errors import UpmsError
from upms.ids import is_id, new_id

from .test_coordination import CoordinationCase
from .test_session_capture import NONE, fields


# Keep the scan on its non-expired branch in the projection and allowance cases.
# The expiry cases advance their own clock and check the bounded fallback.
SCAN_CLOCK = SimpleNamespace(monotonic=lambda: 0.0)


def _pack(lines, earlier, cp_cut, position, stale, start, expected, detail, level, operation, selection, opaque,
          release_id, bound, sizer, *, as_of=None, check=None, restore_lines=(), notices=None, **options):
    def step(action, *args):
        check()
        value = action(*args)
        check()
        return value

    cursor = {key: options.pop(key) for key in ("source_offset", "hit_start", "hit_expected", "cursor",
                                                 "retrieval_position", "begin") if key in options}
    scan = SimpleNamespace(check=check, step=step) if check is not None else None
    view = overview.Page([], scan, as_of, opaque, selection, position, stale, start, expected,
                         restore_lines=restore_lines, notices=notices, **cursor)
    return overview.pack(lines, earlier, cp_cut, view, detail, level, operation, release_id, bound, sizer, **options)


def _partial_page(lines, known_total, position, level, operation, selection, opaque, release_id, bound, sizer,
                  *, restore_lines=(), notices=None):
    view = overview.Page([], None, None, opaque, selection, position, restore_lines=restore_lines, notices=notices)
    return overview.partial_page(lines, known_total, view, level, operation, release_id, bound, sizer)


def _recorded_cuts(case):
    """The position from which each answer from now on lists changes, as the program chose it."""
    real, cuts = overview.assemble, []

    def assemble(*args, **kwargs):
        out = real(*args, **kwargs)
        cuts.append(out[1])
        return out

    spy = mock.patch.object(overview, "assemble", assemble)
    spy.start()
    case.addCleanup(spy.stop)
    return cuts


def _all_lines(case, first, operation, **args):
    lines, page = [], first
    for _ in range(32):
        lines.extend(page["lines"])
        token = page["continuation_token"]
        if token is None:
            return lines
        reply = case.send(case.mcp, operation, continuation_token=token, **args)
        case.assertIsNone(case.envelope(reply)["error"])
        page = json.loads(reply["result"])
    case.fail("overview did not finish paging")


class OverviewCases(CoordinationCase):
    def read(self, operation="get_overview", conn=None, **args):
        out = self.send(conn or self.mcp, operation, **args)
        self.assertIsNone(self.envelope(out)["error"])
        self.assertIsNotNone(out["result"], self.envelope(out))
        return out, json.loads(out["result"])

    @mock.patch.object(overview, "time", SCAN_CLOCK)
    def test_T46_catches_up_same_result_before_and_after_outbox(self):
        self.inst.projection.run()
        others = {line["handle"] for line in _all_lines(self, self.read(level="L1")[1], "get_overview", level="L1")}
        first = self.create(key="sync " + new_id())["revision_id"]
        event = self.direct("an event beside the record")
        _, before = self.read(level="L1")
        self.assertFalse(before["stale"])
        # Every page: the random tokens of a page change its size a little, so a line at its edge can move.
        lines = _all_lines(self, before, "get_overview", level="L1")
        # What this case wrote and nothing else (D4 §11.1): the record, the event, and one change for each
        # commit. D4 fixes no order; this one is the projection's, and catching up must not alter it.
        self.assertEqual([(line["title"], line["sources"][0]["revision_id"], line.get("changes")) for line in lines
                          if line["handle"] not in others],
                         [("Coordination", first, None), ("Recent event", event, None),
                          ("Change", event, ["event_committed"]), ("Change", first, ["coordination_recorded"])])
        self.inst.projection.run()
        _, at_mark = self.read(level="L1")
        self.assertEqual(lines, _all_lines(self, at_mark, "get_overview", level="L1"))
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

        # Inspection can read the superseded record. A targeted read's projection
        # refuses it without proactive authorization.
        reader = authz.Caller(self.ids["owner"], self.mcp.session_id, "explicit")
        with reads.read_snapshot(self.core_dsn) as conn:
            state = overview.Projection(overview.Scan(conn, time.monotonic() + 5), self.inst.committer,
                                        self.inst.store, reader, [self.ids["scope"]],
                                        datetime.now(timezone.utc), proactive=False)
            self.assertTrue(state.inspect(first))
            self.assertFalse(state.usable(first))
            self.assertTrue(state.usable(change))

    def test_COORD1_latest_checkpoint_changes_and_opaque_watermark(self):
        task = new_id()
        first = self.checkpoint(fields(task), declarations=NONE)["result"]["revision_id"]
        before = self.direct("ordinary change before the latest checkpoint")
        revised = {**fields(task), "objective": "latest objective"}
        second = self.checkpoint(revised, declarations=NONE)["result"]["revision_id"]
        change = self.direct("after checkpoint")
        cuts = _recorded_cuts(self)
        _, body = self.read("get_context", task_ref=task)
        checkpoint = body["lines"][0]
        self.assertEqual(checkpoint["revision_id"], second)
        self.assertEqual(checkpoint["checkpoint"]["objective"], "latest objective")
        self.assertEqual(checkpoint["checkpoint"]["confirmed_work"][0]["status"],
                         "claimed by session:" + self.mcp.session_id)
        self.assertNotIn("watermark_position", json.dumps(body))
        page, lines = body, list(body["lines"])
        for _ in range(32):
            self.assertFalse(page["partial"])
            if page["continuation_token"] is None:
                break
            _, page = self.read("get_context", task_ref=task, continuation_token=page["continuation_token"])
            lines.extend(page["lines"])
        else:
            self.fail("task continuation did not finish paging")
        self.assertEqual(len(lines), body["total"])
        refs = {source["revision_id"] for line in lines if line["kind"] == "change" for source in line["sources"]}
        self.assertIn(change, refs)
        self.assertNotIn(first, refs)
        self.assertNotIn(before, refs)
        self.assertNotIn(second, refs)
        self.assertEqual(self.sql("SELECT commit_position FROM canonical.event WHERE revision_id = %s", (second,)),
                         [(cuts[-1],)])
        closed = self.checkpoint({**revised, "task_state": "closed"}, declarations=NONE)["result"]["revision_id"]
        _, overview_result = self.read(level="L1")
        shown = {line.get("revision_id"): line["kind"] for line in overview_result["lines"]}
        self.assertNotEqual(shown.get(closed), "task_checkpoint")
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
        revision = self.checkpoint(fields(task), declarations=NONE)["result"]["revision_id"]
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        committer = self.inst.committer
        budget = self.inst.delivery.allowance(caller, task)
        legacy_spend = 137
        page_limit = overview.LEVEL_LIMITS["L0"]
        # Leave room for a full L0 page and a positive debit after the read.
        legacy = release.Allowance("task:" + task, legacy_spend + page_limit + 1)

        def charge(allowance, amount):
            held = release.hold(committer, scopes=[self.ids["scope"]], connection_id=new_id(), process_id="fixture")
            release.commit(committer, held, caller=caller, operation="expand", items=[revision],
                           allowance=allowance, sizes=release.Sizes(amount, 1, self.inst.sizer.identity))

        charge(legacy, legacy_spend)
        before, _ = self.read("get_context", task_ref=task, detail="index")
        env = self.envelope(before)
        stored = self.release_row(env["release_record_ref"])
        self.assertNotIn(task, stored[4])
        self.assertEqual(stored[4], budget.task_key)
        charged = self.c_ref(before)
        self.assertEqual(stored[:2], ("content", charged))
        self.assertGreater(charged, 0)
        self.assertLessEqual(charged, page_limit)
        remaining = legacy.initial - legacy_spend
        self.assertEqual(env["bounds"]["task_remaining"], remaining)
        left = remaining - charged
        self.assertGreater(left, 0)
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertEqual(release.allowance_remaining(conn, self.tenant, self.mcp.session_id, budget), left)
        charge(budget, left)
        spent = self.send(self.mcp, "get_context", task_ref=task, detail="index")
        self.assertEqual(self.envelope(spent)["status"], "budget_limited")
        self.assertEqual(self.envelope(spent)["bounds"]["task_remaining"], 0)
        self.assertIsNone(spent["content"])
        self.assertIsNone(spent["right_id"])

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


class ReviewRepairs(CoordinationCase):
    def test_F01_hidden_and_absent_expand_requests_take_the_same_route(self):
        hidden = self.create()["revision_id"]
        untagged = self.create()["revision_id"]
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (hidden,))
        no_read = self.session()
        grant = self.revise(session=no_read.session_id, read=False, write_own=True)
        self.assertEqual(grant["result"]["outcome"], "committed")
        with mock.patch.object(overview, "get", wraps=overview.get) as coordination_route:
            for conn, arguments, expected in (
                (self.mcp, {"span": 0, "neighbors": 1}, {"error": "not_found_or_unauthorized"}),
                (self.mcp, {"chunk": "slice"}, {"error": "plan_invalid", "reason": "chunk"}),   # 11b: a chunk is a number
                (self.mcp, {"max_content": 0}, {"error": "not_found_or_unauthorized"}),
                (no_read, {}, {"error": "not_found_or_unauthorized"}),
            ):
                blocked = untagged if conn is no_read else hidden
                for revision in (blocked, new_id()):
                    out = self.send(conn, "expand", revision=revision, **arguments)
                    self.assertEqual(self.envelope(out)["error"], expected)
                    self.assertIsNone(out["right_id"])
            task = new_id()
            budget = self.inst.delivery.allowance(authz.Caller(self.ids["owner"], self.mcp.session_id), task)
            self.sql("INSERT INTO canonical.task_allowance (tenant_id, session_id, task_key, commit_position,"
                     " committed_at, content_ref_tokens) VALUES (%s, %s, %s, 1, now(), 0)",
                     (self.tenant, self.mcp.session_id, budget.task_key))
            for revision in (hidden, new_id()):
                out = self.send(self.mcp, "expand", revision=revision, task_ref=task)
                self.assertEqual(self.envelope(out)["error"], {"error": "not_found_or_unauthorized"})
                self.assertIsNone(out["right_id"])
            coordination_route.assert_not_called()

    def test_F01_pre_delivery_recheck_when_routing_snapshot_was_readable(self):
        revision = self.create()["revision_id"]
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (revision,))
        # Model an earlier routing snapshot that still showed read eligibility.
        with mock.patch.object(authz, "readable", return_value=True), \
                mock.patch.object(self.inst.delivery, "read", wraps=self.inst.delivery.read) as deliver:
            out = self.send(self.mcp, "expand", revision=revision, max_content=0)
        self.assertEqual(self.envelope(out)["error"], {"error": "not_found_or_unauthorized"})
        deliver.assert_not_called()

    def test_A02_archived_coordination_and_registry_stay_explicitly_readable(self):
        item = self.create()
        refs = [item["revision_id"], item["key_id"]]
        def hub():
            out = self.send(self.mcp, "get_overview", level="L1")
            return json.loads(out["result"])["lines"]
        self.assertIn(refs[0], {line.get("revision_id") for line in hub()})
        self.sql("UPDATE canonical.record SET archive_state = 'archived' WHERE revision_id = ANY(%s)", (refs,))
        self.assertNotIn(refs[0], {line.get("revision_id") for line in hub()})
        self.assertEqual(self.line(refs[0])["key"]["key_id"], refs[1])

    def test_F02_L1_and_context_show_identical_key_coverage(self):
        item = self.create()
        for operation, args in (("get_overview", {"level": "L1"}),
                                ("get_context", {"task_ref": new_id()})):
            out = self.send(self.mcp, operation, **args)
            document = json.loads(out["result"])
            lines = _all_lines(self, document, operation, **args)
            self.assertIn(item["revision_id"], {line.get("revision_id") for line in lines})
            self.assertEqual(document["coverage"], overview.COVERAGE)
            self.assertIn(overview.COVERAGE, out["content"])

    def test_F07_uses_latest_readable_checkpoint_in_context_and_hub(self):
        task = new_id()
        old = self.checkpoint(fields(task), declarations=NONE)["result"]["revision_id"]
        newer = {**fields(task), "task_state": "closed"}
        hidden = self.checkpoint(newer, declarations=NONE)["result"]["revision_id"]
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (hidden,))
        after = self.direct("a change after both checkpoints")
        cuts = _recorded_cuts(self)
        out = self.send(self.mcp, "get_context", task_ref=task)
        document = json.loads(out["result"])
        self.assertEqual(document["lines"][0].get("revision_id"), old)
        lines = _all_lines(self, document, "get_context", task_ref=task)
        self.assertIn(after, [s["revision_id"] for line in lines for s in line["sources"]])
        self.assertEqual(self.sql("SELECT commit_position FROM canonical.event WHERE revision_id = %s", (old,)),
                         [(cuts[-1],)])
        hub = json.loads(self.send(self.mcp, "get_overview", level="L1")["result"])
        self.assertIn(old, {line.get("revision_id") for line in hub["lines"]})
        self.assertNotIn(hidden, json.dumps(document) + json.dumps(hub))

    def test_F09_as_of_is_the_utc_read_time_of_a_current_view(self):
        known = self.direct("record a known position")
        out = self.send(self.mcp, "get_overview")
        body = json.loads(out["result"])
        cut = tokens.verify(self.inst.server_key, body["watermark"], kind="watermark",
                            tenant=self.tenant, principal=self.ids["owner"])
        release_id = self.envelope(out)["release_record_ref"]
        position, stamp = self.sql(
            "SELECT commit_position, committed_at FROM canonical.release_right WHERE release_id = %s",
            (release_id,))[0]
        self.assertEqual(cut.position, position)
        (written,), = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id = %s", (known,))
        self.assertIsNotNone(body["as_of"])
        as_of = datetime.fromisoformat(body["as_of"])
        self.assertEqual(as_of.utcoffset(), timedelta(0))
        self.assertTrue(written <= as_of <= stamp, (written, as_of, stamp))


class DeadlineFallback(CoordinationCase):
    def test_D123_deadline_before_reading_restore_gap_reads_bounded_coverage(self):
        from psycopg import errors
        from psycopg.types.range import Range

        from upms import restore_coverage

        rid = new_id()
        cut = datetime(2026, 11, 23, tzinfo=timezone.utc)
        end = datetime(2026, 11, 24, tzinfo=timezone.utc)
        self.inst.committer.internal(lambda txn: txn.insert(
            "restore_record", {"restore_id": rid, "fault_class": "machine_loss", "log_position_applied": 0,
                               "gap_interval": Range(cut, end, "[)"), "proof": "proven"}))
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id = %s", (rid,))
        line = f"records committed between {cut.isoformat()} and {end.isoformat()} may be missing (restore {rid})"
        observed = []
        gap_lines = restore_coverage.gap_lines

        def observe_timeout(conn, tenant):
            observed.append(conn.execute("SHOW statement_timeout").fetchone()[0])
            return gap_lines(conn, tenant)

        with mock.patch.object(overview.Scan, "check", side_effect=overview.ScanExpired):
            with mock.patch.object(restore_coverage, "gap_lines", side_effect=observe_timeout):
                result = self.send(self.mcp, "get_overview", level="L1")
            self.assertEqual(json.loads(result["result"])["restore_coverage"], [line])
            self.assertIn(line, result["content"])
            self.assertEqual(observed, ["200ms"])
            with mock.patch.object(restore_coverage, "gap_lines", side_effect=errors.QueryCanceled):
                refused = self.send(self.mcp, "get_overview", level="L1")
            self.assertEqual(self.envelope(refused)["status"], "budget_limited")
            self.assertEqual(self.envelope(refused)["recovery_unavailable"], {"reason": "coverage_unavailable"})
            self.assertIsNone(refused["content"])
            self.assertIsNone(refused["result"])
            self.assertIsNone(refused["right_id"])

    def test_C03_gap_query_timeout_retries_in_an_independent_snapshot(self):
        from psycopg import errors

        from upms import restore_coverage

        line = "Synthetic restore coverage fixture"
        observed = []

        def read_gap(conn, tenant):
            if isinstance(conn, overview.Scan):
                observed.append("scan")
                with mock.patch.object(conn, "check", return_value=10):
                    conn.execute("SELECT pg_sleep(2)")
            observed.append(conn.execute("SHOW statement_timeout").fetchone()[0])
            return [line]

        with mock.patch.object(overview, "time", SCAN_CLOCK), \
                mock.patch.object(restore_coverage, "gap_lines", side_effect=read_gap):
            out = self.send(self.mcp, "get_overview", level="L1")
        self.assertEqual(observed, ["scan", "200ms"])
        self.assertIsNotNone(out["result"])
        data = json.loads(out["result"])
        self.assertTrue(data["stale"] and data["partial"])
        self.assertEqual(data["restore_coverage"], [line])
        self.assertIn(line, out["content"])

    def test_D123_deadline_after_reading_restore_gap_keeps_coverage(self):
        from upms import restore_coverage

        point = [0.0]
        lines = ["records committed between 2026-11-23T00:00:00+00:00 and "
                 "2026-11-23T01:00:00+00:00 may be missing (restore fixture)"]

        def read_gap(scan, tenant):
            scan.check()
            point[0] = overview.SCAN_SECONDS + 0.01
            return lines

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])), \
                mock.patch.object(restore_coverage, "gap_lines", side_effect=read_gap) as read:
            result = self.send(self.mcp, "get_overview", level="L1")
        self.assertEqual(read.call_count, 1)
        body = json.loads(result["result"])
        self.assertTrue(body["partial"])
        self.assertEqual(body["returned"], 0)
        self.assertEqual(body["restore_coverage"], lines)
        self.assertIn(lines[0], result["content"])

    def test_A03_relationship_expiration_releases_only_a_partial_locator(self):
        revision = self.checkpoint(fields(), declarations=NONE)["result"]["revision_id"]
        label = new_id()
        for suffix in ("first", "second", "third"):
            self.create(key=f"{label} {suffix}")
        point = [0.0]
        comparisons = []

        def compare(left, right, *, check, label_score=None):
            self.assertIsNone(label_score)
            comparisons.append((left, right))
            point[0] = overview.SCAN_SECONDS + 0.01
            return True

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])), \
                mock.patch.object(coordination, "similar", side_effect=compare):
            out = self.send(self.mcp, "get_overview", level="L1")
        result = json.loads(out["result"])
        self.assertEqual(len(comparisons), 1)
        self.assertTrue(result["stale"] and result["partial"])
        self.assertIsNone(result["consistency_token"])
        self.assertIsNone(result["total"])
        self.assertEqual([line["kind"] for line in result["lines"]], ["task_checkpoint"])
        self.assertEqual((result["enumerated"], result["returned"]), (1, 1))
        self.assertEqual(result["lines"][0]["sources"][0]["revision_id"], revision)


class QualifiedFallback(CoordinationCase):
    def test_R2_expires_after_assembling_a_labelled_decision_and_conflicts(self):
        basis = self.create()["revision_id"]
        self.assertIsNone(self.close_record(basis, "withdrawn")["error"])
        decision = self.create(kind="decision", decision={
            "status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
            "authority_basis_ref": new_id(), "purpose": "identified basis",
            "effective_interval": [None, None], "basis_records": [basis]})["revision_id"]
        key = new_id()
        first = self.create(key=key, kind="ownership_claim")
        second = self.create(key=key, kind="ownership_claim", choice={"reuse": first["key_id"]})
        point = [0.0]
        original = overview.assemble

        def assemble_then_expire(*args):
            result = original(*args)
            point[0] = overview.SCAN_SECONDS + 0.01
            return result

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])), \
                mock.patch.object(overview, "assemble", side_effect=assemble_then_expire):
            out = self.send(self.mcp, "get_overview", level="L1")
        data = json.loads(out["result"])
        self.assertTrue(data["stale"] and data["partial"])
        lines = {line["sources"][0]["revision_id"]: line for line in data["lines"]
                 if line["title"] == "Coordination"}
        self.assertEqual(lines[decision].get("decision"), {
            "status": "reported", "authority_basis_ref": "authority basis unavailable",
            "labels": ["evidential routes: none recorded in Slice 1", "cites a withdrawn record"]})
        self.assertIn({"revision_id": second["revision_id"], "author": "session:" + self.mcp.session_id,
                       "reason": "same_key"}, lines[first["revision_id"]].get("conflicts", []))

    def test_R2_release_reassembly_does_not_restart_deadline(self):
        """Late at release, a withdrawal removes the affected row while the independent row survives (W-75)."""
        for withdrawn in (False, True):
            with self.subTest(withdrawn=withdrawn):
                point, kept, commit = [0.0], self.create()["revision_id"], release.commit
                independent = self.create(kind="blocker")["revision_id"]

                def expire_and_retry(*args, **kwargs):
                    if point[0] == 0:
                        point[0] = overview.SCAN_SECONDS + 0.01
                        if withdrawn:
                            self.ok(self.connection("cli"), "add_restriction_tag", request_id=new_id(), target=kept,
                                    tag="embargo")
                        else:
                            self.create()               # a change that the reader may see
                    return commit(*args, **kwargs)

                with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])), \
                        mock.patch.object(release, "commit", side_effect=expire_and_retry), \
                        mock.patch.object(overview, "assemble", wraps=overview.assemble) as assembled:
                    out = self.send(self.mcp, "get_overview", level="L1")
                self.assertEqual(assembled.call_count, 1)
                data = json.loads(out["result"])
                self.assertTrue(data["stale"] and data["partial"])
                shown = [line.get("revision_id") for line in data["lines"]]
                self.assertEqual(kept in shown, not withdrawn)
                self.assertIn(independent, shown)

    def test_R4_expired_targeted_expand_serves_a_bounded_partial_index(self):
        first = self.create(kind="ownership_claim")
        label = self.line(first["revision_id"])["key"]["labels"]["en"]
        for _ in range(2):
            self.create(key=label, kind="ownership_claim", choice={"reuse": first["key_id"]})
        revision, task = first["revision_id"], "deadline-task"
        point = [0.0]
        original = coordination.Relationships.conflict

        def conflict_then_expire(relation, *args, **kwargs):
            original(relation, *args, **kwargs)
            point[0] = overview.SCAN_SECONDS + 0.01

        for detail in ("full", "index"):
            with self.subTest(detail=detail), \
                    mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])), \
                    mock.patch.object(coordination.Relationships, "conflict", conflict_then_expire):
                for class_limit in (4000, 1):
                    with self.subTest(class_limit=class_limit), \
                            mock.patch.dict(delivery.CLASS_LIMITS, {"recall": class_limit}):
                        point[0] = 0.0
                        out = self.send(self.mcp, "expand", revision=revision, detail=detail, task_ref=task)
                        env = self.envelope(out)
                        if class_limit == 4000:
                            self.assertIsNotNone(out["result"])
                            data = json.loads(out["result"])
                            self.assertTrue(data["stale"] and data["partial"])
                            self.assertEqual(env["detail"], "index")
                            self.assertGreater(env["sizes"]["content_ref"], 0)
                            self.assertNotIn("recovery_unavailable", env)
                        else:
                            self.assertIsNone(out["result"])
                            self.assertEqual(env["next_calls"], [])
                            self.assertEqual(env["recovery_unavailable"], {"reason": "page_over_limits"})


class MissingCoordinationRelationships(CoordinationCase):
    def test_R3_hub_excerpt_is_capped_and_expand_serves_whole_value(self):
        common = "漢" * 80
        key = new_id()
        first = self.create(key=key, value=common + "a")
        second = self.create(key=key, value=common + "b", choice={"reuse": first["key_id"]})
        revision = first["revision_id"]
        hub = self.send(self.mcp, "get_overview", level="L1")
        line = next(line for line in json.loads(hub["result"])["lines"] if line.get("revision_id") == revision)
        self.assertEqual(line["value"], common)
        self.assertTrue(line["value_truncated"])
        self.assertIn(second["revision_id"], [item["revision_id"] for item in line["conflicts"]])
        out = self.send(self.mcp, "expand", revision=revision, detail="full")
        self.assertEqual(self.envelope(out)["detail"], "full")
        expanded = json.loads(out["result"])["lines"][0]
        self.assertEqual(expanded["value"], common + "a")
        self.assertNotIn("value_truncated", expanded)
        self.assertIn(common + "a", out["content"])
        self.assertEqual(self.line(revision, detail="excerpt")["value"], common + "a")

    def test_R3_large_expansion_is_budget_limited_with_a_usable_next_call(self):
        revision = self.create(value="distinct word " * 5000)["revision_id"]
        for args in ({}, {"max_content": 0}):
            with self.subTest(args=args):
                out = self.send(self.mcp, "expand", revision=revision, detail="full", **args)
                env = self.envelope(out)
                self.assertEqual(env["status"], "budget_limited")
                if args:
                    self.assertEqual((out["result"], out["content"]), (None, None))
                else:                                   # the notice without the line (Amendment 16)
                    self.assertEqual(json.loads(out["result"])["lines"], [])
                    self.assertNotIn("distinct word", out["result"] + out["content"])
                call, = env["next_calls"]
                self.assertEqual(call["tool"], "upms_expand")
                self.assertEqual(call["args"], {"revision": revision, "detail": "index"})
                self.assertGreater(call["estimated_content_ref"], 0)
        line = self.line(revision, detail="index")
        self.assertEqual(line["sources"][0]["revision_id"], revision)

    @mock.patch.object(overview, "time", SCAN_CLOCK)
    def test_R4_expand_budget_hint_executes_under_the_named_allowance(self):
        revision = self.create(self.connection("cli"), value="distinct word " * 5000)["revision_id"]
        task = "named-locator"
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        named = self.inst.delivery.allowance(caller, task)
        left = 10_000
        for task_key, amount in (("default", 0), (named.task_key, left)):
            self.sql("INSERT INTO canonical.task_allowance (tenant_id, session_id, task_key, commit_position,"
                     " committed_at, content_ref_tokens) VALUES (%s, %s, %s, 1, now(), %s)",
                     (self.tenant, self.mcp.session_id, task_key, amount))
        for maximum in ({}, {"max_content": 0}):
            with self.subTest(maximum=maximum):
                out = self.send(self.mcp, "expand", revision=revision, detail="full", task_ref=task, **maximum)
                env = self.envelope(out)
                self.assertEqual(env["status"], "budget_limited")
                self.assertEqual(env["bounds"]["task_remaining"], left)
                spent = self.release_row(env["release_record_ref"])[1]
                self.assertEqual(spent > 0, not maximum)        # the page with the notice alone
                left -= spent
                call, = env["next_calls"]
                self.assertEqual(call["tool"], "upms_expand")
                retry = self.send(self.mcp, call["tool"].removeprefix("upms_"), **call["args"])
                retry_env = self.envelope(retry)
                self.assertEqual(retry_env["bounds"]["task_remaining"], left)
                self.assertEqual(retry_env["status"], "complete")
                self.assertEqual(retry_env["detail"], "index")
                line, = json.loads(retry["result"])["lines"]
                self.assertEqual(line["sources"][0]["revision_id"], revision)
                row = self.release_row(retry_env["release_record_ref"])
                self.assertEqual(row[4], named.task_key)
                self.assertGreater(row[1], 0)
                left -= row[1]
                with reads.read_snapshot(self.core_dsn) as conn:
                    self.assertEqual(release.allowance_remaining(conn, self.tenant, self.mcp.session_id, named), left)

    @mock.patch.object(overview, "time", SCAN_CLOCK)
    def test_R3_ninth_claim_supports_expansion_and_inherits_into_a_note(self):
        writer = self.connection("cli")
        label = new_id()
        oldest = self.create(writer, key=label, kind="ownership_claim")
        newest = None
        for _ in range(9):
            newest = self.create(writer, key=label, kind="ownership_claim", choice={"reuse": oldest["key_id"]})
        old_ref, new_ref = oldest["revision_id"], newest["revision_id"]
        tag = "test-oldest-claim"
        self.sql("UPDATE canonical.record SET source_classes = ARRAY['R','X'], restriction_tags = ARRAY[%s]"
                 " WHERE revision_id = %s", (tag, old_ref))
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda _: True}):
            out = self.send(self.mcp, "expand", revision=new_ref, detail="full")
        envelope = self.envelope(out)
        self.assertIsNone(envelope["error"])
        self.assertIsNotNone(out["result"], envelope["status"])
        line = json.loads(out["result"])["lines"][0]
        self.assertEqual(line["conflicts_omitted"], 1)
        self.assertNotIn(old_ref, {conflict["revision_id"] for conflict in line["conflicts"]})
        self.assertNotIn(old_ref, {source["revision_id"] for source in line["sources"]})
        self.assertIn("X", line["source_classes"])
        self.assertIn(tag, line["tags"])
        self.assertIn(old_ref, self.release_row(envelope["release_record_ref"])[5])
        note = self.note(text="Subsequent note")["result"]["revision_id"]
        classes, = self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s", (note,))[0]
        self.assertIn("X", classes)

    def test_R2_unavailable_same_key_conflicts_in_hub_and_explicit_expand(self):
        pairs = []
        for kind in ("ownership_claim", "commitment"):
            key = new_id()
            first = self.create(key=key, kind=kind)
            second = self.create(key=key, kind=kind, choice={"reuse": first["key_id"]})
            healthy, missing = first["revision_id"], second["revision_id"]
            self.sql("UPDATE canonical.key_inventory SET state = 'retired'"
                     " WHERE subject_ref = %s AND key_kind = 'unit_data'", (missing,))
            pairs.append((kind, healthy, missing))
        out = self.send(self.mcp, "get_overview", level="L1")
        lines = {line.get("revision_id"): line for line in json.loads(out["result"])["lines"]
                 if line["title"] == "Coordination"}
        for kind, healthy, missing in pairs:
            for revision, peer in ((healthy, missing), (missing, healthy)):
                for view in (lines[revision], self.line(revision)):
                    expected = {"revision_id": peer, "author": "session:" + self.mcp.session_id,
                                "reason": "same_key"}
                    if kind == "commitment":
                        expected["state"] = "unknown: payload unavailable"
                    self.assertIn(expected, view["conflicts"])
                    if revision == missing:
                        self.assertEqual(view["availability"], "payload_unavailable")
                        self.assertNotIn("value", view)


class UnavailablePayloads(CoordinationCase):
    def test_F03_missing_payloads_are_locators_in_a_usable_hub(self):
        note = self.note(text="unavailable event text")["result"]["revision_id"]
        self.assertTrue(self.inst.store.remove(note))
        checkpoint = self.checkpoint(fields(), declarations=NONE)["result"]["revision_id"]
        self.assertTrue(self.inst.store.remove(checkpoint))
        item = self.create()["revision_id"]
        self.sql("UPDATE canonical.key_inventory SET state = 'retired'"
                 " WHERE subject_ref = %s AND key_kind = 'unit_data'", (item,))
        good = self.note(text="a readable event")["result"]["revision_id"]
        out = self.send(self.mcp, "get_overview", level="L1")
        self.assertIsNone(self.envelope(out)["error"])
        lines = json.loads(out["result"])["lines"]
        by_source = {line["sources"][0]["revision_id"]: line for line in lines
                     if line["title"] in ("Recent event", "Task checkpoint", "Coordination")}
        start, = [line for line in lines if line["kind"] == "overlay_start"]
        self.assertEqual((start["revision_id"], start["availability"]), (checkpoint, "payload_unavailable"))
        self.assertNotIn("task_ref", start)
        for revision in (note, checkpoint, item):
            self.assertEqual(by_source[revision]["availability"], "payload_unavailable")
            self.assertTrue({"excerpt", "checkpoint", "value"}.isdisjoint(by_source[revision]))
        self.assertIn(good, by_source)
        self.assertIn("payload_unavailable", out["content"])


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


class Amendment10(CoordinationCase):
    """The rules of Amendment 10, question 4 and defaults a and b, and W-44. Each case has a store of its own."""
    maxDiff = None
    NOTICE = ("a newer checkpoint that you cannot read may exist."
              " A status change or conflict that you cannot read may also exist.")

    def setUp(self):
        super().setUp()
        clock = mock.patch.object(overview, "time", SCAN_CLOCK)      # a class decorator does not reach subclasses
        clock.start()
        self.addCleanup(clock.stop)
        self.cuts = _recorded_cuts(self)

    def walk(self, conn=None, operation="get_overview", **args):
        """All lines of an answer, its first page, and the text of all pages."""
        conn = conn or self.mcp
        args = {"level": "L1", **args} if operation == "get_overview" else args
        lines, texts, first, token = [], [], None, None
        for _ in range(64):
            out = self.send(conn, operation, **args, **({"continuation_token": token} if token else {}))
            self.assertIsNone(self.envelope(out)["error"], out)
            page = json.loads(out["result"])
            first = first or page
            lines += page["lines"]
            texts.append(out["content"])
            self.noticed(conn, out)
            token = page["continuation_token"]
            if token is None:
                break
        self.assertIsNone(token)
        self.assertEqual(len(lines), first["total"])
        return lines, first, "\n".join(texts)

    def noticed(self, conn, out):
        """Each answer with content warns an agent session once in its data and once in its text; the owner never."""
        expected = int(conn.session_id is not None)
        self.assertEqual((out["result"].count(self.NOTICE), out["content"].count(self.NOTICE)), (expected, expected))

    def save(self, task, conn=None, **changes):
        return self.checkpoint({**fields(task), **changes}, conn, declarations=NONE)["result"]["revision_id"]

    def by_another(self, revision):
        """The slice has one human, so the other author is a row of the store's own service principal."""
        (other,), *_ = self.sql("SELECT principal_id FROM canonical.principal WHERE principal_kind <> 'human'"
                                " ORDER BY principal_id")
        self.sql("UPDATE canonical.event SET witness_principal = %s WHERE revision_id = %s", (other, revision))
        self.sql("UPDATE canonical.record SET owner = %s WHERE revision_id = %s", (other, revision))

    def tag(self, revision):
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (revision,))

    @staticmethod
    def changed(lines):
        return {source["revision_id"] for line in lines if line["kind"] == "change" for source in line["sources"]}

    @staticmethod
    def tasks(lines):
        return {line["checkpoint"]["task_ref"]: line["revision_id"] for line in lines if "checkpoint" in line}

    @staticmethod
    def start(lines):
        return [(line["revision_id"], line["task_ref"]) for line in lines if line["kind"] == "overlay_start"]

    def cut(self, page):
        """The position from which the last answer lists changes. The overview sends it, the context does not."""
        if "retrieval" in page:
            self.assertNotIn("checkpoint_watermark", page)
            return self.cuts[-1]
        token = page["checkpoint_watermark"]
        sent = token and tokens.verify(self.inst.server_key, token, kind="watermark", tenant=self.tenant,
                                       principal=self.ids["owner"]).position
        self.assertEqual(sent, self.cuts[-1])
        return sent


class HiddenCheckpoint(Amendment10):
    def test_W47_a_hidden_checkpoint_changes_nothing_in_the_answer(self):
        task, owner = "task " + new_id(), self.connection("cli")
        first = self.direct("a change before every checkpoint")
        views = (("get_overview", {}), ("get_context", {}), ("get_context", {"task_ref": task}))

        def answers():
            out = []
            for operation, args in views:
                lines, page, _ = self.walk(operation=operation, **args)
                out.append((lines, page["total"], page["earlier_changes"], self.cut(page)))
            return out

        # No checkpoint that the reader may read: the changes of seven days, with and without a hidden one.
        before = answers()
        self.assertTrue(all(first in self.changed(lines) and start is None for lines, _, _, start in before))
        self.tag(self.save(task))
        self.assertEqual(answers(), before)

        readable = self.save(task)
        between = self.direct("a change between the two checkpoints")
        before = answers()
        hidden = self.save(task, task_state="closed")
        self.tag(hidden)
        self.assertEqual(answers(), before)
        for lines, *_ in before:
            self.assertEqual(self.tasks(lines), {task: readable})
            self.assertEqual(self.changed(lines), {between})
        self.assertEqual(self.start(before[0][0]), [(readable, task)])
        # The same store, for an owner who satisfies the tag.
        with mock.patch.dict(authz.TAG_SEMANTICS, embargo=lambda caller: caller.session_id is None):
            self.assertEqual(self.tasks(self.walk(owner)[0]), {})
            line = self.walk(owner, "get_context", task_ref=task)[0][0]
            self.assertEqual((line["revision_id"], line["status"]), (hidden, "closed"))
            self.assertEqual(answers(), before)

        closing = self.save(task, task_state="closed")
        for conn in (self.mcp, owner):
            self.assertEqual(self.tasks(self.walk(conn)[0]), {})
            self.assertEqual(self.walk(conn, "get_context", task_ref=task)[0][0]["revision_id"], closing)
        reply = self.ok(owner, "suppress", target_revision=closing, request_id=new_id())
        self.assertIsNone(self.envelope(reply)["error"])
        for conn in (self.mcp, owner):
            lines, page, _ = self.walk(conn)
            self.assertEqual((self.tasks(lines), self.start(lines)), ({task: readable}, [(readable, task)]))
            self.assertIn(between, self.changed(lines))
            self.assertEqual(self.walk(conn, "get_context", task_ref=task)[0][0]["revision_id"], readable)


class HiddenActivity(Amendment10):
    """F-B24-01: the same history with and without a hidden checkpoint gives the same answer."""

    def page(self, **args):
        """An answer without its opaque and random parts, which count alike whatever their letters."""
        sizer = self.inst.delivery.sizer
        with mock.patch.object(sizer, "count", side_effect=lambda text, count=sizer.count: count(
                re.sub(r"[A-Za-z0-9_-]{26,}", "a" * 26, text))):
            out = self.send(self.mcp, "get_overview", level="L1", **args)
        self.assertIsNone(self.envelope(out)["error"], out)
        page = json.loads(out["result"])
        more = page["continuation_token"] is not None
        token = page["consistency_token"] or page["watermark"]
        self.assertIn("Position: " + token, out["content"])
        self.assertIn("As of: " + (page["as_of"] or "null"), out["content"])
        text = out["content"].replace("Position: " + token, "Position: <sealed>")
        for name in ("watermark", "consistency_token", "continuation_token", "release_record_ref"):
            page[name] = page[name] is not None
        page["checkpoint_watermark"] = self.cut(page)
        return page, more, text

    def committed(self, revision):
        (at,), = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id = %s", (revision,))
        return at.astimezone(timezone.utc).isoformat()

    def hide(self):
        self.tag(revision := self.save("hidden " + new_id()))
        return revision

    def test_p32r_a_hidden_checkpoint_beside_the_read_does_not_move_its_time(self):
        self.save("task " + new_id())
        self.direct("a visible change")
        now, hold, hidden = datetime.now(timezone.utc), release.hold, []

        def hold_then_hide(*args, **kwargs):
            held = hold(*args, **kwargs)
            if kwargs.get("proactive") and not hidden:
                hidden.append(None)
                hidden[0] = self.hide()
            return held

        with mock.patch.object(overview, "datetime", SimpleNamespace(now=lambda _: now)):
            before = self.page()
            with mock.patch.object(release, "hold", side_effect=hold_then_hide):
                during = self.page()
        self.assertEqual(len(hidden), 1)
        self.assertEqual(during, before)
        self.assertLess(before[0]["as_of"], self.committed(hidden[0]))

    def test_p32r_hidden_checkpoints_use_up_no_budget(self):
        self.save("task " + new_id())
        last = self.direct("the last change that is projected")
        self.hide()                                             # the projection ends at this one
        self.inst.projection.drain_ready(1024)
        now = datetime.now(timezone.utc)
        with mock.patch.object(overview, "SCAN_COMMITS", 2), \
                mock.patch.object(overview, "datetime", SimpleNamespace(now=lambda _: now)):
            self.direct("one change")
            self.direct("two changes")
            whole = self.page()
            self.assertFalse(whole[0]["stale"])
            self.hide()
            self.assertEqual(self.page(), whole)
            seen = self.save("task " + new_id())                # a visible one counts: three changes
            stale = self.page()
            self.assertTrue(stale[0]["stale"] and stale[0]["partial"])
            self.assertIn(last, self.changed(self.walk()[0]))
            self.hide()
            self.assertEqual(self.page(), stale)
            self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s",
                     (seen,))
            self.assertEqual(self.page(), whole)


class PageScopes(Amendment10):
    def test_p44_reassembly_selects_and_holds_newly_readable_scopes(self):
        from .test_increment16c6a_db import CrossScope

        scope, _ = CrossScope.second_scope(self)
        self.sql("UPDATE canonical.permission_revision SET entries = %s::jsonb WHERE scope_id = %s",
                 (json.dumps([{"who": "owner", "rights": "rwcm"}]), scope))
        assemble = overview.assemble
        attempts = []

        def expose(*args):
            attempts.append(tuple(args[1]))
            if len(attempts) == 1:
                self.sql("UPDATE canonical.permission_revision SET entries = %s::jsonb WHERE scope_id = %s",
                         (json.dumps([{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "rw--"}]), scope))
                raise crypto.KeyWithdrawn()
            return assemble(*args)

        with mock.patch.object(overview, "assemble", side_effect=expose), \
                mock.patch.object(release, "hold", wraps=release.hold) as holds:
            out = self.send(self.mcp, "get_overview", level="L0", detail="index")
        page = json.loads(out["result"])
        self.assertEqual([set(attempt) for attempt in attempts], [{self.ids["scope"]}, {self.ids["scope"], scope}])
        self.assertEqual([set(call.kwargs["scopes"]) for call in holds.call_args_list], list(map(set, attempts)))
        cut = tokens.verify(self.inst.server_key, page["consistency_token"], kind="snapshot",
                            tenant=self.tenant, principal=self.ids["owner"])
        self.assertEqual(set(cut.scopes), set(attempts[-1]))

class CheckpointPageMarks(Amendment10):
    def test_p44_W59_W63_e_index_and_recovery_show_recorded_authors_and_actual_start(self):
        task = "Synthetic task"
        a = self.save(task, objective=" ".join(f"word-{n}" for n in range(175)))
        author_a = "session:" + self.mcp.session_id
        peer = self.session()
        b = self.save(task, peer, objective=" ".join(f"other-{n}" for n in range(175)))
        self.by_another(b)
        author_b = "session:" + peer.session_id
        for available in (True, False):
            if not available:
                self.assertTrue(self.inst.store.remove(a))
                self.assertTrue(self.inst.store.remove(b))
            for operation, args, expected in (
                    ("get_overview", {}, {"overlay_start": (a, author_a), "task_checkpoint": (b, author_b)}),
                    ("get_context", {"task_ref": task}, {"task_checkpoint": (b, author_b)})):
                with self.subTest(operation=operation, available=available):
                    lines, _, text = self.walk(operation=operation, detail="index", **args)
                    for kind, (revision, author) in expected.items():
                        row, = [row for row in lines if row["kind"] == kind]
                        self.assertEqual((row["revision_id"], row["author"]), (revision, author))
                        rendered, = [line for line in text.splitlines() if row["handle"] in line]
                        self.assertIn(author, rendered)
                        if operation == "get_context":
                            self.assertIn(revision, rendered)
                        if not available:
                            self.assertEqual(row["availability"], "payload_unavailable")
                            self.assertIn("payload_unavailable", rendered)

        # The index recovery is the actual call offered when an excerpt cannot be released.
        out = self.send(self.mcp, "get_context", task_ref=task, detail="excerpt", max_content=1)
        call, = self.envelope(out)["next_calls"]
        self.assertEqual((call["tool"], call["args"]["detail"]), ("upms_get_context", "index"))
        recovered = self.send(self.mcp, "get_context", **call["args"])
        row = json.loads(recovered["result"])["lines"][0]
        self.assertEqual((row["revision_id"], row["author"]), (b, author_b))
        self.assertIn(author_b, recovered["content"])

class TasklessCheckpoint(Amendment10):
    def test_p44r_taskless_first_page_names_the_closed_or_unavailable_start(self):
        task = "Synthetic closed task"
        peer = self.session()
        other = self.save("Another task", peer)
        self.by_another(other)
        start = self.save(task, task_state="closed")
        for n in range(8):
            self.create(key=f"Synthetic obligation {n}")
        for n in range(25):
            self.note(text=f"Synthetic page filler {n}")

        with mock.patch.object(search, "context_hits", wraps=search.context_hits) as retrieval:
            for unavailable in (False, True):
                with self.subTest(unavailable=unavailable):
                    if unavailable:
                        self.assertTrue(self.inst.store.remove(start))
                    out = self.send(self.mcp, "get_context", detail="index")
                    self.assertIsNone(self.envelope(out)["error"])
                    first = json.loads(out["result"])
                    self.assertIsNotNone(first["continuation_token"])
                    self.assertGreater(first["remaining"], len(first["lines"]))
                    marker = first["lines"][0]
                    self.assertEqual((marker["kind"], marker["revision_id"]), ("overlay_start", start))
                    self.assertIn(f"changes since checkpoint {start}", out["content"])
                    self.assertEqual(marker.get("availability"), "payload_unavailable" if unavailable else None)
                    self.assertEqual(marker.get("task_ref"), None if unavailable else task)
                    retrieval.assert_not_called()
                    self.assertEqual(first["retrieval"]["coverage"],
                                     {"status": "not_evaluated", "reason": "no_task_query"})

    def test_p44r_taskless_page_cut_at_another_task_still_names_the_start(self):
        """F-RP44R-01: the clock runs out in the first other checkpoint, with the start open or closed."""
        self.by_another(self.save("Synthetic other task", self.session()))
        for state in ("open", "closed"):
            with self.subTest(state=state):
                start, tick, project = self.save("Synthetic own task", task_state=state), [0.0], checkpoint.project

                def slow(conn, committer, store, caller, revision, **kwargs):
                    if revision != start:
                        tick[0] = 0.5
                    return project(conn, committer, store, caller, revision, **kwargs)

                with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: tick[0])), \
                        mock.patch.object(checkpoint, "project", side_effect=slow):
                    out = self.send(self.mcp, "get_context", detail="index")
                self.assertEqual((self.envelope(out)["error"], self.envelope(out)["status"], tick), (None, "cut", [0.5]))
                self.assertEqual({line["revision_id"] for line in json.loads(out["result"])["lines"]}, {start})
                self.assertIn(f"changes since checkpoint {start}", out["content"])

    def test_p44_W63_b_taskless_context_uses_only_an_established_open_objective(self):
        task, objective = "Synthetic task", "distinct checkpoint objective"
        real = search.context_hits

        def taskless(lead, query):
            with mock.patch.object(search, "context_hits", wraps=real) as retrieval:
                page = json.loads(self.send(self.mcp, "get_context", detail="index")["result"])
            if query is None:
                retrieval.assert_not_called()
                self.assertEqual(page["retrieval"]["coverage"],
                                 {"status": "not_evaluated", "reason": "no_task_query"})
            else:
                self.assertEqual(retrieval.call_args.args[4], query)
            if lead is None:
                self.assertNotEqual(page["lines"][0]["kind"], "task_checkpoint")
            else:
                self.assertEqual(page["lines"][0]["revision_id"], lead)
            return page

        foreign = self.save(task, self.session())
        self.by_another(foreign)
        self.assertNotIn("overlay_start", [line["kind"] for line in taskless(None, None)["lines"]])
        start = self.save(task)
        peer = self.session()
        newest = self.save(task, peer, objective=objective)
        self.by_another(newest)
        taskless(newest, objective)
        closed = self.save(task, peer, task_state="closed", objective="closed objective")
        self.by_another(closed)
        taskless(None, None)
        explicit, _, _ = self.walk(operation="get_context", detail="index", task_ref=task)
        self.assertEqual((explicit[0]["revision_id"], explicit[0]["status"]), (closed, "closed"))
        self.tag(closed)
        taskless(newest, objective)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[]::text[] WHERE revision_id = %s", (closed,))
        owner = self.connection("cli")
        suppressed = self.envelope(self.send(owner, "suppress", target_revision=closed, request_id=new_id()))
        self.assertIsNone(suppressed["error"])
        taskless(newest, objective)
        lifted = self.envelope(self.send(owner, "lift_suppression", target_revision=closed, request_id=new_id()))
        self.assertIsNone(lifted["error"])
        self.assertTrue(self.inst.store.remove(closed))
        taskless(None, None)
        lines, _, text = self.walk(operation="get_context", detail="index")
        locator, = [line for line in lines if line.get("revision_id") == closed]
        self.assertEqual(locator["availability"], "payload_unavailable")
        self.assertIn(f"changes since checkpoint {start}", text)


class ReadTime(Amendment10):
    """F-B28-03: `as_of` is the UTC read time of a current view and is null for stale or deadline-cut views.
    The position and the coverage say what the view holds."""
    VIEWS = (("get_overview", {"level": "L0"}), ("get_overview", {"level": "L1"}), ("get_context", {}),
             ("get_context", {"task_ref": "a task"}))

    def ask(self, operation, args):
        out = self.send(self.mcp, operation, **args)
        self.assertIsNone(self.envelope(out)["error"], out)
        return json.loads(out["result"]), out["content"]

    def position(self, page, kind):
        token = page["watermark" if kind == "watermark" else "consistency_token"]
        return tokens.verify(self.inst.server_key, token, kind=kind, tenant=self.tenant,
                             principal=self.ids["owner"]).position

    def committed(self, revision):
        return self.sql("SELECT commit_position, committed_at FROM canonical.record WHERE revision_id = %s", (revision,))[0]

    def undated(self, page, position=None):
        """A stale or cut view: no read time and no current token, and still a position and the coverage."""
        self.assertTrue(page["stale"] and page["partial"])
        self.assertIn("as_of", page)
        self.assertEqual((page["as_of"], page["consistency_token"]), (None, None))
        if position is False:       # not read before the cut, so not named (W-65)
            self.assertIsNone(page["watermark"])
        else:
            cut = self.position(page, "watermark")
            if position is not None:
                self.assertEqual(cut, position)
        if page["level"] == "L0":
            self.assertEqual(page["coverage"], overview.COVERAGE)

    def test_p44_W65_ordinary_pages_have_time_and_position_in_both_forms(self):
        self.inst.delivery.initial_allowance = 1_000_000
        for n in range(12):
            self.note(text=f"Synthetic fixture note {n}")
        self.inst.projection.drain_ready(1024)
        for operation, args in self.VIEWS[:3]:
            token = None
            with self.subTest(operation=operation, args=args):
                while True:
                    out = self.send(self.mcp, operation, detail="index", **args,
                                    **({"continuation_token": token} if token else {}))
                    page = json.loads(out["result"])
                    self.assertIsNotNone(page["as_of"])
                    self.assertIn("As of: " + page["as_of"], out["content"])
                    self.assertIn("Position: " + page["consistency_token"], out["content"])
                    self.assertGreater(self.position(page, "snapshot"), 0)
                    token = page["continuation_token"]
                    if token is None:
                        break
                with mock.patch.object(overview.Scan, "check", side_effect=overview.ScanExpired):
                    cut, text = self.ask(operation, args)
                self.undated(cut, False)
                self.assertIn("As of: null", text)
                self.assertIn("Position: unavailable", text)

    def test_p44_a_deadline_continuation_retries_its_original_row(self):
        for n in range(16):
            self.note(text=f"Synthetic event {n}")
        for operation, args in self.VIEWS[:3]:
            with self.subTest(operation=operation, args=args):
                first, _ = self.ask(operation, {**args, "detail": "index"})
                token = first["continuation_token"]
                self.assertIsNotNone(token)
                continuation = {**args, "detail": "index", "continuation_token": token}
                pack = overview.pack
                expired = False

                def expire_once(*pack_args, **pack_options):
                    nonlocal expired
                    if not expired:
                        expired = True
                        raise overview.ScanExpired()
                    return pack(*pack_args, **pack_options)

                with mock.patch.object(overview, "pack", side_effect=expire_once):
                    out = self.send(self.mcp, operation, **continuation)
                self.assertIsNone(out["content"])
                self.assertEqual(self.envelope(out)["error"],
                                 {"error": "position_unsatisfied", "reason": "incomplete"})
                later, _ = self.ask(operation, continuation)
                self.assertTrue(later["lines"])
                self.assertFalse({line["handle"] for line in first["lines"]}
                                 & {line["handle"] for line in later["lines"]})

    def test_p55e_the_end_of_the_keys_time_is_the_cutoff_that_came_before_it(self):
        """D4 §11.3 (Amendments 16 and 25): "For the same pending page, use one generic incomplete refusal for any
        projection cap that prevents safe delivery", and a first page is the bounded reply, "including release". What
        was opened is too old for either (§15), so no line of it is there."""
        for n in range(16):
            self.note(text=f"Synthetic event {n}")
        cache, monotonic = self.inst.committer.key_cache, time.monotonic
        clock = cache.clock
        for operation, args in self.VIEWS[1:3]:
            first, _ = self.ask(operation, {**args, "detail": "index"})
            token = first["continuation_token"]
            for owner, name in ((overview, "pack"), (release, "commit")):
                for continued in (False, True):
                    call, shift = getattr(owner, name), [0.0]

                    def slow(*given, **options):
                        crypto.check()
                        shift[0] = 61
                        return call(*given, **options)

                    request = {**args, "detail": "index", **({"continuation_token": token} if continued else {})}
                    with self.subTest(operation=operation, at=name, continued=continued), \
                            mock.patch.object(owner, name, slow), \
                            mock.patch.object(cache, "clock", lambda: clock() + shift[0]), \
                            mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: monotonic() + shift[0])):
                        out = self.send(self.mcp, operation, **request)
                        self.assertEqual(shift, [61])
                        if continued:
                            self.assertEqual(self.envelope(out)["error"],
                                             {"error": "position_unsatisfied", "reason": "incomplete"})
                            self.assertIsNone(out["content"])
                        else:
                            self.assertIsNone(self.envelope(out)["error"])
                            page = json.loads(out["result"])
                            self.undated(page, False)
                            self.assertEqual((page["lines"], page["continuation_token"]), ([], None))
                    if continued:
                        self.assertTrue(self.ask(operation, request)[0]["lines"])

    def test_p44_final_content_sizing_expires_before_the_next_count(self):
        tick = [0.0]
        sizer, fit_page = self.inst.delivery.sizer, reads.fit_page
        count, fitted, started = sizer.count, [], []

        def mark_fit(*args, **kwargs):
            page = fit_page(*args, **kwargs)
            fitted.append(page)
            return page

        def measured(text):
            if fitted and '"as_of":' in text and '"as_of":null' not in text:
                started.append("data")
                tick[0] = overview.SCAN_SECONDS + 0.01
            if fitted and text.startswith(delivery.DATA_NOTICE) and "As of: null" not in text:
                started.append("text")
            return count(text)

        self.note(text="A synthetic sizing fixture")
        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: tick[0])), \
                mock.patch.object(reads, "fit_page", side_effect=mark_fit), \
                mock.patch.object(sizer, "count", side_effect=measured):
            page, text = self.ask("get_overview", {"level": "L1"})
        self.assertEqual(started, ["data"])
        self.undated(page)
        self.assertIn("As of: null", text)
        self.assertIn("Position: " + page["watermark"], text)

    def test_p49_a_later_page_waits_for_a_barrier_and_not_for_its_scan(self):
        for n in range(12):
            self.note(text=f"Synthetic continuation fixture {n}")
        first, _ = self.ask("get_overview", {"detail": "index"})
        token = first["continuation_token"]
        self.assertIsNotNone(token)
        tick = [0.0]

        def fenced(*_):
            tick[0] = overview.SCAN_SECONDS + 0.01
            raise release._FenceOpen(release.time.monotonic() - release.BARRIER_DEADLINE_SECONDS)

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: tick[0])), \
                mock.patch.object(release, "_internal", side_effect=fenced), \
                mock.patch.object(release, "settle_exited", return_value=False) as settle:
            with self.assertRaises(UpmsError) as refused:
                overview.get(self.inst.delivery, self.inst.store, self.inst.server_key,
                             caller=authz.Caller(self.ids["owner"], self.mcp.session_id),
                             connection_id=self.mcp.connection_id, process_id=self.mcp.process_id,
                             args={"detail": "index", "continuation_token": token}, home_scope=self.ids["scope"])
        self.assertEqual((refused.exception.code, refused.exception.fields), ("release_unavailable", {}))
        settle.assert_called_once()

    def test_p44r_first_page_outwaits_the_scan_at_a_release_barrier(self):
        committer, scope = self.inst.committer, self.ids["scope"]
        for operation, args in self.VIEWS:
            with self.subTest(operation=operation, args=args):
                held = release.hold(committer, scopes=[scope], connection_id=new_id(), process_id=new_id())
                release.commit(committer, held, caller=authz.Caller(self.ids["owner"]), operation=operation, items=[])
                release.begin_send(committer, held.right_id)
                cutoff = release._internal(committer, lambda txn: release.fence(txn, [scope])).cutoff
                tick, barriers, settle = [0.0], release._barriers_of, release.settle_exited

                def discover(*args):
                    found = barriers(*args)
                    tick[0] += 0.5      # longer than a scan: the wait is no part of the build
                    return found

                def finish(*args, **kwargs):
                    release.end_send(committer, held.right_id)
                    with mock.patch.object(release, "settle_exited", settle):
                        release.wait_for_senders(committer, cutoff)
                    return True

                with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: tick[0])), \
                        mock.patch.object(release, "_barriers_of", side_effect=discover), \
                        mock.patch.object(release, "settle_exited", side_effect=finish) as waited, \
                        mock.patch.object(overview, "assemble", wraps=overview.assemble) as assemble:
                    try:
                        out = self.send(self.mcp, operation, **args)
                    finally:
                        if not waited.called:
                            finish()   # End the fixture's send even when the read refuses early.
                env = self.envelope(out)
                self.assertIsNone(env["error"], out)
                page = json.loads(out["result"])
                self.assertEqual((page["stale"], page["partial"], page["as_of"] is None), (False, False, False))
                self.noticed(self.mcp, out)
                self.assertIsNotNone(out["right_id"])
                waited.assert_called_once()
                assemble.assert_called_once()

    def test_p44_retrieval_withdrawal_leaves_the_hub_budget_for_reassembly(self):
        self.save("synthetic task")
        tick, calls = [0.0], []
        real = search.context_hits

        def retrieve(*args, **kwargs):
            calls.append(tick[0])
            if len(calls) == 1:
                tick[0] = 1.0
                raise crypto.KeyWithdrawn()
            return real(*args, **kwargs)

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: tick[0])), \
                mock.patch.object(search, "context_hits", side_effect=retrieve):
            page, _ = self.ask("get_context", {"detail": "index"})
        self.assertEqual(calls, [0.0, 1.0])
        self.assertIsNotNone(page["as_of"])

    def test_p32r2_a_commit_under_way_is_in_the_view_and_may_be_later_than_its_read_time(self):
        real = release.hold
        for operation, args in self.VIEWS:
            with self.subTest(operation=operation, args=args):
                written = []

                def commit_then_hold(*positional, **named):
                    if named.get("proactive") and not written:
                        written.append(None)
                        written[0] = self.direct("committed while the read waited for its right")
                    return real(*positional, **named)

                start = datetime.now(timezone.utc)
                with mock.patch.object(release, "hold", side_effect=commit_then_hold):
                    page, _ = self.ask(operation, args)
                position, at = self.committed(written[0])
                self.assertFalse(page["stale"])
                self.assertTrue(start <= datetime.fromisoformat(page["as_of"]) <= at)
                self.assertGreaterEqual(self.position(page, "snapshot"), position)
                self.assertIn(written[0], {source["revision_id"] for line in page["lines"] for source in line["sources"]})

    def test_p32r2_a_clock_that_steps_back_dates_a_current_view_and_no_stale_one(self):
        """The clock is right again after the read has looked at it. The position holds, whatever the clock said."""
        self.direct("projected")
        self.inst.projection.drain_ready(1024)
        last, = self.sql("SELECT max(commit_position) FROM serving.hub_change")[0]
        self.direct("not projected")
        reading = datetime.now(timezone.utc) + timedelta(hours=1)
        with mock.patch.object(overview, "datetime", SimpleNamespace(now=lambda zone: reading.astimezone(zone))):
            for operation, args in self.VIEWS:
                with self.subTest(operation=operation, args=args):
                    seen = self.direct("the newest commit")
                    page, _ = self.ask(operation, args)
                    self.assertEqual((page["stale"], page["as_of"]), (False, reading.isoformat()))
                    self.assertGreaterEqual(self.position(page, "snapshot"), self.committed(seen)[0])
                    with mock.patch.object(overview, "SCAN_COMMITS", 0):
                        self.undated(self.ask(operation, args)[0], last)

    def test_p32r2_no_view_that_the_deadline_cut_has_a_read_time(self):
        self.direct("projected")
        self.inst.projection.drain_ready(1024)
        last, = self.sql("SELECT max(commit_position) FROM serving.hub_change")[0]
        self.direct("not projected")
        pack = overview.pack

        def expire_once():
            left = [None]
            return mock.patch.object(overview, "pack", side_effect=lambda *positional, **named: (
                self.expire() if left and left.pop() is None else pack(*positional, **named)))

        cuts = {"before the snapshot": lambda: mock.patch.object(overview.Scan, "check", side_effect=overview.ScanExpired),
                "after the snapshot": lambda: mock.patch.object(overview, "assemble", side_effect=overview.ScanExpired),
                "while packing": expire_once}
        for operation, args in self.VIEWS:
            for name, cut in cuts.items():
                for limit in (overview.SCAN_COMMITS, 0):
                    with self.subTest(operation=operation, args=args, cut=name, limit=limit), \
                            mock.patch.object(overview, "SCAN_COMMITS", limit), cut():
                        self.undated(self.ask(operation, args)[0], False if name == "before the snapshot" else
                                     None if limit else last)

    @staticmethod
    def expire():
        raise overview.ScanExpired()

    def test_p32r3_a_context_whose_search_part_was_cut_by_its_deadline_has_no_read_time(self):
        """F-B32-01, W-65: the answer keeps the position of its hub, has no current token, and says that it is cut."""
        for n in range(12):         # more than one page
            self.note(text=f"Synthetic event {n} with " + "some more words " * 12)
        self.save("same synthetic task")
        real = search.context_hits

        def other_gap(*args, **kwargs):
            hits, coverage, cursor = real(*args, **kwargs)
            return hits, {**coverage, "status": "partial", "skipped": [{"reason": "index_not_ready"}]}, cursor

        cuts = {"while the query is prepared": (mock.patch.object(
                    search, "_declared_referents", side_effect=search.MetadataBudget), True),
                "with no time left": (mock.patch.object(search, "WORK_BUDGET", 0), True),
                "no cut": (mock.patch.object(search, "_suppressed", search._suppressed), False),
                "a gap that is no deadline": (mock.patch.object(search, "context_hits", other_gap), False)}
        for name, (cut, late) in cuts.items():
            for args in ({}, {"detail": "index"}, {"task_ref": "same synthetic task"}):
                with self.subTest(cut=name, args=args), cut:
                    out = self.send(self.mcp, "get_context", **args)
                    page, envelope = json.loads(out["result"]), self.envelope(out)
                    self.assertFalse(page["stale"])
                    now, = self.sql("SELECT max(commit_position) FROM canonical.event")[0]
                    self.assertEqual((page["as_of"] is None, page["consistency_token"] is None), (late, late))
                    self.assertGreaterEqual(self.position(page, "watermark" if late else "snapshot"), now)
                    if "task_ref" in args:
                        self.assertIsNone(page["continuation_token"])
                        self.assertEqual(envelope["status"], "cut" if late else "complete")
                    self.assertEqual(re.search(r"^Retrieval: partial \(.*work_budget.*\)\.$", out["content"], re.M) is not None,
                                     late)
                    if name == "with no time left" and not args:
                        self.assertIsNotNone(page["continuation_token"])
                    if late and page["continuation_token"]:         # a later page is no better than the first
                        later = json.loads(self.send(self.mcp, "get_context", **args,
                                                     continuation_token=page["continuation_token"])["result"])
                        self.assertEqual((later["as_of"], later["consistency_token"]), (None, None))

    def test_p32r2_a_restore_gap_qualifies_a_dated_view_and_an_undated_one(self):
        gap = "records committed after a synthetic time may be missing"
        self.direct("projected")
        self.inst.projection.drain_ready(1024)
        self.direct("not projected")
        with mock.patch.object(restore_coverage, "gap_lines", return_value=[gap]):
            for operation, args in self.VIEWS:
                for limit in (overview.SCAN_COMMITS, 0):
                    with self.subTest(operation=operation, args=args, limit=limit), \
                            mock.patch.object(overview, "SCAN_COMMITS", limit):
                        page, text = self.ask(operation, args)
                        self.assertEqual((page["restore_coverage"], text.count(gap)), ([gap], 1))
                        if limit:
                            self.assertFalse(page["stale"])
                            self.assertIsNotNone(page["as_of"])
                        else:
                            self.undated(page)


class EveryAnswerWarns(Amendment10):
    def test_p32r_pages_cut_answers_and_source_pages_carry_the_warning(self):
        task, key = "task " + new_id(), "key " + new_id()
        self.save(task)
        first = self.create(kind="ownership_claim", key=key)
        for _ in range(9):
            self.create(kind="ownership_claim", key=key, choice={"reuse": first["key_id"]})
        for conn in (self.mcp, self.connection("cli")):
            for operation, args in (("get_overview", {"level": "L0"}), ("get_context", {"task_ref": task})):
                with self.subTest(operation=operation, session=conn.session_id):
                    lines, page, _ = self.walk(conn, operation, **args)     # walk() judges every page
                    self.assertLess(page["returned"], page["total"])
                    token = next(line["source_continuation_token"] for line in lines if "sources_omitted" in line)
                    out = self.send(conn, operation, continuation_token=token, **args)
                    self.assertIn("handle", json.loads(out["result"]))
                    self.noticed(conn, out)

    def test_p32r_a_cut_answer_keeps_every_fixed_warning(self):
        """The restore gap, the backup (D4 §14.5) and the checkpoint, wherever the deadline ends the read."""
        gap = "records committed after a synthetic time may be missing"
        for number in range(12):
            self.note(text=f"event {number}")
        real, given = backup.protection, []

        def protection(*args, **kwargs):
            given.append(real(*args, **kwargs))
            return given[-1]

        cuts = {"at once": lambda: mock.patch.object(overview.Scan, "check", side_effect=overview.ScanExpired),
                "at the gap count": lambda: mock.patch.object(overview.Projection, "cut",
                                                              side_effect=overview.ScanExpired),
                "at the lines": lambda: mock.patch.object(overview, "assemble", side_effect=overview.ScanExpired)}
        for conn in (self.mcp, self.connection("cli")):
            for operation, args in (("get_overview", {}), ("get_context", {}), ("get_context", {"task_ref": "a task"})):
                for name, cut in cuts.items():
                    with self.subTest(operation=operation, args=args, cut=name, session=conn.session_id), cut(), \
                            mock.patch.object(restore_coverage, "gap_lines", return_value=[gap]), \
                            mock.patch.object(backup, "protection", side_effect=protection):
                        out = self.send(conn, operation, **args)
                        page = json.loads(out["result"])
                        self.assertTrue(page["stale"] and page["partial"])
                        self.assertEqual((page["restore_coverage"], out["content"].count(gap)), ([gap], 1))
                        warning = given[-1]["l0_line"]
                        self.assertIn("see upms backup status", warning)
                        self.assertEqual((page.get("backup_warning"), page["lines"]), (warning, []))
                        self.assertEqual(out["content"].count(warning), 1)
                        self.noticed(conn, out)
        # A level that does not carry the backup line does not get it here either; a healthy backup gives none.
        for args, state in (({"level": "L1"}, real), ({}, lambda *_, **__: {"l0_line": None})):
            with cuts["at once"](), mock.patch.object(backup, "protection", side_effect=state):
                self.assertNotIn("Backup: ", "".join(self.send(self.mcp, "get_overview", **args)[part]
                                                     for part in ("result", "content")))


class BackupWarning(Amendment10):
    def test_p32r2_every_page_of_L0_carries_the_backup_warning(self):
        """F-B28-04, D4 §14.5: this store never had an archive."""
        self.inst.delivery.initial_allowance = 1_000_000        # the task allowance is not the subject here
        warning = "Backup: no verified off-machine archive; see upms backup status"
        task, key = "task " + new_id(), "key " + new_id()
        self.save(task)
        first = self.create(kind="ownership_claim", key=key)
        for _ in range(9):
            last = self.create(kind="ownership_claim", key=key, choice={"reuse": first["key_id"]})

        def said(out):
            return out["result"].count(warning), out["content"].count(warning)

        def pages(conn, operation, args):
            token, source = None, None
            while True:
                out = self.send(conn, operation, **args, **({"continuation_token": token} if token else {}))
                self.assertIsNone(self.envelope(out)["error"], out)
                page = json.loads(out["result"])
                yield out, page
                source = source or next((line["source_continuation_token"] for line in page["lines"]
                                         if "sources_omitted" in line), None)
                if (token := page["continuation_token"]) is None:
                    break
            out = self.send(conn, operation, **args, continuation_token=source)
            page = json.loads(out["result"])
            self.assertIn("handle", page)
            yield out, page

        for conn in (self.mcp, self.connection("cli")):
            for operation, args in (("get_overview", {}), ("get_overview", {"detail": "index"}),
                                    ("get_context", {}), ("get_context", {"task_ref": task})):
                with self.subTest(operation=operation, args=args, session=conn.session_id):
                    seen = list(pages(conn, operation, args))
                    self.assertGreater(len(seen), 2)
                    for out, page in seen:
                        self.assertEqual((page.get("backup_warning"), said(out)), (warning, (1, 1)))
                        self.assertNotIn("Backup", {line.get("title") for line in page.get("lines", ())})
                        self.assertEqual(self.release_row(self.envelope(out)["release_record_ref"])[1], self.c_ref(out))
                        self.assertLessEqual(self.c_ref(out), overview.LEVEL_LIMITS["L0"])
            for out, page in pages(conn, "get_overview", {"level": "L1"}):
                self.assertEqual(said(out), (0, 0))
            self.assertEqual(said(self.send(conn, "expand", revision=last["revision_id"])), (0, 0))
        # Where it does not fit, the envelope alone names a call that does.
        out = self.send(self.mcp, "get_overview", max_content=60)
        envelope = self.envelope(out)
        self.assertEqual((envelope["status"], out["result"]), ("budget_limited", None))
        call, = envelope["next_calls"]
        self.assertEqual(said(self.send(self.mcp, call["tool"].removeprefix("upms_"), **call["args"])), (1, 1))
        # A warning that ends or begins between two pages leaves the walk as it is.
        page = json.loads(self.send(self.mcp, "get_overview")["result"])
        with mock.patch.object(backup, "protection", return_value={"l0_line": None}):
            out = self.send(self.mcp, "get_overview", continuation_token=page["continuation_token"])
        self.assertNotIn("backup_warning", json.loads(out["result"]))
        self.assertEqual(said(out), (0, 0))


class StartingPoints(Amendment10):
    def test_p82_the_short_line_of_the_start_names_its_author_at_index_only(self):
        """D4 §10.8: at ``index`` any line naming a checkpoint as the start includes its recorded author."""
        task = "task " + new_id()
        start = self.save(task)
        self.direct("between the two")
        self.by_another(self.save(task))
        for n in range(12):
            self.direct(f"after the second {n}")
        page_size = reads.page_size

        def compact(sizer, parts):
            # Force the compact line even when random IDs and tokens make the full start row fit.
            if parts is not None and re.search(r'"kind":\s*"overlay_start"', parts[0]):
                return float("inf")
            return page_size(sizer, parts)

        self.enterContext(mock.patch.object(reads, "page_size", side_effect=compact))
        author = f"session:{self.mcp.session_id}"
        for bound in (850, 1250):                   # no row, and the leading checkpoint alone
            for damaged in (False, True):
                with self.subTest(bound=bound, damaged=damaged), mock.patch.object(
                        overview.reads, "_text", side_effect=self.without(start) if damaged else overview.reads._text):
                    out = self.send(self.mcp, "get_context", detail="index", max_content=bound)
                    page = json.loads(out["result"])
                    self.assertEqual(self.envelope(out)["detail"], "index")
                    self.assertNotIn("overlay_start", [line["kind"] for line in page["lines"]])
                    self.assertEqual(page["starting_checkpoint"], {
                        "revision_id": start, "author": author,
                        **({"availability": "payload_unavailable"} if damaged else {})})
                    self.assertIn(f"Changes since checkpoint {start} by {author}.", out["content"].splitlines())
        out = self.send(self.mcp, "get_context", detail="excerpt")
        self.assertEqual(json.loads(out["result"])["starting_checkpoint"], {"revision_id": start})
        self.assertIn(f"Changes since checkpoint {start}.", out["content"].splitlines())

    def without(self, revision):
        (payload,), = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (revision,))
        native = overview.reads._text

        def read(committer, store, target, *args, **kwargs):
            if target.payload_ref == payload:
                raise UpmsError("payload_unavailable", reason="payload")
            return native(committer, store, target, *args, **kwargs)
        return read

    def test_W48_continuation_and_overview_start_from_two_checkpoints(self):
        task, other = "task " + new_id(), "other " + new_id()
        early = self.direct("before every checkpoint")
        foreign = self.save(task)
        self.by_another(foreign)
        # Nothing of the caller's own: seven days in the overview; the task continues from the other's.
        lines, page, _ = self.walk()
        self.assertEqual((self.start(lines), page["checkpoint_watermark"]), ([], None))
        self.assertLessEqual({early, foreign}, self.changed(lines))
        a = self.save(task)
        between = self.direct("between A and B")
        b = self.save(task)
        self.by_another(b)
        after = self.direct("after B")

        def continued():
            lines, page, _ = self.walk(operation="get_context", task_ref=task)
            self.assertEqual(self.tasks(lines), {task: b})
            self.assertEqual(lines[0]["revision_id"], b)
            self.assertEqual(self.start(lines), [])
            self.assertEqual(self.sql("SELECT commit_position FROM canonical.event WHERE revision_id = %s", (b,)),
                             [(self.cut(page),)])
            return self.changed(lines)

        self.assertEqual(continued(), {after})
        # A task_ref names the task allowance of an overview and does not choose its start.
        for args in ({}, {"level": "L0"}, {"task_ref": task}, {"task_ref": other}):
            lines, page, text = self.walk(**args)
            self.assertEqual(self.start(lines), [(a, task)])
            self.assertEqual(self.changed(lines), {between, b, after})
            self.assertEqual(self.tasks(lines), {task: b})
            self.assertIn(f'changes since checkpoint {a} of task "{task}"', text)
            shown, = [line for line in lines if line["kind"] == "task_checkpoint"]
            (at,), = self.sql("SELECT committed_at FROM canonical.event WHERE revision_id = %s", (b,))
            self.assertEqual(shown["time"], at.astimezone(timezone.utc).isoformat())
        lines, _, text = self.walk(detail="index")
        self.assertEqual(self.start(lines), [(a, task)])
        # Without a task, the context leads with the caller's last task, as its latest checkpoint leaves it.
        out = self.send(self.mcp, "get_context")
        first_page = json.loads(out["result"])
        start = next((line for line in first_page["lines"] if line["kind"] == "overlay_start"),
                     first_page.get("starting_checkpoint"))
        self.assertIsNotNone(start)
        self.assertEqual((start["revision_id"], start.get("task_ref", task)), (a, task))
        self.assertIn(f"hanges since checkpoint {a}", out["content"])
        lines, *_ = self.walk(operation="get_context")
        self.assertEqual((lines[0]["revision_id"], self.start(lines)), (b, [(a, task)]))

        c = self.save(other, self.session())
        last = self.direct("after C")
        lines, *_ = self.walk()
        self.assertEqual((self.start(lines), self.changed(lines)), ([(c, other)], {last}))
        self.assertEqual(self.tasks(lines), {task: b, other: c})
        self.assertEqual(continued(), {after, c, last})


    def test_p32r2_no_view_makes_a_position_token_that_it_does_not_send(self):
        """F-B28-07: the position tokens of a view are the ones on its page, for a current and a stale one."""
        self.save("task " + new_id())
        self.direct("a change")
        issue = tokens.issue
        for operation, args in (("get_overview", {}), ("get_context", {}), ("get_context", {"task_ref": "a task"})):
            for limit in (overview.SCAN_COMMITS, 0):
                made = []

                def issued(*positional, **named):
                    token = issue(*positional, **named)
                    if named["kind"] != "continuation":         # those are measured before one is chosen
                        made.append(token)
                    return token

                with self.subTest(operation=operation, args=args, limit=limit), \
                        mock.patch.object(overview, "SCAN_COMMITS", limit), \
                        mock.patch.object(tokens, "issue", side_effect=issued):
                    out = self.send(self.mcp, operation, **args)
                    self.assertTrue(made)
                    self.assertEqual([out["result"].count(token) for token in made], [1] * len(made))



class StartingScopes(Amendment10):
    def test_W63_a_one_area_starts_at_the_readers_last_checkpoint_there(self):
        """Point 8a: L1 starts at the latest own checkpoint in the area shown, L0 at the latest in any area, and an area
        without one at seven days. Point 8e, apart from that: the context names the start of L0."""
        from .test_increment16c6a_db import CrossScope

        home, mine = self.ids["scope"], self.ids["owner"]
        self.sql("DROP INDEX canonical.scope_one_personal")
        areas = {scope: owner for scope, owner in (CrossScope.second_scope(self), CrossScope.second_scope(self))}
        second, third = areas

        def there(scope, save):
            """A write needs the scope's owner, so the reader owns it for this write only."""
            self.sql("UPDATE canonical.scope SET owner = %s WHERE scope_id = %s", (mine, scope))
            try:
                return save()["result"]["revision_id"]
            finally:
                self.sql("UPDATE canonical.scope SET owner = %s WHERE scope_id = %s", (areas[scope], scope))

        old, recent, _ = (there(scope, lambda: self.note(text=text, scope=scope)) for scope, text in (
            (third, "ten days old there"), (third, "of this week there"), (second, "before the checkpoint there")))
        self.sql("UPDATE canonical.outbox SET committed_at = now() - interval '10 days' WHERE commit_position ="
                 " (SELECT commit_position FROM canonical.event WHERE revision_id = %s)", (old,))
        here, elsewhere = "task " + new_id(), "task " + new_id()
        first = self.save(here)
        between = self.direct("after the first checkpoint")
        later = there(second, lambda: self.checkpoint(fields(elsewhere), scope=second, declarations=NONE))
        after = self.direct("after the later checkpoint")
        followed = there(second, lambda: self.note(text="after the later checkpoint there", scope=second))
        with self.subTest(point="8a"):
            for args, start, changed in (
                    ({"level": "L1"}, [(first, here)], {between, after}),
                    ({"level": "L1", "scope": home}, [(first, here)], {between, after}),
                    ({"level": "L1", "scope": second}, [(later, elsewhere)], {followed}),
                    ({"level": "L1", "scope": third}, [], {recent}),
                    ({"level": "L0"}, [(later, elsewhere)], {after, followed})):
                with self.subTest(args={key: value if key == "level" else list([home, *areas]).index(value)
                                        for key, value in args.items()}):
                    lines, page, _ = self.walk(**args)
                    self.assertEqual((self.start(lines), self.changed(lines)), (start, changed))
                    self.assertEqual(page["checkpoint_watermark"] is None, not start)
                    if args.get("scope") == third:
                        self.assertEqual(page["earlier_changes"], 1)
        with self.subTest(point="8e"):
            lines, page, text = self.walk(operation="get_context")
            self.assertEqual((page["lines"][0]["revision_id"], self.start(lines)), (later, [(later, elsewhere)]))
            self.assertIn(f"changes since checkpoint {later}", text)


class ChangedGrants(Amendment10):
    def test_W49_the_owner_sees_every_grant_change_and_a_session_its_own(self):
        peer = self.session()
        made = {}
        for conn in (self.mcp, peer):
            self.assertEqual(self.revise(session=conn.session_id, read=True)["result"]["outcome"], "committed")
            (at,), = self.sql("SELECT committed_at FROM canonical.session_grant WHERE session_id = %s", (conn.session_id,))
            made[conn.session_id] = at.astimezone(timezone.utc).isoformat()
        mine, theirs = made[self.mcp.session_id], made[peer.session_id]
        for conn, expected in ((self.connection("cli"), {mine, theirs}), (self.mcp, {mine}), (peer, {theirs})):
            for level in ("L0", "L1"):
                lines, *_ = self.walk(conn, level=level)
                with self.subTest(place="controls"):
                    self.assertEqual({line["time"] for line in lines if line["kind"] == "session_grant"}, expected)
                with self.subTest(place="overlay"):
                    self.assertEqual({line["time"] for line in lines if line["kind"] == "change"
                                      and line["changes"] == ["session_grant_revised"]}, expected)


class EarlierChanges(Amendment10):
    def test_W50_earlier_changes_are_counted_exactly_or_not_counted(self):
        for text in ("one old change", "another old change"):
            old = self.direct(text)
            self.sql("UPDATE canonical.outbox SET committed_at = now() - interval '10 days' WHERE refs ? %s", (old,))
        self.direct("a recent change")
        task = "task " + new_id()
        for operation, args in (("get_overview", {}), ("get_context", {}), ("get_context", {"task_ref": task})):
            _, page, text = self.walk(operation=operation, **args)
            self.assertEqual(page["earlier_changes"], 2)
            self.assertIn("Earlier changes: 2.", text)
        self.save(task)
        for operation, args in (("get_overview", {}), ("get_context", {}), ("get_context", {"task_ref": task})):
            _, page, text = self.walk(operation=operation, **args)
            self.assertIsNone(page["earlier_changes"])
            self.assertIn("Earlier changes: not counted.", text)


class MixedEvents(Amendment10):
    def test_W44_an_event_with_several_classes_is_one_locator(self):
        parts = ("typed by the owner. ", "pasted from a letter.", "written by the agent. ", "copied from a page.")
        typed = self.ok(self.connection("cli"), "capture_direct", request_id=new_id(), text=parts[0] + parts[1],
                        input_modes=[[0, len(parts[0]), "A"], [len(parts[0]), len(parts[0] + parts[1]), "R"]])
        noted = self.note(text=parts[2] + parts[3], marks=[[len(parts[2]), len(parts[2] + parts[3]), "X"]])
        for revision, classes in ((typed["result"]["revision_id"], ["A", "R"]), (noted["result"]["revision_id"], ["M", "X"])):
            for level in ("L0", "L1"):
                lines, _, text = self.walk(level=level)
                line, = [line for line in lines if line["title"] == "Recent event"
                         and line["sources"][0]["revision_id"] == revision]
                self.assertEqual(line["sources"][0]["classes"], classes)
                self.assertEqual(line.keys() - {"handle", "title", "scope", "sources", "source_classes", "tags",
                                                "stale", "partial", "label"},
                                 {"kind", "time", "time_precision", "author"})
                row, = [row for row in text.splitlines() if f"[{line['handle']}]" in row]
                self.assertIn(f'"time":"{line["time"]}"', row)
                self.assertIn(line["author"], row)
                self.assertNotIn('"key"', row)
                for part in parts:
                    self.assertNotIn(part.strip(), text + json.dumps(lines))


class IndexFacts(Amendment10):
    def test_p32r_index_keeps_time_precision_and_author_and_an_unknown_time_is_said(self):
        for text, marks in (("written by the agent", []), ("copied from a page", [[0, 18, "X"]])):
            known = self.note(text=text, marks=marks)["result"]["revision_id"]
            unknown = self.note(text=text, marks=marks)["result"]["revision_id"]
            self.sql("UPDATE canonical.event SET observed_at = NULL, observed_precision = 'unknown'"
                     " WHERE revision_id = %s", (unknown,))
            (at, precision), = self.sql("SELECT observed_at, observed_precision FROM canonical.event"
                                        " WHERE revision_id = %s", (known,))
            for revision, time_, exact in ((known, at.astimezone(timezone.utc).isoformat(), precision),
                                           (unknown, None, "unknown")):
                for detail in ("index", "excerpt"):
                    with self.subTest(text=text, time=time_, detail=detail):
                        lines, _, said = self.walk(detail=detail)
                        line, = [line for line in lines if line["title"] == "Recent event"
                                 and line["sources"][0]["revision_id"] == revision]
                        self.assertEqual({name: line.get(name, "missing") for name in
                                          ("kind", "time", "time_precision", "author")},
                                         {"kind": "agent_note", "time": time_, "time_precision": exact,
                                          "author": "session:" + self.mcp.session_id})
                        row, = [row for row in said.splitlines() if f"[{line['handle']}]" in row]
                        for name in ("time", "time_precision", "author"):
                            self.assertIn(f'"{name}":{json.dumps(line[name])}', row)
                        if detail == "index":
                            self.assertNotIn(text, said)

    def test_p32r_index_keeps_the_time_of_an_open_checkpoint(self):
        revision = self.save("task " + new_id())
        (at,), = self.sql("SELECT committed_at FROM canonical.event WHERE revision_id = %s", (revision,))
        lines, _, said = self.walk(detail="index")
        line, = [line for line in lines if line["kind"] == "task_checkpoint"]
        self.assertEqual(line.get("time"), at.astimezone(timezone.utc).isoformat())
        row, = [row for row in said.splitlines() if f"[{line['handle']}]" in row]
        self.assertIn(f'"time":"{line["time"]}"', row)



class LineFields(Amendment10):
    def test_p32r2_each_kind_has_its_fields_in_both_layers(self):
        """W-51 and D4 §§10.8, 11.1: what a line of each kind has to say, and its text says the same."""
        event = {"kind", "time", "time_precision", "author"}
        expected = {
            "Coordination": ({"kind", "status"}, {"kind", "status", "key", "value", "author", "due", "overdue"}),
            "Task checkpoint": ({"kind", "status", "time", "headings"}, {"kind", "status", "time", "author", "checkpoint"}),
            "Control": ({"kind"}, {"kind", "time"}),
            "Recent event": (event, event | {"excerpt"}),
            "Changes since": ({"kind", "revision_id", "time", "task_ref"},) * 2,
            "Change": ({"kind", "time", "changes"},) * 2}
        self.save("task " + new_id())
        self.create(due=(datetime.now(timezone.utc) + timedelta(days=1)).isoformat())
        gone = self.direct("suppressed")
        self.assertIsNone(self.envelope(self.ok(self.connection("cli"), "suppress", target_revision=gone,
                                                request_id=new_id()))["error"])
        for n in range(12):
            self.direct(f"event {n}")                               # class R: a locator in each layer
            self.note(text=f"note {n}")                             # class M: quoted
        for layer, detail in enumerate(("index", "excerpt")):
            lines, first, said = self.walk(detail=detail, level="L0")
            self.assertGreater(first["remaining"], 0)               # read to its end over several pages
            self.assertEqual({line["title"] for line in lines}, set(expected))
            for line in lines:
                with self.subTest(detail=detail, title=line["title"]):
                    asked = expected[line["title"]][layer]
                    if not set(line["source_classes"]) <= {"A", "M"}:
                        asked = asked - {"excerpt"}
                        self.assertNotIn("excerpt", line)
                    self.assertLessEqual(asked, line.keys())
                    row, = [row for row in said.splitlines() if f"[{line['handle']}]" in row]
                    for name in ("key", "time", "changes"):
                        value = json.dumps(line.get(name), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                        self.assertEqual(f'"{name}":{value}' in row, name in line, (name, row))
        for kinds in ({line["kind"] for line in lines if line["title"] == "Control"},
                      {kind for line in lines for kind in line.get("changes", ())}):
            self.assertTrue(any("suppression" in kind for kind in kinds), kinds)


class SourceWalkFixture(Amendment10):
    def setUp(self):
        super().setUp()
        self.inst.delivery.initial_allowance = 1_000_000        # the task allowance is not the subject here
        key = new_id()                      # no word in common with the other case, which shares the store
        first = self.create(kind="ownership_claim", key=key)
        self.claims = [first["revision_id"], *(self.create(
            kind="ownership_claim", key=key, choice={"reuse": first["key_id"]})["revision_id"] for _ in range(17))]
        self.expected = {first["key_id"], *self.claims}

    def ask(self, conn=None, operation="expand", **args):
        out = self.send(conn or self.mcp, operation, **args)
        return self.envelope(out), out["result"] and json.loads(out["result"])

class SourceWalks(SourceWalkFixture):
    def test_p32r_expanding_one_record_reaches_all_its_sources(self):
        target, last = self.claims[-1], self.claims[0]
        self.sql("UPDATE canonical.record SET archive_state = 'archived' WHERE revision_id = %s", (target,))
        self.assertNotIn(target, {line.get("revision_id") for line in self.walk()[0]})      # only `expand` shows it
        for detail in ("index", "excerpt", "full"):
            with self.subTest(detail=detail):
                envelope, page = self.ask(revision=target, detail=detail)
                line, = page["lines"]
                cited, pages = [source["revision_id"] for source in line["sources"]], 0
                self.assertEqual((envelope["status"], len(cited) + line["sources_omitted"]), ("cut", len(self.expected)))
                call, = envelope["next_calls"]
                self.assertEqual(call["args"]["continuation"], line["source_continuation_token"])
                while envelope["next_calls"]:
                    call, = envelope["next_calls"]
                    self.assertEqual(call["tool"], "upms_expand")
                    envelope, page = self.ask(**call["args"])
                    self.assertIsNotNone(page, envelope)
                    self.assertEqual(page.get("handle"), line["handle"])
                    cited += [source["revision_id"] for source in page["sources"]]
                    self.assertLessEqual(self.expected, set(self.release_row(envelope["release_record_ref"])[5]))
                    pages += 1
                self.assertGreater(pages, 1)
                self.assertCountEqual(cited, self.expected)
                self.assertEqual(envelope["status"], "complete")
                if detail != "full":
                    continue
                # The token is for this record, layer and session, and each page judges the sources again.
                token = call["args"]["continuation"]
                refused = {"error": "position_unsatisfied", "reason": "token"}
                for conn, args in ((self.mcp, {"revision": last, "detail": "full"}), (self.mcp, {"revision": target}),
                                   (self.session(), {"revision": target, "detail": "full"})):
                    self.assertEqual(self.ask(conn, continuation=token, **args)[0]["error"], refused)
                self.tag(last)
                envelope, page = self.ask(revision=target, detail="full", continuation=token)
                self.assertIsNone(page)
                self.assertEqual(envelope["error"],
                                 {"error": "position_unsatisfied", "reason": "hub_projection_changed"})

    def test_p32r2_a_source_walk_goes_on_when_its_next_call_does_not_fit_the_envelope(self):
        """F-B28-06, D4 §10.10: the envelope may drop the call of a page and counts it. The token stays in the
        result, and the same call with it goes on."""
        task = ""
        for word in " ".join(["qzxe kyvwp 9342 xz774"] * 4):
            if not delivery.task_ref_fits(self.inst.delivery.sizer, task + word):
                break
            task += word
        args = {"revision": self.claims[-1], "detail": "full", "task_ref": task.strip(), "max_content": 4000}
        envelope, page = self.ask(**args)
        line, = page["lines"]
        self.assertEqual((envelope["next_calls"], envelope.get("next_calls_omitted")), ([], 1))
        cited, token = [source["revision_id"] for source in line["sources"]], line["source_continuation_token"]
        while token is not None:
            envelope, page = self.ask(continuation=token, **args)
            self.assertIsNone(envelope["error"], envelope)
            cited += [source["revision_id"] for source in page["sources"]]
            token = page["continuation_token"]
        self.assertCountEqual(cited, self.expected)

    def test_p32r_a_source_walk_cut_by_the_deadline_goes_on_at_the_same_source(self):
        walks = []
        lines, *_ = self.walk()
        line = next(line for line in lines if "sources_omitted" in line)
        walks.append(("get_overview", {"level": "L1", "continuation_token": line["source_continuation_token"]}, line))
        _, page = self.ask(revision=self.claims[-1])
        line, = page["lines"]
        walks.append(("expand", {"revision": self.claims[-1], "continuation": line["source_continuation_token"]}, line))
        for operation, args, line in walks:
            with self.subTest(operation=operation):
                with mock.patch.object(overview.Scan, "check", side_effect=overview.ScanExpired):
                    envelope, page = self.ask(operation=operation, **args)
                self.assertIsNone(page)
                self.assertEqual(envelope["error"], {"error": "position_unsatisfied", "reason": "incomplete"})
                envelope, page = self.ask(operation=operation, **args)
                self.assertIsNone(envelope["error"])
                self.assertEqual(page["remaining"] + page["returned"], line["sources_omitted"])
                self.assertFalse({source["revision_id"] for source in page["sources"]}
                                 & {source["revision_id"] for source in line["sources"]})


    def test_p32r3_every_source_page_of_a_stale_view_says_so(self):
        """F-B32-05, core §10.5.3: from the first source page to the last, in the data and in the text."""
        self.inst.projection.drain_ready(1024)
        last, = self.sql("SELECT max(commit_position) FROM serving.hub_change")[0]
        self.direct("not projected")
        for operation, args in (("get_overview", {"level": "L0"}), ("get_overview", {"level": "L1"}), ("get_context", {})):
            for limit in (overview.SCAN_COMMITS, 0):
                with self.subTest(operation=operation, args=args, limit=limit), \
                        mock.patch.object(overview, "SCAN_COMMITS", limit):
                    token, sources = None, []
                    while not sources:
                        envelope, page = self.ask(operation=operation, detail="index", **args,
                                                  **({"continuation_token": token} if token else {}))
                        self.assertIsNone(envelope["error"])
                        sources = [line["source_continuation_token"] for line in page["lines"]
                                   if "source_continuation_token" in line]
                        token = page["continuation_token"]
                        self.assertTrue(sources or token)
                    token, pages = sources[0], 0
                    while token is not None:
                        out = self.send(self.mcp, operation, detail="index", **args, continuation_token=token)
                        page = json.loads(out["result"])
                        self.assertEqual((page["stale"], page["partial"], out["content"].count("Overview stale and partial.")),
                                         (not limit, not limit, int(not limit)))
                        self.assertEqual("watermark" in page, not limit)
                        if not limit:
                            self.assertEqual(tokens.verify(self.inst.server_key, page["watermark"], kind="watermark",
                                                           tenant=self.tenant, principal=self.ids["owner"]).position, last)
                        self.assertEqual(self.c_ref(out), self.release_row(self.envelope(out)["release_record_ref"])[1])
                        token, pages = page["continuation_token"], pages + 1
                    self.assertGreater(pages, 1)


class SourcePageMarks(SourceWalkFixture):
    def test_p44_W65_source_walk_keeps_the_hub_position_and_read_time(self):
        coverage = "Conflict detection covers identical coordination keys only; the rest of memory is unscreened in Slice 1."
        self.inst.projection.drain_ready(1024)
        last, = self.sql("SELECT max(commit_position) FROM serving.hub_change")[0]
        newer = self.direct("A change still outside the projected prefix")
        (new_commit,), = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id = %s", (newer,))
        for operation, args in ReadTime.VIEWS[:3]:
            for conn in (self.mcp, self.connection("cli")):
                for stale in (False, True):
                    with self.subTest(operation=operation, args=args, stale=stale, agent=conn is self.mcp), \
                            mock.patch.object(overview, "SCAN_COMMITS", 0 if stale else 1000):
                        cursor, token = None, None
                        for _ in range(64):
                            envelope, page = self.ask(conn, operation, detail="index", **args,
                                                      **({"continuation_token": cursor} if cursor else {}))
                            self.assertIsNone(envelope["error"])
                            token = next((line["source_continuation_token"] for line in page["lines"]
                                          if line.get("source_continuation_token")
                                          and line["sources"][0]["revision_id"] in self.claims), None)
                            cursor = page["continuation_token"]
                            if token is not None or cursor is None:
                                break
                        self.assertIsNotNone(token)
                        pages = 0
                        while token is not None:
                            out = self.send(conn, operation, detail="index", **args, continuation_token=token)
                            self.assertIsNone(self.envelope(out)["error"])
                            page = json.loads(out["result"])
                            self.noticed(conn, out)
                            self.assertEqual(page["coverage"], coverage)
                            self.assertIn(coverage, out["content"])
                            self.assertEqual(page["stale"], stale)
                            self.assertEqual(page["as_of"] is None, stale)
                            field, kind = ("watermark", "watermark") if stale else ("consistency_token", "snapshot")
                            cut = tokens.verify(self.inst.server_key, page[field], kind=kind,
                                                tenant=self.tenant, principal=self.ids["owner"]).position
                            if stale:
                                self.assertEqual(cut, last)
                            else:
                                self.assertGreaterEqual(cut, new_commit)
                            self.assertIn("Position: " + page[field], out["content"])
                            self.assertIn("As of: " + (page["as_of"] or "null"), out["content"])
                            token = page["continuation_token"]
                            pages += 1
                        self.assertGreater(pages, 1)

class HubLines(Amendment10):
    def setUp(self):
        super().setUp()
        self.events = [self.note(text=f"synthetic event {n}")["result"]["revision_id"] for n in range(3)]
        self.inst.projection.drain_ready(1024)
        self.cache = self.inst.committer.key_cache
        self.hub, = self.sql("SELECT key_id FROM canonical.key_inventory WHERE key_kind = 'scope_hub'"
                             " AND subject_ref = %s", (self.ids["scope"],))[0]

    def excerpts(self):
        lines, *_ = self.walk()
        return {line["sources"][0]["revision_id"]: line["excerpt"] for line in lines
                if line["title"] == "Recent event" and line["sources"][0]["revision_id"] in self.events}

    def unwraps(self):
        """The hub keys that the KMS opens from now on."""
        real, seen = self.inst.kms.unwrap, []

        def unwrap(wrapper, wrapped, context):
            if context == crypto.wrap_context(self.tenant, self.hub, 1, self.ids["scope"]):
                seen.append(self.cache.clock())
            return real(wrapper, wrapped, context)

        spy = mock.patch.object(self.inst.kms, "unwrap", side_effect=unwrap)
        spy.start()
        self.addCleanup(spy.stop)
        return seen


class LateCopies(HubLines):
    def test_p32r3_no_copy_is_used_after_60_s_and_no_key_waits_for_its_decoding(self):
        """F-B32-03, D4 §9.6, §15 (Amendment 15), R-14. The clock moves 61 s while one text is opened or decoded:
        what was made of it is discarded, and no other key gives this request more time. So no page is finished in its
        time, and none is sent (U7). The next request shows the line."""
        saved = self.save("synthetic task")
        value = self.create(value="synthetic value")["revision_id"]
        lost = self.events[1]
        self.sql("DELETE FROM serving.hub_line WHERE handle = %s", (lost,))       # read from its file
        whole = {ref: line for line in self.walk()[0] if not line["title"].startswith("Change")
                 for ref in [line.get("revision_id") or line["sources"][0]["revision_id"]]}
        real, decode, unwrap = crypto.open_sealed, json.loads, self.inst.kms.unwrap
        # The unit whose key opens the text, and what tells its decoding apart from the others.
        cases = {"a stored hub line": (self.events[0], self.ids["scope"], f"hub-line/{self.ids['scope']}/{self.events[0]}/1"),
                 "an event from its file": (lost, lost, "payload"), "a checkpoint": (saved, saved, "payload"),
                 "a coordination record": (value, value, "coordination")}
        for name, (ref, unit, purpose) in cases.items():
            for moment in ("open", "decode"):
                now, late, held, unwrapped, leases = [1000.0], [], [], [], []
                lease = lexical.Lease

                def kept(*args):
                    made = lease(*args)
                    leases.append(weakref.ref(made))
                    return made

                def pass_a_minute():
                    if not late:
                        late.append(len(unwrapped))
                        now[0] += 61
                        self.cache.purge_expired()

                class Copy(bytes):
                    """The opened text. Its decoding starts with the first look at it."""
                    def decode(self, *args, **kwargs):
                        held.append(sum(made() is not None for made in leases))
                        if moment == "decode":
                            pass_a_minute()
                        return bytes(self).decode(*args, **kwargs)

                    def __getitem__(self, part):
                        return Copy(bytes(self)[part])

                def loads(text, **options):
                    return decode(text.decode() if isinstance(text, Copy) else text, **options)

                def opened(key, tenant, at, why, sealed):
                    text = real(key, tenant, at, why, sealed)
                    if (at, why) != (unit, purpose):
                        return text
                    if moment == "open":
                        pass_a_minute()
                    return Copy(text)

                def seen(wrapper, wrapped, context):
                    unwrapped.append(context)
                    return unwrap(wrapper, wrapped, context)

                with self.subTest(name, moment=moment), \
                        mock.patch.object(self.cache, "clock", lambda: now[0]), \
                        mock.patch.object(lexical, "Lease", kept), mock.patch.object(crypto, "open_sealed", opened), \
                        mock.patch.object(json, "loads", loads), mock.patch.object(self.inst.kms, "unwrap", seen):
                    self.cache.drop_subject(unit)
                    out = self.send(self.mcp, "get_overview", level="L1")
                    self.assertEqual((self.envelope(out)["error"], out["result"]),
                                     ({"error": "payload_unavailable", "reason": "key_deadline"}, None))
                    self.assertEqual(held, [] if moment == "open" else [0])     # what opened too late is not even decoded
                    self.assertEqual(late, [len(unwrapped)])
                    self.assertEqual(next(line for line in self.first_lines() if not line["title"].startswith("Change")
                                          and ref in (line.get("revision_id"), line["sources"][0]["revision_id"])), whole[ref])
                self.cache.drop_subject(unit)

    def first_lines(self):
        """The lines of an L1 overview that fits one page."""
        out = self.send(self.mcp, "get_overview", level="L1")
        self.assertIsNone(self.envelope(out)["error"], out)
        page = json.loads(out["result"])
        self.assertIsNone(page["continuation_token"])
        return page["lines"]


class HubKeys(HubLines):
    def test_p72_hub_snapshot_cannot_refill_the_key_after_a_drop(self):
        committer, scope = self.inst.committer, self.ids["scope"]
        original = hub_storage.read_event
        calls = []

        def cross(*args, **options):
            if not calls:
                committer.internal(lambda txn: release.fence(txn, [scope]))
                try:
                    return original(*args, **options)
                finally:
                    calls.append(self.cache.holds(self.hub, 1))
            return original(*args, **options)

        with mock.patch.object(hub_storage, "read_event", side_effect=cross):
            self.assertEqual(len(self.excerpts()), 3)
        self.assertEqual(calls, [False], "an old hub snapshot refilled the invalidated key")
        self.assertTrue(self.cache.holds(self.hub, 1), "the new snapshot must unwrap the shared key")

    def test_p72_hub_snapshot_starts_before_the_right(self):
        committer = self.inst.committer
        held, dropping, begin, tried, finish = (Event() for _ in range(5))
        hold, mark, read = release.hold, committer._mark_barriers, hub_storage.read_event
        warmed = []

        def take(*args, **options):
            right = hold(*args, **options)
            if not held.is_set():
                held.set()
                self.assertTrue(begin.wait(10))
            return right

        def dropping_before_commit(*args):
            dropping.set()
            self.assertTrue(finish.wait(10))
            return mark(*args)

        def inspect(*args, **kwargs):
            try:
                return read(*args, **kwargs)
            finally:
                if not tried.is_set():
                    warmed.append(self.cache.holds(self.hub, 1))
                    tried.set()

        with (mock.patch.object(release, "hold", side_effect=take),
              mock.patch.object(committer, "_mark_barriers", side_effect=dropping_before_commit),
              mock.patch.object(hub_storage, "read_event", side_effect=inspect),
              mock.patch.object(overview, "time", SCAN_CLOCK),
              ThreadPoolExecutor(max_workers=2) as pool):
            reader = pool.submit(self.excerpts)
            try:
                self.assertTrue(held.wait(5))
                barrier = pool.submit(committer.internal, lambda txn: release.fence(txn, [self.ids["scope"]]))
                self.assertTrue(dropping.wait(5))
                begin.set()
                self.assertTrue(tried.wait(5))
                self.assertFalse(barrier.done())
                self.assertEqual(warmed, [False], "the pre-commit snapshot rewarmed the dropped hub key")
            finally:
                begin.set()
                finish.set()
            barrier.result(8)
            self.assertEqual(len(reader.result(8)), 3)
        self.assertTrue(self.cache.holds(self.hub, 1))

    def test_p67_withdrawn_hub_line_and_fresh_shared_key(self):
        target, survivor, _ = self.events
        committer, scope = self.inst.committer, self.ids["scope"]
        sealed, = self.sql("SELECT sealed FROM serving.hub_line WHERE handle=%s", (survivor,))[0]
        row = self.sql("SELECT key_id, key_version, wrapped_key, scope_key_ref"
                       " FROM canonical.key_inventory WHERE key_id=%s", (self.hub,))[0]
        seen = self.unwraps()
        self.assertEqual(hub_storage.read_event(committer, scope, survivor, row, sealed)["excerpt"],
                         "synthetic event 1")
        self.assertTrue(self.cache.holds(self.hub, 1))
        self.assertFalse(seen, "the survivor must first hit the shared key")

        corrected = self.send(self.mcp, "correct", target_revision=target, request_id=new_id(),
                              replacement="the corrected event")
        result = self.envelope(corrected)
        self.assertIsNone(result["error"])
        replacement = result["result"]["revision_id"]
        self.assertEqual(self.sql("SELECT handle FROM serving.hub_line WHERE handle=ANY(%s)",
                                  ([target, replacement],)), [], "withdrawal belongs to the barrier transaction")
        self.assertFalse(self.cache.holds(self.hub, 1), "a new check cannot use the pre-barrier hub key")
        with mock.patch.object(self.inst.kms, "available", False):
            self.assertIsNone(hub_storage.read_event(committer, scope, survivor, row, sealed))
        self.assertEqual(hub_storage.read_event(committer, scope, survivor, row, sealed)["excerpt"],
                         "synthetic event 1")
        self.assertEqual(len(seen), 2, "the unavailable and recovered unwraps must both run")
        self.inst.projection.drain_ready(1024)
        self.assertEqual(self.sql("SELECT handle FROM serving.hub_line WHERE handle=ANY(%s)",
                                  ([target, replacement],)), [(replacement,)])

    def test_p44_open_and_decode_do_not_start_after_the_previous_stage_expires(self):
        revision = self.events[0]
        self.sql("DELETE FROM serving.hub_line WHERE handle = %s", (revision,))
        original_get = self.inst.store.get
        original_open = crypto.open_sealed
        lease = reads._payload_key
        for delay in ("file", "unwrap", "open"):
            tick, steps = [0.0], []

            def get(unit, *args):
                sealed = original_get(unit, *args)
                if unit == revision:
                    steps.append("file")
                    if delay == "file":
                        tick[0] = overview.SCAN_SECONDS + 0.01
                return sealed

            def acquired(committer, target):
                key = lease(committer, target)
                if reads.parse_payload_ref(target.payload_ref)[0] == revision:
                    steps.append("unwrap")
                    if delay == "unwrap":
                        tick[0] = overview.SCAN_SECONDS + 0.01
                return key

            class Opened(bytes):
                def __getitem__(self, position):
                    steps.append("decode")
                    return super().__getitem__(position)

            def opened(key, tenant, unit, purpose, sealed):
                value = original_open(key, tenant, unit, purpose, sealed)
                if unit == revision and purpose == "payload":
                    steps.append("open")
                    if delay == "open":
                        tick[0] = overview.SCAN_SECONDS + 0.01
                    return Opened(value)
                return value

            with self.subTest(delay=delay), \
                    mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: tick[0])), \
                    mock.patch.object(self.inst.store, "get", side_effect=get), \
                    mock.patch.object(reads, "_payload_key", side_effect=acquired), \
                    mock.patch.object(crypto, "open_sealed", side_effect=opened):
                out = self.send(self.mcp, "get_overview", level="L1")
            page = json.loads(out["result"])
            order = ("file", "unwrap", "open")
            self.assertEqual(tuple(steps), order[:order.index(delay) + 1])
            self.assertTrue(page["partial"])
            self.assertIsNone(page["as_of"])

    def test_p32r2_no_local_hub_key_waits(self):
        """F-B28-05, D4 §§9.6, 15: the copy that the read itself holds, apart from the shared cache."""
        self.sql("DELETE FROM serving.hub_line WHERE handle = %s", (self.events[1],))   # read from its file
        leases, steps = [], []
        lease, execute, get, unwrap = (hub_storage._lease, overview.Scan.execute, self.inst.store.get,
                                       self.inst.kms.unwrap)

        def leased(*args, **kwargs):
            made = lease(*args, **kwargs)
            leases.append(weakref.ref(made))
            steps.append(("key", 0))
            return made

        def waits(name, real):
            def wait(*args, **kwargs):
                steps.append((name, sum(ref() is not None for ref in leases)))
                return real(*args, **kwargs)
            return wait

        with mock.patch.object(hub_storage, "_lease", leased), \
                mock.patch.object(overview.Scan, "execute", waits("query", execute)), \
                mock.patch.object(self.inst.store, "get", waits("file", get)), \
                mock.patch.object(self.inst.kms, "unwrap", waits("kms", unwrap)):
            self.cache.drop_subject(self.ids["scope"])
            self.assertIsNone(self.envelope(self.send(self.mcp, "get_overview", level="L1"))["error"])
        self.assertEqual(self.excerpts(), {ref: f"synthetic event {n}" for n, ref in enumerate(self.events)})
        names = [name for name, _ in steps]
        self.assertGreater(names.count("key"), 1)
        self.assertLessEqual({"query", "file", "kms"}, set(names))
        self.assertEqual({held for _, held in steps}, {0})
        # The rights and the wrapped keys are read before the first text is opened.
        opened = names[names.index("key"):len(names) - names[::-1].index("key")]
        self.assertNotIn("query", opened)

    def test_p32r2_a_barrier_between_two_lines_reaches_the_second(self):
        read, seen, lines = hub_storage.read_event, self.unwraps(), []

        def then_barrier(*args, **kwargs):
            stored = read(*args, **kwargs)
            lines.append(stored)
            if len(lines) == 1:
                self.cache.drop_subject(self.ids["scope"])
            return stored

        self.cache.drop_subject(self.ids["scope"])
        with mock.patch.object(hub_storage, "read_event", side_effect=then_barrier):
            self.assertEqual(len(self.excerpts()), 3)
        self.assertEqual((len(lines) > 2, None in lines, len(seen)), (True, False, 2))

    def test_p32r2_the_shared_hub_key_ends_after_60_s_and_at_a_barrier(self):
        now = [1000.0]
        with mock.patch.object(self.cache, "clock", lambda: now[0]):
            self.cache.drop_subject(self.ids["scope"])
            seen = self.unwraps()
            # A key with less than 15 s left would end the request that takes it (D4 §15, Amendment 15).
            for at, expected in ((1000.0, [1000.0]), (1045.0, [1000.0]), (1046.0, [1000.0, 1046.0]),
                                 (1091.0, [1000.0, 1046.0])):
                now[0] = at
                self.assertEqual(len(self.excerpts()), 3)
                self.assertEqual(seen, expected)
            self.cache.drop_subject(self.ids["scope"])
            self.assertFalse(self.cache.holds(self.hub, 1))
            self.assertEqual(len(self.excerpts()), 3)
            self.assertEqual(seen, [1000.0, 1046.0, 1091.0])
            self.cache.drop_subject(self.ids["scope"])          # no entry of a made-up clock stays behind


class CheckpointChoice(unittest.TestCase):
    def test_P32_the_choice_is_made_in_few_steps(self):
        """40 tasks with 40 checkpoints each, of which only the oldest can be read; the reader wrote every fourth."""
        rows, readable = [], set()
        for task in range(40):
            for age in range(40):
                commit = 1 + task + 40 * (39 - age)
                rows.append((bytes([task]), f"r{commit}", "scope", "me" if task % 4 == 0 else "you", None, commit, None))
            readable.add(f"r{1 + task}")
        asked = []
        latest, own = checkpoint.latest_rows(
            SimpleNamespace(execute=lambda *_: rows), "tenant", ["scope"], 9999, asked.append, readable.__contains__,
            principal="me", check=lambda: None)
        self.assertEqual({key[1][0]: row.revision for key, row in latest.items()},
                         {task: f"r{1 + task}" for task in range(40)})
        self.assertEqual(own.revision, "r37")
        self.assertLessEqual(len(asked), 10)


class CoordinationPopulation(CoordinationCase):
    def test_R4_shared_word_leaves_33_records_in_hub_and_expand(self):
        direct = self.connection("cli")
        records = {}
        for _ in range(33):
            # Offer lookup uses a fresh term. The stored registry labels share a word.
            result = self.create(direct, kind="blocker", key=new_id(),
                                 choice={"new": {"label": "release " + new_id(), "language": "en"}})
            records[result["revision_id"]] = result["key_id"]

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: 0.0)):
            seen, token = set(), None
            for _ in range(len(records) + 1):
                args = {"continuation_token": token} if token else {}
                out = self.send(direct, "get_overview", level="L1", detail="index", **args)
                page = json.loads(out["result"])
                self.assertFalse(page["partial"])
                self.assertNotIn("omitted", page)
                for line in page["lines"]:
                    if line["title"] == "Coordination":
                        seen.add(line["sources"][0]["revision_id"])
                        self.assertTrue(line["more_possible_duplicates"])
                        self.assertEqual(len(line["possible_duplicate_key"]), 8)
                        self.assertNotIn("possible_duplicate_key_omitted", line)
                token = page["continuation_token"]
                if seen == records.keys() or token is None:
                    break
            self.assertEqual(seen, records.keys())

            for revision, key in records.items():
                out = self.send(self.mcp, "expand", revision=revision, detail="full")
                line, = json.loads(out["result"])["lines"]
                self.assertEqual(line["revision_id"], revision)
                self.assertTrue(line["more_possible_duplicates"])
                self.assertNotIn("possible_duplicate_key_omitted", line)
                peers = line["possible_duplicate_key"]
                self.assertEqual(len(peers), 8)
                expected_sources = {revision, key} | set(peers) | {records[peer] for peer in peers}
                self.assertEqual(set(self.release_row(self.envelope(out)["release_record_ref"])[5]), expected_sources)


class WindowReason(unittest.TestCase):
    def test_W43_a_token_brings_the_windows_reason_back_whole(self):
        from upms import search

        scopes = sorted((new_id(), new_id()))
        for replay in ("model_unbound", {"reason": None, "scopes": {}},
                       {"reason": None, "scopes": {scopes[1]: {"a_unbuilt": 0}, scopes[0]: {"missing": 2, "key": 1}}},
                       {"reason": "work_budget", "scopes": {scopes[0]: {"version": 3, "processor_ineligible": 0}}}):
            with self.subTest(replay=replay):
                carried = json.loads(json.dumps(search._short_replay(replay, scopes)))
                self.assertEqual(search._whole_replay(carried, scopes[::-1]), replay)


class LineLogic(unittest.TestCase):
    def test_p44r_retrieval_cannot_push_the_actual_start_off_page_one(self):
        lines = [overview.Line("lead", "Task checkpoint", "scope",
                               {"kind": "task_checkpoint", "status": "open", "revision_id": "newest",
                                "value": "Synthetic long checkpoint. " * 40}, ()),
                 overview.Line("start", "Changes since", "scope",
                               {"kind": "overlay_start", "revision_id": "actual-start", "task_ref": "task",
                                "author": "owner"}, (overview.Source("actual-start", ("A",), ()),))]
        hits = []
        for i in range(12):
            item = {"revision_ref": str(i), "source_classes": ["A"],
                    "attribution": {"channel": "direct_entry", "witness": "owner"}, "excerpt": "short hit"}
            hits.append((item, item, []))
        sizer = refsize.StandInTokens()
        result = _pack(lines, None, 1, 2, False, 0, None, "excerpt", "L0", "get_context",
                       "selection", lambda kind, *_: kind, "release", 1500, sizer,
                       retrieval=(hits, {"status": "complete"}, None), begin="actual-start")
        body = json.loads(result.result)
        self.assertEqual([line["revision_id"] for line in body["lines"]], ["newest"])
        self.assertEqual(body.get("starting_checkpoint"), {"revision_id": "actual-start"})
        self.assertIn("Changes since checkpoint actual-start", result.text)
        self.assertIn("actual-start", result.items)
        self.assertTrue(body["retrieval"]["items"])
        self.assertGreater(body["retrieval"]["omitted"], 0)
        self.assertLessEqual(sizer.count(result.result) + sizer.count(result.text), 1500)

    def test_P22_scan_propagates_caller_cancel(self):
        from psycopg import errors
        conn = mock.Mock()
        error = errors.QueryCanceled()
        conn.execute.side_effect = [None, error]
        with self.assertRaises(errors.QueryCanceled) as caught:
            overview.Scan(conn, overview.time.monotonic() + 10).execute("SELECT 1")
        self.assertIs(caught.exception, error)

    def test_T64_V39_event_locator_versus_eligible_class_quote(self):
        at = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for classes in (["R"], ["M", "R"], ["M", "X"]):
            fields = overview.event_fields("agent_note", at, "exact", "session", classes, "source text")
            self.assertEqual(fields, {"kind": "agent_note", "time": at.isoformat(), "time_precision": "exact",
                                      "author": "session"})
        for classes in (["A"], ["M"], ["A", "M"]):
            self.assertEqual(overview.event_fields("agent_note", at, "exact", "session", classes, "source text")["excerpt"],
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
        page = _pack(lines, 0, None, 200, True, 0, None, "excerpt", "L0", "get_overview",
                             "selection", lambda kind, *_: kind, "release", 500, sizer)
        result = json.loads(page.result)
        returned = len(result["lines"])
        self.assertTrue(0 < returned < len(lines))
        self.assertEqual(result["remaining"], len(lines) - returned)
        self.assertEqual(result["continuation_token"], "continuation")
        self.assertIsNone(result["consistency_token"])
        self.assertLessEqual(sizer.count(page.result) + sizer.count(page.text), 500)

    def test_R3_04_later_overview_and_context_line_controls_recovery(self):
        sizer = refsize.StandInTokens()
        tags = tuple(f"tag {i} " + "label " * 40 for i in range(8))
        lines = [
            overview.Line("first", "Event", "scope", {"kind": "agent_note"}, ()),
            overview.Line("later", "Event", "scope",
                          {"kind": "agent_note", "excerpt": "wide excerpt " * 550},
                          (overview.Source("revision", ("A",), tags),)),
        ]
        allowance = 400
        for operation in ("get_overview", "get_context"):
            with self.subTest(operation=operation):
                calls = [{"tool": "upms_" + operation, "args": {"detail": "index"}}]

                def pack(start, detail):
                    return _pack(lines, None, None, 1, False, start, None, detail, "L0", operation,
                                         "selection", lambda kind, *_: kind, "release", allowance, sizer,
                                         budget_next_calls=calls)

                first = pack(0, "index")
                self.assertEqual(first.status, "cut")
                start = len(json.loads(first.result)["lines"])
                self.assertEqual(start, 1)
                with self.assertRaises(delivery.NothingFits) as raised:
                    pack(start, "index")
                failure = raised.exception
                self.assertIsNone(failure.minimum)       # an index repeat never prices the first page
                self.assertGreater(failure.later_minimum, allowance)
                class_limit = overview.LEVEL_LIMITS["L0"]
                self.assertLess(failure.later_minimum, class_limit)
                expected = [{"call": "escalate", "by": "owner_direct_entry",
                             "estimated_content_ref": failure.later_minimum}], None
                self.assertEqual(failure.recovery(allowance, class_limit), expected)
                self.assertEqual(failure.recovery(class_limit, allowance), ([], "page_over_limits"))

                with self.assertRaises(delivery.NothingFits) as fallback:
                    pack(start, "excerpt")
                self.assertEqual(fallback.exception.recovery(allowance, class_limit), expected)
                self.assertEqual(fallback.exception.recovery(class_limit, allowance), ([], "page_over_limits"))

    def test_D12_1_a_disputed_hit_too_long_for_a_page_names_fewer_rivals(self):
        """F-B8-01 (D4 §10.8, §12.1 item 4): eight rivals with long names take more than a page of L0. The
        hit is served with the names that fit, counts the others in both forms, and the next hit follows."""
        rivals = [{"revision_id": f"peer-{n}", "author": f"author-{n}-" + "long name " * 40, "reason": "same_key",
                   **({"state": "unknown: payload unavailable"} if n > 4 else {})} for n in range(8)]
        plain = {"revision_ref": "calm", "source_classes": ["A"], "attribution": {"channel": "cli", "witness": "w"},
                 "excerpt": "short text"}
        disputed = {**plain, "revision_ref": "disputed", "conflicts": rivals, "conflicts_omitted": 3,
                    "unknown_conflicts_omitted": 1}
        hits = [(row, dict(row), [row["revision_ref"]], ([], [])) for row in (disputed, plain)]
        limit, sizer = overview.LEVEL_LIMITS["L0"], refsize.StandInTokens()
        for detail in ("index", "excerpt"):
            with self.subTest(detail=detail):
                served, tokens = {}, []

                def opaque(kind, position, extra=None):
                    if kind == "continuation":
                        tokens.append(extra)
                    return kind

                state = {}
                while len(served) < 2:
                    try:
                        page = _pack([], None, None, 1, False, 0, state.get("f"), detail, "L0", "get_context",
                                             "selection", opaque, "release", limit, sizer, limit=limit,
                                             retrieval=(hits, {"status": "complete"}, None),
                                             hit_start=state.get("h", 0), hit_expected="h" in state)
                    except delivery.NothingFits:
                        self.fail(f"the walk stops after {len(served)} hits")
                    self.assertLessEqual(sizer.count(page.result) + sizer.count(page.text), limit)
                    items = json.loads(page.result)["retrieval"]["items"]
                    self.assertTrue(items)
                    served.update((item["revision_ref"], (item, page.text)) for item in items)
                    state = tokens[-1] if tokens else {}
                item, text = served["disputed"]
                named = item["conflicts"]
                self.assertEqual(named, rivals[:len(named)])
                self.assertLess(len(named), 8)
                self.assertEqual(len(named) + item["conflicts_omitted"], 11)
                self.assertEqual(sum("state" in peer for peer in named) + item["unknown_conflicts_omitted"], 4)
                said = re.search(r"; conflicts: 11 \((?:.*; )?(\d+) more(?:, (\d+) of them unknown)?: upms_get_overview", text)
                self.assertIsNotNone(said, "the text does not count every rival")
                shown = sum(f"peer-{n}" in text for n in range(8))
                self.assertEqual(shown + int(said[1]), 11)
                self.assertEqual(int(said[2]), 4 - max(0, shown - 5))

    def test_D12_1_a_line_at_the_edge_of_a_page_is_served_whatever_its_tokens_measure(self):
        """F-B8-01 (D4 §10.8): two sealed tokens for one place differ in size. A line that was found to
        fit must be served with the token that it was measured with, or the walk ends before it."""
        limit, sizer = overview.LEVEL_LIMITS["L0"], refsize.StandInTokens()
        sealed = []

        def opaque(kind, position, extra=None):
            if kind == "continuation":
                sealed.append(extra)
                return "token " * (20 * len(sealed))      # each one longer than the one before it
            return kind

        def pack(lines, start, expected):
            try:
                return _pack(lines, None, None, 1, False, start, expected, "excerpt", "L0", "get_overview",
                                     "selection", opaque, "release", limit, sizer, limit=limit)
            except delivery.NothingFits:
                self.fail(f"the walk stops at line {start}")

        forms = set()
        for length in range(300, 1500):
            lines = [overview.Line(f"line-{n}", "Coordination", "scope",
                                   {"kind": "commitment", "status": "open", "value": "word " * length},
                                   (overview.Source(f"record-{n}", ("A",), ()),)) for n in range(3)]
            sealed.clear()
            page = pack(lines, 0, None)
            served, mark = json.loads(page.result)["lines"], sealed[-1]["f"]
            sealed.clear()
            page = pack(lines, len(served), mark)
            served += json.loads(page.result)["lines"]
            self.assertGreaterEqual(len(served), 2, length)
            forms.add("value" in served[1])
        self.assertEqual(forms, {True, False})      # the lengths cross the edge

    def test_A03_relationship_deadline_stops_inside_pair_enumeration(self):
        point = [0.0]
        records = [coordination.ProjectedRecord(
            str(i), {"kind": "blocker", "status": "open", "author": "author"}, [], str(i), str(i),
            coordination.Key(str(i), str(i), "scope", None, "shared", {"en": "shared"}), "scope", "entry")
            for i in range(50)]
        comparisons = []

        def compare(left, right, *, check, label_score=None):
            self.assertIsNone(label_score)
            comparisons.append((left, right))
            if len(comparisons) == 3:
                point[0] = overview.SCAN_SECONDS + 0.01
            return True

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])), \
                mock.patch.object(coordination, "similar", side_effect=compare):
            scan = overview.Scan(None, overview.SCAN_SECONDS)
            with self.assertRaises(overview.ScanExpired):
                coordination._relationships(records, scan.check)
        self.assertEqual(len(comparisons), 3)

    def test_A03_deadline_stops_during_serialization(self):
        point = [0.0]
        count = [0]
        original = json.JSONEncoder

        class Encoder(original):
            def iterencode(self, value, *args, **kwargs):
                for part in super().iterencode(value, *args, **kwargs):
                    count[0] += 1
                    if count[0] == 40:
                        point[0] = overview.SCAN_SECONDS + 0.01
                    yield part

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])), \
                mock.patch.object(overview.json, "JSONEncoder", Encoder):
            scan = overview.Scan(None, overview.SCAN_SECONDS)
            with self.assertRaises(overview.ScanExpired):
                overview._render(list(range(2000)), scan.check)
        self.assertLessEqual(count[0], 65)

    def test_A03_page_fitting_stops_between_token_counts_and_returns_known_partial_count(self):
        point = [0.0]
        sizer = refsize.StandInTokens()
        count = []

        def expire(value):
            count.append(value)
            point[0] = overview.SCAN_SECONDS + 0.01
            return sizer.count(value)

        lines = [overview.Line(str(i), "Coordination", "scope", {"value": "content"},
                               (overview.Source(str(i), ("A",), ()),)) for i in range(12)]
        opaque = lambda kind, *_: kind
        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])):
            scan = overview.Scan(None, overview.SCAN_SECONDS)
            with self.assertRaises(overview.ScanExpired):
                _pack(lines, 0, None, 200, False, 0, None, "excerpt", "L0", "get_overview",
                              "selection", opaque, "release", 1500, SimpleNamespace(count=expire),
                              check=scan.check)
        self.assertEqual(len(count), 1)
        fallback = _partial_page(lines, len(lines), 200, "L0", "get_overview",
                                         "selection", opaque, "release", 1500, sizer)
        result = json.loads(fallback.result)
        self.assertTrue(result["partial"] and result["stale"])
        self.assertIsNone(result["consistency_token"])
        self.assertEqual(result["total"], len(lines))
        self.assertEqual(result["remaining"], len(lines) - result["returned"])
        self.assertEqual(result["returned"], len(result["lines"]))
        self.assertGreater(result["returned"], 0)
        self.assertLessEqual(sizer.count(fallback.result) + sizer.count(fallback.text), 1500)

    def test_D123_empty_locator_fallback_charges_mandatory_restore_coverage(self):
        sizer = refsize.StandInTokens()
        restore_lines = ["records committed during the displayed restore interval may be missing"]
        line = overview.Line("huge", "Long locator " * 600, "scope", {},
                             (overview.Source("fixture", ("A",), ()),))

        def page(lines, bound):
            return _partial_page(lines, 1, 200, "L0", "get_overview", "selection",
                                         lambda kind, *_: kind, "release", bound, sizer,
                                         restore_lines=restore_lines)

        # The large row does not fit, leaving the coverage-only reply to measure.
        empty = page([line], 1000)
        self.assertEqual(json.loads(empty.result)["lines"], [])
        bound = sizer.count(empty.result) + sizer.count(empty.text)
        result = page([line], bound)
        body = json.loads(result.result)
        self.assertEqual(body["lines"], [])
        self.assertEqual(body["restore_coverage"], restore_lines)
        self.assertIn(restore_lines[0], result.text)
        with self.assertRaises(delivery.NothingFits):
            page([line], bound - 1)

    def test_A04_long_decision_purpose_is_absent_from_compact_index(self):
        sentinel = "purpose sentinel " * 200
        decision = {"status": "reported", "labels": ["cites an interpretation"],
                    "purpose": sentinel, "display": f"decided by author for {sentinel}",
                    "authority_basis_ref": "authority basis unavailable"}
        lines = [overview.Line("decision-handle", "Coordination", "scope",
                               {"kind": "decision", "decision": decision}, (overview.Source("r", ("A",), ()),))]
        self.assertNotIn("purpose", lines[0].public("index", False)["decision"])
        result = _pack(lines, 0, None, 100, False, 0, None, "index", "L0", "get_overview",
                               "selection", lambda kind, *_: kind, "release", 500, refsize.StandInTokens())
        row = json.loads(result.result)["lines"][0]
        self.assertEqual(row["handle"], "decision-handle")
        self.assertEqual(row["decision"], {"status": "reported", "labels": ["cites an interpretation"],
                                           "authority_basis_ref": "authority basis unavailable"})
        self.assertNotIn("purpose sentinel", result.result + result.text)
        self.assertIn("cites an interpretation", result.text)

    def test_R2_fallback_keeps_qualifications_or_counts_omission(self):
        source = overview.Source("r", ("A",), ())
        conflict = {"revision_id": "other", "author": "other author", "reason": "same_key"}
        decision = {"status": "recorded", "authority_basis_ref": "authority basis unavailable",
                    "labels": ["cites a withdrawn record",
                                                     "evidential routes: none recorded in Slice 1"]}
        qualified = overview.Line("decision", "Coordination", "scope",
                                  {"kind": "decision", "decision": decision, "conflicts": [conflict]}, (source,))
        completion = overview.Line("commitment", "Coordination", "scope",
                                   {"kind": "commitment", "completion": "claimed fulfilled by author"}, (source,))
        oversized = overview.Line("omitted", "Long locator " * 600, "scope", qualified.fields, (source,))
        lines = [qualified, oversized, completion]
        page = _partial_page(lines, None, 100, "L1", "get_overview", "selection",
                                     lambda kind, *_: kind, "release", 1000, refsize.StandInTokens())
        body = json.loads(page.result)
        self.assertEqual(body["omitted"], 1)
        self.assertIsNone(body["total"])
        self.assertEqual([line["handle"] for line in body["lines"]], ["decision", "commitment"])
        self.assertEqual(body["lines"][0].get("decision"), decision)
        self.assertEqual(body["lines"][0].get("conflicts"), [conflict])
        self.assertEqual(body["lines"][1].get("completion"), "claimed fulfilled by author")
        self.assertIn("cites a withdrawn record", page.text)
        self.assertIn("claimed fulfilled by author", page.text)

    def test_R2_large_population_caps_relationships_sources_and_tokenizer_inputs(self):
        records = []
        for i in range(180):
            group = str(i // 12)
            key = coordination.Key(group, "registry-" + group, "scope", "system", group, {})
            records.append(coordination.ProjectedRecord(
                str(i), {"kind": "ownership_claim", "status": "open", "author": "author"},
                [str(i), key.revision], key.key_id, key.revision, key, "scope", "entry"))
        relationships = coordination._relationships(records, lambda: None)
        # Capped where they are collected, not only where a page shows them (F-I13AR-A03).
        self.assertEqual({len(row.conflicts) for row in relationships.values()}, {8})
        state = overview.Projection(SimpleNamespace(check=lambda: None), SimpleNamespace(tenant_id="tenant"),
                                    None, authz.Caller("author"), ["scope"], None, proactive=True)
        lines = []
        with mock.patch.object(state, "source", side_effect=lambda ref: overview.Source(ref, ("A",), ())), \
                mock.patch.object(state, "token", side_effect=lambda title, value: value[1]):
            for row in records:
                relationships[row.revision].project(row.content, row.sources)
                lines.append(state.line("Coordination", row.scope, row.content, row.sources))
        first = lines[0].public("excerpt", False)
        self.assertEqual(len(first["conflicts"]), 8)
        self.assertEqual(first["conflicts_omitted"], 3)
        self.assertEqual(len(first["sources"]), 8)
        self.assertEqual(first["sources_omitted"], 5)
        self.assertIn(first["conflicts"][-1]["revision_id"], [source.revision for source in lines[0].sources])
        lengths = []

        def count(text):
            lengths.append(len(text))
            return 1  # Force the materialization ceiling to bind before the token budget.

        page = _pack(lines, 0, None, 100, False, 0, None, "excerpt", "L1", "get_overview",
                             "continuation", lambda kind, *_: kind, "release", 3000, SimpleNamespace(count=count))
        body = json.loads(page.result)
        self.assertIsNotNone(body["continuation_token"])
        self.assertEqual(body["remaining"], len(records) - body["returned"])
        self.assertTrue(lengths)
        self.assertLessEqual(max(lengths), overview.PAGE_CHARS)
        self.assertIn(first["conflicts"][-1]["revision_id"], page.items)

    def test_R2_fingerprint_checks_inside_a_long_serialization_piece(self):
        point = [0.0]
        pieces = []

        def write(part):
            pieces.append(part)
            if len(part) > overview.FINGERPRINT_CHARS:
                point[0] = overview.SCAN_SECONDS + 0.01

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])):
            scan = overview.Scan(None, overview.SCAN_SECONDS)
            with self.assertRaises(overview.ScanExpired):
                overview._fingerprint_line(SimpleNamespace(update=write), {"long": "字" * 9000}, scan.check)
        self.assertEqual(sum(len(part) > overview.FINGERPRINT_CHARS for part in pieces), 1)
        self.assertLessEqual(max(map(len, pieces)), 4 * overview.FINGERPRINT_CHARS)

    def test_R3_counted_relationships_keep_the_ninth_peers_sources(self):
        for kind in ("ownership_claim", "commitment"):
            with self.subTest(kind=kind):
                rows = []
                key = coordination.Key("key", "key", "scope", None, "label", {"en": "label"})
                for i in range(10):
                    value = None if kind == "commitment" and i == 9 else str(i)
                    fields = {"kind": kind, "status": "open", "author": "author"}
                    rows.append(coordination.ProjectedRecord(
                        str(i), fields, [str(i), key.key_id], key.key_id, key.revision, key, "scope", value))
                target = rows[0]
                relations = coordination._relationships(rows, lambda: None)
                relations[target.revision].project(target.content, target.sources)
                state = self._projection_with_sources({"9"})
                line = state.line("Coordination", target.scope, target.content, target.sources)
                page = self._dependency_page([line])
                shown = json.loads(page.result)["lines"][0]
                self.assertEqual(shown["conflicts_omitted"], 1)
                self.assertNotIn("9", {item["revision_id"] for item in shown["conflicts"]})
                if kind == "commitment":
                    self.assertEqual(shown["unknown_conflicts_omitted"], 1)
                self.assertIn("9", page.items)
                self.assertNotIn("9", {item["revision_id"] for item in shown["sources"]})
                self.assertEqual(shown["source_classes"], ["R", "X"])
                self.assertEqual(shown["tags"], ["peer-tag"])

    def test_R4_duplicate_overflow_has_no_count_or_dependencies(self):
        rows = []
        for i in range(33):
            key_id = f"key-{i}"
            key = coordination.Key(key_id, key_id, "scope", None, key_id, {"en": f"release {i}"})
            fields = {"kind": "blocker", "status": "open", "author": "author"}
            rows.append(coordination.ProjectedRecord(
                str(i), fields, [str(i), key_id], key_id, key_id, key, "scope", str(i)))
        state = self._projection_with_sources({"32", "key-32"})
        relations = coordination._relationships(rows, state.conn.check)
        for row in rows:
            with self.subTest(revision=row.revision):
                relations[row.revision].project(row.content, row.sources)
                line = state.line("Coordination", row.scope, row.content, row.sources)
                page = self._dependency_page([line], detail="excerpt")
                data = json.loads(page.result)
                self.assertEqual(data["returned"], 1)
                shown, = data["lines"]
                self.assertTrue(shown["more_possible_duplicates"])
                self.assertNotIn("possible_duplicate_key_omitted", shown)
                peers = shown["possible_duplicate_key"]
                self.assertEqual(len(peers), 8)
                self.assertEqual(set(page.items), {row.revision, row.key_revision, *peers,
                                                   *(f"key-{peer}" for peer in peers)})
                self.assertIn("More possible duplicates may exist.", page.text)
                if row.revision != "32":
                    self.assertEqual(shown["source_classes"], ["R"])
                    self.assertEqual(shown["tags"], [])

    def test_R4_expand_keeps_every_dependency_above_the_hub_limit(self):
        records = [str(i) for i in range(70)]
        canonical_rows = [
            (rev, "key", "ownership_claim", None, "author", None, b"sealed", None, None, None, None, None,
             None, "scope", "open", None, None) for rev in records]
        state = self._projection_with_sources({records[-1]})
        state.usable, state.prefetch = lambda _: True, lambda _: None

        def execute(sql, args):
            if "FROM canonical.coordination c LEFT JOIN" in sql:
                return canonical_rows
            if "FROM canonical.key_registry_entry" in sql:
                return [("key", "key", None, b"sealed")]
            if "FROM canonical.coordination_action a JOIN" in sql:
                return []
            if "control_kind = 'suppression'" in sql:
                return SimpleNamespace(fetchone=lambda: None)
            self.fail("unexpected projection query")

        def open_fields(conn, committer, revision, purpose, sealed):
            if purpose == "registry":
                return {"identifier": "key", "labels": {"en": "release"}}
            return {"value": "whole value"}

        state.conn.execute = execute
        lines = []
        with mock.patch.object(coordination, "_open", side_effect=open_fields):
            overview.assemble(state, ["scope"], 100, "full", None, "expand", "scope", records[0], lines)
        page = _pack(lines, None, None, 100, False, 0, None, "full", "L0", "expand",
                             "selection", lambda kind, *_: kind, "release", 4000, refsize.StandInTokens())
        data = json.loads(page.result)
        self.assertEqual(data["returned"], 1)
        self.assertNotIn("omitted", data)
        line, = data["lines"]
        self.assertEqual(line["revision_id"], records[0])
        self.assertEqual(line["value"], "whole value")
        self.assertEqual(len(line["conflicts"]), 8)
        self.assertEqual(line["conflicts_omitted"], 61)
        self.assertEqual(line["source_classes"], ["R", "X"])
        self.assertEqual(line["tags"], ["peer-tag"])
        self.assertEqual(set(page.items), {*records, "key"})

    def test_R3_overbound_coordination_line_counts_its_rivals_and_says_it_has_more_sources(self):
        """The line was once left out. D4 §12.1 item 4 shows a conflict wherever either record appears."""
        relation = coordination.Relationships()
        state = self._projection_with_sources({"63"})
        for i in range(63):
            relation.conflict(str(i + 1), "author", "same_key", (str(i + 1), "key"))
        content, refs = {}, ["0", "key"]
        relation.project(content, refs)
        line = state.line("Coordination", "scope", dict(content), refs)
        prefix = self._projection_with_sources({"62"}).line("Coordination", "scope", {}, list(dict.fromkeys(refs))[:64])
        at_limit = json.loads(self._dependency_page([prefix]).result)["lines"][0]
        self.assertEqual(at_limit["tags"], ["peer-tag"])
        self.assertEqual(at_limit["source_classes"], ["R", "X"])
        self.assertEqual(len(line.sources), overview.LINE_DEPENDENCY_LIMIT + 1)
        for i in range(100):
            relation.conflict(f"extra-{i}", "author", "same_key", (f"extra-{i}", "key"))
        self.assertEqual(len(relation.dependencies), 164)
        data, complete_refs = {}, ["0", "key"]
        relation.project(data, complete_refs)
        all_peers = state.line("Coordination", "scope", data, complete_refs)
        expected = ["0", "key", *map(str, range(1, 64)), *(f"extra-{i}" for i in range(100))]
        self.assertEqual(self._dependency_page([all_peers]).items, expected)
        self.assertEqual(relation.conflicts_omitted, 155)
        keep = state.line("Coordination", "scope", {"status": "open"}, ["other"])
        page = self._dependency_page([line, keep])
        data = json.loads(page.result)
        self.assertEqual((data["total"], data["returned"], data["remaining"]), (2, 2, 0))
        self.assertFalse(data["partial"])
        self.assertEqual(page.status, "complete")
        shown, whole = data["lines"]
        self.assertEqual(shown["tags"], ["peer-tag"])
        self.assertEqual(shown["source_classes"], ["R", "X"])
        self.assertEqual(shown["sources_omitted"], 64)
        self.assertIn("63", page.items)
        fields = json.loads(shown["source_continuation_token"])
        self.assertEqual((fields["n"], fields["w"]), (0, 1))
        self.assertTrue(shown.get("more_sources"))
        self.assertNotIn("more_sources", whole)
        self.assertEqual((shown["conflicts"], shown["conflicts_omitted"]), ([], 63))
        self.assertEqual(shown["expand"], {"tool": "upms_expand", "args": {"revision": "0"}})
        self.assertEqual(page.items, [*(source.revision for source in line.sources), "other"])

    def test_R3_change_unions_all_references_and_each_is_read_to_the_end(self):
        """D4 §11.2: a line carries its source revisions. A page names eight, or one where there are over 64."""
        refs = [new_id() for _ in range(65)]
        at = datetime(2026, 1, 1, tzinfo=timezone.utc)
        state = self._projection_with_sources({refs[64]})
        state.clock = at
        counts = 65, 64, 9, 8
        with mock.patch.object(state, "changes", return_value=[
                (30 - i, at, {"scope": ({"event"}, dict.fromkeys(refs[:count]))}) for i, count in enumerate(counts)]):
            lines, _ = state.overlay(30, None)
        page = self._dependency_page(lines)
        result = json.loads(page.result)
        self.assertEqual(result["remaining"], 0)
        self.assertEqual(page.items, refs)
        self.assertEqual([line.get("more_sources", False) for line in result["lines"]], [True, False, False, False])
        self.assertEqual((result["lines"][0]["source_classes"], result["lines"][0]["tags"]), (["R", "X"], ["peer-tag"]))
        self.assertEqual((result["lines"][1]["source_classes"], result["lines"][1]["tags"]), (["R"], []))

        def step(token, lines=lines):
            args = json.loads(token)
            return _pack(lines, None, None, 30, False, args["n"], args["f"], "index", "L1",
                                 "get_overview", "selection", lambda kind, _, fields=None: json.dumps(fields),
                                 "release", 3000, refsize.StandInTokens(), source_offset=args["w"])

        other = (*lines[0].sources[:-1], replace(lines[0].sources[-1], revision=new_id()))
        for shown, count, named in zip(result["lines"], counts, (1, 8, 8, 8), strict=True):
            with self.subTest(sources=count):
                self.assertEqual(shown["title"], "Change")
                seen = list(shown["sources"])
                self.assertEqual((len(seen), shown.get("sources_omitted", 0)), (named, count - named))
                token = shown.get("source_continuation_token")
                self.assertEqual(token is None, count == named)
                if token is not None:
                    with self.assertRaises(UpmsError) as changed:
                        step(token, [replace(lines[0], sources=other), *lines[1:]])
                    self.assertEqual(changed.exception.fields["reason"], "hub_projection_changed")
                while token:
                    part = step(token)
                    body = json.loads(part.result)
                    seen.extend(body["sources"])
                    self.assertEqual(body["remaining"], count - len(seen))
                    self.assertEqual(part.items, refs[:count])
                    token = body["continuation_token"]
                self.assertEqual([s["revision_id"] for s in seen], refs[:count])

    def test_R3_full_value_that_does_not_fit_has_no_truncated_page(self):
        line = overview.Line("handle", "Coordination", "scope", {"value": "word " * 16000},
                             (overview.Source("revision", ("R",), ()),))
        calls = [{"tool": "upms_expand", "args": {"revision": "revision", "detail": "index"}}]
        with self.assertRaises(delivery.NothingFits) as raised:
            _pack([line], None, None, 1, False, 0, None, "full", "L0", "expand",
                          "selection", lambda kind, *_: kind, "release", 4000, refsize.StandInTokens(),
                          budget_next_calls=calls)
        self.assertEqual(raised.exception.next_calls, calls)

    def _projection_with_sources(self, restricted):
        state = overview.Projection(SimpleNamespace(check=lambda: None), SimpleNamespace(tenant_id="tenant"),
                                    None, authz.Caller("author"), ["scope"], None, proactive=True)
        state.token = lambda title, value: str(value[1])
        state.source = lambda ref: (overview.Source(ref, ("X",), ("peer-tag",)) if ref in restricted
                                    else overview.Source(ref, ("R",), ()))
        return state

    def _dependency_page(self, lines, *, detail="index"):
        return _pack(lines, None, None, 30, False, 0, None, detail, "L1", "get_overview",
                             "selection", lambda kind, _, fields=None: json.dumps(fields),
                             "release", 3000, refsize.StandInTokens())
