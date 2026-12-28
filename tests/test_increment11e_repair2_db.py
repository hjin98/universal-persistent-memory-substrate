"""The round-two retrieval findings at the registered release boundaries."""
from __future__ import annotations

from collections import Counter
import json
from types import SimpleNamespace
from unittest.mock import patch

from upms import authz, coordination, delivery, escalation, overview, search
from upms.ids import new_id

from . import test_increment11e_repair_db as prior
from .test_increment11a_db import word
from .test_overview import SCAN_CLOCK
from .test_session_capture import NONE, fields


class ProjectionMatrix(prior.ReviewFixture):
    def pages(self, server, out, operation, args):
        seen = set()
        key = "continuation" if operation == "expand" else "continuation_token"
        for _ in range(100):
            env, body, text = self.tool(server, out, operation, **args)
            self.assertIsNone(env["error"], (operation, (env.get("error") or {}).get("error")))
            self.assertIsNotNone(body, (operation, env["status"], env.get("recovery_unavailable")))
            yield env, body, text
            token = body.get("continuation_token")
            if token is None:
                return
            self.assertTrue(token not in seen, "pagination repeated a token")
            seen.add(token)
            args = {**args, key: token}
        self.fail("pagination did not reach a terminal page")

    def test_R2_01_02_retrieval_kind_and_status_matrix_to_last_page(self):
        needle = word("subject")
        # This event's body spans more than one expand page.
        event = self.put(needle + " short event heading\n\n" + "expanded paragraph fixture " * 600)
        original = self.own("He updated the work yesterday.")
        rendered = self.envelope(self.send(
            self.mcp, "add_rendering", request_id=new_id(), of_revision=original, of_span=0, declarations=NONE,
            edits=[{"insert_at": 2, "text": f" [{needle}]", "link_ref": original, "basis": "author context"}],
        ))["result"]["revision_id"]
        rows = [(event, "event", None), (rendered, "rendering", None)]
        for kind in coordination.KINDS:
            for state in ("open", *coordination.CLOSED):
                extra = {"decision": self.decision()} if kind == "decision" else {}
                row = self.create(kind=kind, key=word("key"), value=f"{needle} {kind} {state}", **extra)
                ref = row["revision_id"]
                if state != "open":
                    self.assertIsNone(self.close_record(ref, state)["error"])
                rows.append((ref, kind, state))
        retracted, hidden = self.own("a withdrawn basis"), self.own("an unreadable basis")
        missing = new_id()
        cases = {}
        for label, target in (("withdrawn", retracted), ("unreadable", hidden), ("missing", None)):
            extra = {"status": "recorded"} if label == "withdrawn" else {}
            if target is not None:
                self.send(self.mcp, "expand", revision=target)
            decision = self.create(kind="decision", key=word("decision"), value=f"{needle} different basis {label}",
                                   decision=self.decision([target] if target is not None else [], **extra))
            ref = decision["revision_id"]
            if target is None:
                # Canonical references may be missing after restoration.
                self.sql("UPDATE canonical.coordination SET basis_records = jsonb_build_array(%s::text)"
                         " WHERE revision_id = %s", (missing, ref))
            cases[label] = ref
            rows.append((ref, "decision", "open"))
        withdrew = self.applied("correct", retracted, retraction=True)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (hidden,))

        # Each eligible record has its own discover cell. This detects a missing or duplicate kind/status
        # even though discover returns aggregate cells rather than revision identifiers.
        expected_cells = set()
        for i, (ref, kind, _) in enumerate(rows):
            month = f"{2018 + i // 12}-{i % 12 + 1:02d}"
            table = "span" if kind in ("event", "rendering") else "coordination"
            self.sql(f"UPDATE canonical.{table} SET committed_at = %s WHERE revision_id = %s",
                     (f"{month}-15T00:00:00Z", ref))
            expected_cells.add((month, kind if table == "span" else "coordination"))
        self.build()
        server, out, conn = self.mcp_server()
        task = word("task")
        checkpoint = {**fields(task), "objective": needle, "confirmed_work": [], "decision_refs": [],
                      "artifact_refs": [], "obligation_refs": [], "blockers": [], "open_questions": [], "next_steps": []}
        saved = self.checkpoint(checkpoint, conn, declarations=NONE)
        self.assertIsNone(saved["error"])
        cp = saved["result"]["revision_id"]
        expected = {ref for ref, _, _ in rows}
        states = {ref: state for ref, _, state in rows if state is not None}

        with patch.object(overview, "time", SCAN_CLOCK), patch.object(
                search, "_query_vector", return_value=(None, "embedding_model", 0)), patch.object(
                self.inst.delivery, "initial_allowance", 200_000):
            operations = [("search", {"query_text": needle, "page_size": 3}),
                          ("get_context", {"task_ref": task, "detail": "index"}),
                          ("get_context", {"task_ref": task, "detail": "excerpt"}),
                          ("discover", {"max_content": 900}),
                          ("expand", {})]
            for op, args in operations:
                with self.subTest(operation=op, layer=args.get("detail")):
                    if op == "expand":
                        for ref, kind, state in [*rows, (cp, "event", None)]:
                            # Rendering hits name the original citation as the expansion target.
                            expanded = original if kind == "rendering" else ref
                            answers = list(self.pages(server, out, op, {"revision": expanded, "detail": "full",
                                                                        "max_content": 2400}))
                            if kind in ("event", "rendering"):
                                items = [i for _, body, _ in answers for i in body["items"]]
                                self.assertTrue(all(i["revision_ref"] == expanded for i in items))
                                if ref == event:
                                    extents = [i["selected_span"]["bytes"] for i in items]
                                    self.assertGreater(len(extents), 1)
                                    self.assertEqual(extents[0][0], 0)
                                    self.assertEqual([x[1] for x in extents[:-1]], [x[0] for x in extents[1:]])
                            else:
                                line, = answers[-1][1]["lines"]
                                self.assertTrue(line["revision_id"] == ref)
                                self.assertEqual(line.get("coordination_status", line["status"]), state)
                                if ref == cases["withdrawn"]:
                                    self.assertIn("cites a withdrawn record", line["decision"]["labels"])
                        continue

                    seen, pages = Counter(), 0
                    for env, body, text in self.pages(server, out, op, args):
                        pages += 1
                        if op == "discover":
                            seen.update({(c["month"], c["kind"]): c["count"]["value"] for c in body["counts"]
                                         if (c["month"], c["kind"]) in expected_cells})
                            continue
                        items = body["items"] if op == "search" else body["retrieval"]["items"]
                        for item in items:
                            ref = item["revision_ref"]
                            seen[ref] += 1
                            if ref == cases["withdrawn"]:
                                self.assertIn("cites a withdrawn record", item["decision"]["labels"])
                                released = self.release_row(env["release_record_ref"])[5]
                                self.assertTrue(retracted in released and withdrew["control_id"] in released)
                            if ref in cases.values():
                                public = json.dumps(item) + text
                                self.assertFalse(hidden in public or missing in public)
                            if ref in states:
                                self.assertIn(item.get("modality"), coordination.KINDS)
                                self.assertEqual(item["act_state"], states[ref])
                                self.assertIsNone(item.get("selected_span"))
                            elif ref == rendered:
                                self.assertTrue(item["selected_span"]["span"] == [original, 0])
                    self.assertGreater(pages, 1)
                    target = expected_cells if op == "discover" else expected
                    if op == "search":
                        target = expected | {cp}
                    missing_kinds = [(kind, state) for ref, kind, state in rows if ref in target - set(seen)]
                    self.assertTrue(set(seen) == target, (op, len(seen), len(target), missing_kinds))
                    self.assertTrue(all(count == 1 for count in seen.values()))

        # Direct search uses the same per-item release authorization.
        raw, _ = self.direct_cli(["search", needle, "--page-size", "30", "--json"], operation="search")
        self.assertTrue(cases["withdrawn"] in json.loads(raw)["result"]["groups"]["exact"])


