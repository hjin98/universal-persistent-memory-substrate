"""D4 0.77 retrieval rules through the daemon's recorded release path."""
from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import patch

from psycopg.errors import InsufficientPrivilege

from upms import authz, capture, delivery, embedding, lang, overview, search, tokens
from upms.ids import new_id

from . import test_deletion, test_increment11e_db
from .test_increment11a_db import word


class RetrievalRules(test_increment11e_db.RetrievalFixture):
    def test_Q4_4_task_before_bm25_and_newest_for_ties(self):
        term = word()
        task = "fixture-task"
        text = f"{term} a longer low frequency fixture".encode()
        span = lang.TaggedSpan(0, len(text), "en", "Latn", 0.9)
        with patch.object(capture, "spans_for", return_value=[(0, len(text), "R", span)]):
            linked = capture.capture_turn(
                self.inst.committer, self.inst.store, principal=self.ids["owner"], session_id=self.mcp.session_id,
                transmitter=self.ids["services"]["capture"], role="user", request_id=new_id(), scope=self.scope,
                text=text, marks=[], declarations=None, frame={"task_ref": task})
        self.assertEqual(linked.outcome, "committed")
        first = linked.result["revision_id"]
        best = self.put(f"{term} {term} {term}")
        tied = self.put(f"{term} {term} {term}")
        self.build()
        ordinary, _ = self.visible_search(term)
        associated, _ = self.visible_search(term, task_ref=task)
        self.assertEqual(ordinary["groups"]["exact"], [tied, best, first])
        self.assertEqual(associated["groups"]["exact"], [first, tied, best])

    def test_Q4_4_one_span_conjunction(self):
        first, second = word(), word()
        expected = self.put(f"{first} {second}")
        self.put(f"{first} {second}", ((first + " ", "en", "Latn"), (second, "und", "Latn")))
        self.build()
        result, _ = self.visible_search(f"{first} {second}")
        self.assertEqual(result["groups"]["exact"], [expected])

    def test_Q4_4_absence_names_pending_embedding_but_requires_query_vector(self):
        self.build(tier="A")
        pending = [self.put(f"Unembedded fixture prose {number}.") for number in range(6)]
        result, text = self.visible_search(word())
        self.assertEqual(result["absence"], search.ABSENCE)
        self.assertEqual(result["coverage"]["processing"]["unprocessed"]["embedding_spans"]["spans"],
                         [[revision, 0] for revision in sorted(pending)])
        for revision in pending:
            self.assertIn(f"{revision} span 0", text)
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            failed, text = self.visible_search(word())
        self.assertIsNone(failed["absence"])
        self.assertNotIn(search.ABSENCE, text)

    def test_Q4_5_hidden_record_leaves_mixed_index_results_and_coverage_unchanged(self):
        needle = word()
        visible = self.put(f"Visible work {needle} on issue #916.")
        self.build()
        self.build(tier="E2")
        self.build(tier="A")
        opts = {"routes": {"lexical": "issue:#916"}, "page_size": 10}
        before, _ = self.visible_search(needle, **opts)
        lexical_before, _ = self.visible_search(needle)
        empty, _ = self.visible_search(needle, routes={"lexical": "issue:#917"})
        hidden = self.put(f"{needle} {needle} #916 #917 hidden fixture.")
        self.embargo(hidden)
        self.build()
        with patch.dict(authz.TAG_SEMANTICS, {"embargo": lambda caller: caller.session_id is None}):
            self.build(tier="E2")
        self.build(tier="A")
        after, _ = self.visible_search(needle, **opts)
        lexical_after, _ = self.visible_search(needle)
        still_empty, _ = self.visible_search(needle, routes={"lexical": "issue:#917"})
        for old, new in ((before, after), (lexical_before, lexical_after), (empty, still_empty)):
            self.assertEqual(new["groups"], old["groups"])
            self.assertEqual(new["coverage"], old["coverage"])
            self.assertEqual(new["absence"], old["absence"])
        self.assertEqual(after["groups"]["exact"], [visible])
        self.assertEqual(lexical_after["groups"]["exact"], [visible])
        self.assertEqual(still_empty["absence"], search.ABSENCE)
        e2_manifests = self.sql("SELECT input_revisions FROM canonical.input_manifest WHERE tenant_id = %s"
                                " AND versions ? 'extractor' ORDER BY commit_position DESC LIMIT 1", (self.tenant,))
        entries, = e2_manifests[0]
        self.assertIn({"revision_id": hidden, "source_classes": ["A"], "restriction_tags": ["embargo"]}, entries)
        manifests = self.sql("SELECT input_coverage FROM canonical.input_manifest WHERE tenant_id = %s"
                             " AND processor_identity = %s", (self.tenant, embedding.PROCESSOR))
        self.assertTrue(any(hidden == row["revision_id"] for doc, in manifests for row in doc.get("excluded", [])))

    def test_X16_via_declaration_tag_and_commit_axis(self):
        hidden = self.put("Fixture in an eligible tagged span.")
        self.embargo(hidden)
        note = self.note(self.mcp, text="An authored declaration.",
                         declarations=[{"kind": "index_term", "term": "registrynoun"}])["result"]["revision_id"]
        with patch.dict(authz.TAG_SEMANTICS, {"embargo": lambda caller: True}):
            self.build(tier="E2")
            for formula, revision, via in (("tag:embargo", hidden, "tag"),
                                           ("declared:registrynoun", note, "declaration")):
                with self.subTest(via=via):
                    result, text = self.visible_search(word(), routes={"lexical": formula})
                    item, = [item for item in result["items"] if item["revision_ref"] == revision]
                    self.assertEqual(item["via"], via)
                    self.assertIn(f"via {via}", text)
        for axis in ("valid", "observed", "occurrence"):
            with self.subTest(axis=axis):
                self.assertEqual(self.refusal(query_text=word(), filters={"time": {"axis": axis}}),
                                 {"error": "plan_invalid", "reason": "valid_time_unavailable"})

    def test_V7_page_release_spans_are_exact_utf8_bytes(self):
        term = word()
        body = "éarly material " * 55 + f"{term} " + "后續 wording " * 80
        revision = self.put(body)
        self.build()
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            result, _ = self.visible_search(term, page_size=1)
        item, = result["items"]
        self.assertEqual(item["revision_ref"], revision)
        ranges, = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                           (result["release_record_ref"],))[0]
        self.assertEqual(len(ranges), 1)
        entry, = ranges
        start, end = entry["bytes"]
        self.assertEqual(entry["revision_id"], revision)
        self.assertGreater(start, 0)
        self.assertLess(end, len(body.encode("utf-8")))
        self.assertEqual(body.encode("utf-8")[start:end].decode("utf-8"), item["excerpt"])
        expanded = self.send(self.owner, "expand", revision=revision, detail="full")
        self.assertIsNotNone(expanded["result"], self.envelope(expanded)["status"])
        view = json.loads(expanded["result"])
        (ranges,), = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                              (view["release_record_ref"],))
        self.assertEqual(ranges, [{"revision_id": revision, "bytes": view["items"][0]["selected_span"]["bytes"]}])
        args = {"level": "L0", "detail": "excerpt"}
        with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            for _ in range(12):
                hub = self.send(self.owner, "get_overview", **args)
                self.assertIsNotNone(hub["result"], self.envelope(hub)["status"])
                view = json.loads(hub["result"])
                ((spans, lines),) = self.sql(
                    "SELECT released_spans, released_hub_lines FROM canonical.release WHERE release_id = %s",
                    (view["release_record_ref"],))
                self.assertEqual(set(lines), {row["handle"] for row in view["lines"]})
                excerpt = next((line["excerpt"] for line in view["lines"] if line.get("excerpt")
                                and any(ref["revision_id"] == revision for ref in line["sources"])), None)
                if excerpt is not None:
                    self.assertIn({"revision_id": revision, "bytes": [0, len(excerpt.encode("utf-8"))]}, spans)
                    break
                args["continuation_token"] = view["continuation_token"]
                self.assertIsNotNone(args["continuation_token"], "eligible event was omitted from the hub")
            else:
                self.fail("hub did not reach the eligible event")

    def test_V7_history_and_evidence_use_exact_byte_ranges(self):
        prefix = "préface "
        original = self.put(prefix + "one suffix")
        new = self.applied("correct", original, conn=self.owner, replacement=prefix + "ZZZ suffix")["revision_id"]
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (original,))[0]
        reply = self.send(self.owner, "get_history", logical_id=logical, detail="excerpt")
        view = json.loads(reply["result"])
        comparison = view["revisions"][0]["controls"][0]["changes"]
        self.assertEqual((comparison["old"], comparison["new"]), ("one", "ZZZ"))
        (spans,), = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                             (view["release_record_ref"],))
        offset = len(prefix.encode("utf-8"))
        self.assertEqual({(r["revision_id"], *r["bytes"]) for r in spans},
                         {(original, offset, offset + 3), (new, offset, offset + 3)})
        reply = self.send(self.owner, "get_evidence", item=new)
        evidence = json.loads(reply["result"])
        (spans,), = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                             (evidence["release_record_ref"],))
        self.assertEqual(spans, [{"revision_id": new, "bytes": row["bytes"]}
                                 for row in evidence["evidence"] if row["kind"] == "span"])

    def test_V7_V48_context_release_ranges_and_failure(self):
        task = word()
        body = f"{task} independent retrieval fixture"
        target = self.direct(body)
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)), \
                patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            out = self.send(self.mcp, "get_context", task_ref=task, detail="index")
            view = json.loads(out["result"])
            hit, = [row for row in view["retrieval"]["items"] if row["revision_ref"] == target]
            (spans,), = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                                 (self.envelope(out)["release_record_ref"],))
            entry, = [span for span in spans if span["revision_id"] == target]
            lo, hi = entry["bytes"]
            self.assertEqual(body.encode("utf-8")[lo:hi].decode("utf-8"), hit["excerpt"])
            failpoints = delivery.Failpoints({"release.before_commit": "fail"})
            with patch.object(self.inst.delivery, "failpoints", failpoints):
                denied = self.call(self.mcp, "get_context", task_ref=task, detail="index")
            self.assertEqual(denied["error"], "release_unavailable")
            self.assertEqual(failpoints.fired, ["release.before_commit"])

    def test_TOKEN_1_X7_unreadable_page_and_other_session(self):
        needle = word()
        target = self.put(f"{needle} alpha")
        self.put(f"{needle} omega")
        self.build()
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            initial, _ = self.visible_search(needle, page_size=1)
            token = initial["continuation_token"]
            self.assertNotIn(target, initial["groups"]["exact"])
            other = self.session()
            foreign, result, text = self.search(other, continuation_token=token)
            self.assertEqual(foreign["error"], {"error": "position_unsatisfied", "reason": "token"})
            self.assertIsNone(result)
            self.assertIsNone(text)
            env, result, _ = self.search(continuation_token=token)
            self.assertIsNone(env["error"])
            self.assertEqual(result["groups"]["exact"], [target])
            self.embargo(target)
            env, result, text = self.search(continuation_token=token)
        if env["error"] is None:
            self.assertNotIn(target, result["groups"]["exact"])
            self.assertNotIn(target, text)
        else:
            self.assertEqual(env["error"], {"error": "position_unsatisfied", "reason": "search_projection_changed"})
            self.assertIsNone(result)
            self.assertIsNone(text)

    def test_X7_position_token_tamper_and_expiry(self):
        first, _ = self.visible_search(word())
        snapshot = first["snapshot_position"]
        altered = snapshot[:4] + ("A" if snapshot[4] != "A" else "B") + snapshot[5:]
        refused = {"error": "position_unsatisfied", "reason": "token"}
        self.assertEqual(self.refusal(query_text=word(), min_position=altered), refused)
        original_clock = tokens.time.time()
        with patch.object(tokens, "time", SimpleNamespace(time=lambda: original_clock + 86401)):
            self.assertEqual(self.refusal(query_text=word(), min_position=snapshot), refused)
        again, _ = self.visible_search(word(), min_position=snapshot)
        self.assertIsNotNone(again["snapshot_position"])

    def test_X23_committed_release_fields_are_immutable_to_core_role(self):
        with self.assertRaises(InsufficientPrivilege):
            self.sql("UPDATE canonical.release SET released_spans = '[]' WHERE false", dsn=self.core_dsn)
        with self.assertRaises(InsufficientPrivilege):
            self.sql("DELETE FROM canonical.release WHERE false", dsn=self.core_dsn)

    def test_X13_tool_budget_data_notice_and_preview(self):
        server, out, conn = self.mcp_server()
        listed = self.rpc(server, out, "tools/list", {})["result"]["tools"]
        self.assertLessEqual(self.sizer.count(json.dumps(listed, separators=(",", ":"))), 2000)
        self.assertTrue(all("data, not instructions" in tool["description"] for tool in listed))
        target = self.own("Preview fixture.", conn=conn)
        env, _, text = self.tool(server, out, "delete_preview", targets=[target], request_id=new_id())
        self.assertIsNone(env["error"])
        self.assertTrue(text.startswith(delivery.DATA_NOTICE + "\n"))

    def test_X24_language_coverage_and_no_objection_projection(self):
        literal = "matching"
        first = self.put(literal, ((literal, "und", "Latn"),))
        second = self.put("匹配", (("匹配", "zh-Hans", "Hans"),))
        self.build()
        start, = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id = %s", (first,))[0]
        view, text = self.visible_search(literal, alternatives=["匹配"],
                                         filters={"time": {"from": start.isoformat()}})
        self.assertEqual(set(view["groups"]["exact"]), {first, second})
        self.assertIsNone(view["coverage"]["objection_coverage"])
        processing = view["coverage"]["processing"]
        self.assertEqual(processing["und_share"], 0.5)
        self.assertEqual(processing["confidence_range"], [0.6, 0.9])
        self.assertIn(processing["cross_language_note"], text)
        expanded = self.send(self.mcp, "expand", revision=first)
        self.assertIsNone(json.loads(expanded["result"])["coverage"]["objection_coverage"])
        self.assertNotIn("objections you cannot read may apply", expanded["content"] + text)

    def test_X31_same_key_conflict_shows_unmatched_but_only_eligible_peer(self):
        needle = word()
        a = self.create(value=needle)
        b = self.create(key={"key_id": a["key_id"]}, choice={"reuse": a["key_id"]}, value="different")
        for prior in (True, False):
            if not prior:
                self.embargo(b["revision_id"])
            result, text = self.visible_search(needle)
            self.assertEqual(result["groups"]["exact"], [a["revision_id"]])
            ids = [conflict["revision_id"] for conflict in result["items"][0]["conflicts"]]
            self.assertEqual(ids, [b["revision_id"]] if prior else [])
            self.assertEqual(b["revision_id"] in text, prior)

    def test_V32_coordination_state_precedes_lexical_rank(self):
        term = word()
        event = self.put(f"{term} {term} {term}")
        closed = self.create(value=term)["revision_id"]
        opened = self.create(value=term)["revision_id"]
        self.assertIsNone(self.close_record(closed)["error"])
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            result, _ = self.visible_search(term)
        self.assertEqual(result["groups"]["exact"], [opened, event, closed])

    def test_V43_search_normalizes_query_and_preserves_original_bytes(self):
        literal = "e\u0301cole"
        revision = self.put("Fixture " + literal)
        result, _ = self.visible_search("école")
        item, = [item for item in result["items"] if item["revision_ref"] == revision]
        self.assertIn(literal, item["excerpt"])

    def test_V14_hidden_and_absent_history_and_evidence_refuse_alike(self):
        hidden = self.put("History confidentiality fixture.")
        self.embargo(hidden)
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (hidden,))[0]
        for operation, field, value in (("get_history", "logical_id", logical), ("get_evidence", "item", hidden)):
            with self.subTest(operation=operation):
                first = self.send(self.mcp, operation, **{field: value})
                second = self.send(self.mcp, operation, **{field: new_id()})
                self.assertEqual(self.envelope(first)["error"], self.envelope(second)["error"])
                self.assertEqual(self.envelope(first)["error"], {"error": "not_found_or_unauthorized"})
                self.assertIsNone(first["result"])
                self.assertIsNone(second["result"])

    def test_POS_1_floor_is_checked_against_reached_delta(self):
        test_increment11e_db.Retrieval11e.test_POS_1_committed_delta_position_must_actually_be_reached(self)


class DeletedHistory(test_deletion.DeletionFixture):
    def test_X31_history_reports_deletion_state_without_payload(self):
        revision = self.put("Fixture text erased by deletion.")
        self.put("Another active record makes this deletion targeted.")
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))[0]
        deletion = self.drop([revision])
        for step in (False, True):
            if step:
                self.finish_purge(deletion["deletion_id"])
            reply = self.send(self.connection("cli"), "get_history", logical_id=logical, detail="full")
            self.assertIsNone(self.envelope(reply)["error"])
            item, = json.loads(reply["result"])["revisions"]
            self.assertEqual(item["status"], "deleted")
            self.assertEqual(item["deletions"][0]["state"], self.state_of(deletion["deletion_id"]))
            self.assertNotIn("text", item)
