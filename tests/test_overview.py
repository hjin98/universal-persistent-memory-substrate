"""Increment 13a branches of COORD-1, T36, T46, T56, OVL-1, T63 and F-I12C-R1."""
from __future__ import annotations

import json
import time
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from upms import authz, coordination, delivery, overview, reads, refsize, release, tokens
from upms.ids import is_id, new_id

from .test_coordination import CoordinationCase
from .test_session_capture import NONE, fields


# Keep the scan on its non-expired branch in the projection and allowance cases.
# The expiry cases advance their own clock and check the bounded fallback.
SCAN_CLOCK = SimpleNamespace(monotonic=lambda: 0.0)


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

        # Inspection can read the superseded record. Exercise the independent
        # source guard used by the projection without proactive authorization.
        reader = authz.Caller(self.ids["owner"], self.mcp.session_id, "inspection")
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
        out = self.send(self.mcp, "get_context", task_ref=task)
        document = json.loads(out["result"])
        self.assertEqual(document["lines"][0]["revision_id"], old)
        lines = _all_lines(self, document, "get_context", task_ref=task)
        self.assertIn(after, [s["revision_id"] for line in lines for s in line["sources"]])
        cut = tokens.verify(self.inst.server_key, document["checkpoint_watermark"], kind="watermark",
                            tenant=self.tenant, principal=self.ids["owner"])
        self.assertEqual(self.sql("SELECT commit_position FROM canonical.event WHERE revision_id = %s", (old,)),
                         [(cut.position,)])
        hub = json.loads(self.send(self.mcp, "get_overview", level="L1")["result"])
        self.assertIn(old, {line.get("revision_id") for line in hub["lines"]})
        self.assertNotIn(hidden, json.dumps(document) + json.dumps(hub))

    def test_F09_as_of_is_the_utc_time_of_the_watermark_position(self):
        self.direct("record a known position")
        out = self.send(self.mcp, "get_overview")
        body = json.loads(out["result"])
        cut = tokens.verify(self.inst.server_key, body["watermark"], kind="watermark",
                            tenant=self.tenant, principal=self.ids["owner"])
        release_id = self.envelope(out)["release_record_ref"]
        position, stamp = self.sql(
            "SELECT commit_position, committed_at FROM canonical.release_right WHERE release_id = %s",
            (release_id,))[0]
        self.assertEqual(cut.position, position)
        self.assertEqual(body["as_of"], stamp.astimezone(timezone.utc).isoformat())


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
                raise errors.QueryCanceled()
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
        self.assertEqual(result["enumerated"], 1)
        self.assertEqual(result["returned"], 1)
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
            "status": "reported",
            "labels": ["evidential routes: none recorded in Slice 1", "cites a withdrawn record"]})
        self.assertIn({"revision_id": second["revision_id"], "author": "session:" + self.mcp.session_id,
                       "reason": "same_key"}, lines[first["revision_id"]].get("conflicts", []))

    def test_R2_release_reassembly_does_not_restart_deadline(self):
        point = [0.0]
        self.create()

        def expire_and_retry(*args):
            if point[0] == 0:
                point[0] = overview.SCAN_SECONDS + 0.01
                raise release.Reassemble()

        with mock.patch.object(overview, "time", SimpleNamespace(monotonic=lambda: point[0])), \
                mock.patch.object(overview, "_accounting_check", side_effect=expire_and_retry), \
                mock.patch.object(overview, "assemble", wraps=overview.assemble) as assembled:
            out = self.send(self.mcp, "get_overview", level="L1")
        self.assertEqual(assembled.call_count, 1)
        data = json.loads(out["result"])
        self.assertTrue(data["stale"] and data["partial"])
        self.assertEqual(data["enumerated"], 0)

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
                self.assertIsNone(out["content"])
                self.assertIsNone(out["result"])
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
        by_source = {line["sources"][0]["revision_id"]: line for line in lines if line["title"] != "Change"}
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