class ContextShare(prior.ReviewFixture):
    def test_R2_03_first_page_releases_retrieval_at_both_layers(self):
        needle, task = word(), word("task")
        hits = {self.put(f"{needle} retrieval content with surrounding words {i}") for i in range(12)}
        checkpoint = {**fields(task), "objective": needle, "confirmed_work": [], "decision_refs": [],
                      "artifact_refs": [], "obligation_refs": [], "blockers": [], "open_questions": [], "next_steps": []}
        server, out, conn = self.mcp_server()
        self.assertIsNone(self.checkpoint(checkpoint, conn, declarations=NONE)["error"])
        for i in range(12):
            self.put(f"Independent activity and review after the checkpoint {i}.")
        for detail in ("index", "excerpt"):
            with self.subTest(detail=detail), patch.object(overview, "time", SCAN_CLOCK), patch.object(
                    search, "_query_vector", return_value=(None, "embedding_model", 0)):
                env, body, text = self.tool(server, out, "get_context", task_ref=task, detail=detail)
                self.assertIsNotNone(body, env["status"])
                retrieved = body["retrieval"]["items"]
                self.assertTrue(retrieved and body["retrieval"]["omitted"])
                tail = text.split("\nRetrieval:", 1)[1].splitlines()[1:]
                hit_text = "\n".join(line for line in tail if line.startswith("[record "))
                self.assertTrue(hit_text)
                self.assertTrue({row["revision_ref"] for row in retrieved} <= hits)
                wire = sum(self.sizer.count(delivery.render(row)) for row in retrieved) + self.sizer.count(hit_text)
                limit = env["bounds"]["class_limit"]
                self.assertLessEqual(wire, 3 * limit // 4)
                # The page should be within one more complete hit of the bound.
                # Allow for JSON separators and the size variation of opaque tokens.
                hit_lines = [line for line in tail if line.startswith("[record ")]
                self.assertEqual(len(hit_lines), len(retrieved))
                next_hit = min(self.sizer.count(delivery.render(row)) + self.sizer.count(line)
                               for row, line in zip(retrieved, hit_lines))
                self.assertGreater(env["sizes"]["content_ref"] + next_hit, limit - 32)

    def test_R2_07_implicit_task_excludes_all_of_its_checkpoints(self):
        needle, task = word(), word("task")
        expected = self.put(needle)
        for _ in range(3):
            self.checkpoint({**fields(task), "objective": needle, "decision_refs": [], "obligation_refs": [],
                             "artifact_refs": [], "confirmed_work": []}, self.mcp, declarations=NONE)
        with patch.object(overview, "time", SCAN_CLOCK), patch.object(
                search, "_query_vector", return_value=(None, "embedding_model", 0)):
            out = self.send(self.mcp, "get_context", detail="index")
        view = json.loads(out["result"])["retrieval"]
        self.assertEqual(view["coverage"]["exact"]["value"], 1)
        self.assertTrue(all(row["revision_ref"] == expected for row in view["items"]))


class AdmissionAndMetadata(prior.ReviewFixture):
    def test_R2_04_whole_referent_lookup_ignores_popular_prefixes(self):
        needle = word("lookup")
        clause = f"the {needle}"
        target = self.put("declared independent target")
        match = self.put(clause)
        wanted = {"kind": "referent", "mention": clause, "referent_ref": target}
        self.assertIsNone(self.note(text="the declared phrase", declarations=[wanted])["error"])
        for batch in range(8):
            declarations = [{"kind": "referent", "mention": f"the unrelated {batch} {i}", "referent_ref": target}
                            for i in range(25)]
            self.assertIsNone(self.note(text="unrelated authored phrases", declarations=declarations)["error"])
        caller, _ = self.caller_task("phrase")
        with search.read_snapshot(self.inst.committer.conninfo) as conn, patch.object(
                search, "_metadata_check", wraps=search._metadata_check) as checks:
            aliases = search._declared_referents(conn, self.inst.committer, caller, search.Request(clause), [self.scope])
        self.assertTrue(aliases == {("the", needle): target})
        self.assertEqual(checks.call_count, 2)  # one matched row and the final deadline check
        env, answer, _ = self.search(query_text=clause)
        self.assertIsNone(env["error"])
        self.assertTrue({match, target} <= set(answer["groups"]["exact"]))

    def test_R2_04_second_lookup_cut_keeps_lexical_pages_available(self):
        alias = word("alias")
        target = self.put("declared independent target")
        lexical = {self.put(f"{alias} lexical fixture {i}") for i in range(2)}
        self.assertIsNone(self.note(text="declaration", declarations=[
            {"kind": "referent", "mention": alias, "referent_ref": target}])["error"])
        lookup = search._declared_referents

        def bounded(*args, **kwargs):
            if kwargs.get("mentions") is not None:
                raise search.MetadataBudget()
            return lookup(*args, **kwargs)

        with patch.object(search, "_declared_referents", side_effect=bounded), patch.object(
                search, "_query_vector", return_value=(None, "embedding_model", 0)):
            env, page, _ = self.search(query_text=alias, page_size=1)
            self.assertIsNone(env["error"])
            self.assertEqual(page["plan"]["resolved"], [])
            self.assertIsNotNone(page["continuation_token"])
            env, following, _ = self.search(continuation_token=page["continuation_token"])
        self.assertIsNone(env["error"])
        self.assertTrue(set(page["groups"]["exact"] + following["groups"]["exact"]) == lexical)

    def test_R2_05_X20_recall_over_T_still_runs_with_spent_engine_ledger(self):
        needle, task = word(), word("spent")
        phrase = f"{needle} review admission metadata"
        revision = self.put(phrase)
        self.build()
        self.build(tier="A")              # no query is embedded without a tier that can use it (F-CT3-02)
        caller, allowance = self.caller_task(task)
        escalation.reserve_engine(self.inst.delivery, caller, allowance, self.inst.delivery.initial_engine_ms)
        with patch.dict(search.CLASS_CAPS, {"recall": (1.0, 2, 4_000)}):
            env, answer, _ = self.search(query_text=phrase, task_ref=task)
        self.assertIsNone(env["error"])
        self.assertEqual(env["status"], "budget_limited")
        self.assertTrue(revision in answer["groups"]["exact"])
        self.assertIn("internal_tokens", answer["coverage"]["execution"]["events"])
        self.assertFalse(any(c.get("args", {}).get("escalate") for c in env["next_calls"]))

    def test_R2_06_continuation_does_not_repeat_admission(self):
        task = word("paging")
        phrase = f"{word('query')} continuation budget"
        expected = {self.put(phrase) for _ in range(2)}
        with patch.dict(search.CLASS_CAPS, {"decision_basis": (2.0, 2, 8_000)}):
            env, first, _ = self.search(query_text=phrase, page_size=1, task_ref=task,
                                        consequence_class="decision_basis")
            self.assertIsNone(env["error"])
            self.assertTrue(any(call.get("args", {}).get("escalate") for call in env["next_calls"]))
            caller, allowance = self.caller_task(task)
            escalation.reserve_engine(self.inst.delivery, caller, allowance, self.inst.delivery.initial_engine_ms)
            env, second, _ = self.search(continuation_token=first["continuation_token"], task_ref=task)
        self.assertIsNone(env["error"])
        self.assertTrue(set(first["groups"]["exact"] + second["groups"]["exact"]) == expected)
        self.assertEqual(env["next_calls"], [])

    def test_R2_08_each_capture_gap_uses_one_readable_witness(self):
        for _ in range(12):
            self.note(self.mcp, text="captured turn fixture")
        self.sql("UPDATE canonical.event SET declarations_state = 'missing' WHERE session_id = %s",
                 (self.mcp.session_id,))
        caller, _ = self.caller_task("session")
        outcome = SimpleNamespace(scopes=[self.scope], position=1 << 60)
        with search.read_snapshot(self.inst.committer.conninfo) as conn, patch.object(
                authz, "readable", wraps=authz.readable) as check:
            gaps = search._capture_gaps(conn, self.tenant, caller, outcome)
        self.assertIn("captured session records are missing declarations", gaps)
        self.assertEqual(check.call_count, 1)


class ProjectionBoundaries(prior.ReviewFixture):
    def test_R2_01_retracted_event_support_is_fenced_and_recorded(self):
        basis = self.own("event supporting a decision")
        needle = word()
        decision = self.create(kind="decision", value=needle, decision=self.decision([basis]))["revision_id"]
        withdrew = self.applied("correct", basis, retraction=True)["control_id"]
        response = self.call(self.mcp, "search", query_text=needle)
        self.assertNotIn("error", response)
        out = response["result"]
        result = json.loads(out["result"])
        item, = [row for row in result["items"] if row["revision_ref"] == decision]
        self.assertIn("cites a withdrawn record", item["decision"]["labels"])
        released = self.release_row(self.envelope(out)["release_record_ref"])[5]
        self.assertTrue({basis, withdrew, decision} <= set(released))

    def test_R2_02_spanless_coordination_hit_at_both_layers(self):
        needle, task = word(), word("subject")
        commitment = self.create(value=f"{needle} deliberate commitment")["revision_id"]
        server, out, conn = self.mcp_server()
        checkpoint = {**fields(task), "objective": needle, "decision_refs": [], "obligation_refs": [],
                      "artifact_refs": [], "confirmed_work": [], "blockers": [], "open_questions": [], "next_steps": []}
        self.assertIsNone(self.checkpoint(checkpoint, conn, declarations=NONE)["error"])
        with patch.object(overview, "time", SCAN_CLOCK), patch.object(
                search, "_query_vector", return_value=(None, "embedding_model", 0)):
            for layer in ("index", "excerpt"):
                try:
                    env, result, text = self.tool(server, out, "get_context", detail=layer, task_ref=task)
                except (KeyError, json.JSONDecodeError):
                    self.fail("a spanless hit prevented release")
                self.assertIsNone(env["error"])
                self.assertIsNotNone(result)
                self.assertTrue(any(item["revision_ref"] == commitment and item.get("selected_span") is None
                                    for item in result["retrieval"]["items"]))
                self.assertTrue(f"record {commitment}" in text)

    def test_R2_07_metadata_timeout_cannot_admit_checkpoint_text_to_model(self):
        needle, task = word(), word("task")
        self.put(needle)
        cp = {**fields(task), "objective": needle, "artifact_refs": [], "obligation_refs": [], "decision_refs": []}
        self.assertIsNone(self.checkpoint(cp, self.mcp, declarations=NONE)["error"])
        with patch.object(overview, "time", SCAN_CLOCK), patch.object(
                search.similarity, "ready_scopes", lambda *args, **kwargs: {self.scope}), patch.object(
                search, "_metadata_window", side_effect=search.MetadataBudget), patch.object(
                search, "_query_vector", return_value=(None, "embedding_model", 0)) as vector:
            out = self.send(self.mcp, "get_context", detail="index", task_ref=task)
        self.assertIsNone(self.envelope(out)["error"])
        self.assertIsNotNone(out["result"])
        vector.assert_not_called()
