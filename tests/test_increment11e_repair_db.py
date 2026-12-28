"""Counterexamples from the independent 11e review, on real canonical state."""
from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import patch

from upms import authz, delivery, escalation, overview, release, search
from upms.errors import UpmsError
from upms.ids import new_id
from upms.recovery_log import CopyUnavailable

from . import test_increment11e_db as original
from .test_increment11a_db import word
from .test_overview import SCAN_CLOCK
from .test_session_capture import NONE, fields


class ReviewFixture(original.RetrievalFixture):
    def caller_task(self, task):
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        return caller, self.inst.delivery.allowance(caller, task)

    def content_left(self, task, amount):
        _, allowance = self.caller_task(task)
        self.sql("UPDATE canonical.task_allowance SET content_ref_tokens = %s"
                 " WHERE tenant_id = %s AND session_id = %s AND task_key = %s",
                 (amount, self.tenant, self.mcp.session_id, allowance.task_key))

    def approve_page(self, operation, task, args):
        self.content_left(task, 1)
        out = self.send(self.mcp, operation, task_ref=task, **args)
        env = self.envelope(out)
        self.assertIsNone(env["error"])
        call, = env["next_calls"]
        self.assertEqual(call.get("call"), "escalate")
        issued = self.ok(self.owner, "approve", approval_ref=call["approval_ref"])
        out = self.send(self.mcp, issued["next_call"]["tool"].removeprefix("upms_"),
                        task_ref=task, **issued["next_call"]["args"])
        self.assertIsNone(self.envelope(out)["error"])
        self.assertIsNotNone(out["result"])
        return json.loads(out["result"])


