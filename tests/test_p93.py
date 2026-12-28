"""D4 0.86 §§10.5, 10.7–10.10 and 12.6 on the ordinary read paths."""
import json
from contextlib import nullcontext
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from upms import authz, bootstrap, deletion, discover, overview, reads, tokens
from upms.ids import new_id

from . import test_increment11c_db
from .test_session_capture import NONE, fields


class Counts(TestCase):
    def test_p93_scope_completion(self):
        empty, complete, partial, unreached = "a", "b", "c", "d"
        scopes = [empty, complete, partial, unreached]
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = (10,)
        halted = False
        december = datetime(2026, 12, 1, tzinfo=timezone.utc)
        january = datetime(2027, 1, 1, tzinfo=timezone.utc)

        def span(rev, month, origin=None):
            return SimpleNamespace(ref=(rev, 0), revision=rev, original_revision=origin,
                                   committed_at=month, language="und", script="Zyyy")

        spans = {empty: [], complete: [span("b", december)],
                 partial: [span("c", december), span("ren", january, "c")]}
        visited = []

        def snapshot(conn, tenant, scope, **options):
            visited.append(scope)
            return SimpleNamespace(stopped=None, spans=spans.get(scope, []), segments=[])

        def coordination(conn, tenant, caller, scopes, filters, stop, bound, *, narrowed, visit):
            if scopes == [partial]:
                nonlocal halted
                visit(partial, "2026-12", True)
                halted = True
                return "work_budget"
            return None

        committer = SimpleNamespace(tenant_id="test")
        with patch.object(discover, "readable_scopes", return_value=scopes), \
                patch.object(discover.index, "Snapshot", side_effect=snapshot), \
                patch.object(discover.index, "published", return_value=[]), \
                patch.object(discover.index, "coverage", side_effect=lambda spans, *_: ([], spans)), \
                patch.object(discover.search, "_record_rows", return_value={}), \
                patch.object(discover.embedding, "policy", return_value=None), \
                patch.object(discover.search, "_metadata_window", side_effect=lambda *_: nullcontext()), \
                patch.object(discover.search, "opening_population", return_value=([], True)), \
                patch.object(discover, "_coordination", side_effect=coordination):
            _, _, rows, unknown, skipped = discover.count(
                conn, committer, authz.Caller("reader"), {}, stop=lambda: "work_budget" if halted else None)
        counts = {(row["scope"], row["month"], row["kind"]): (row["count"]["value"], row["count"]["status"])
                  for row in rows}
        self.assertEqual(counts.get((complete, "2026-12", "event")), (1, "exact"))
        self.assertEqual(counts.get((empty, None, None)), (0, "exact"))
        self.assertEqual(counts.get((partial, "2026-12", "event")), (1, "exact"))
        self.assertEqual(counts.get((partial, "2027-01", "rendering")), (1, "exact"))
        self.assertEqual(counts.get((partial, "2026-12", "coordination")), (1, "lower_bound"))
        self.assertEqual(counts.get((partial, None, None)), (3, "lower_bound"))
        self.assertEqual(counts.get((unreached, None, None)), (None, "unknown"))
        self.assertEqual((unknown["value"], unknown["status"]), (3, "lower_bound"))
        self.assertEqual(visited, scopes[:3])
        self.assertTrue(skipped)
        result, _ = discover._page(rows, 0, len(rows), unknown, {}, "plan", "release", "snapshot",
                                   skipped, scopes, None, {})
        result = json.loads(result)
        self.assertEqual(result["total"], {"value": 4, "unit": "cell", "status": "lower_bound"})
        self.assertEqual(result["returned"], {"value": 4, "unit": "cell", "status": "exact"})

    def test_p93_stop_before_a_scope(self):
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = (10,)
        with patch.object(discover, "readable_scopes", return_value=["scope"]), \
                patch.object(discover.index, "Snapshot") as census:
            _, _, rows, unknown, _ = discover.count(
                conn, SimpleNamespace(tenant_id="test"), authz.Caller("reader"), {}, budget=0)
        census.assert_not_called()
        self.assertEqual(rows, [{"scope": "scope", "month": None, "kind": None,
                                 "count": {"value": None, "unit": "record", "status": "unknown"}}])
        self.assertEqual(unknown, {"value": None, "unit": "span", "status": "unknown"})

    def test_p93_direct_preview_over_5000_items(self):
        scope = new_id()
        rows = [["target", new_id(), scope, "event"] for _ in range(5001)]
        document = {"selection": {"scope": scope}, "bulk": True, "scope": scope, "visible": rows, "digest": "fixture"}
        service = Mock()
        service.committer.tenant_id = new_id()
        service.read.side_effect = lambda **options: options["build"](reads.NO_LIMIT, new_id())
        conn = Mock()
        conn.execute.return_value = [(ref, [0]) for _, ref, _, _ in rows]
        with patch.object(reads, "read_snapshot", return_value=nullcontext(conn)), \
                patch.object(deletion, "snapshot", return_value=document):
            content = deletion._opened_page(service, bytes(32), authz.Caller(new_id()), scope, new_id(), new_id(),
                                            {}, "delete_preview", new_id(), document,
                                            changed=False, confirm_refusal=False)
        page = json.loads(content.result)
        self.assertEqual(len(page["items"]), 5001)
        self.assertEqual([item["revision_id"] for item in page["items"]], [ref for _, ref, _, _ in rows])
        self.assertEqual({tuple(item.get("spans", ())) for item in page["items"]}, {(0,)})
        self.assertIn("confirmation_token", page)