class LineLogic(unittest.TestCase):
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
        page = overview.pack(lines, 0, None, 200, True, 0, None, "excerpt", "L0", "get_overview",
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
                    return overview.pack(lines, None, None, 1, False, start, None, detail, "L0", operation,
                                         "selection", lambda kind, *_: kind, "release", allowance, sizer,
                                         budget_next_calls=calls)

                first = pack(0, "index")
                self.assertEqual(first.status, "cut")
                start = len(json.loads(first.result)["lines"])
                self.assertEqual(start, 1)
                with self.assertRaises(delivery.NothingFits) as raised:
                    pack(start, "index")
                failure = raised.exception
                self.assertLessEqual(failure.minimum, allowance)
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
                overview.pack(lines, 0, None, 200, False, 0, None, "excerpt", "L0", "get_overview",
                              "selection", opaque, "release", 1500, SimpleNamespace(count=expire),
                              check=scan.check)
        self.assertEqual(len(count), 1)
        fallback = overview.partial_page(lines, len(lines), 200, None, "L0", "get_overview",
                                         "selection", opaque, "release", 1500, sizer)
        result = json.loads(fallback.result)
        self.assertTrue(result["partial"] and result["stale"])
        self.assertIsNone(result["consistency_token"])
        self.assertEqual(result["total"], len(lines))
        self.assertEqual(result["remaining"], len(lines) - result["returned"])
        self.assertGreater(result["returned"], 0)
        self.assertLessEqual(result["returned"], 8)

    def test_D123_empty_locator_fallback_charges_mandatory_restore_coverage(self):
        sizer = refsize.StandInTokens()
        restore_lines = ["records committed during the displayed restore interval may be missing"]
        line = overview.Line("huge", "Long locator " * 600, "scope", {},
                             (overview.Source("fixture", ("A",), ()),))

        def page(lines, bound):
            return overview.partial_page(lines, 1, 200, None, "L0", "get_overview", "selection",
                                         lambda kind, *_: kind, "release", bound, sizer,
                                         restore_lines=restore_lines)

        empty = page([None], 1000)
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
                    "purpose": sentinel, "display": f"decided by author for {sentinel}"}
        lines = [overview.Line("decision-handle", "Coordination", "scope",
                               {"kind": "decision", "decision": decision}, (overview.Source("r", ("A",), ()),))]
        self.assertNotIn("purpose", lines[0].public("index", False)["decision"])
        result = overview.pack(lines, 0, None, 100, False, 0, None, "index", "L0", "get_overview",
                               "selection", lambda kind, *_: kind, "release", 500, refsize.StandInTokens())
        row = json.loads(result.result)["lines"][0]
        self.assertEqual(row["handle"], "decision-handle")
        self.assertEqual(row["decision"], {"status": "reported", "labels": ["cites an interpretation"]})
        self.assertNotIn("purpose sentinel", result.result + result.text)
        self.assertIn("cites an interpretation", result.text)

    def test_R2_fallback_keeps_qualifications_or_counts_omission(self):
        source = overview.Source("r", ("A",), ())
        conflict = {"revision_id": "other", "author": "other author", "reason": "same_key"}
        decision = {"status": "recorded", "labels": ["cites a withdrawn record",
                                                     "evidential routes: none recorded in Slice 1"]}
        qualified = overview.Line("decision", "Coordination", "scope",
                                  {"kind": "decision", "decision": decision, "conflicts": [conflict]}, (source,))
        completion = overview.Line("commitment", "Coordination", "scope",
                                   {"kind": "commitment", "completion": "claimed fulfilled by author"}, (source,))
        oversized = overview.Line("omitted", "Coordination", "scope", qualified.fields,
                                  (source,) * (overview.LINE_SOURCE_LIMIT + 1))
        lines = [qualified, completion, oversized]
        page = overview.partial_page(lines, None, 100, None, "L1", "get_overview", "selection",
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

        page = overview.pack(lines, 0, None, 100, False, 0, None, "excerpt", "L1", "get_overview",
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
        state.usable = lambda _: True

        def execute(sql, args):
            if "FROM canonical.coordination c LEFT JOIN" in sql:
                return canonical_rows
            if "FROM canonical.key_registry_entry" in sql:
                return SimpleNamespace(fetchone=lambda: ("key", None, b"sealed"))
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
            overview.assemble(state, ["scope"], 100, 0, "full", None, "expand", "scope", records[0], lines)
        page = overview.pack(lines, None, None, 100, False, 0, None, "full", "L0", "expand",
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

    def test_R3_overbound_coordination_line_is_omitted_as_a_unit(self):
        relation = coordination.Relationships()
        state = self._projection_with_sources({"63"})
        for i in range(63):
            relation.conflict(str(i + 1), "author", "same_key", (str(i + 1), "key"))
        content, refs = {}, ["0", "key"]
        relation.project(content, refs)
        self.assertIsNone(state.line("Coordination", "scope", content, refs))
        for i in range(100):
            relation.conflict(f"extra-{i}", "author", "same_key", (f"extra-{i}", "key"))
        self.assertEqual(len(relation.dependencies), overview.LINE_DEPENDENCY_LIMIT + 1)
        self.assertEqual(relation.conflicts_omitted, 155)
        keep = state.line("Coordination", "scope", {"status": "open"}, ["other"])
        page = self._dependency_page([None, keep])
        data = json.loads(page.result)
        self.assertEqual((data["total"], data["returned"], data["omitted"], data["remaining"]), (2, 1, 1, 0))
        self.assertTrue(data["partial"])
        self.assertEqual(page.status, "cut")
        self.assertEqual(page.items, ["other"])

    def test_R3_change_unions_all_references_or_is_omitted_as_a_unit(self):
        refs = [new_id() for _ in range(65)]
        at = datetime(2026, 1, 1, tzinfo=timezone.utc)
        state = self._projection_with_sources({refs[63]})
        state.clock = at
        state.conn.execute = mock.Mock(side_effect=[
            [(30, at, "event", refs), (29, at, "event", refs[:64])],
            [(ref, "scope") for ref in refs],
            [(ref, "scope") for ref in refs[:64]],
        ])
        with mock.patch.object(state, "usable", return_value=True):
            lines, _ = state.overlay(0, 30, None)
        page = self._dependency_page(lines)
        result = json.loads(page.result)
        self.assertEqual(result.get("omitted"), 1)
        shown, = result["lines"]
        self.assertEqual(shown["title"], "Change")
        self.assertEqual(shown["sources_omitted"], 56)
        self.assertEqual(shown["source_classes"], ["R", "X"])
        self.assertEqual(shown["tags"], ["peer-tag"])
        self.assertEqual(page.items, refs[:64])
        self.assertNotIn(refs[64], page.items)

    def test_R3_full_value_that_does_not_fit_has_no_truncated_page(self):
        line = overview.Line("handle", "Coordination", "scope", {"value": "word " * 16000},
                             (overview.Source("revision", ("R",), ()),))
        calls = [{"tool": "upms_expand", "args": {"revision": "revision", "detail": "index"}}]
        with self.assertRaises(delivery.NothingFits) as raised:
            overview.pack([line], None, None, 1, False, 0, None, "full", "L0", "expand",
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
        return overview.pack(lines, None, None, 30, False, 0, None, detail, "L1", "get_overview",
                             "selection", lambda kind, *_: kind, "release", 3000, refsize.StandInTokens())