class Review(ReviewFixture):
    def test_F01_expand_and_search_approval_progresses_from_page_two(self):
        needle = word()
        revision = self.put("fixture fragment " * 1250)
        for i in range(3):
            self.put(f"{needle} independent {i}")
        for operation, args, token_name in (
            ("expand", {"revision": revision, "detail": "full", "max_content": 1800}, "continuation"),
            ("search", {"query_text": needle, "page_size": 1}, "continuation_token"),
        ):
            with self.subTest(operation=operation), patch.object(delivery, "ENVELOPE_LIMIT", 2048):
                task = word("page")
                initial = self.send(self.mcp, operation, task_ref=task, **args)
                first = json.loads(initial["result"])
                token = first["continuation_token"]
                self.assertIsNotNone(token)
                self.content_left(task, 1)
                follow = {"task_ref": task, token_name: token}
                out = self.send(self.mcp, operation, **follow)
                ref = self.envelope(out)["next_calls"][0]["approval_ref"]
                approved = self.ok(self.owner, "approve", approval_ref=ref)
                resumed = self.send(self.mcp, operation, task_ref=task, **approved["next_call"]["args"])
                self.assertIsNone(self.envelope(resumed)["error"])
                page = json.loads(resumed["result"])
                if operation == "expand":
                    self.assertGreater(page["items"][0]["selected_span"]["bytes"][0], 0)
                else:
                    self.assertNotEqual(page["items"][0]["revision_ref"], first["items"][0]["revision_ref"])

    def test_F02_ordinary_recall_still_runs_on_a_spent_engine_ledger(self):
        needle, task = word(), word("spent")
        revision = self.put(needle)
        caller, allowance = self.caller_task(task)
        escalation.reserve_engine(self.inst.delivery, caller, allowance, self.inst.delivery.initial_engine_ms)
        before = self.engine_used(self.mcp, task)
        env, result, _ = self.search(query_text=needle, task_ref=task)
        self.assertIsNone(env["error"])
        self.assertIn(revision, result["groups"]["exact"])
        self.assertEqual(self.engine_used(self.mcp, task), before)

    def test_W119_only_escalated_calls_draw_task_engine_time(self):
        needle, task = word(), word("spent")
        revision = self.put(needle)
        caller, allowance = self.caller_task(task)
        capacity = self.inst.delivery.initial_engine_ms
        self.assertEqual(escalation.reserve_engine(self.inst.delivery, caller, allowance, capacity), capacity)
        with patch.object(escalation, "reserve_engine", wraps=escalation.reserve_engine) as reserve:
            env, result, _ = self.search(query_text=needle, task_ref=task)
            self.assertIsNone(env["error"])
            self.assertIn(revision, result["groups"]["exact"])
            answer = self.send(self.mcp, "discover", task_ref=task)
            self.assertIsNone(self.envelope(answer)["error"])
            self.assertIsNotNone(answer["result"])
            reserve.assert_not_called()
        self.assertEqual(self.engine_used(self.mcp, task), capacity)
        with patch.object(escalation, "estimate", self.four_seconds), patch.object(search, "WORK_BUDGET", 2):
            env, result, _ = self.search(query_text=needle, task_ref=task, consequence_class="decision_basis")
        self.assertEqual(env["error"]["error"], "escalation_required")
        self.assertIsNone(result)
        self.assertEqual(self.engine_used(self.mcp, task), capacity)

    def test_F03_approved_reassembly_gets_the_same_engine_cap(self):
        needle, task = word(), word("reassembly")
        revision = self.put(needle)
        caller, allowance = self.caller_task(task)
        escalation.reserve_engine(self.inst.delivery, caller, allowance, self.inst.delivery.initial_engine_ms)
        with patch.object(escalation, "estimate", self.four_seconds), patch.object(search, "WORK_BUDGET", 2):
            env, _, _ = self.search(query_text=needle, task_ref=task, consequence_class="decision_basis")
            approved = self.ok(self.owner, "approve", approval_ref=env["error"]["approval_ref"])
            commit = release.commit

            def reassemble(*args, **kwargs):
                if not tried:
                    tried.append(True)
                    raise release.Reassemble()
                return commit(*args, **kwargs)

            tried = []
            with patch.object(release, "commit", side_effect=reassemble), patch.object(
                    search, "execute", wraps=search.execute) as execute:
                env, answer, _ = self.search(task_ref=task, **approved["next_call"]["args"])
            self.assertIsNone(env["error"])
            self.assertEqual([c.kwargs["budget"] for c in execute.call_args_list], [4.0, 4.0])
            self.assertIn(revision, answer["groups"]["exact"])

    def test_F04_spent_read_needs_no_log_and_reuses_the_reference(self):
        revision = self.put("bounded recovery fixture")
        task = word("log")
        with patch.object(self.inst.delivery, "initial_allowance", 1), patch.object(
                self.inst.delivery, "logged", self.inst.logged, create=True), patch.object(
                self.inst.logged.log, "append", side_effect=CopyUnavailable("offsite")) as append:
            try:
                responses = [self.call(self.mcp, "expand", task_ref=task, revision=revision,
                                       max_content=0) for _ in range(2)]
            except CopyUnavailable:
                self.fail("a budget-limited read waited for the recovery log copy")
        append.assert_not_called()
        offers = [self.envelope(raw["result"]) for raw in responses]
        self.assertTrue(all(e["error"] is None for e in offers))
        self.assertEqual(*(e["next_calls"][0]["approval_ref"] for e in offers))

    def test_F05_declared_referent_keeps_lexical_matches(self):
        alias = word("alias")
        lexical = self.put(alias)
        target = self.put("independent target")
        self.assertIsNone(self.note(text="declaration", declarations=[
            {"kind": "referent", "mention": alias, "referent_ref": target}])["error"])
        env, result, _ = self.search(query_text=alias)
        self.assertIsNone(env["error"])
        self.assertTrue({lexical, target} <= set(result["groups"]["exact"]))

    def test_F06_shipped_cold_start_does_not_predict_or_limit_a_complete_answer(self):
        needle = word()
        revision = self.put(needle)
        with patch.object(search, "WORK_BUDGET", 2):
            env, result, _ = self.search(query_text=needle, consequence_class="decision_basis", task_ref=word())
        self.assertIsNone(env["error"])
        self.assertEqual(env["status"], "complete")
        self.assertIn(revision, result["groups"]["exact"])
        self.assertIsNone(result["plan"]["admission"]["estimate"])

    def test_F08_context_recovery_measures_a_hit_only_page(self):
        task = word("context")
        small = self.put("small item")
        large = self.put("large item")
        attribution = {"channel": "direct_entry", "witness": "owner"}

        def row(ref, excerpt):
            item = {"revision_ref": ref, "selected_span": {"span": [ref, 0]},
                    "source_classes": ["A"], "attribution": attribution, "excerpt": excerpt, "exact_facts": {}}
            return item, item, [ref]

        # Keep the second page within the class bound while leaving it above the task allowance.
        fixture = ([row(small, "small"), row(large, "next hit needs a wider page " * 74)],
                   {"status": "complete"}, None)
        def no_hub(*args):
            args[-1].clear()
            return None, None

        with patch.object(search, "context_hits", return_value=fixture), patch.object(
                overview, "assemble", no_hub), patch.object(overview, "time", SCAN_CLOCK), \
                patch.object(delivery, "ENVELOPE_LIMIT", 2000):
            first = self.send(self.mcp, "get_context", task_ref=task, detail="index", max_content=1200)
            self.assertIsNotNone(first["result"], self.envelope(first)["status"])
            page = json.loads(first["result"])
            self.assertEqual(page["retrieval"]["returned"], 1)
            self.assertIsNotNone(page["continuation_token"])
            self.content_left(task, 1100)
            out = self.send(self.mcp, "get_context", task_ref=task, detail="index",
                            continuation_token=page["continuation_token"])
            call, = self.envelope(out)["next_calls"]
        self.assertEqual(call.get("call"), "escalate")
        self.assertGreater(call["estimated_content_ref"], 1100)
        self.assertLessEqual(call["estimated_content_ref"], 1500)

    def test_F09_capture_scans_only_rows_with_a_gap(self):
        revision = self.note(self.mcp, text="captured without gap")["result"]["revision_id"]
        caller, _ = self.caller_task("gap")
        from upms.reads import read_snapshot
        with read_snapshot(self.inst.committer.conninfo) as conn, patch.object(
                authz, "readable", wraps=authz.readable) as readable:
            search._capture_gaps(conn, self.tenant, caller,
                                 SimpleNamespace(scopes=[self.scope], position=1 << 60))
        self.assertNotIn(revision, [c.args[2] for c in readable.call_args_list])

    def test_F10_refused_escalation_refunds_unused_time(self):
        task, needle = word("refusal"), word()
        self.put(needle)
        with patch.object(escalation, "estimate", self.four_seconds), patch.object(search, "WORK_BUDGET", 2):
            env, _, _ = self.search(query_text=needle, consequence_class="decision_basis", task_ref=task)
            call = next(c for c in env["next_calls"] if c["args"].get("escalate"))
            with patch.object(search, "accounting_clock", return_value=0.0), patch.object(
                    search, "execute", side_effect=UpmsError("position_unsatisfied")):
                refused, _, _ = self.search(**call["args"])
        self.assertEqual(refused["error"]["error"], "position_unsatisfied")
        self.assertLess(self.engine_used(self.mcp, task), 4_000)

    def test_F01_history_and_evidence_approvals_continue(self):
        first = current = self.own("initial history fixture")
        for _ in range(5):
            current = self.applied("correct", current, replacement="updated fixture")["revision_id"]
        evidence = self.own("evidence fixture")
        for _ in range(7):
            self.applied_rendering(evidence)
        for operation, fields_, rows, maximum in (
            ("get_history", {"logical_id": self.logical(first)}, "revisions", 950),
            ("get_evidence", {"item": evidence}, "evidence", 800),
        ):
            with self.subTest(operation=operation), patch.object(delivery, "ENVELOPE_LIMIT", 2048):
                task = word("history")
                initial = self.send(self.mcp, operation, task_ref=task, max_content=maximum, **fields_)
                first_page = json.loads(initial["result"])
                token = first_page["continuation_token"]
                self.assertIsNotNone(token)
                resumed = self.approve_page(operation, task, {**fields_, "continuation_token": token})
                self.assertNotEqual(first_page[rows][0], resumed[rows][0])

    def test_F01_preview_approval_reaches_confirmation_and_status_continues(self):
        targets = [self.own("preview fixture") for _ in range(32)]
        self.own("unselected guard")
        task = word("preview")
        with patch.object(delivery, "ENVELOPE_LIMIT", 2048):
            args = {"targets": targets, "request_id": new_id()}
            first = self.send(self.mcp, "delete_preview", task_ref=task, max_content=580, **args)
            page = json.loads(first["result"])
            self.assertNotIn("confirmation_token", page)
            published = [row["revision_id"] for row in page["items"]]
            for _ in range(len(targets)):
                if "confirmation_token" in page:
                    break
                page = self.approve_page("delete_preview", task, {
                    "preview_ref": page["result_id"], "continuation_token": page["continuation_token"]})
                published.extend(row["revision_id"] for row in page["items"])
            self.assertTrue(published == sorted(targets))
            self.assertIn("confirmation_token", page)
            out = self.send(self.mcp, "delete_confirm", request_id=new_id(),
                            confirmation_token=page["confirmation_token"])
            self.assertIsNone(self.envelope(out)["error"])
            self.assertIn("deletion_id", self.envelope(out)["result"])
            status_target = self.own("status fixture with prior delivery")
            for _ in range(8):
                self.send(self.mcp, "expand", revision=status_target)
            direct = self.send(self.mcp, "delete_preview", targets=[status_target], request_id=new_id())
            token = json.loads(direct["result"])["confirmation_token"]
            finished = self.send(self.mcp, "delete_confirm", request_id=new_id(), confirmation_token=token)
            self.assertIsNone(self.envelope(finished)["error"])
            identity = self.envelope(finished)["result"]["deletion_id"]
            task = word("status")
            status = self.send(self.mcp, "deletion_status", task_ref=task, deletion_id=identity, max_content=750)
            status_page = json.loads(status["result"])
            page_two = self.approve_page("deletion_status", task, {
                "deletion_id": identity, "continuation_token": status_page["continuation_token"]})
            def entries(body):
                return {(key, json.dumps(item, sort_keys=True))
                        for key in ("surfaces", "backups", "archive_staging", "unresolved_copies", "releases",
                                    "attestations") for item in body[key]}

            self.assertTrue(entries(status_page) and entries(page_two))
            self.assertFalse(entries(status_page).intersection(entries(page_two)))

    def test_F01_offer_approval_releases_all_pages_before_key_choice(self):
        label, task = word("shared"), word("offer")
        with patch.dict(delivery.CLASS_LIMITS, {"recall": 16_000}):
            first = self.create(key=label)
            for _ in range(11):
                self.create(key=label, choice={"reuse": first["key_id"]})
        fields_ = {"kind": "commitment", "key": label, "value": "offer fixture", "declarations": NONE}
        with patch.dict(delivery.CLASS_LIMITS, {"recall": 1200}), patch.object(delivery, "ENVELOPE_LIMIT", 2048):
            initial = self.send(self.mcp, "record_coordination", **fields_, request_id=new_id(), task_ref=task)
            offer = json.loads(initial["result"])["key_offer"]
            ref = offer["offer_id"]
            self.assertIsNotNone(offer["continuation_token"])
            completed = [item["revision_id"] for item in offer["similar_open_records"]]
            for _ in range(12):
                if offer["continuation_token"] is None:
                    break
                body = self.approve_page("record_coordination", task,
                                         {"offer_ref": ref, "continuation_token": offer["continuation_token"]})
                offer = body["key_offer"]
                completed.extend(item["revision_id"] for item in offer["similar_open_records"])
        self.assertIsNone(offer["continuation_token"])
        self.assertEqual(len(set(completed)), len(completed))
        self.assertEqual(len(completed), offer["total"])
        choice = self.send(self.mcp, "record_coordination", **fields_, request_id=new_id(), key_offer_ref=ref,
                           key_choice={"reuse": first["key_id"]})
        self.assertIsNone(self.envelope(choice)["error"])

    def test_F09_referent_lookup_keys_legacy_rows_in_background(self):
        from upms import referents

        alias = word("referent")
        target = self.put("independent target")
        legacy = self.note(text="legacy declaration", declarations=[
            {"kind": "referent", "mention": alias, "referent_ref": target}])["result"]["revision_id"]
        self.sql("UPDATE canonical.declaration SET mention_key = NULL WHERE revision_id = %s", (legacy,))
        caller, _ = self.caller_task("referent")
        committer = self.inst.committer
        with search.read_snapshot(committer.conninfo) as conn:
            self.assertEqual(search._declared_referents(conn, committer, caller, search.Request(alias), [self.scope]), {})
        marker = referents.backfill(committer, limit=1)
        self.assertIsNotNone(marker)
        self.assertIsNone(referents.backfill(committer, marker))
        with search.read_snapshot(committer.conninfo) as conn:
            resolved = search._declared_referents(conn, committer, caller, search.Request(alias), [self.scope])
        self.assertTrue(resolved == {(alias,): target})

    def test_F13_migration_owns_registry_as_upms_owner(self):
        self.assertEqual(self.sql("SELECT tableowner FROM pg_tables WHERE schemaname = 'canonical'"
                                  " AND tablename = 'retrieval_escalation'"), [("upms_owner",)])

    def test_F14_candidate_cap_preserves_position_and_continuation(self):
        needle = word()
        records = [self.put(needle) for _ in range(5)]
        self.build()
        floor, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id = %s", (records[-1],))[0]
        from upms import tokens
        minimum = tokens.issue(self.inst.server_key, kind="snapshot", tenant=self.tenant,
                               principal=self.ids["owner"], scopes=[self.scope], position=floor)
        with patch.object(search, "CANDIDATE_CAP", 2), self.one_block():
            env, answer, _ = self.search(query_text=needle, min_position=minimum)
        self.assertIsNone(env["error"])
        self.assertIn("candidate_cap", answer["coverage"]["execution"]["events"])
        self.assertIsNotNone(answer["continuation_token"])

    def test_F01_full_history_approval_can_step_down_at_the_same_row(self):
        first = self.own("small revision")
        later = self.applied("correct", first, replacement="wide history example " * 1600)["revision_id"]
        task = word("widelater")
        with patch.object(delivery, "ENVELOPE_LIMIT", 2048):
            args = {"logical_id": self.logical(first), "detail": "full"}
            first_page = self.send(self.mcp, "get_history", task_ref=task, **args)
            token = json.loads(first_page["result"])["continuation_token"]
            body = self.approve_page("get_history", task, {**args, "continuation_token": token})
        self.assertEqual(len(body["revisions"]), 1)
        self.assertTrue(body["revisions"][0]["revision_id"] == later)


