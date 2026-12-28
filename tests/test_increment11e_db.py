"""Increment 11e at registered CLI and MCP boundaries."""
from __future__ import annotations

import io
import json
import os
from dataclasses import replace
from types import SimpleNamespace
from unittest import SkipTest
from unittest.mock import patch

from upms import authz, delivery, embedding, escalation, index, index_jobs, mcp, overview, reads, refsize, search, tokens
from upms.errors import UpmsError
from upms.ids import new_id

from . import test_coordination, test_increment11a_db, test_increment16b_db, test_skeleton
from .test_increment11a_db import word
from .test_overview import SCAN_CLOCK
from .test_session_capture import NONE, fields


class RetrievalFixture(test_increment11a_db.SearchCase, test_coordination.CoordinationCase):
    direct_cli = test_increment16b_db.DaemonBranches.direct_cli
    decision = test_coordination.DecisionIntegrity.decision
    record_decision = test_coordination.DecisionIntegrity.record_decision
    rpc = test_skeleton.McpServer.rpc
    fail_exit = test_skeleton.McpServer.fail_exit

    @classmethod
    def setUpClass(cls):
        path = refsize.default_path(os.environ.get("UPMS_TOKENIZER_DIR", "/nonexistent"))
        if not os.path.isfile(path):
            raise SkipTest("requires the pinned reference tokenizer")
        cls.sizer = refsize.ReferenceTokens(path)
        super().setUpClass()

    def setUp(self):
        super().setUp()
        if not self.sql("SELECT 1 FROM serving.e1_ready WHERE tenant_id = %s", (self.tenant,)):
            self.put("Baseline control record.")
            self.build()

    def mcp_server(self):
        out = io.BytesIO()
        client = test_skeleton.FakeClient(self, self.connection("mcp"))
        server = mcp.Server(client, out, exit=self.fail_exit)
        self.rpc(server, out, "initialize", {"protocolVersion": "2025-06-18",
                                             "clientInfo": {"name": "codex", "version": "0.166.0"}})
        return server, out, client.conn

    def tool(self, server, out, operation, **args):
        reply = self.rpc(server, out, "tools/call", {"name": "upms_" + operation, "arguments": args})
        values = [part["text"] for part in reply["result"]["content"]]
        return json.loads(values[0]), json.loads(values[1]) if len(values) > 1 else None, (
            values[2] if len(values) > 2 else None)

    def visible_search(self, text, **options):
        envelope, result, rendering = self.search(query_text=text, **options)
        self.assertIsNone(envelope["error"])
        self.assertIsNotNone(result)
        return result, rendering

    @staticmethod
    def four_seconds(*args):
        return {"work": 195, "engine_ms": 4_000, "internal_tokens": 32, "content_ref": 800}

    def grant_state(self, ref):
        return self.sql("SELECT phase, state FROM canonical.retrieval_escalation WHERE approval_ref = %s",
                        (ref,))[0]

    def engine_used(self, conn, task):
        caller = authz.Caller(self.ids["owner"], conn.session_id)
        key = self.inst.delivery.allowance(caller, task).task_key
        rows = self.sql("SELECT engine_used_ms FROM canonical.task_allowance WHERE tenant_id = %s"
                        " AND session_id = %s AND task_key = %s", (self.tenant, conn.session_id, key))
        return rows[0][0] if rows else 0