class Reads(test_increment11c_db.RecoveryFixture):
    def snapshot(self, value):
        return tokens.verify(self.inst.server_key, value, kind="snapshot", tenant=self.tenant,
                             principal=self.ids["owner"]).position

    def test_p93_history_and_evidence_keep_the_snapshot(self):
        original = self.own("甲 X 乙 Y 丙 Z 丁 W 戊 V 己 U 庚 T 辛 S")
        current = original
        for number in range(6):
            current = self.applied("correct", current, replacement=f"Revision text is {number}.")["revision_id"]
        evidence_source = self.own("Source for several independently stored renderings.")
        for _ in range(6):
            self.applied_rendering(evidence_source)
        for op, field, ref, rows in (
                ("get_history", "logical_id", self.logical(original), "revisions"),
                ("get_evidence", "item", evidence_source, "evidence")):
            with self.subTest(operation=op):
                args = {field: ref, "max_content": 1230}
                first = self.inspect(op, **args)
                token = first.get("continuation_token")
                self.assertIsNotNone(token, first)
                self.own("An unrelated later note", conn=self.session())
                second = self.inspect(op, **args, continuation_token=token)
                self.assertEqual(self.snapshot(second["snapshot"]), self.snapshot(first["snapshot"]))
                self.assertNotIn(first[rows][-1], second[rows])
        # A newly committed correction or rendering cannot enter an old window.
        for op, field, ref, change in (
                ("get_history", "logical_id", self.logical(original),
                 lambda: self.applied("correct", current, replacement="A revision after the first page.")),
                ("get_evidence", "item", evidence_source, lambda: self.applied_rendering(evidence_source))):
            with self.subTest(related_write=op):
                args = {field: ref, "max_content": 1230}
                first = self.inspect(op, **args)
                change()
                second = self.inspect(op, **args, continuation_token=first["continuation_token"])
                self.assertEqual(self.snapshot(second["snapshot"]), self.snapshot(first["snapshot"]))

    def test_p93_deletion_text(self):
        first, second = self.own("First deletion source"), self.own("Second deletion source")
        for targets, bulk, delay in (([first], False, 0), ({"logical_id": self.logical(second)}, True, 3600)):
            with self.subTest(bulk=bulk):
                args = {"targets": targets, "request_id": new_id()}
                out = self.send(self.mcp, "delete_preview", **args)
                self.assertIsNone(self.envelope(out)["error"])
                result = json.loads(out["result"])
                self.assertEqual((result["bulk"], result["delay_seconds"]), (bulk, delay))
                self.assertIn(f"Bulk deletion {'yes' if bulk else 'no'}", out["content"].splitlines())
                self.assertIn(f"Delay {delay} seconds", out["content"].splitlines())
        identity = self.drop([first], self.mcp)["deletion_id"]
        self.finish_purge(identity)
        out = self.send(self.mcp, "deletion_status", deletion_id=identity)
        self.assertEqual(self.page(out)["state"], "managed_complete")
        self.assertIn("Backup material outside UPMS's accounting may still contain some or all of the deleted "
                      "content or its wrapped data key.", out["content"].splitlines())

    def test_p93_direct_preview_fits_the_frame(self):
        first, second = self.own("Preview target one"), self.own("Preview target two")
        self.own("Preserve a visible record outside the selection")
        # The second row fits on its own. A complete page with two rows and a
        # confirmation must fit the same frame or give a continuation instead.
        owner = self.connection("cli")
        args = {"targets": [first, second], "request_id": new_id()}
        whole = self.send(owner, "delete_preview", **args)
        full_size = len(json.dumps([whole["result"], whole["content"]], ensure_ascii=False).encode())
        with patch.object(reads, "MAX_FRAME", (64 << 10) + full_size - 1):
            out = self.send(owner, "delete_preview", **args)
            page = json.loads(out["result"] or "{}")
            self.assertTrue(page.get("continuation_token"), self.envelope(out))
            self.assertNotIn("confirmation_token", page)
            self.assertEqual(len(page["items"]), 1)
            self.assertTrue(reads.frame_fits((out["result"], out["content"])))
            self.direct("An unrelated write during the preview")
            last = self.inspect("delete_preview", owner, **args, continuation_token=page["continuation_token"])
            self.assertEqual([item["revision_id"] for part in (page, last) for item in part["items"]],
                             sorted((first, second)))
            self.assertIn("confirmation_token", last)

    def test_p93_configuration_revisions_in_retrieval_plans(self):
        scope = self.ids["scope"]
        event = self.own("A configuration witness")
        disc = self.inspect("discover")
        first = disc["plan_ref"]
        instance, = self.sql("SELECT max(revision_no) FROM canonical.instance_config")[0]
        revision, processors = self.sql(
            "SELECT s.config_revision, c.eligible_processors FROM canonical.scope s JOIN canonical.scope_config c"
            " ON (c.scope_id, c.revision_no) = (s.scope_id, s.config_revision) WHERE s.scope_id=%s", (scope,))[0]
        processing, = self.sql("SELECT configuration_revision FROM canonical.processing WHERE output_ref=%s",
                               (event,))
        self.assertEqual(processing[0], {"instance": instance, "scopes": {scope: revision}})
        # Use the ordinary direct-entry operation to create a new effective revision.
        owner = self.connection("cli")
        changed = self.ok(owner, "set_scope_config", scope_id=scope, expected_revision=revision,
                          eligible_processors=processors, quota_bytes=1 << 30,
                          default_session_grant=bootstrap.DEFAULT_SESSION_GRANT, request_id=new_id())
        self.assertEqual(changed["outcome"], "committed")
        reissued = self.inspect("discover", plan_ref=first)["plan_ref"]
        out = self.send(self.mcp, "search", query_text="configuration", refines_plan=reissued)
        self.assertIsNone(self.envelope(out)["error"])
        rows = self.sql(
            "SELECT fields, configuration_revision FROM canonical.plan"
            " WHERE plan_id = ANY(%s) OR fields->>'refines_plan'=%s ORDER BY commit_position",
            ([first, reissued], reissued))
        self.assertEqual(len(rows), 3)
        self.assertEqual([binding for _, binding in rows],
                         [{"instance": instance, "scopes": {scope: rev}}
                          for rev in (revision, revision + 1, revision + 1)])
        self.assertEqual(rows[1][0]["reissue_of"], first)
        self.assertEqual(rows[2][0]["refines_plan"], reissued)

    def test_p93_e0_census_has_a_statement_deadline(self):
        self.own("A record to count with bounded E0 statements")
        native = discover.index.Snapshot
        settings = []

        def census(conn, *args, **kwargs):
            settings.append(conn.execute("SHOW statement_timeout").fetchone()[0])
            return native(conn, *args, **kwargs)

        with reads.read_snapshot(self.core_dsn) as conn, patch.object(discover.index, "Snapshot", side_effect=census):
            self.assertEqual(conn.execute("SHOW statement_timeout").fetchone()[0], "0")
            discover.count(conn, self.inst.committer, authz.Caller(self.ids["owner"], self.mcp.session_id), {}, budget=2)
            self.assertEqual(conn.execute("SHOW statement_timeout").fetchone()[0], "0")
        self.assertTrue(settings)
        self.assertNotIn("0", settings)

    def test_p93_hub_pages_keep_the_snapshot(self):
        with patch.object(overview, "time", SimpleNamespace(monotonic=lambda: 0)):
            for number in range(12):
                self.own(f"Hub fixture note number {number}.")
            for op, args in (("get_overview", {"level": "L0"}), ("get_context", {})):
                with self.subTest(operation=op):
                    args["detail"] = "index"
                    first = self.inspect(op, **args)
                    token = first["continuation_token"]
                    self.assertIsNotNone(token, first)
                    for advance in (False, True):
                        if advance:
                            self.own("A newer eligible hub change")
                            # §11.3: a view is current at read or marked stale, so its later page is refused.
                            out = self.send(self.mcp, op, **args, continuation_token=token)
                            self.assertEqual(self.envelope(out)["error"], {
                                "error": "position_unsatisfied", "reason": "hub_projection_changed"})
                            continue
                        second = self.inspect(op, **args, continuation_token=token)
                        self.assertEqual(self.snapshot(second["consistency_token"]),
                                         self.snapshot(first["consistency_token"]))
                        self.assertNotIn(first["lines"][-1], second["lines"])

    def test_p100_a_stale_first_page_keeps_both_cuts(self):
        query = "quagga" + new_id()
        checkpoint = self.checkpoint({**fields(), "task_ref": query, "objective": query}, declarations=NONE)
        self.assertIsNone(checkpoint["error"], checkpoint)

        def match(label):
            return self.create(key=f"{query} {label}", value=f"fixture {label}")["revision_id"]

        expected = {match(str(number)) for number in range(6)}
        for number in range(8):
            self.own(f"hub-only observation {number}")
        self.inst.projection.drain_ready(1024)
        unseen = match("outside the hub cut")
        args = {"detail": "index", "task_ref": query}

        def page(**extra):
            out = self.send(self.mcp, "get_context", **args, **extra)
            self.assertIsNone(self.envelope(out)["error"], self.envelope(out))
            return self.page(out), out["content"]

        with patch.object(overview, "time", SimpleNamespace(monotonic=lambda: 0)):
            with patch.object(overview, "SCAN_COMMITS", 0):
                first, text = page()
            first_cut = tokens.verify(self.inst.server_key, first["watermark"], kind="watermark",
                                      tenant=self.tenant, principal=self.ids["owner"]).position
            later = match("outside both cuts")
            self.inst.projection.drain_ready(1024)
            handles, hits = [], []
            current = first
            for _ in range(32):
                self.assertEqual((current["stale"], current["partial"], current["consistency_token"]),
                                 (True, True, None))
                self.assertIn("Overview stale and partial.", text)
                cut = tokens.verify(self.inst.server_key, current["watermark"], kind="watermark",
                                    tenant=self.tenant, principal=self.ids["owner"]).position
                self.assertEqual(cut, first_cut)
                self.assertNotIn(later, json.dumps(current) + text)
                self.assertNotIn(unseen, json.dumps(current["lines"]))
                handles.extend(line["handle"] for line in current["lines"])
                hits.extend(hit["revision_ref"] for hit in current["retrieval"]["items"])
                if (token := current["continuation_token"]) is None:
                    break
                current, text = page(continuation_token=token)
            self.assertIsNotNone(first["continuation_token"])
            self.assertIsNone(token)
            self.assertEqual((len(set(handles)), len(set(hits))), (len(handles), len(hits)))
            self.assertTrue(expected | {unseen} <= set(hits), hits)