class CheckpointProcessor(ReviewFixture):
    """A store of its own: the vectors of the test need a scope that owes no other index work."""

    def test_F07_checkpoint_text_obeys_processor_policy(self):
        task, needle = word("task"), word()
        self.put(needle)
        out = self.checkpoint({**fields(task), "objective": needle, "decision_refs": [], "obligation_refs": [],
                               "artifact_refs": [], "confirmed_work": []}, self.mcp, declarations=NONE)
        self.assertIsNone(out["error"])
        self.build()
        self.build(tier="A")

        def context():
            with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)) as vector, \
                    patch.object(search.similarity, "ready_scopes", lambda *args, **kwargs: {self.scope}), \
                    patch.object(overview, "time", SCAN_CLOCK):
                out = self.send(self.mcp, "get_context", task_ref=task)
            self.assertIsNone(self.envelope(out)["error"])
            return vector

        context().assert_called_once()              # an allowed processor gets the checkpoint's text
        original_processors = self.sql(
            "SELECT revision_no, eligible_processors::text FROM canonical.scope_config WHERE scope_id = %s",
            (self.scope,))
        for version, processors in original_processors:
            self.addCleanup(self.sql, "UPDATE canonical.scope_config SET eligible_processors = %s::jsonb"
                            " WHERE scope_id = %s AND revision_no = %s", (processors, self.scope, version))
        self.sql("UPDATE canonical.scope_config SET eligible_processors = '[]'::jsonb WHERE scope_id = %s",
                 (self.scope,))
        # A scope with a usable tier A, so that only the checkpoint's own policy keeps the model away (F-CT3-02).
        context().assert_not_called()