class Retrieval11e(RetrievalFixture):
    def test_T158_V50_owner_approval_is_bound_and_task_escalation_is_independent(self):
        needle = word()
        revision = self.put(needle + " decision basis")
        first_task, other_task = "first-" + needle, "other-" + needle
        server, out, conn = self.mcp_server()
        # Exhaust one task's time through the same durable ledger that admits a plan.
        caller = authz.Caller(self.ids["owner"], conn.session_id)
        allowance = self.inst.delivery.allowance(caller, first_task)
        self.assertEqual(escalation.reserve_engine(self.inst.delivery, caller, allowance, 28_000), 28_000)
        with patch.object(escalation, "estimate", self.four_seconds), patch.object(search, "WORK_BUDGET", 2):
            env, body, _ = self.tool(server, out, "search", query_text=needle, task_ref=first_task,
                                     consequence_class="decision_basis")
            self.assertIsNone(body)
            self.assertEqual(env["error"]["error"], "escalation_required")
            self.assertEqual(env["error"]["estimate"], self.four_seconds())
            ref = env["error"]["approval_ref"]
            self.assertEqual(self.grant_state(ref)[0], escalation.REQUEST)
            self.assertEqual(self.envelope(self.ok(conn, "approve", approval_ref=ref))["error"]["error"], "forbidden")
            self.assertEqual(self.tool(server, out, "search", approval_ref=ref, task_ref=first_task)[0]["error"],
                             {"error": "not_found_or_unauthorized"})
            raw, _ = self.direct_cli(["approve", ref, "--json"], operation="approve")
            issued = json.loads(raw)
            self.assertEqual(issued["budget"], self.four_seconds())
            self.assertEqual(self.grant_state(ref)[0], escalation.APPROVED)
            other_server, other_out, _ = self.mcp_server()
            for srv, sink, task in ((server, out, other_task), (other_server, other_out, first_task)):
                failed, _, _ = self.tool(srv, sink, "search", approval_ref=ref, task_ref=task)
                self.assertEqual(failed["error"], {"error": "not_found_or_unauthorized"})
            self.assertEqual(self.grant_state(ref)[0], escalation.APPROVED)
            approved, result, _ = self.tool(server, out, "search", task_ref=first_task, **issued["next_call"]["args"])
            self.assertIsNone(approved["error"])
            self.assertIn(revision, result["groups"]["exact"])
            self.assertEqual(result["plan"]["escalation"]["answer"], "approved")
            self.assertGreater(self.engine_used(conn, first_task), 28_000)
            self.assertEqual(self.grant_state(ref)[0], escalation.USED)
            self.assertEqual(self.tool(server, out, "search", approval_ref=ref, task_ref=first_task)[0]["error"],
                             {"error": "not_found_or_unauthorized"})
            env, result, _ = self.tool(server, out, "search", query_text=needle, task_ref=other_task,
                                       consequence_class="decision_basis")
            self.assertEqual(env["status"], "budget_limited")
            call = next(c for c in env["next_calls"] if c.get("args", {}).get("escalate"))
            before = self.engine_used(conn, other_task)
            _, escalated, _ = self.tool(server, out, "search", **call["args"])
            self.assertEqual(escalated["plan"]["escalation"]["answer"], "task")
            self.assertGreater(self.engine_used(conn, other_task), before)
            self.assertEqual(self.tool(server, out, "search", **call["args"])[0]["error"]["error"],
                             "not_found_or_unauthorized")

    def test_T166_expires_and_ends_open_capabilities_at_a_proven_restore(self):
        needle = word()
        revision = self.put(needle + " durable")
        task = "durable-" + needle
        with patch.object(escalation, "estimate", self.four_seconds), patch.object(search, "WORK_BUDGET", 2):
            env, result, _ = self.search(query_text=needle, task_ref=task, consequence_class="decision_basis")
            self.assertEqual(env["status"], "budget_limited")
            ref = result["plan_ref"]
            call = next(c for c in env["next_calls"] if c.get("args", {}).get("escalate"))
            self.assertEqual(result["plan"]["admission"]["estimate"], self.four_seconds())
            with patch.object(escalation, "time", return_value=self.grant_state(ref)[1]["expires_at"] + 1):
                expired, _, _ = self.search(**call["args"])
                self.assertEqual(expired["error"], {"error": "not_found_or_unauthorized"})
            _, second, _ = self.search(**call["args"])
            self.assertNotEqual(second["plan_ref"], ref)
            self.assertEqual(self.grant_state(ref)[0], escalation.USED)
            _, pending, _ = self.search(query_text=needle, task_ref=task, consequence_class="decision_basis")

        from upms.restore import utc
        from datetime import datetime, timezone

        logged = self.inst.logged
        with patch.object(self.inst.delivery, "initial_allowance", 1):
            envelope = self.envelope(self.send(self.mcp, "expand", revision=revision, task_ref=word(), max_content=0))
        approved = envelope["next_calls"][0]["approval_ref"]
        self.ok(self.owner, "approve", approval_ref=approved)
        head = logged.log.head
        restore_id = new_id()
        outcome = logged.run(principal=self.ids["owner"], request_id="restore:" + restore_id, operation="restore",
                             args={"restore_id": restore_id, "archive_id": None, "cut": 0,
                                   "cut_at": utc(datetime.now(timezone.utc)), "log_position_applied": head,
                                   "proof": "proven", "unproven_interval": None, "acknowledged_at": None,
                                   "unresolved_entries": [], "missing_references": [], "credentials_replaced": None})
        self.assertEqual(outcome.outcome, "committed")
        self.assertEqual(self.grant_state(ref)[0], escalation.USED)
        self.assertEqual(self.grant_state(pending["plan_ref"])[0], escalation.ENDED)
        self.assertEqual(self.grant_state(approved)[0], escalation.ENDED)
        self.assertNotIn("retrieval_escalation", [entry.body["kind"] for entry in logged.log.entries()])

    def test_T166_only_the_grant_can_run_past_the_two_second_cap(self):
        needle = word()
        task = "cap-" + needle
        first = self.put(needle + " earlier work unit")
        later = self.put(needle + " later work unit")
        clock = SimpleNamespace(now=0.0)
        read = self.jobs.read

        def checkpoint(conn, span):
            if span.revision == first:
                clock.now = 2.1
            return read(conn, span)

        with patch.object(escalation, "estimate", self.four_seconds), patch.object(search, "WORK_BUDGET", 2), \
                patch.object(self.jobs, "read", checkpoint), patch.object(search, "_query_vector",
                                                                            return_value=(None, "embedding_model", 0)), \
                patch.object(search, "time", SimpleNamespace(monotonic=lambda: clock.now)):
            env, result, _ = self.search(query_text=needle, task_ref=task, consequence_class="decision_basis")
            self.assertIn("work_budget", result["coverage"]["execution"]["events"])
            self.assertNotIn(later, result["groups"]["exact"])
            call = next(c for c in env["next_calls"] if c.get("args", {}).get("escalate"))
            clock.now = 0.0
            _, result, _ = self.search(**call["args"])
            self.assertIn(later, result["groups"]["exact"])
            self.assertNotIn("work_budget", result["coverage"]["execution"]["events"])

    def test_Q3_2_owner_recovery_reissues_the_same_search(self):
        needle = word()
        revision = self.put(needle + " budget recovery")
        task = "recovery-" + needle
        with patch.object(self.inst.delivery, "initial_allowance", 32):
            response, result, _ = self.search(query_text=needle, task_ref=task, max_content=0)
            self.assertIsNone(result)
            self.assertEqual(response["status"], "budget_limited")
            call, = response["next_calls"]
            self.assertEqual((call["call"], call["by"], call["task_ref"]), ("escalate", "owner_direct_entry", task))
            self.assertLessEqual(response["sizes"]["envelope_ref"], 256)
            ref = call["approval_ref"]
            issued = self.ok(self.owner, "approve", approval_ref=ref)
            env, released, _ = self.search(task_ref=task, **issued["next_call"]["args"])
            self.assertIsNone(env["error"])
            self.assertEqual(released["groups"]["exact"], [revision])
            self.assertEqual(released["plan"]["escalation"]["answer"], "approved")

    def test_Q3_9_discover_and_history_owner_recovery_replay_the_original_task(self):
        revision = self.put("Direct record for the recovery fixture.")
        task = '"' * 29 + "x"
        self.assertEqual(self.sizer.count(json.dumps(task)), 32)
        server, out, _ = self.mcp_server()
        listed = self.rpc(server, out, "tools/list")["result"]["tools"]
        by_name = {tool["name"]: tool["inputSchema"] for tool in listed}
        history_schema = by_name["upms_get_history"]
        self.assertIn("approval_ref", history_schema["properties"])
        self.assertNotIn("logical_id", history_schema.get("required", []))
        for operation, args, field in (("discover", {}, "counts"),
                                       ("get_history", {"logical_id": self.logical(revision)}, "revisions")):
            with self.subTest(operation=operation), patch.object(self.inst.delivery, "initial_allowance", 1):
                envelope, _, _ = self.tool(server, out, operation, task_ref=task, max_content=0, **args)
                call, = envelope["next_calls"]
                self.assertEqual((call["call"], call["task_ref"]), ("escalate", task))
                self.assertIn("approval_ref", call)
                self.assertLessEqual(envelope["sizes"]["envelope_ref"], 256)
                approved = self.ok(self.owner, "approve", approval_ref=call["approval_ref"])
                resumed, result, _ = self.tool(server, out, operation,
                                               task_ref=task, **approved["next_call"]["args"])
                self.assertIsNone(resumed["error"])
                self.assertIsNotNone(result)
                self.assertTrue(result[field])

    def test_V1_AC7_direct_search_expand_history_and_discover_keep_own_record_entitlement(self):
        needle = word()
        revision = self.put(needle + " own source")
        (prior,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                             (self.scope,))
        expected = {"scope_id": self.scope, "entries": [{"who": "owner", "rights": "rwcm"},
                                                         {"who": "other", "rights": "----"}]}
        update = self.ok(self.owner, "set_permissions", request_id=new_id(), expected_revision=prior,
                         **{**expected, "entries": [{"who": "owner", "rights": "-wcm"},
                                                   {"who": "other", "rights": "----"}]})
        self.assertEqual(update["outcome"], "committed")
        self.addCleanup(self.ok, self.owner, "set_permissions", request_id=new_id(),
                        expected_revision=prior + 1, **expected)
        raw, calls = self.direct_cli(["search", needle, "--json"], operation="search")
        self.assertEqual(json.loads(raw)["result"]["groups"]["exact"], [revision])
        self.assertEqual(calls[-2:], ["begin_send", "end_send"])
        self.direct_cli(["expand", revision], operation="expand")
        self.direct_cli(["history", self.logical(revision)], operation="get_history")
        raw, _ = self.direct_cli(["discover", "--json"], operation="discover")
        self.assertTrue(json.loads(raw)["result"]["counts"])

    def test_V35_owner_search_exceeds_the_agent_content_bound(self):
        needle = word()
        refs = [self.put(f"{needle} item {i} " + "context " * 40) for i in range(30)]
        with patch.object(self.inst.delivery, "initial_allowance", 1):
            raw, _ = self.direct_cli(["search", needle, "--page-size", "30", "--json"], operation="search")
        answer = json.loads(raw)
        self.assertEqual(set(answer["result"]["groups"]["exact"]), set(refs))
        self.assertGreater(self.inst.delivery.sizer.count(json.dumps(answer["result"]))
                           + self.inst.delivery.sizer.count(answer["rendering"]), 8000)
        self.assertEqual(answer["envelope"]["status"], "complete")

    def test_T62_T163_rendered_match_cites_and_shows_original(self):
        original = self.put("He fixed the fixture yesterday.")
        rendered = self.rendering(original)
        server, out, _ = self.mcp_server()
        _, result, text = self.tool(server, out, "search", query_text="Bob Lee", page_size=3)
        hit = next(i for i in result["items"] if i["revision_ref"] == rendered)
        self.assertEqual(hit["via"], "rendering_insertion")
        self.assertEqual(hit["selected_span"]["span"], [original, 0])
        self.assertIn("He fixed the fixture yesterday.", hit["original_excerpt"])
        self.assertIn("Bob Lee", hit["excerpt"])
        self.assertIn(f"record {original} span 0", text)
        self.assertIn("interpretation", text)
        self.assertNotIn(original, result["groups"]["exact"])

    def test_CH3_rendering_vector_proposal_is_an_interpretation_and_stops_at_the_barrier(self):
        original = self.capture_text("He fixed it yesterday.")
        rendered = self.rendering(original)
        self.build(tier="A", embedding_version=2)
        version = embedding.VERSIONS[2]
        vector = next(vec for loc, vec in self.rows(version) if loc.rendering == rendered)
        cfg = replace(self.inst.cfg, retrieval_configuration=2)
        with patch.object(self.inst, "cfg", cfg), patch.object(search, "_query_vector", return_value=(vector, None, 1)):
            result, text = self.visible_search("Bob Lee repaired the login bug", page_size=5,
                                               routes={"lexical": '"phrase with no exact match"'})
            item = next(hit for hit in result["items"] if hit.get("rendering_ref") == rendered)
            self.assertEqual(item["representation"], "rendering")
            self.assertEqual(item["selected_span"]["span"], [original, 0])
            self.assertEqual(item["modality"], "interpretation")
            self.assertIn("interpretation, unconfirmed", text)
            self.assertIn("Bob Lee", item["excerpt"])
            self.assertEqual(item["original_excerpt"], "He fixed it yesterday.")
            self.applied("correct", rendered, conn=self.owner,
                         replacement={"edits": [{"insert_at": 2, "text": " [the maintainer]",
                                                 "link_ref": original, "basis": "Correction"}]})
            result, _ = self.visible_search("Bob Lee repaired the login bug", page_size=5,
                                            routes={"lexical": '"phrase with no exact match"'})
            self.assertFalse(any(hit.get("rendering_ref") == rendered for hit in result["items"]))

    def test_DEC_1_search_reports_decision_status_and_all_qualifications(self):
        needle = word()
        rendered = self.rendering(self.put("He fixed it yesterday."))
        source = self.create()["revision_id"]
        decision = self.create(kind="decision", value=needle + " fixture decision",
                               decision=self.decision([rendered, source]))["revision_id"]
        self.close_record(source, "withdrawn")
        envelope, result, text = self.search(query_text=needle)
        self.assertIsNone(envelope["error"])
        item = next(i for i in result["items"] if i["revision_ref"] == decision)
        self.assertTrue(item["source_refs"])
        recorded = self.release_row(envelope["release_record_ref"])[5]
        self.assertTrue(set(item["source_refs"]) <= set(recorded))
        self.assertEqual(item["decision"]["status"], "reported")
        for label in ("cites an interpretation", "cites a withdrawn record",
                      "evidential routes: none recorded in Slice 1"):
            self.assertIn(label, item["decision"]["labels"])
            self.assertIn(label, text)

    def test_P_RES_resolves_an_authored_alias_and_leaves_other_mentions_lexical(self):
        alias = word()
        source = self.put("The unique binding document for this fixture.")
        declared = self.note(text="An authored alias for the binding document.",
                             declarations=[{"kind": "referent", "mention": alias, "referent_ref": source}])
        self.assertIsNone(declared["error"])
        result, _ = self.visible_search(f"I {alias}", alternatives=["the deployment we discussed"])
        self.assertIn({"mention": alias, "resolved_to": source, "basis": "declaration", "member": "query_text"},
                      result["plan"]["resolved"])
        self.assertIn("the deployment we discussed", result["plan"]["unresolved"])
        self.assertIn(source, result["groups"]["exact"])

    def test_T164_session_gap_is_rendered_to_each_reader_whom_the_answer_may_show_its_records(self):
        """D4 §10.5: "for each session whose records the answer may show", so also another session and the owner."""
        server, out, conn = self.mcp_server()
        needle = word()
        note = self.note(conn, text=needle)["result"]["revision_id"]
        gap = "captured session records are missing declarations"
        self.assertNotIn(gap, self.visible_search(needle)[0]["coverage"]["capture"]["known_gaps"])
        self.sql("UPDATE canonical.event SET declarations_state = 'missing' WHERE revision_id = %s", (note,))
        for cls in ("recall", "explanation", "decision_basis"):
            _, result, text = self.tool(server, out, "search", query_text=needle, consequence_class=cls)
            self.assertIn(gap, result["coverage"]["capture"]["known_gaps"])
            self.assertIn(gap, text)
        for reader in (self.mcp, self.connection("cli")):
            _, result, text = self.search(reader, query_text=needle)
            self.assertEqual(result["groups"]["exact"], [note])
            self.assertIn(gap, result["coverage"]["capture"]["known_gaps"])
            self.assertIn(gap, text)

    def test_CM6_T160_context_retrieval_and_overview_citations_at_both_layers(self):
        server, out, conn = self.mcp_server()
        needle = word()
        task = "subject-" + needle
        revision = self.put(f"Nearby words. {needle} appears in this independent retrieval source.")
        checkpoint = {**fields(task), "objective": needle, "decision_refs": [], "obligation_refs": [],
                      "artifact_refs": [], "confirmed_work": [], "blockers": [], "open_questions": [], "next_steps": []}
        self.assertIsNone(self.checkpoint(checkpoint, conn, declarations=NONE)["error"])
        hub = self.put("Independent hub change after the checkpoint.")
        for detail, expected in (("index", "index"), ("full", "excerpt")):
            with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)), \
                    patch.object(overview, "time", SCAN_CLOCK):
                env, view, text = self.tool(server, out, "get_context", task_ref=task, detail=detail)
                self.assertIsNotNone(view)
                lines = list(view["lines"])
                token = view["continuation_token"]
                for _ in range(8):
                    if token is None:
                        break
                    _, next_page, _ = self.tool(server, out, "get_context", task_ref=task, detail=detail,
                                                continuation_token=token)
                    lines.extend(next_page["lines"])
                    token = next_page["continuation_token"]
                self.assertIsNone(token, "CM-6 fixture did not reach its terminal page")
            self.assertEqual(env["detail"], expected)
            self.assertIsNotNone(view)
            checkpoint_line, = [line for line in view["lines"] if line["title"] == "Task checkpoint"]
            self.assertTrue(any(source["revision_id"] == hub for line in lines[1:] for source in line["sources"]))
            self.assertEqual("checkpoint" in checkpoint_line, expected == "excerpt")
            if expected == "index":
                self.assertEqual(checkpoint_line["headings"], overview.CHECKPOINT_HEADINGS)
            self.assertNotIn(revision, [source["revision_id"] for row in view["lines"] for source in row["sources"]])
            self.assertIn(revision, [row["revision_ref"] for row in view["retrieval"]["items"]])
            self.assertIn(f"record {revision} span 0", text)
            self.assertIn("support unassessed", text)
            self.assertLessEqual(env["sizes"]["content_ref"], env["bounds"]["class_limit"])
        self.create(key="paper " + word(), value="Bring the paper.")       # hub text that cites no span (T160)
        with patch.object(overview, "time", SCAN_CLOCK):
            args, uncited = {}, []
            while not uncited:                                             # a page may hold the checkpoint alone
                _, view, text = self.tool(server, out, "get_overview", **args)
                self.assertIsNotNone(view)
                uncited = [line for line in view["lines"] if line["title"] == "Coordination"]
                args = {"continuation_token": view["continuation_token"]}
                self.assertTrue(uncited or args["continuation_token"], "the commitment is on no page")
        uncited, = uncited
        self.assertFalse(any(source.get("spans") for source in uncited["sources"]))
        self.assertEqual(uncited.get("label"), "orientation")
        self.assertIn(f"[orientation] Coordination [{uncited['handle']}]", text)

    def test_CM6_hub_and_retrieval_use_their_content_shares(self):
        rows = [overview.Line(f"line-{i}", "Hub fixture", "scope",
                              {"value": "hub material " * 35}, ()) for i in range(12)]
        hit = {"revision_ref": "target", "selected_span": {"span": ["target", 0]},
               "source_classes": ["A"], "attribution": {"channel": "direct_entry", "witness": "owner"},
               "excerpt": "retrieval material " * 35, "exact_facts": {"eligible_at": 1}}
        view = overview.Page([], None, None, lambda kind, *_: kind, "selection",
                             position=1, retrieval_position=1)
        result = overview.pack(
            rows, None, None, view, "excerpt", "L0", "get_context", "release", 1500, self.sizer,
            retrieval=([(hit, hit, []) for _ in range(12)], {"status": "complete"}, None))
        answer = json.loads(result.result)
        self.assertGreater(len(answer["lines"]), 0)
        self.assertGreater(answer["retrieval"]["returned"], len(answer["lines"]))
        hub_cost = sum(self.sizer.count(overview._render(line, None)) + self.sizer.count(overview._line_text(line))
                       for line in answer["lines"])
        self.assertLessEqual(hub_cost, 1500 // 4)

    def test_Q3_9_overview_and_context_continuation_keeps_task(self):
        task = "pagination-" + word()
        for i in range(12):
            self.put(f"Overview window fixture {i} {word()}")
        for operation, extra in (("get_overview", {"level": "L1"}), ("get_context", {})):
            request = {"task_ref": task, "detail": "index", **extra}
            with patch.object(overview, "time", SCAN_CLOCK), patch.object(delivery, "ENVELOPE_LIMIT", 2000):
                first = self.send(self.mcp, operation, **request)
                envelope = self.envelope(first)
                if not json.loads(first["result"])["continuation_token"]:
                    request["max_content"] = 950
                    first = self.send(self.mcp, operation, **request)
                    envelope = self.envelope(first)
                call = next(c for c in envelope["next_calls"] if "continuation_token" in c["args"])
                self.assertEqual(call["args"]["task_ref"], task)
                followed = self.send(self.mcp, operation, **call["args"])
                self.assertIsNone(self.envelope(followed)["error"])

    def test_POS_1_committed_delta_position_must_actually_be_reached(self):
        needle = word()
        earlier = self.put(needle + " earlier position")
        revision = self.put(needle + " pending position")
        position, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id = %s", (revision,))[0]
        floor = tokens.issue(self.inst.server_key, kind="snapshot", tenant=self.tenant,
                             principal=self.ids["owner"], scopes=[self.scope], position=position)
        result, _ = self.visible_search(needle, min_position=floor)
        self.assertIn(revision, result["groups"]["exact"])
        clock = SimpleNamespace(now=0.0)
        real = self.jobs.read

        def delta_stop(conn, span):
            if span.revision == earlier:
                clock.now = 3.0
            return real(conn, span)

        with patch.object(search, "time", SimpleNamespace(monotonic=lambda: clock.now)), \
                patch.object(search, "WORK_BUDGET", 2), patch.object(self.jobs, "read", delta_stop):
            env, result, _ = self.search(query_text=needle, min_position=floor)
        error = env["error"]
        self.assertIsNone(result)
        self.assertEqual(error["error"], "position_unsatisfied")
        reached = tokens.verify(self.inst.server_key, error["reached"], kind="snapshot", tenant=self.tenant,
                                principal=self.ids["owner"]).position
        self.assertLess(reached, position)

    def test_SLICE_1_unsupported_kinds_refused_by_both_surfaces(self):
        server, out, _ = self.mcp_server()
        before, = self.sql("SELECT count(*) FROM canonical.coordination")[0]
        for kind in ("claim", "judgment", "objection"):
            args = {"kind": kind, "key": word(), "value": "fixture only", "declarations": NONE}
            env, _, _ = self.tool(server, out, "record_coordination", **args)
            self.assertEqual(env["error"], {"error": "unsupported_in_slice"})
            direct = self.envelope(self.send(self.owner, "record_coordination", request_id=new_id(), **args))
            self.assertEqual(direct["error"], env["error"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination"), [(before,)])


class VectorAfterCorrection(RetrievalFixture):
    def test_W90_R3_a_corrected_language_tag_leaves_the_vector_of_the_note_in_use(self):
        """Core §9.4: a language correction withdraws the exact entries of the older tag. The vector is of the text alone,
        so the search by similarity goes on with it, and nothing is embedded again."""
        note = self.capture_text("The login form accepts the pass phrase again.")
        self.build(tier="A", embedding_version=2)
        version = embedding.VERSIONS[2]
        before = {loc.revision: vec.tobytes() for loc, vec in self.rows(version)}
        vector = next(vec for loc, vec in self.rows(version) if loc.revision == note)
        with patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_configuration=2)), \
                patch.object(search, "_query_vector", return_value=(vector, None, 1)):
            for tag in (None, "de", "fr"):
                with self.subTest(tag=tag):
                    if tag is not None:
                        self.applied("correct", note, conn=self.owner, language_tag={"span": 0, "tag": tag})
                    result, _ = self.visible_search("Sign in works", page_size=5,
                                                    routes={"lexical": '"phrase with no exact match"'})
                    self.assertIn(note, [hit["revision_ref"] for hit in result["items"]])
                    self.assertEqual({loc.revision: vec.tobytes() for loc, vec in self.rows(version)}, before)

    def test_W90_R3_a_corrected_language_tag_withdraws_the_exact_entries_and_embeds_nothing_again(self):
        """The same correction, seen at the parts of the index. A new vector with the same bytes would be a needless one."""
        note = self.capture_text("The registration form accepts the pass phrase again.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier, **({"embedding_version": 2} if tier == "A" else {}))

        def parts():
            """Of each tier: whether it holds the note, and all its bodies."""
            with reads.read_snapshot(self.core_dsn) as conn:
                spans = index.Snapshot(conn, self.tenant, self.scope, {(note, 0)}).spans
                tiers = {tier: index.published(conn, self.tenant, self.scope, tier) for tier in ("E1", "E2", "A")}
                return ({tier: not index.coverage(spans, segments)[1] for tier, segments in tiers.items()},
                        {segment.identity for segment in tiers["A"]})

        held, bodies = parts()
        self.assertEqual(held, {"E1": True, "E2": True, "A": True})
        with patch.object(embedding.Model, "embed", side_effect=AssertionError("a text was embedded again")) as model:
            for tag in ("de", "fr"):
                with self.subTest(tag=tag):
                    self.applied("correct", note, conn=self.owner, language_tag={"span": 0, "tag": tag})
                    self.assertEqual(parts(), ({"E1": False, "E2": False, "A": True}, bodies))
                    with self.assertRaises(UpmsError) as nothing_to_do:
                        self.build(index_jobs.APPEND, tier="A", embedding_version=2)
                    self.assertEqual(nothing_to_do.exception.fields.get("reason"), "index_not_due")
                    for tier in ("E1", "E2"):
                        self.build(index_jobs.APPEND, tier=tier)
                    self.assertEqual(parts(), ({"E1": True, "E2": True, "A": True}, bodies))
        model.assert_not_called()