class PagingProjection(ReviewFixture):
    def test_F01_overview_context_and_discover_approvals_continue(self):
        needle = word()
        for i in range(12):
            revision = self.put(f"{needle} nearby fixture words {i}")
            self.sql("UPDATE canonical.span SET committed_at = %s WHERE revision_id = %s",
                     (f"2025-{i+1:02d}-15T12:00:00Z", revision))
        for operation, fields_, maximum in (
            ("get_overview", {"level": "L1", "detail": "index"}, 1550),
            ("get_context", {}, 1300),
            ("discover", {}, 850),          # the smallest page takes about 800, some ten more or less by its random names
        ):
            with self.subTest(operation=operation), patch.object(delivery, "ENVELOPE_LIMIT", 2048), \
                    patch.object(overview, "time", SCAN_CLOCK), patch.object(
                        search, "_query_vector", return_value=(None, "embedding_model", 0)):
                task = needle if operation == "get_context" else word("enumeration")
                initial = self.send(self.mcp, operation, task_ref=task, max_content=maximum, **fields_)
                self.assertIsNotNone(initial["result"], self.envelope(initial)["status"])
                first_page = json.loads(initial["result"])
                token = first_page["continuation_token"]
                self.assertIsNotNone(token)
                resumed = self.approve_page(operation, task, {**fields_, "continuation_token": token})
                if operation == "get_context":
                    first_rows = {row["revision_ref"] for row in first_page["retrieval"]["items"]}
                    next_rows = {row["revision_ref"] for row in resumed["retrieval"]["items"]}
                    first_rows.update(line["handle"] for line in first_page["lines"])
                    next_rows.update(line["handle"] for line in resumed["lines"])
                    self.assertTrue(first_rows and next_rows)
                    self.assertFalse(first_rows.intersection(next_rows))
                else:
                    rows = "counts" if operation == "discover" else "lines"
                    self.assertNotEqual(first_page[rows][0], resumed[rows][0])


class ContextQuery(ReviewFixture):
    def test_F11_context_matches_independent_text_and_excludes_all_task_checkpoints(self):
        needle, task = word(), word("task")
        independent = self.put(f"Investigating {needle}")
        checkpoints = []
        for phrase in ("fix", "diagnose"):
            checkpoint = {**fields(task), "objective": f"{word(phrase)} {needle} {word('qualifier')}",
                          "decision_refs": [], "obligation_refs": [], "artifact_refs": [], "confirmed_work": []}
            checkpoints.append(self.checkpoint(checkpoint, self.mcp, declarations=NONE)["result"]["revision_id"])
        hits = set()
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)), \
                patch.object(overview, "time", SCAN_CLOCK):
            args = {"task_ref": task, "detail": "index"}
            for _ in range(10):
                out = self.send(self.mcp, "get_context", **args)
                self.assertIsNone(self.envelope(out)["error"])
                page = json.loads(out["result"])
                hits.update(row["revision_ref"] for row in page["retrieval"]["items"])
                if page["continuation_token"] is None:
                    break
                args["continuation_token"] = page["continuation_token"]
            else:
                self.fail("context did not finish paging")
        self.assertIn(independent, hits)
        self.assertFalse(hits.intersection(checkpoints))
