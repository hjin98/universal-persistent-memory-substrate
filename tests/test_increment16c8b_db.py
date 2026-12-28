"""Increment 16c-8b cases at the serving and persistence boundaries."""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextvars import Context
from threading import Event
from time import monotonic
from unittest.mock import patch

import psycopg

from upms import delivery, search
from upms.ids import new_id

from . import test_backup, test_deletion, test_increment11e_db, test_increment16c5_db, test_increment16c6a_db
from . import test_increment16c6b_db, test_restore, test_restore_assembly
from .child_environment import ChildEnvironments
from .dbclock import InjectedClock
from .test_increment11a_db import word
from .test_recovery_log import cut_back
from .test_restore_assembly import released


class RetrievalCases(test_increment11e_db.RetrievalFixture):
    def setUp(self):
        super().setUp()
        for _ in range(32):
            pending, = self.sql("SELECT EXISTS (SELECT 1 FROM serving.a_cleanup WHERE tenant_id=%s"
                                " UNION ALL SELECT 1 FROM serving.a_rewrite WHERE tenant_id=%s)",
                                (self.tenant, self.tenant))[0]
            if not pending:
                return
            self.inst.purge.tick()
        self.fail("pending test fixture rewrites did not drain")

    def test_X16_key_atom_withholds_absence_over_coordination_and_unextracted_spans(self):
        key = self.create()
        missing = word()
        self.put("A fixture to publish in the structural tier.")
        self.build(tier="E2")
        self.put("A fixture entered after the structural publication.")
        self.build(tier="E1")
        self.build(tier="A")

        for target in (key["key_id"], missing):
            for route in ({"structural": ["key:" + target]}, {"lexical": "key:" + target}):
                with self.subTest(route=tuple(route)):
                    result, _ = self.visible_search(word(), routes=route,
                                                    consequence_class="explanation")
                    self.assertFalse(result["groups"]["exact"])
                    self.assertIsNone(result["absence"])
                    skipped = result["coverage"]["execution"]["skipped"]
                    self.assertTrue(any(p["reason"] == "structural_atom_not_evaluated" for p in skipped))
                    self.assertTrue(any(p["part"] == "E2 delta" and p["spans"] > 0 for p in skipped),
                                    "an unextracted span was treated as evaluated")

    def test_X31_i_named_key_path_and_issue_are_exact(self):
        key = self.create()
        path, issue = "src/fixture_example.py", "#36851"
        note = self.put(f"The task links {path} and {issue}.")
        self.build(tier="E2")
        result, _ = self.visible_search(f"{key['key_id']} {path} {issue}", consequence_class="explanation")
        self.assertEqual(set(result["groups"]["exact"]), {key["revision_id"], note})
        facts = {item["revision_ref"]: item["exact_facts"]["route_matches"] for item in result["items"]}
        self.assertIn("identifier", {fact["route"] for fact in facts[key["revision_id"]]})
        self.assertEqual({fact["structural"]["kind"] for fact in facts[note] if "structural" in fact}, {"path", "issue"})
        self.assertEqual(self.sql("SELECT compiler_version FROM canonical.plan WHERE plan_id = %s",
                                  (result["plan_ref"],)), [(search.COMPILER_VERSION,)])

    def test_X31_k_unavailable_segment_statistics_leave_total_unknown_not_estimated(self):
        from upms.errors import UpmsError
        from upms.index_jobs import APPEND

        needle = word()
        good = self.put(needle + " successful fixture #14312")
        self.build()
        unavailable = self.put(needle + " unavailable fixture")
        last = self.build(APPEND)
        self.build(tier="E2")
        read = self.jobs.read

        def read_with_loss(conn, span):
            if span.revision == unavailable:
                raise UpmsError("payload_unavailable", reason="not_published")
            return read(conn, span)

        def total(result):
            return result["coverage"]["execution"]["total"]["status"]

        baseline, _ = self.visible_search(needle)
        self.assertEqual(total(baseline), "exact")
        with patch.object(search, "CANDIDATE_CAP", 1):
            capped, _ = self.visible_search(needle)
        self.assertEqual(total(capped), "lower_bound")
        self.sql("UPDATE serving.e1_body SET statistics=NULL,postings=%s WHERE segment_id=%s",
                 (b"", last.identity))
        with patch.object(self.jobs, "read", side_effect=read_with_loss):
            partial, _ = self.visible_search(needle)
        self.assertEqual(total(partial), "unknown")
        self.assertTrue(partial["groups"]["exact"] == [good])
        skipped = partial["coverage"]["execution"]["skipped"]
        self.assertTrue(any(p["part"] == "E1 segment" and p["spans"] == 1 for p in skipped))
        self.assertTrue(any(p["reason"] == "statistics_unavailable" and p["spans"] == 1 for p in skipped))
        for args in ({"query_text": good}, {"query_text": "#14312", "routes": {"structural": ["issue:#14312"]}},
                     {"query_text": "I you"}, {"query_text": needle, "routes": {"lexical": "NOT " + needle}}):
            with self.subTest(route=tuple(args)):
                _, result, _ = self.search(**args)
                self.assertIn(total(result), {"exact", "lower_bound", "unknown"})

    def test_T62_translation_refused_without_release_or_processor_input(self):
        revision = self.put("A synthetic source for an unavailable operation.")
        self.embargo(revision)
        before = self.sql("SELECT count(*) FROM canonical.processing")
        with patch.object(search, "_query_vector", side_effect=AssertionError("unexpected processor input")):
            reply = self.call(self.mcp, "translate", revision=revision, language="zh-Hans")["result"]
        self.assertIn("envelope", reply)
        envelope = json.loads(reply["envelope"])
        self.assertEqual(envelope["error"], {"error": "unsupported_in_slice", "operation": "unknown"})
        self.assertEqual((reply["result"], reply["content"], reply["right_id"]), (None, None, None))
        self.assertEqual(self.sql("SELECT entry_kind, c_ref FROM canonical.release WHERE release_id = %s",
                                  (envelope["release_record_ref"],)), [("size_only", 0)])       # D4 §13.1
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.processing"), before)

    def test_Q4_4_hidden_statistics_cannot_reorder_two_readable_matches(self):
        left, right = "quokka", "ibexes"
        needle = left + " " + right
        second = self.put((right + " ") * 5 + left)
        first = self.put((left + " ") * 5 + right)
        self.build()
        baseline, _ = self.visible_search(needle)
        self.assertEqual(baseline["groups"]["exact"], [first, second])
        hidden = self.put((left + " ") * 120 + "hidden")
        self.embargo(hidden)
        self.build()
        after, _ = self.visible_search(needle)
        self.assertEqual(after["groups"]["exact"], [first, second])
        self.assertEqual(after["coverage"]["execution"]["total"], baseline["coverage"]["execution"]["total"])

    def test_CM8_spent_read_waits_at_account_hold(self):
        revision = self.put("Synthetic spent read marker.")
        self.inst.delivery.initial_allowance = 0
        reached = Event()
        self.inst.delivery.failpoints = fp = delivery.Failpoints(
            {"account.hold_commit": "hold"}, log=lambda _: reached.set())
        before = self.sql("SELECT count(*) FROM canonical.release")
        with ThreadPoolExecutor(max_workers=1) as pool:
            pending = pool.submit(self.call, self.mcp, "expand", revision=revision, task_ref="spent-read")
            try:
                self.assertTrue(reached.wait(10))
                self.assertFalse(pending.done())
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.release"), before)
            finally:
                fp.release("account.hold_commit")
            wire = pending.result(timeout=30)["result"]
        self.assertEqual(fp.fired, ["account.hold_commit"])
        self.assertIsNone(wire.get("content"))
        env = self.envelope(wire)
        self.assertEqual(env["bounds"]["task_remaining"], 0)
        self.assertEqual(self.sql("SELECT c_ref, g_ref, e_ref FROM canonical.release WHERE release_id = %s",
                                  (env["release_record_ref"],)), [(0, 0, self.sizer.count(wire["envelope"]))])

    def test_T60_serves_korean_fallback_and_und_union(self):
        from .fretrieval import F_MIX

        sentence = F_MIX[0]
        mixed = self.put(sentence.text, tuple((part.text, part.language, part.script) for part in sentence.parts))
        english = self.put("Confirm Kubernetes deployment.")
        korean = "설명을 확인합니다"
        fallback = self.put(korean, ((korean, "und", "Hang"),))
        self.build()
        answer, text = self.visible_search("확인합니다")
        self.assertIn(fallback, answer["groups"]["exact"])
        self.assertIsNone(answer["absence"])
        self.assertGreaterEqual(answer["coverage"]["processing"]["unprocessed"]["n_gram_only_spans"], 1)
        self.assertIn(korean, text)
        union, _ = self.visible_search("Kubernetes", alternatives=["확인합니다"])
        self.assertTrue({mixed, english, fallback} <= set(union["groups"]["exact"]))

    def test_T143_CAP_1_one_segment_stops_without_absence_or_page_limit(self):
        from types import SimpleNamespace
        from upms import index
        from upms.index_jobs import APPEND

        needle = word()
        self.put("The first synthetic test segment.")
        self.build()
        self.put("The second synthetic test segment.")
        last = self.build(APPEND)
        self.build(tier="A")
        complete, _ = self.visible_search(needle)
        self.assertEqual(complete["absence"], search.ABSENCE)
        clock = [0.0]
        decode = index.decode

        def after_summary(tenant, segment, part, *args, **kwargs):
            value = decode(tenant, segment, part, *args, **kwargs)
            if segment.tier == "E1" and segment.identity != last.identity and part == index.SUMMARY:
                clock[0] = 3.0
            return value

        with patch.object(search, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                patch.object(search, "WORK_BUDGET", 2.0), patch.object(index, "decode", after_summary):
            env, result, text = self.search(query_text=needle)
        self.assertEqual(env["status"], "budget_limited")
        self.assertIsNone(result["absence"])
        self.assertNotIn(search.ABSENCE, text)
        execution = result["coverage"]["execution"]
        self.assertNotIn("page_limit", execution["events"])
        self.assertEqual(execution["total"]["status"], "lower_bound")
        skipped = [part for part in execution["skipped"] if part["reason"] == "work_budget"]
        parts = [part for part in skipped if part["route"] == "query_text" and part["part"] == "E1 segment"]
        self.assertEqual([part["spans"] for part in parts], [1])

    def test_T160_every_search_item_line_carries_unassessed_support(self):
        needle = word()
        exact = self.put(needle + " fixture")
        proposed = self.put("Users reported a token refresh stall.")
        self.build()
        self.build(tier="A")
        server, out, _ = self.mcp_server()
        env, body, text = self.tool(server, out, "search", query_text=needle,
                                    semantic_text="Users reported a token refresh stall.",
                                    consequence_class="explanation")
        self.assertIsNone(env["error"])
        self.assertIn(exact, body["groups"]["exact"])
        self.assertTrue(any(row["revision_ref"] == proposed and "proposal_ref" in row for row in body["items"]))
        lines = [line for line in text.splitlines() if line.startswith(("[record ", "[similarity proposal "))]
        self.assertEqual(len(lines), len(body["items"]))
        self.assertTrue(all("support unassessed" in line for line in lines))
        for item in body["items"]:
            line = next(line for line in lines if item["revision_ref"] in line)
            self.assertIn("source classes " + ",".join(item["source_classes"]), line)
            attribution = item["attribution"]
            self.assertIn(f"{attribution['channel']} by {attribution['witness']}", line)

    def test_CM_6_every_read_reports_its_layer_with_room_and_none_without_allowance(self):
        from upms import overview
        from .test_overview import SCAN_CLOCK

        revision = self.put("Synthetic context layer fixture. " * 12)
        self.build()
        logical = self.logical(revision)
        server, out, _ = self.mcp_server()
        values = (
            ("search", {"query_text": "fixture"}, "index", ("index", "index", "index")),
            ("discover", {}, "index", ("index", "index", "index")),
            ("expand", {"revision": revision}, "excerpt", ("excerpt", "excerpt", "full")),
            ("get_evidence", {"item": revision}, "full", ("full", "full", "full")),
            ("get_context", {}, "excerpt", ("index", "excerpt", "excerpt")),
            ("get_overview", {}, "excerpt", ("index", "excerpt", "excerpt")),
            ("get_history", {"logical_id": logical}, "index", ("index", "excerpt", "full")),
            ("explain_access", {"target": revision}, "index", ("index", "index", "full")),
        )
        for operation, args, default, layers in values:
            for requested, expected in zip((None, "index", "excerpt", "full"), (default, *layers), strict=True):
                # A slow host must not expire the hub scan, whose partial page is always an index page.
                with self.subTest(operation=operation, requested=requested), patch.object(overview, "time", SCAN_CLOCK):
                    options = {} if requested is None else {"detail": requested}
                    envelope, payload, rendering = self.tool(server, out, operation, **args, **options)
                    self.assertIsNone(envelope["error"])
                    self.assertEqual(envelope["detail"], expected)
                    if operation == "get_history" and expected == "index":
                        self.assertNotIn("Synthetic context layer fixture.", rendering)
                        self.assertNotIn("Synthetic context layer fixture.", json.dumps(payload))
                    if operation == "search":
                        self.assertTrue(payload["items"])
                        self.assertTrue(all(self.sizer.count(item["excerpt"]) <= 40 for item in payload["items"]))
        # D4 §10.8 with Amendment 6 point 2 (D-216): a page of structure alone still serves its layer.
        for requested in ("index", "excerpt", "full"):
            envelope, payload, _ = self.tool(server, out, "search", query_text="fixture", detail=requested,
                                             filters={"kinds": ["coordination"]})
            self.assertEqual((payload["items"], envelope["sizes"]["content_ref"], envelope["detail"]), ([], 0, "index"))
            self.assertGreater(envelope["sizes"]["structure_ref"], 0)
        # The same mappings with nothing left for the task: the envelope alone, which names no layer.
        with patch.object(self.inst.delivery, "initial_allowance", 0), patch.object(overview, "time", SCAN_CLOCK):
            for operation, args, default, layers in values:
                for requested, expected in zip((None, "index", "excerpt", "full"), (default, *layers), strict=True):
                    with self.subTest(operation=operation, requested=requested, allowance=0):
                        options = {} if requested is None else {"detail": requested}
                        envelope, payload, rendering = self.tool(server, out, operation, **args, **options,
                                                                 task_ref="spent-" + operation)
                        self.assertEqual((envelope["error"], payload, rendering), (None, None, None))
                        self.assertEqual(envelope["bounds"]["task_remaining"], 0)
                        if operation == "explain_access" and envelope["result"] is not None:
                            # Its layer travels in the envelope: CM-6 names it, D-216 gives null to an
                            # envelope alone. Open; see the comment in ``Tap.call`` of 16c8c.
                            self.assertIn(envelope["detail"], (expected, None))
                        else:
                            self.assertEqual((envelope["status"], envelope["detail"]), ("budget_limited", None))

    def test_CM_1_zero_allowance_continuation_is_accounted_as_envelope(self):
        from upms import authz

        needle, task = word(), "search-continuation"
        for _ in range(3):
            self.put(needle + " fixture")
        self.build()
        server, out, conn = self.mcp_server()
        first, body, _ = self.tool(server, out, "search", query_text=needle, page_size=1, task_ref=task)
        token = body["continuation_token"]
        self.assertIsNotNone(token)
        task_key = self.inst.delivery.allowance(authz.Caller(self.ids["owner"], conn.session_id), task).task_key
        table = "canonical.task_allowance"
        where = "WHERE tenant_id=%s AND session_id=%s AND task_key=%s"
        binding = (self.tenant, conn.session_id, task_key)
        used, = self.sql("SELECT sum(c_ref + g_ref) FROM canonical.release " + where, binding)[0]
        self.assertEqual(used, first["sizes"]["content_ref"] + first["sizes"]["structure_ref"])
        self.sql(f"UPDATE {table} SET content_ref_tokens = %s {where}", (used + 1, *binding))
        short, payload, _ = self.tool(server, out, "search", continuation_token=token, task_ref=task, max_content=1)
        self.assertIsNone(payload)
        self.assertEqual(short["status"], "budget_limited")
        self.assertEqual(short["bounds"]["requested_limit"], 1)
        self.assertEqual(short["bounds"]["task_remaining"], 1)
        self.sql(f"UPDATE {table} SET content_ref_tokens = %s {where}", (used, *binding))
        empty, payload, rendered = self.tool(server, out, "search", continuation_token=token, task_ref=task)
        self.assertEqual((empty["status"], payload, rendered), ("budget_limited", None, None))
        self.assertEqual(empty["bounds"]["task_remaining"], 0)
        self.assertIsNone(empty["detail"])
        self.assertEqual(self.sql("SELECT c_ref, g_ref, task_key FROM canonical.release WHERE release_id=%s",
                                  (empty["release_record_ref"],)), [(0, 0, task_key)])

    def test_Q3_5_query_vector_is_request_local(self):
        import weakref

        self.put("Synthetic non-retained query vector subject.")
        self.build(tier="A")
        native = search._query_vector
        observed = []

        def observe(*args, **kwargs):
            vector, error, used = native(*args, **kwargs)
            self.assertIsNone(error)
            observed.append(weakref.ref(vector))
            return vector, error, used

        with patch.object(search, "_query_vector", observe):
            for _ in range(2):
                self.visible_search("query vector lifetime")
                self.assertTrue(all(ref() is None for ref in observed))
        self.assertEqual(len(observed), 2)

    def test_CH_1_each_changed_embedding_constituent_leaves_old_segments_unused(self):
        from dataclasses import replace
        from upms import embedding

        self.put("Synthetic versioned embedding source.")
        original = self.build(tier="A")
        incumbent = embedding.VERSIONS[1]
        changes = {"model_hash": "different", "tokenizer_hash": "different", "numeric": "float16",
                   "query_prefix": "other: ", "header": "other", "maximum": 255, "renderings": True}
        for field, value in changes.items():
            with self.subTest(field=field):
                revised = replace(incumbent, **{field: value})
                with patch.dict(embedding.VERSIONS, {1: revised}):
                    result, _ = self.visible_search("unrelated synthetic question")
                self.assertNotIn(original.identity, json.dumps(result["index_watermarks"]))
                self.assertFalse(result["groups"]["similarity_only"])
                self.assertEqual(result["coverage"]["execution"]["similarity"]["status"], "partial")
                self.assertTrue(any(part["part"] == "A" and part["reason"] == "a_unbuilt"
                                    for part in result["coverage"]["execution"]["skipped"]))

    def test_T159_seeded_discover_narrows_with_eligible_counts(self):
        from .fretrieval import f_env

        refs = [self.put(raw.decode()) for _, raw in f_env(limit=12)]
        hidden = refs.pop()
        self.embargo(hidden)
        ref = self.create()["revision_id"]
        self.build()
        server, out, _ = self.mcp_server()
        envelope, body, text = self.tool(server, out, "discover")
        self.assertIsNone(envelope["error"])
        self.assertEqual(body["similarity"], {"status": "not_evaluated", "reason": "no_query_text", "k": 0})
        self.assertEqual(body["hub_orientation"], {"served_by": "upms_get_overview"})
        self.assertIn("upms_get_overview", text)
        self.assertTrue(body["snapshot"])
        self.assertEqual(body["unknown_structure"]["unit"], "span")
        self.assertTrue(all(cell["count"]["unit"] == "record" for cell in body["counts"]))
        plan = body["plan_ref"]
        for narrowed in ({"kinds": ["event"]}, {"kinds": ["event"], "source_classes": ["A"]}):
            _, answer, _ = self.tool(server, out, "search", query_text="fixture", filters=narrowed,
                                     refines_plan=plan)
            self.assertTrue(answer)
            self.assertNotIn(hidden, answer["groups"]["exact"])
            cells = answer["coverage"]["execution"]["unexplored"]["cells"]
            self.assertTrue(any(cell["kind"] == "coordination" and cell["size"]["unit"] == "record" for cell in cells))
            plan = answer["plan_ref"]
        self.assertNotIn(ref, answer["groups"]["exact"])

    def test_X3_restart_and_retry_preserve_the_uncertain_attempt_and_publish_the_new_manifest(self):
        self.put("Crash and restart embedding sentinel.")
        failpoint = delivery.Failpoints({"processing.after_input_before_outcome": "fail"})
        self.inst.failpoints = failpoint
        staged = []
        with self.assertRaises(delivery._Injected):
            self.build(tier="A", before_publish=lambda segment: staged.append(segment.identity))
        self.assertEqual(failpoint.fired, ["processing.after_input_before_outcome"])
        original, = staged
        self.restart()
        retry = self.build(tier="A")
        self.assertNotEqual(original, retry.identity)
        entries = self.sql("SELECT revision_id,input_manifest_ref,outcome,completed_at,output_ref"
                           " FROM canonical.processing WHERE revision_id = ANY(%s) OR output_ref=%s",
                           ([original, retry.identity], retry.identity))
        attempts = {row[0]: row[1:] for row in entries if row[0] in (original, retry.identity)}
        self.assertEqual(attempts[original][1:], ("uncertain", None, None))
        self.assertEqual(attempts[retry.identity][1:], ("uncertain", None, None))
        self.assertNotEqual(attempts[original][0], attempts[retry.identity][0])
        completion, = [row for row in entries if row[4] == retry.identity]
        self.assertEqual(completion[1:3], (attempts[retry.identity][0], "completed"))
        self.assertIsNotNone(completion[3])

    def _x5_fanout(self):
        from .test_session_capture import NONE

        needle = word()
        source = self.own("Replaceable evidence for this bounded fan-out.")
        authored = self.own("Independent authored observation", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": source}])
        generated = set()
        for _ in range(5):
            out = self.send(self.mcp, "add_rendering", request_id=new_id(), of_revision=source, of_span=0,
                            edits=[{"insert_at": 0, "text": needle + " ", "link_ref": source,
                                    "basis": "Synthetic rendering witness."}], declarations=NONE)
            generated.add(self.envelope(out)["result"]["revision_id"])
        self.build()
        self.build(tier="E2")
        self.build(tier="A")
        before, _ = self.visible_search(needle, consequence_class="decision_basis")
        self.assertTrue(generated <= set(before["groups"]["exact"]))
        return source, authored, generated, needle

    def test_X5_correction_hides_renderings_beyond_the_walk_bound(self):
        from upms import graph

        source, authored, generated, needle = self._x5_fanout()
        with patch.object(graph, "NODES", 4):
            evidence = self.inspect("get_evidence", item=source)["evidence"]
            self.assertIn({"kind": "ancestry_coverage", "state": "truncated"}, evidence)
            replacement = self.applied("correct", source, conn=self.owner, replacement="New evidence.")
            self.assertIsNotNone(replacement["revision_id"])
            after, text = self.visible_search(needle, consequence_class="decision_basis")
            self.assertFalse({source, *generated} & {item["revision_ref"] for item in after["items"]})
            self.assertNotIn(needle, text)
            self.assertIn("Independent authored observation", self.expand(revision=authored)["content"])

    def test_T145_a_new_key_releases_nothing_past_a_barrier_or_a_removed_right(self):
        """D4 §§9.6, 13.2: the keys have less than 15 s left when a structural search begins, so it takes new ones.
        A deletion, an embargo or a narrowed grant that commits while it reads holds."""
        self.removed_in_a_search(at_release=False)

    def test_T145_a_removal_after_the_last_read_holds_at_the_release(self):
        """D4 §13.2: the change commits when the answer is assembled and no key is asked for again."""
        self.removed_in_a_search(at_release=True)

    def removed_in_a_search(self, at_release):
        import time

        from upms import bootstrap, index, release

        def remove_read():
            applied = self.ok(self.owner, "set_session_grant", request_id=new_id(), session_id=self.mcp.session_id,
                              expected_revision=0, grant={**bootstrap.DEFAULT_SESSION_GRANT, "read": False})
            self.assertEqual(applied["outcome"], "committed")

        issue = "#4716" if at_release else "#4713"                  # the tests of a class share the store
        notes = kept, embargoed, deleted = [self.put(f"The {name} note on synthetic issue {issue}.")
                                            for name in ("first", "second", "third")]
        self.build()
        self.build(tier="E2")
        committer, decode, unwrap = self.inst.committer, index.decode, self.inst.kms.unwrap
        commit = release.commit
        request = new_id()

        def delete():
            """It holds at once. Its confirmation waits for this search, which has opened what it removes (§13.2)."""
            token = self.preview([deleted], self.owner)[0]
            blocked = Context().run(self.call, self.owner, "delete_confirm", confirmation_token=token, request_id=request)
            self.assertEqual(blocked, {"id": 7, "error": "barrier_deadline_failed"})
            confirmed.append(token)

        confirmed = []
        for change, readable in ((None, set(notes)), (lambda: self.embargo(embargoed), {kept, deleted}),
                                 (delete, {kept}), (remove_read, set())):
            with self.subTest(readable=len(readable)):
                skew, renewed, changes = [0.0], [], []

                def clock():
                    return time.monotonic() + skew[0]

                def change_once(tenant, segment, kind, key, sealed):
                    value = decode(tenant, segment, kind, key, sealed)
                    if (segment.tier, kind) == ("E2", index.POSTINGS) and changes and not at_release:
                        changes.pop()()
                    return value

                def change_before(*args, **kwargs):
                    if at_release and changes:
                        changes.pop()()
                    return commit(*args, **kwargs)

                def observe(*args):
                    if skew[0]:
                        renewed.append(args)
                    return unwrap(*args)

                with (patch.object(committer.key_cache, "clock", clock), patch.object(self.jobs, "clock", clock),
                      patch.object(self.jobs.segment_cache, "clock", clock), patch.object(index, "decode", change_once),
                      patch.object(self.inst.kms, "unwrap", observe), patch.object(release, "commit", change_before)):
                    self.search(query_text=issue, routes={"structural": ["issue:" + issue]}, filters={"kinds": ["event"]})
                    changes[:], skew[0] = [change or (lambda: None)], 50.0
                    envelope, answer, text = self.search(query_text=issue, routes={"structural": ["issue:" + issue]},
                                                         filters={"kinds": ["event"]})
                self.assertTrue(renewed and not changes, "no key was near its end, or none was asked for anew")
                self.assertIsNone(envelope["error"])
                self.assertEqual(set(answer["groups"]["exact"]), readable)
                for revision in set(notes) - readable:
                    self.assertNotIn(revision, json.dumps(answer) + text)
                if confirmed:
                    self.assertIsNone(self.envelope(self.confirm(confirmed.pop(), self.owner, request))["error"])

    def test_p55b_a_search_whose_time_ends_asks_for_no_key_and_is_refused(self):
        """D4 §15 (Amendment 15), U1 and U7: every key and copy of one request has its one deadline, and an answer that
        was not finished before it is not sent, whatever it says that it lacks."""
        import time

        from upms import index

        note = self.put("A note on synthetic issue #4799.")
        self.build()
        self.build(tier="E2")
        committer, decode, unwrap = self.inst.committer, index.decode, self.inst.kms.unwrap
        skew, late = [0.0], []

        def end_the_request(tenant, segment, kind, key, sealed):
            value = decode(tenant, segment, kind, key, sealed)
            if (segment.tier, kind) == ("E2", index.POSTINGS):
                skew[0] = 60.0
            return value

        def observe(*args):
            late.extend([args] if skew[0] else [])
            return unwrap(*args)

        def clock():
            return time.monotonic() + skew[0]

        with (patch.object(committer.key_cache, "clock", clock), patch.object(self.jobs, "clock", clock),
              patch.object(self.jobs.segment_cache, "clock", clock), patch.object(index, "decode", end_the_request),
              patch.object(self.inst.kms, "unwrap", observe)):
            envelope, answer, text = self.search(query_text="#4799", routes={"structural": ["issue:#4799"]},
                                                 filters={"kinds": ["event"]})
        self.assertEqual((skew, late), ([60.0], []))
        self.assertEqual((envelope["error"], answer, text),
                         ({"error": "payload_unavailable", "reason": "key_deadline"}, None, None))
        envelope, answer, _ = self.search(query_text="#4799", routes={"structural": ["issue:#4799"]},
                                          filters={"kinds": ["event"]})
        self.assertIsNone(envelope["error"])
        self.assertIn(note, answer["groups"]["exact"])

    def test_X5_deletion_hides_renderings_beyond_the_walk_bound_with_stale_indexes(self):
        from upms import graph
        from .key_cache_build import segments

        source, authored, generated, needle = self._x5_fanout()
        catalog = "SELECT segment_id FROM canonical.segment WHERE tenant_id=%s AND state='published' ORDER BY segment_id"
        pinned = self.sql(catalog, (self.tenant,))
        self.assertTrue(segments(self.jobs.segment_cache), "no decrypted vector copy was used before deletion")
        with patch.object(graph, "NODES", 4):
            evidence = self.inspect("get_evidence", item=source)["evidence"]
            self.assertIn({"kind": "ancestry_coverage", "state": "truncated"}, evidence)
            deleted = self.drop([source], self.owner)
            self.assertEqual(self.status(deleted["deletion_id"])["state"], "serving_blocked")
            self.assertTrue(self.sql(catalog, (self.tenant,)) == pinned, "the stale index set was rewritten")
            answer, text = self.visible_search(needle, consequence_class="decision_basis")
            self.assertFalse({source, *generated} & {item["revision_ref"] for item in answer["items"]})
            self.assertFalse(needle in text, "the released answer includes the withdrawn rendering")
            self.assertIn("Independent authored observation", self.expand(revision=authored)["content"])
            covered = {ref for ref, in self.sql(
                "SELECT logical_or_revision_id FROM canonical.tombstone WHERE tenant_id=%s", (self.tenant,))}
            self.assertTrue({source, *generated} <= covered, "the barrier missed a dependent beyond the frontier")

    def test_T155_every_live_tier_drops_the_deleted_fixture(self):
        from upms import embedding, index, reads

        needle = word()
        source = self.put(f"{needle} #919929")
        kept = self.put("Independent retained fixture #918929")
        self.build()
        self.build(tier="E2")
        self.build(tier="A")
        receipt = self.drop([source], self.owner)
        identity = receipt["deletion_id"]
        self.assertTrue(self.status(identity)["state"] == "serving_blocked")
        for number in range(4):
            self.put(f"Capture tick {number} after the deletion.")
            self.inst.purge.tick()
            self.assertNotIn(source, self.visible_search(needle)[0]["groups"]["exact"])
        self.finish_purge(identity)
        with reads.read_snapshot(self.core_dsn) as conn:
            for tier in ("E1", "E2"):
                members = set()
                for segment in index.published(conn, self.tenant, self.scope, tier):
                    sealed, = conn.execute(f"SELECT postings FROM serving.{tier.lower()}_body WHERE segment_id=%s",
                                           (segment.identity,)).fetchone()
                    key = self.jobs.index_key(conn, self.scope, segment.key_version).use(self.jobs.clock)
                    postings = index.decode(self.tenant, segment, index.POSTINGS, key, sealed)
                    members.update(entry[0] for entries in postings.values() for entry in entries)
                self.assertIn(kept, members)
                self.assertNotIn(source, members)
        self.assertIn(kept, {row.revision for row, _ in self.rows(embedding.SERVED, physical=True)})
        self.assertNotIn(source, {row.revision for row, _ in self.rows(embedding.SERVED, physical=True)})

    def test_X7_continuation_rejects_altered_token_plan_and_snapshot_floor(self):
        import base64
        from upms import tokens

        needle = word()
        for _ in range(3):
            self.put(needle + " paged fixture")
        self.build()
        first, _ = self.visible_search(needle, page_size=1)
        continuation = first["continuation_token"]
        prefix, ciphertext = continuation.split(".", 1)
        raw = bytearray(base64.urlsafe_b64decode(ciphertext + "=" * (-len(ciphertext) % 4)))
        self.assertIsNotNone(continuation)
        for at in (0, len(raw) // 2, -1):
            changed = bytearray(raw)
            changed[at] ^= 1
            flipped = prefix + "." + base64.urlsafe_b64encode(changed).decode().rstrip("=")
            self.assertEqual(self.refusal(continuation_token=flipped),
                             {"error": "position_unsatisfied", "reason": "token"})
        self.put("A post-window fixture.")
        other, _ = self.visible_search(word())
        for plan in (first["plan_ref"], other["plan_ref"]):
            with self.subTest(same_plan=plan == first["plan_ref"]):
                self.assertEqual(self.refusal(continuation_token=continuation, plan_ref=plan),
                                 {"error": "plan_invalid", "reason": "plan_ref"})
        restart = self.refusal(continuation_token=continuation, min_position=other["snapshot_position"])
        self.assertEqual(restart["reason"], "restart_required")
        env, next_page, _ = self.search(continuation_token=continuation)
        self.assertIsNone(env["error"])
        self.assertTrue(set(first["groups"]["exact"]).isdisjoint(next_page["groups"]["exact"]))
        before, after = (tokens.verify(self.inst.server_key, page["snapshot_position"], kind="snapshot",
                                       tenant=self.tenant, principal=self.ids["owner"]).position
                         for page in (first, next_page))
        self.assertEqual(after, before)
        reached = tokens.verify(self.inst.server_key, restart["reached"], kind="snapshot",
                                tenant=self.tenant, principal=self.ids["owner"])
        self.assertEqual(reached.position, before)

    def test_X7_each_reached_refusal_fits_the_reference_token_envelope(self):
        from upms import index, tokens

        needle = word()
        for _ in range(3):
            self.put(needle + " synthetic position fixture")
        self.build()
        first, _ = self.visible_search(needle, page_size=1)
        self.put("A later synthetic position fixture.")
        later, _ = self.visible_search(needle)
        claims = {"kind": "snapshot", "tenant": self.tenant, "principal": self.ids["owner"]}
        floor = tokens.verify(self.inst.server_key, later["snapshot_position"], **claims)
        ahead = tokens.issue(self.inst.server_key, **claims, scopes=list(floor.scopes),
                             position=floor.position + 10_000)
        prior = tokens.verify(self.inst.server_key, first["snapshot_position"], **claims)
        self.assertEqual(len(prior.scopes), 1)
        snapshot = index.Snapshot

        def stop_population(*args, **kwargs):
            return snapshot(*args, **{**kwargs, "stop": lambda: "work_budget"})

        observed = set()
        cases = (
            ("continuation", {"continuation_token": first["continuation_token"],
                              "min_position": later["snapshot_position"]}, prior.position),
            ("request floor", {"query_text": needle, "min_position": ahead}, None),
            ("execution floor", {"query_text": needle, "min_position": later["snapshot_position"]}, 0),
        )
        for site, args, expected in cases:
            with self.subTest(site=site):
                for _ in range(8):
                    with patch.object(index, "Snapshot", side_effect=(
                            stop_population if site == "execution floor" else snapshot)) as population:
                        reply = self.send(self.mcp, "search", **args)
                    envelope = self.envelope(reply)
                    self.assertIsNone(reply["result"])
                    self.assertEqual(envelope["error"]["error"], "position_unsatisfied")
                    self.assertEqual(bool(population.called), site == "execution floor")
                    count = self.sizer.count(reply["envelope"])
                    self.assertEqual(envelope["sizes"]["envelope_ref"], count)
                    self.assertLessEqual(count, delivery.ENVELOPE_LIMIT)
                    token = envelope["error"]["reached"]
                    # Ciphertext token counts vary with the nonce. Reserve one token per ASCII
                    # byte, keeping the assertion independent of a fortunate wire sample.
                    prefix, suffix = reply["envelope"].split(token)
                    reserved = self.sizer.count(prefix) + len(token.encode("ascii")) + self.sizer.count(suffix)
                    self.assertLessEqual(reserved, delivery.ENVELOPE_LIMIT)
                    reached = tokens.verify(self.inst.server_key, token, **claims)
                    self.assertEqual(reached.scopes, prior.scopes)
                    if expected is not None:
                        self.assertEqual(reached.position, expected)
                    observed.add(token)
        self.assertEqual(len(observed), 24)

    def test_Q4_6_hidden_duplicate_reveals_only_equality_and_quota_can_be_retried(self):
        label = "unique duplicate " + word()
        hidden = self.create(key=label)
        self.embargo(hidden["key_id"])
        self.embargo(hidden["revision_id"])
        args, offer = self.offer(key=label)
        self.assertNotIn(hidden["key_id"], json.dumps(offer))
        self.assertNotIn(hidden["revision_id"], json.dumps(offer))
        refusal = self.write(args, offer, {"new": {"label": label, "language": "en"}})
        self.assertEqual(refusal["error"], {"error": "revision_conflict", "reason": "duplicate_key"})
        target = self.direct("Quota recovery fixture.")
        query = "UPDATE canonical.scope_config SET quota_bytes=%s WHERE scope_id=%s"
        original, = self.sql("SELECT max(quota_bytes) FROM canonical.scope_config WHERE scope_id=%s",
                             (self.scope,))[0]
        self.addCleanup(self.sql, query, (original, self.scope))
        used, = self.sql("SELECT sum(payload_bytes) FROM canonical.event WHERE tenant_id=%s", (self.tenant,))[0]
        self.sql(query, (used, self.scope))
        change = "A new synthetic correction after raising the quota."
        denied = self.mutate("correct", target, replacement=change, conn=self.owner)
        self.assertEqual(denied["error"], {"error": "quota_exceeded"})
        self.sql(query, (original, self.scope))
        result = self.applied("correct", target, replacement=change, conn=self.owner)
        self.assertIn(change, self.expand(revision=result["revision_id"])["content"])

    def test_E1_TE01_content_ancestry_and_permissions_are_separate_and_no_standing_is_stored(self):
        original_text = "Synthetic immutable authored observation."
        original = self.own(original_text)
        coordination = self.create()["revision_id"]
        initial = self.sql("SELECT entries FROM canonical.permission_revision"
                           " WHERE scope_id=%s AND revision_no=1", (self.scope,))
        self.assertEqual(initial, [([{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "----"}],)])
        before, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (original,))[0]
        derived = self.applied_rendering(original)
        after, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (original,))[0]
        self.assertEqual(before, after)
        self.assertIn(original_text, self.expand(revision=original, detail="full")["content"])
        self.assertEqual(self.sql("SELECT of_revision FROM canonical.rendering WHERE revision_id=%s", (derived,)),
                         [(original,)])
        self.assertTrue(self.sql("SELECT 1 FROM canonical.ancestry_edge WHERE child_revision=%s AND parent_ref=%s",
                                 (derived, original)))
        self.assertTrue(self.sql("SELECT 1 FROM canonical.coordination WHERE revision_id=%s", (coordination,)))
        self.assertEqual(self.sql("SELECT table_name FROM information_schema.columns"
                                  " WHERE table_schema='canonical' AND column_name LIKE %s", ("standing%",)), [])
        self.assertFalse(any(item["standing_ref"] is not None
                             for item in self.visible_search("immutable authored observation")[0]["items"]))

    def test_X30_owner_explain_capture_and_status_expose_control_fields(self):
        from upms import capture

        raw, _ = self.direct_cli(["explain-capture"], operation="explain_capture")
        explained = json.loads(raw)
        self.assertEqual(explained["categories"], sorted(capture.NEVER_STORE))
        tracked = self.direct("Synthetic tracked status fixture.")
        self.build()
        receipt = self.drop({"scope": self.scope}, self.owner)
        self.assertEqual(receipt["status"], "scheduled")
        status = self.ok(self.owner, "status")
        self.assertTrue(any(row["deletion_id"] == receipt["deletion_id"] for row in status["scheduled_deletions"]))
        self.assertTrue(all(isinstance(status["queue_depth"][field], int) for field in ("index", "explicit_rebuilds")))
        self.assertTrue(any(row["retained_payload_bytes"] >= len("Synthetic tracked status fixture.")
                            for row in status["storage_growth_by_month"]))
        self.assertTrue(self.inst.store.exists(tracked))

    def test_X30_retraction_is_visible_on_the_decision_in_search_and_on_its_basis_in_history(self):
        needle = word()
        source = self.own(needle + " synthetic basis to be retracted.")
        decision = self.create(kind="decision", value=needle + " synthetic decision",
                               decision=self.decision([source]))["revision_id"]
        self.build()
        before, _ = self.visible_search(needle, consequence_class="explanation")
        self.assertIn(source, before["groups"]["exact"])
        label = "cites a withdrawn record"
        self.assertNotIn(label, next(i for i in before["items"] if i["revision_ref"] == decision)["decision"]["labels"])
        withdrawn = self.applied("correct", source, retraction=True)
        after, rendered = self.visible_search(needle, consequence_class="explanation")
        self.assertNotIn(source, after["groups"]["exact"])
        self.assertIn(label, next(i for i in after["items"] if i["revision_ref"] == decision)["decision"]["labels"])
        self.assertIn(label, rendered)
        history = self.revisions(source, detail="excerpt")
        self.assertTrue(any(control.get("mode") == "retraction" and control["control_id"] == withdrawn["control_id"]
                            for item in history for control in item["controls"]))


    def test_X20_recall_reports_estimate_and_unevaluated_work(self):
        from upms import escalation

        phrase = "Synthetic forecast too large for a recall request."
        self.put(phrase)
        self.build()
        estimate = {"work": 195, "engine_ms": 4_000, "internal_tokens": 32, "content_ref": 800}
        with patch.object(escalation, "estimate", return_value=estimate), \
                patch.dict(search.CLASS_CAPS, {"recall": (2.0, 2, 4_000)}):
            envelope, body, _ = self.search(query_text=phrase)
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertEqual(body["plan"]["admission"]["estimate"], estimate)
        self.assertTrue(any(part["route"] == "similarity" and part["reason"] == "internal_tokens"
                            for part in body["coverage"]["execution"]["skipped"]))

    def test_Q3_1_max_content_ten_holds_the_excerpt_and_structure_has_no_marker(self):
        marker = "Ω"
        content = "缓存 " + marker
        revision = self.put(content, ((content, "zh-Hans", "Hans"),))
        self.build()
        server, out, _ = self.mcp_server()
        (at,), = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id=%s", (revision,))
        args = {"query_text": "缓存", "filters": {"time": {"from": at.isoformat()}},
                "consequence_class": "orientation"}
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            env, body, text = self.tool(server, out, "search", **args, max_content=10)
        self.assertIsNone(env["error"])
        self.assertEqual(body["groups"]["exact"], [revision])
        item, = body["items"]
        excerpt = item.pop("excerpt")
        self.assertIn(marker, excerpt)
        self.assertEqual(env["sizes"]["content_ref"],
                         2 * self.sizer.count(json.dumps(excerpt, ensure_ascii=False)))
        self.assertLessEqual(env["sizes"]["content_ref"], 10)
        self.assertGreater(env["sizes"]["structure_ref"], 10)
        self.assertNotIn(marker, json.dumps(body, ensure_ascii=False))
        self.assertNotIn(marker, text.replace(excerpt, "", 1))

    def test_ORD_1_recorded_plan_and_release_have_no_ordering_key(self):
        needle = word()
        self.put(needle + " short")
        self.put(needle + " " + needle + " repeated")
        self.build()
        result, _ = self.visible_search(needle)
        tables = self.sql("SELECT table_schema, table_name, column_name FROM information_schema.columns"
                          " WHERE table_schema IN ('canonical','serving') AND column_name IN"
                          " ('ordering_key','order_key','bm25_score','rrf_score')")
        self.assertEqual(tables, [])
        for table, key, ref in (("plan", "plan_id", result["plan_ref"]),
                                ("release", "release_id", result["release_record_ref"])):
            row, = self.sql(f"SELECT to_jsonb(t) #- '{{sealed}}' FROM canonical.{table} t WHERE {key}=%s", (ref,))[0]
            self.assertFalse(any(f'"{field}"' in json.dumps(row)
                                 for field in ("ordering_key", "order_key", "bm25_score", "rrf_score")))

    def test_Q3_9_overview_and_context_continuations_debit_the_originating_task(self):
        from upms import authz, overview
        from .test_overview import SCAN_CLOCK

        for number in range(12):
            self.put(f"Continuation fixture {number}: synthetic content for paged hub and context reports.")
        server, out, conn = self.mcp_server()
        caller = authz.Caller(self.ids["owner"], conn.session_id)
        for operation, options in (("get_overview", {"level": "L1"}), ("get_context", {})):
            task = operation + "-s8b"
            with self.subTest(operation=operation), patch.object(overview, "time", SCAN_CLOCK):
                env, body, _ = self.tool(server, out, operation, detail="index", max_content=1100,
                                         task_ref=task, **options)
                token = body["continuation_token"]
                self.assertIsNotNone(token)
                self.assertLessEqual(env["sizes"]["envelope_ref"], 256)
                calls = [call["args"] for call in env["next_calls"] if "continuation_token" in call["args"]]
                if calls:
                    self.assertEqual(calls[0]["task_ref"], task)
                else:
                    self.assertGreater(env["next_calls_omitted"], 0)
                following = {"continuation_token": token, "task_ref": task, "detail": "index", "max_content": 1100,
                             **options}
                next_env, next_body, _ = self.tool(server, out, operation, **following)
                self.assertIsNone(next_env["error"])
                self.assertTrue(next_body)
                self.assertLessEqual(next_env["sizes"]["envelope_ref"], 256)
                task_key = self.inst.delivery.allowance(caller, task).task_key
                self.assertEqual(self.sql("SELECT task_key,c_ref FROM canonical.release WHERE release_id=%s",
                                          (next_env["release_record_ref"],)),
                                 [(task_key, next_env["sizes"]["content_ref"])])
                self.assertGreater(next_env["sizes"]["content_ref"], 0)

    def test_T17_tiny_mcp_read_bounds_and_decision_basis_class_limit(self):
        revision = self.put("Synthetic candidate with text to bound.")
        self.build()
        server, out, _ = self.mcp_server()
        for operation, args, limit in (
                ("search", {"query_text": "candidate", "consequence_class": "decision_basis"}, 8000),
                ("discover", {}, 1500),
                ("expand", {"revision": revision}, 4000),
                ("get_evidence", {"item": revision}, 4000),
                ("get_history", {"logical_id": self.logical(revision)}, 4000),
                ("get_context", {}, 1500),
                ("get_overview", {}, 1500),
                ("explain_access", {"target": revision}, 0)):
            with self.subTest(operation=operation):
                env, _, _ = self.tool(server, out, operation, max_content=1, task_ref="limits", **args)
                self.assertIsNone(env["error"])
                self.assertEqual(env["bounds"]["class_limit"], limit)
                self.assertEqual(env["bounds"]["requested_limit"], 1)
                self.assertEqual(env["sizes"]["content_ref"], 0)

    def test_ENC_1_h_date_quantity_and_code_have_protected_witnesses(self):
        values = {"date": "2031-03-15", "quantity": "123.4 m/s", "code": "Cache.reload"}
        content = "Measured 123.4 m/s on 2031-03-15 with `Cache.reload`."
        revision = self.put(content)
        self.build(tier="E2")
        from upms import e2, eq

        snapshot = self.snap()
        for kind, value in values.items():
            with self.subTest(kind=kind):
                actual = e2.lookup(snapshot, eq.Structural(kind, value), self.jobs)
                routes = actual.routes[revision, 0]
                self.assertEqual(len(routes), 1)
                route = routes[0]
                self.assertEqual(route["value"], value)
                start, end = route["match_range"]
                self.assertEqual(content.encode()[start:end].decode(), value)
                self.assertEqual(route["text"], content)
                self.same_as_reference(snapshot, eq.Structural(kind, value))

    def test_ENC_1_h_path_url_and_issue_have_protected_witnesses(self):
        from upms import e2, eq

        values = {"path": "src/upms/cache.py", "url": "https://example.test/notes/7", "issue": "#4182"}
        content = "See src/upms/cache.py and https://example.test/notes/7 for #4182 in this fixture."
        revision = self.put(content)
        self.put("See src/upms/cache.pyi and https://example.test/notes/71 for #41821 instead.")
        self.build(tier="E2")
        snapshot = self.snap()
        for kind, value in values.items():
            with self.subTest(kind=kind):
                actual = e2.lookup(snapshot, eq.Structural(kind, value), self.jobs)
                self.assertEqual(set(actual.routes), {(revision, 0)})
                route, = actual.routes[revision, 0]
                self.assertEqual((route["value"], route["text"]), (value, content))
                start, end = route["match_range"]
                self.assertEqual(content.encode()[start:end].decode(), value)
                self.same_as_reference(snapshot, eq.Structural(kind, value))

    def test_ENC_1_h_a_literal_key_id_finds_its_own_coordination_record(self):
        # D4 §10.3 step 10, R-44: structural atoms do not reach these records; the ID goes through §10.2.
        label, value = "owner of " + word(), "fixture duty " + word()
        record = self.create(key=label, value=value)
        other = self.create(key={"system": "tracker", "identifier": label}, value="another duty",
                            choice={"new": {"label": label, "language": "en"}})
        self.assertNotEqual(record["key_id"], other["key_id"])
        self.assertEqual(self.sql("SELECT key_ref FROM canonical.coordination WHERE revision_id = %s",
                                  (record["revision_id"],)), [(record["key_id"],)])
        result, _ = self.visible_search(record["key_id"])
        self.assertEqual(result["groups"]["exact"], [record["revision_id"]])
        # Similar records of the shared scope may follow in their own group.
        item, = [i for i in result["items"] if i["revision_ref"] == record["revision_id"]]
        self.assertEqual({i["revision_ref"] for i in result["items"]},
                         {record["revision_id"], *(ref.split(":")[0] for ref in result["groups"]["similarity_only"])})
        route, = item["exact_facts"]["route_matches"]
        self.assertEqual((route["route"], route["representation"]), ("identifier", "coordination"))
        sealed, = self.sql("SELECT sealed FROM canonical.coordination WHERE revision_id = %s",
                           (record["revision_id"],))[0]
        canonical = self.open_field(record["revision_id"], "coordination", sealed)
        self.assertEqual(canonical["value"], value)
        self.assertIn(canonical["value"], item["excerpt"])

    def test_ENC_1_e_partial_and_tight_a_cache_keep_the_same_search(self):
        from upms import reads, similarity
        from upms.index_jobs import APPEND
        from upms.segment_cache import SegmentCache
        from .key_cache_build import segments

        needle = word()
        first = self.put(needle + " synthetic vector in the first segment.")
        self.build()
        left = self.build(tier="A")
        second = self.put(needle + " synthetic vector in the second segment.")
        self.build(APPEND)
        right = self.build(APPEND, tier="A")
        published = {left.identity, right.identity}

        def read():
            answer, _ = self.visible_search(needle, consequence_class="explanation")
            self.assertTrue({first, second} <= set(answer["groups"]["exact"]))
            self.assertEqual(answer["coverage"]["execution"]["similarity"]["status"], "evaluated")
            return answer

        def loads(answer):
            return answer["plan"].get("timing", {}).get("segments_decrypted_on_demand", 0)

        cache = self.jobs.segment_cache
        control = read()
        entries = [row for row in segments(cache) if row["segment_id"] in published]
        self.assertEqual(len(entries), 2)
        bound = max(row["bytes"] for row in entries)
        self.assertEqual(loads(read()), 0)
        for capacity in (bound, 0):
            with self.subTest(has_room=bool(capacity)):
                limited = SegmentCache(self.jobs.clock, capacity)
                try:
                    with patch.object(self.jobs, "segment_cache", limited):
                        if capacity:
                            with reads.read_snapshot(self.core_dsn) as conn:
                                _, reason, rows = next(similarity.published_vectors(
                                    conn, self.jobs, self.scope, self.jobs.served, lambda _: True,
                                    covers=lambda segment: segment.identity == left.identity))
                                self.assertIsNone(reason)
                                self.assertTrue(list(rows))
                            self.assertEqual(len(segments(limited)), 1)
                        result = read()
                    self.assertEqual(result["groups"], control["groups"])
                    self.assertEqual(loads(result), 1 if capacity else 2)
                    self.assertLessEqual(sum(row["bytes"] for row in segments(limited)), capacity)
                finally:
                    limited.close()

    def test_CM_2_repeated_search_resends_after_restart_and_rechecks_current_tags(self):
        from dataclasses import replace
        from .test_session_capture import NONE

        session_key = "s8b-reuse-" + word()
        begin = {"integration": {"name": "codex", "build": "fixture"}, "session_key": session_key}

        def connect(**options):
            conn = self.connection("mcp")
            with patch.object(self.inst, "cfg", replace(self.inst.cfg, binding="per_session")):
                receipt = self.ok(conn, "session_open", request_id=new_id(), **{**begin, **options})
            self.assertEqual(receipt["outcome"], "committed")
            return conn

        conn = connect()
        marker = word()
        result = self.send(conn, "save_note", text=marker + " synthetic context.", marks=[],
                           declarations=NONE, request_id=new_id())
        revision = self.envelope(result)["result"]["revision_id"]
        self.build()
        resumed = connect()
        forked = connect(session_key="fork-" + word(), forked_from_key=session_key)
        self.assertEqual(resumed.session_id, conn.session_id)
        self.assertNotEqual(forked.session_id, conn.session_id)
        for call in (conn, conn, resumed, forked):
            env, body, rendered = self.search(call, query_text=marker, task_ref="refetch")
            self.assertIsNone(env["error"])
            self.assertIn(revision, body["groups"]["exact"])
            self.assertIn(marker, rendered)
        self.restart()
        self.owner = self.connection("cli")
        caller = connect()
        self.assertEqual(caller.session_id, conn.session_id)
        env, body, rendered = self.search(caller, query_text=marker, task_ref="refetch")
        self.assertIsNone(env["error"])
        self.assertIn(revision, body["groups"]["exact"])
        self.assertIn(marker, rendered)
        self.embargo(revision)
        env, body, rendered = self.search(caller, query_text=marker, task_ref="refetch")
        self.assertIsNone(env["error"])
        self.assertNotIn(revision, body["groups"]["exact"])
        self.assertNotIn(marker, rendered)



    def test_T149_a_source_is_sent_again_by_every_read_after_a_compaction_and_after_a_resume(self):
        """D4 §10.9, annex R9 item 4. A client that compacts its context tells UPMS nothing: to the product a
        compaction is the next call of the same session (D4 §4.3), and a resume is a new connection that gives
        the same session key. CM-2 asks the same after a fork, which is a session of its own in the parent's
        group, and after a restart of upmsd. That the real client keeps its key when it compacts is I-1, not shown here."""
        import io
        from dataclasses import replace

        from upms import mcp

        from .test_skeleton import FakeClient

        source = f"Exact source {word()}: the fixture was moved on Tuesday."
        revision = self.put(source)
        self.build()
        opened = {"integration": {"name": "codex", "build": "fixture"}, "session_key": "t149-" + word()}

        def connect(**options):
            conn, wire = self.connection("mcp"), io.BytesIO()
            with patch.object(self.inst, "cfg", replace(self.inst.cfg, binding="per_session")):
                self.ok(conn, "session_open", request_id=new_id(), **{**opened, **options})
            server = mcp.Server(FakeClient(self, conn), wire)
            server.session_id = conn.session_id
            return server, wire, conn.session_id

        reads = {("search", "index"): {"query_text": source}, ("expand", "excerpt"): {"revision": revision},
                 ("expand", "full"): {"revision": revision},
                 ("get_history", "full"): {"logical_id": self.logical(revision)}}
        live, sent = connect(), set()
        for moment in ("first", "compacted", "resumed", "forked", "restarted"):
            if moment == "restarted":
                self.restart()
                self.owner = self.connection("cli")
            fork = {"session_key": "t149-" + word(), "forked_from_key": opened["session_key"]}
            server, wire, session = (live if moment in ("first", "compacted") else
                                     connect(**fork if moment == "forked" else {}))
            for (operation, detail), args in reads.items():
                with self.subTest(moment=moment, operation=operation, detail=detail):
                    self.assertEqual(session == live[2], moment != "forked")
                    env, _, text = self.tool(server, wire, operation, detail=detail, task_ref="t149", **args)
                    self.assertEqual((env["error"], env["status"], env["detail"]), (None, "complete", detail))
                    self.assertIn(source, text)
                    self.assertNotIn(env["release_record_ref"], sent)
                    self.assertFalse([ref for ref in sent if ref in text], "an earlier release stands in the answer")
                    self.assertGreaterEqual(env["sizes"]["content_ref"], self.sizer.count(source))
                    self.assertIn(revision, self.release_row(env["release_record_ref"])[5])
                    sent.add(env["release_record_ref"])

    def test_X24_search_uses_the_memory_result_shape_and_resolvable_records(self):
        from .test_skeleton import COVERAGE_R4, EXACT_FACTS, ITEM_FIELDS, MEMORY_RESULT_TOP

        needle = word()
        revision = self.put(needle + " schema source.", ((needle + " schema source.", "und", "Latn"),))
        self.build()
        result, _ = self.visible_search(needle)
        self.assertFalse(set(MEMORY_RESULT_TOP) - result.keys())
        item = next(item for item in result["items"] if item["revision_ref"] == revision)
        self.assertFalse(set(ITEM_FIELDS) - item.keys())
        self.assertFalse(set(EXACT_FACTS) - item["exact_facts"].keys())
        self.assertTrue(all(fact["versions"]["analyzer"] for fact in item["exact_facts"]["route_matches"]))
        for name, fields in COVERAGE_R4.items():
            self.assertIn(name, result["coverage"])
            if fields:
                self.assertFalse(set(fields) - result["coverage"][name].keys())
        self.assertEqual(self.sql("SELECT plan_ref FROM canonical.release WHERE release_id=%s",
                                  (result["release_record_ref"],)), [(result["plan_ref"],)])
        self.assertEqual(self.sql("SELECT 1 FROM canonical.plan WHERE plan_id=%s", (result["plan_ref"],)), [(1,)])
        for field in ("modality", "act_state", "synthesis", "standing_ref"):
            self.assertIsNone(item[field])

    def test_Q4_5_restart_retains_the_latest_curator_language_tag(self):
        content = "配置缓存"
        source = self.put(content, ((content, "und", "Zyyy"),))
        for language in ("zh-Hans", "und", "zh"):
            result = self.applied("correct", source, conn=self.owner, language_tag={"span": 0, "tag": language})
            self.assertIsNotNone(result)
        self.restart()
        self.assertEqual(self.sql("SELECT language,script,analysis_generation,language_corrected"
                                  " FROM canonical.span WHERE revision_id=%s", (source,)), [("zh", "Hans", 3, True)])
        self.build()
        self.assertEqual(self.sql("SELECT language,analysis_generation FROM canonical.span WHERE revision_id=%s",
                                  (source,)), [("zh", 3)])

    def test_T97_monthly_retention_witness_uses_real_status_and_maintenance(self):
        from datetime import datetime, timezone

        month_rows = {}
        for month in range(1, 13):
            source = self.direct(f"Synthetic monthly control source, month {month}.")
            self.applied_rendering(source)
            reply = self.expand(revision=source)
            self.assertTrue(reply["content"])
            self.sql("UPDATE canonical.record SET committed_at=%s WHERE revision_id=%s",
                     (datetime(2004, month, 1, tzinfo=timezone.utc), source))
            month_rows[f"2004-{month:02d}"] = len(f"Synthetic monthly control source, month {month}.")
        queries = {
            "release": "SELECT release_id FROM canonical.release WHERE tenant_id=%s",
            "processing": "SELECT revision_id FROM canonical.processing WHERE tenant_id=%s",
            "ancestry": "SELECT child_revision,parent_ref,edge_kind FROM canonical.ancestry_edge WHERE tenant_id=%s",
            "tombstone": "SELECT logical_or_revision_id FROM canonical.tombstone WHERE tenant_id=%s",
        }
        deleted = self.direct("Synthetic tombstone retention fixture.")
        self.finish_purge(self.drop([deleted], self.owner)["deletion_id"])
        baseline = {kind: set(self.sql(query, (self.tenant,))) for kind, query in queries.items()}
        self.assertTrue(all(baseline.values()))
        self.build()
        for _ in range(4):
            self.inst.purge.tick()
        for kind, query in queries.items():
            self.assertTrue(baseline[kind] <= set(self.sql(query, (self.tenant,))), kind)
        rows = self.ok(self.owner, "status")["storage_growth_by_month"]
        self.assertEqual({row["month"]: row["retained_payload_bytes"] for row in rows
                          if row["month"] in month_rows}, month_rows)

    def test_Q4_2_open_archive_pin_keeps_the_unit_key_unwrappable(self):
        import psycopg
        from upms import archive, crypto

        text = "Synthetic payload that must survive an open pin."
        target = self.direct(text)
        self.direct("Independent retained archive pin companion.")
        cut, = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id=%s", (self.tenant,))[0]
        identity = archive.new_archive_id()
        lock = archive.pin_lock_key(identity)
        with psycopg.connect(self.core_dsn, autocommit=True) as session:
            session.execute("SELECT pg_advisory_lock(%s)", (lock,))
            session.execute("INSERT INTO upms_meta.archive_pin (archive_id,tenant_id,cut,lock_key,expires_at)"
                            " VALUES (%s,%s,%s,%s,clock_timestamp()+interval '1 hour')",
                            (identity, self.tenant, cut, lock))
            deletion_id = self.drop([target], self.owner)["deletion_id"]
            for _ in range(2):
                self.inst.purge.tick()
            self.assertEqual(self.state_of(deletion_id), "purging")
            key_id, version, wrapped, scope_key = self.sql(
                "SELECT key_id,key_version,wrapped_key,scope_key_ref FROM canonical.key_inventory"
                " WHERE subject_ref=%s AND key_kind='unit_data'", (target,))[0]
            key = self.inst.committer.kms.unwrap(scope_key, bytes(wrapped),
                                                 crypto.wrap_context(self.tenant, key_id, version, target))
            self.assertEqual(len(key), crypto.KEY_BYTES)
            self.assertTrue(self.inst.store.exists(target))
        self.finish_purge(deletion_id)
        self.assertFalse(self.inst.store.exists(target))



    def test_ENC_1_c_unavailable_index_key_withholds_lexical_and_structural_results(self):
        from upms import crypto

        needle = word()
        self.put(needle + " see issue #394251.")
        self.build()
        self.build(tier="E2")
        routes = {"structural": ["issue:#394251"]}
        baseline, _ = self.visible_search(needle, routes=routes)
        self.assertTrue(baseline["groups"]["exact"])
        key_id, version = self.sql("SELECT key_id,key_version FROM canonical.key_inventory WHERE subject_ref=%s"
                                   " AND key_kind='scope_index' AND state='live'", (self.scope,))[0]
        index_context = crypto.wrap_context(self.tenant, key_id, version, self.scope)
        unwrap = self.inst.kms.unwrap

        def unavailable(wrapper, wrapped, context):
            if context == index_context:
                raise crypto.KmsUnavailable("unavailable fixture")
            return unwrap(wrapper, wrapped, context)

        self.inst.committer.key_cache.drop_subject(self.scope)
        with patch.object(self.inst.kms, "unwrap", side_effect=unavailable):
            result, rendered = self.visible_search(needle, routes=routes)
        self.assertEqual(result["groups"]["exact"], [])
        self.assertIsNone(result["absence"])
        self.assertNotIn(needle, rendered)
        skipped = result["coverage"]["execution"]["skipped"]
        self.assertTrue(any(part["part"] == "E1" and part["reason"] == "index_key" for part in skipped))
        self.assertTrue(any(part["part"] == "E2" and part["reason"] == "index_key" for part in skipped))

    def test_TE02_small_projection_withholds_instead_of_dropping_status(self):
        row = self.create(kind="commitment", value="Synthetic commitment status fixture.")
        revision = row["revision_id"]
        self.assertIsNone(self.close_record(revision, to_status="fulfilled")["error"])
        server, out, _ = self.mcp_server()
        env, body, _ = self.tool(server, out, "expand", revision=revision, detail="excerpt")
        self.assertIsNone(env["error"])
        line, = body["lines"]
        self.assertEqual((line["kind"], line["status"]), ("commitment", "fulfilled"))
        env, body, rendered = self.tool(server, out, "expand", revision=revision, detail="excerpt", max_content=1)
        self.assertEqual((env["status"], body, rendered), ("budget_limited", None, None))

    def test_F1_man_tagged_derived_note_and_source_are_excluded_from_embedding_manifest(self):
        from .fretrieval import F_TAG

        source = self.put(F_TAG.text)
        note = self.own(F_TAG.note, declarations=[{"kind": "referent", "mention": "input", "referent_ref": source}])
        self.embargo(source)
        self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id=%s", (note,)), [([],)])
        self.embargo(note)
        for _ in range(16):
            self.inst.purge.tick()
            if not self.sql("SELECT 1 FROM serving.a_cleanup WHERE tenant_id=%s", (self.tenant,)):
                break
        self.put("Synthetic untagged positive embedding control.")
        attempt = self.build(tier="A")
        excluded, = self.sql("SELECT m.input_coverage -> 'excluded' FROM canonical.input_manifest m"
                             " JOIN canonical.processing p ON p.input_manifest_ref=m.manifest_id"
                             " WHERE p.revision_id=%s", (attempt.identity,))[0]
        reasons = {row["revision_id"]: row["reason"] for row in excluded}
        self.assertEqual({revision: reasons.get(revision) for revision in (source, note)},
                         {source: "processor_ineligible", note: "processor_ineligible"})



    def test_X16_similarity_proposes_at_most_fifty_of_fifty_four_eligible_chunks(self):
        first = self.put("Synthetic semantic match for an exhausted worker queue.")
        for _ in range(53):
            self.put("Synthetic semantic match for an exhausted worker queue.")
        self.build(tier="A")
        (start,), = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id=%s", (first,))
        env, result, _ = self.search(self.owner, query_text=word(), page_size=10,
                                     semantic_text="Synthetic semantic match for an exhausted worker queue.",
                                     filters={"time": {"from": start.isoformat()}})
        self.assertIsNone(env["error"])
        proposals = []
        for _ in range(12):
            self.assertEqual(result["groups"]["exact"], [])
            proposals.extend(result["groups"]["similarity_only"])
            continuation = result["continuation_token"]
            if continuation is None:
                break
            env, result, _ = self.search(self.owner, continuation_token=continuation)
            self.assertIsNone(env["error"])
        self.assertIsNone(continuation)
        self.assertEqual((len(proposals), len(set(proposals))), (50, 50))

    def test_RETRY_1a_changed_output_bound_reuses_the_committed_deletion(self):
        source = self.direct("Synthetic deletion confirmation retry fixture.")
        self.direct("Another live fixture.")
        token, _, _ = self.preview([source], self.owner)
        request = new_id()
        first = self.envelope(self.confirm(token, self.owner, request, max_content=1000))
        self.assertIsNone(first["error"])
        repeated = self.envelope(self.confirm(token, self.owner, request, max_content=0))
        self.assertIsNone(repeated["error"])
        self.assertTrue(repeated["result"]["replayed"])
        identity = first["result"]["deletion_id"]
        self.assertEqual(repeated["result"]["deletion_id"], identity)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE request_id=%s", (identity,)), [(1,)])
        self.finish_purge(identity)



    def test_Q4_6_abandoned_offer_vector_is_request_local(self):
        import weakref
        from upms import embedding

        label = "abandoned synthetic label " + word()
        seen = []
        compute = embedding.request_vector
        before = self.sql("SELECT (SELECT count(*) FROM serving.a_label),"
                          " (SELECT count(*) FROM canonical.key_registry_entry),"
                          " (SELECT count(*) FROM canonical.coordination),"
                          " (SELECT count(*) FROM canonical.processing)")

        def observe(*args, **kwargs):
            vector = compute(*args, **kwargs)
            seen.append(weakref.ref(vector))
            return vector

        with patch.object(embedding, "request_vector", observe):
            _, offered = self.offer(key=label)
        self.assertTrue(offered)
        self.assertEqual(len(seen), 1)
        self.assertIsNone(seen[0]())
        self.assertEqual(self.sql("SELECT (SELECT count(*) FROM serving.a_label),"
                                  " (SELECT count(*) FROM canonical.key_registry_entry),"
                                  " (SELECT count(*) FROM canonical.coordination),"
                                  " (SELECT count(*) FROM canonical.processing)"), before)
        self.assertFalse(any(label.encode() in bytes(row[0]) for row in self.sql(
            "SELECT sealed FROM canonical.result_record WHERE tenant_id=%s AND sealed IS NOT NULL", (self.tenant,))))


    def test_T17_concurrent_search_and_expand_share_the_content_and_structure_debit(self):
        from threading import Barrier
        from upms import authz

        needle = word()
        revision = self.put(needle + " synthetic shared allowance source")
        self.build()
        one, out_one, conn = self.mcp_server()
        two, out_two, peer = self.mcp_server()
        # Two authenticated transports consuming one session's allowance.
        peer.session_id = conn.session_id
        rendezvous = Barrier(2)
        task = "shared-accounting"

        def call(server, stream, operation, args):
            rendezvous.wait(timeout=10)
            return self.tool(server, stream, operation, task_ref=task, **args)[0]

        with ThreadPoolExecutor(max_workers=2) as pool:
            searching = pool.submit(call, one, out_one, "search", {"query_text": needle})
            expanding = pool.submit(call, two, out_two, "expand", {"revision": revision})
            results = [searching.result(timeout=30), expanding.result(timeout=30)]
        self.assertEqual([entry["error"] for entry in results], [None, None])
        self.assertGreater(results[0]["sizes"]["structure_ref"], 0)
        self.assertTrue(all(entry["sizes"]["content_ref"] > 0 for entry in results))
        spent = sum(entry["sizes"]["content_ref"] + entry["sizes"].get("structure_ref", 0) for entry in results)
        caller = authz.Caller(self.ids["owner"], conn.session_id)
        allowance = self.inst.delivery.allowance(caller, task)
        release_ids = [entry["release_record_ref"] for entry in results]
        self.assertEqual(self.sql("SELECT count(*),sum(c_ref+g_ref) FROM canonical.release"
                                  " WHERE task_key=%s AND release_id=ANY(%s)", (allowance.task_key, release_ids)),
                         [(2, spent)])
        env, _, _ = self.tool(one, out_one, "expand", revision=revision, task_ref=task, max_content=0)
        self.assertEqual(env["bounds"]["task_remaining"], allowance.initial - spent)



    def test_X31_m_content_alone_exhausts_the_task_budget_before_engine_time(self):
        from upms import escalation

        revision = self.put("Synthetic context debit fixture. " * 180)
        task = "content-first"
        estimate = {"work": 195, "engine_ms": 4_000, "internal_tokens": 32, "content_ref": 8_000}
        consumed = 0
        for _ in range(50):
            read = self.send(self.mcp, "expand", revision=revision, detail="full", task_ref=task)
            env = self.envelope(read)
            self.assertIsNone(env["error"])
            consumed += env["sizes"]["content_ref"]
            if 50_000 - consumed < estimate["content_ref"]:
                break
        self.assertGreater(consumed, 42_000)
        self.assertEqual(self.engine_used(self.mcp, task), 0)
        with patch.object(escalation, "estimate", return_value=estimate), patch.object(search, "WORK_BUDGET", 2):
            env, body, _ = self.search(query_text="synthetic owner forecast", task_ref=task,
                                       consequence_class="decision_basis")
        self.assertIsNone(body)
        self.assertEqual(env["error"]["error"], "escalation_required")
        self.assertEqual(env["error"]["estimate"], estimate)
        self.assertEqual(self.engine_used(self.mcp, task), 0)

    def test_X31_s_correction_history_shows_both_versions_and_claims_no_erasure(self):
        old_text = "Synthetic prior history observation."
        new_text = "Synthetic replacement history observation."
        original = self.direct(old_text)
        logical = self.logical(original)
        replacement = self.applied("correct", original, replacement=new_text, conn=self.owner)["revision_id"]
        reply = self.send(self.owner, "get_history", logical_id=logical, detail="full")
        data = json.loads(reply["result"])
        rows = {row["revision_id"]: row for row in data["revisions"]}
        self.assertEqual(rows[original]["status"], "corrected")
        self.assertEqual(rows[original]["text"], old_text)
        self.assertEqual(rows[replacement]["text"], new_text)
        self.assertIn(old_text, reply["content"])
        self.assertIn(new_text, reply["content"])
        self.assertNotIn("erased", reply["content"].lower())

    def test_X31_x_suppress_and_lift_retries_have_one_control_each(self):
        revision = self.own("Synthetic suppression and release fixture.")
        for operation in ("suppress", "lift_suppression"):
            request = new_id()
            first = self.mutate(operation, revision, request_id=request)
            retry = self.mutate(operation, revision, request_id=request)
            self.assertIsNone(first["error"])
            self.assertIsNone(retry["error"])
            self.assertEqual(first["result"]["control_id"], retry["result"]["control_id"])
            self.assertTrue(retry["result"]["replayed"])
        controls = self.sql("SELECT state FROM canonical.control WHERE control_kind='suppression'"
                            " AND target_refs ? %s ORDER BY commit_position", (revision,))
        self.assertEqual(controls, [("active",), ("lifted",)])



class ScopeKeyCases(test_increment11e_db.RetrievalFixture):
    second_scope = test_increment16c6a_db.CrossScope.second_scope

    def test_ENC_1_a_same_exact_term_has_different_protected_postings_by_scope(self):
        import hmac

        from upms import analyzer, capture, index, lang, lexical, reads

        other, peer = self.second_scope()  # Two principals only in the F-MULTI key fixture.
        needle = word()
        payload = f"The {needle} fixture is ready."
        home = self.put(payload)
        size = len(payload.encode())
        witness = (0, size, "A", lang.TaggedSpan(0, size, "en", "Latn", 1.0))
        with patch.object(capture, "spans_for", return_value=[witness]):
            written = capture.capture_direct(self.inst.committer, self.inst.store, principal=peer, scope=other,
                                             request_id=new_id(), text=payload.encode(),
                                             input_modes=[capture.ClassRun(0, size, "A")])
        self.assertEqual(written.outcome, "committed")
        away = written.result["revision_id"]
        home_segment = self.build()
        away_segment = self.builder().build(other, "rebuild")
        digests = []
        with reads.read_snapshot(self.core_dsn) as conn:
            for scope, segment, revision in ((self.scope, home_segment, home), (other, away_segment, away)):
                lease = self.jobs.index_key(conn, scope, segment.key_version)
                key = lease.use(self.jobs.clock)
                domain = f"{analyzer.VERSION}\0{analyzer.ORIGINAL}\0".encode("ascii")
                digest = hmac.digest(key, domain + needle.encode(), "sha256")[:16].hex()
                sealed, = conn.execute("SELECT postings FROM serving.e1_body WHERE segment_id=%s",
                                       (segment.identity,)).fetchone()
                postings = index.decode(self.tenant, segment, index.POSTINGS, key, sealed)
                self.assertTrue(any(row[0] == revision for row in postings[digest]))
                self.assertNotIn(needle, postings)
                digests.append(digest)
                checked = self.jobs.verify_against_reference(index.Snapshot(conn, self.tenant, scope),
                                                             lexical.Term(needle), "en")
                self.assertEqual(checked.outcome, "agreement")
                self.assertTrue(set(checked.execution.matches) == {(revision, 0)})
        self.assertTrue(digests[0] != digests[1], "two scopes share a keyed posting")
        answer, _ = self.visible_search(needle)
        self.assertTrue(set(answer["groups"]["exact"]) == {home, away})


class IndexSequenceCases(test_deletion.DeletionFixture):
    quota_bytes = 64 << 30          # F-ENV holds 10 GiB

    def test_T145_e2_issue_agrees_with_a_nearly_expired_index_lease(self):
        from contextlib import contextmanager

        from upms import crypto, eq, index, lexical
        from upms.errors import UpmsError
        from upms.index_jobs import APPEND

        first = self.put("Review synthetic issue #4711.")
        self.build()
        first_segment = self.build(tier="E2")
        second = self.put("Also review synthetic issue #4711.")
        self.build(APPEND, tier="E2")
        snapshot = self.snap({(first, 0), (second, 0)})
        now = 1.0
        near_expiry = now + crypto.KEY_CACHE_SECONDS - 0.0005
        decode = index.decode
        statement_deadline = lexical.statement_deadline

        def clock():
            return now

        def after_first_body(tenant, segment, kind, key, sealed):
            nonlocal now
            result = decode(tenant, segment, kind, key, sealed)
            if segment.identity == first_segment.identity and kind == index.POSTINGS:
                now = near_expiry
            return result

        for phase in ("checkout", "retained lease", "inside statement gate"):
            with self.subTest(phase=phase):
                now = 1.0
                cache = crypto.KeyCache(clock)
                self.addCleanup(cache.close)
                body = after_first_body if phase == "retained lease" else decode
                deadlines = []

                @contextmanager
                def at_gate(conn, deadline, clock):
                    nonlocal now
                    if phase == "inside statement gate" and now == 1.0:
                        now = near_expiry
                    try:
                        with statement_deadline(conn, deadline, clock):
                            yield
                    except UpmsError as error:
                        if error.fields.get("reason") == "key_deadline":
                            deadlines.append("key_deadline")
                        raise

                predicate = eq.Structural("issue", "#4711")
                with (patch.object(self.inst.committer, "key_cache", cache), patch.object(self.jobs, "clock", clock),
                      patch.object(index, "decode", body), patch.object(lexical, "statement_deadline", at_gate)):
                    self.jobs.index_key(snapshot.conn, self.scope, first_segment.key_version)
                    if phase == "checkout":
                        now = near_expiry
                    with cache.attempt():
                        found = self.jobs.evaluate(snapshot, snapshot.compile(predicate, "en"))
                both = {(first, 0), (second, 0)}
                if phase == "checkout":             # the work begins with a key of its own (Amendment 15)
                    self.assertEqual((found.matches.keys(), found.unevaluated_spans, deadlines), (both, set(), []))
                else:
                    self.assertEqual((found.matches, found.unevaluated_spans), ({}, both))
                    self.assertIn("key_deadline", deadlines)

    def test_T145_a_match_that_cannot_be_confirmed_is_not_called_absent(self):
        """R6: the index names the note, and its canonical text cannot be opened. So nobody knows whether it matches."""
        from upms import eq

        readable, closed = [self.put(f"Note {number} of synthetic issue #4715.") for number in range(2)]
        self.build()
        self.build(tier="E2")
        change = "UPDATE canonical.key_inventory SET state = %s WHERE key_kind = 'unit_data' AND subject_ref = %s"
        self.sql(change, ("retired", closed))
        self.addCleanup(self.sql, change, ("live", closed))
        snapshot = self.snap({(readable, 0), (closed, 0)})
        found = self.jobs.evaluate(snapshot, snapshot.compile(eq.Structural("issue", "#4715"), "en"))
        self.assertEqual((set(found.matches), set(found.unevaluated_spans)), ({(readable, 0)}, {(closed, 0)}))
        self.assertFalse(found.absence)

    def test_T145_a_search_whose_time_ends_at_any_step_names_what_it_did_not_evaluate(self):
        """D4 §15 (Amendment 15): a search is one attempt, which no new key renews. The clock jumps over its end
        at each of its readings in turn: in every step of a segment, and between two."""
        from upms import crypto, eq
        from upms.index_jobs import APPEND

        first = [self.put(f"Step {number} of synthetic issue #4712.") for number in range(2)]
        self.build()
        self.build(tier="E2")
        first.append(self.put("Another segment names synthetic issue #4712."))
        self.build(APPEND, tier="E2")
        matching = {(revision, 0) for revision in first}
        other = self.put("No issue is named here.")
        self.build(APPEND, tier="E2")
        population = matching | {(other, 0)}
        snapshot = self.snap(population)
        plan = snapshot.compile(eq.Structural("issue", "#4712"), "en")

        def run(jump):
            """The execution, the clock readings and the unwraps that began after the jump."""
            state = {"looks": 0, "now": 1.0, "after": 0}

            def clock():
                state["looks"] += 1
                if state["looks"] == jump:
                    state["now"] += crypto.KEY_CACHE_SECONDS
                return state["now"]

            native = self.inst.kms.unwrap

            def unwrap(*args):
                state["after"] += state["now"] > 1.0
                return native(*args)

            cache = crypto.KeyCache(clock)
            self.addCleanup(cache.close)
            with (patch.object(self.inst.committer, "key_cache", cache), patch.object(self.jobs, "clock", clock),
                  patch.object(self.inst.kms, "unwrap", unwrap), cache.attempt()):
                return self.jobs.evaluate(snapshot, plan), state

        whole, state = run(None)
        self.assertEqual((set(whole.matches), whole.unevaluated_spans), (matching, set()))
        looks = state["looks"]
        self.assertGreater(looks, 20)
        partly = 0
        for at in range(2, looks + 1):                  # the first reading begins the attempt
            with self.subTest(jump_at=at, of=looks):
                found, state = run(at)
                # What was confirmed in time stays. Nothing else is called absent.
                missing = matching - found.matches.keys()
                self.assertTrue(set(found.matches) <= matching)
                self.assertTrue(all(len(facts) == 1 for facts in found.matches.values()))
                self.assertTrue(missing <= set(found.unevaluated_spans))
                self.assertFalse(found.absence)
                self.assertEqual(state["after"], 0, "a key was unwrapped for work whose time has ended")
                partly += 0 < len(missing) < len(matching)
        self.assertGreater(partly, 0)

    def test_ENC_1_no_byte_of_an_index_key_is_used_after_its_end(self):
        """D4 §9.6: at most 60 s from an unwrap. The key ends between two uses of it: after each
        decoding and each keyed word in turn, in the word index and in the identifier index."""
        from upms import analyzer, crypto, e2, eq, index, lexical

        word_revision = self.put("Synthetic held witness heldfixture names issue #4713.")
        self.build()
        self.build(tier="E2")
        snapshot = self.snap({(word_revision, 0)})
        state = {}

        def guarded(real):
            def use(*args, **kwargs):
                self.assertLess(state["now"], state["lease"].deadline, "a key is used after its end")
                result = real(*args, **kwargs)
                state["uses"] += 1
                if state["uses"] == state["jump"]:
                    state["now"] += crypto.KEY_CACHE_SECONDS
                return result
            return use

        def run(plan, jump):
            state.update(now=1.0, uses=0, jump=jump)
            cache = crypto.KeyCache(lambda: state["now"])
            self.addCleanup(cache.close)
            native = self.jobs.index_key

            def index_key(*args, **kwargs):
                state["lease"] = native(*args, **kwargs)
                return state["lease"]

            with (patch.object(self.inst.committer, "key_cache", cache),
                  patch.object(self.jobs, "clock", lambda: state["now"]),
                  patch.object(self.jobs, "index_key", index_key),
                  patch.object(index, "decode", guarded(index.decode)),
                  patch.object(analyzer, "keyed_term", guarded(analyzer.keyed_term)),
                  patch.object(e2, "term_hash", guarded(e2.term_hash)), cache.attempt()):
                return self.jobs.evaluate(snapshot, plan), state["uses"]

        for tier, predicate in (("E1", lexical.Term("heldfixture")), ("E2", eq.Structural("issue", "#4713"))):
            plan = snapshot.compile(predicate, "en")
            whole, uses = run(plan, 0)
            self.assertEqual(set(whole.matches), {(word_revision, 0)})
            self.assertGreaterEqual(uses, 4)            # summary, statistics, postings and the term
            for jump in range(1, uses + 1):
                with self.subTest(tier=tier, ends_after_use=jump):
                    found, used = run(plan, jump)
                    waiting = (found.unevaluated_spans if tier == "E2" else
                               set().union(*(part.pending for part in (*found.segments.values(), found.delta))))
                    self.assertEqual((found.matches, waiting, used, found.absence), ({}, {(word_revision, 0)}, jump, False))

    def test_ENC_1_only_the_end_of_the_lease_in_use_is_a_refusal_for_time(self):
        """A statement that another limit cancels is not that end: it reaches the caller as it is."""
        from upms import lexical

        revision = self.put("Synthetic cancelled witness issue #4714.")
        self.build()
        self.build(tier="E2")
        conn = self.snap({(revision, 0)}).conn
        for own_limit, lease, outcome in (("40ms", 60.0, psycopg.errors.QueryCanceled), ("0", 0.05, lexical.LeaseEnded)):
            with self.subTest(own_limit=own_limit):
                conn.execute("SELECT set_config('statement_timeout', %s, true)", (own_limit,))
                with self.assertRaises(outcome), lexical.statement_deadline(conn, monotonic() + lease, monotonic):
                    conn.execute("SELECT pg_sleep(5)")
                self.assertEqual(conn.execute("SELECT current_setting('statement_timeout')").fetchone()[0], own_limit)
        conn.execute("SELECT set_config('statement_timeout', '0', true)")
        # A caller cancel can arrive in the final millisecond or after expiry.
        # The backend supplies the real diagnostic and the same snapshot is still usable.
        for at in (59.9995, 61.0):
            with (self.assertRaises(psycopg.errors.QueryCanceled) as caught,
                  lexical.statement_deadline(conn, 60, iter([0, 0, at]).__next__)):
                conn.execute("SELECT pg_cancel_backend(pg_backend_pid())")
            self.assertIsNotNone(caught.exception.diag.message_primary)
            self.assertEqual(conn.execute("SHOW statement_timeout").fetchone()[0], "0")

    def test_T145_an_e1_read_that_outlasts_its_key_preserves_the_key_reason(self):
        from upms import crypto, index, lexical

        revision = self.put("Synthetic budget witness renewalfixture.")
        segment = self.build()
        snapshot = self.snap({(revision, 0)})
        plan = snapshot.compile(lexical.Term("renewalfixture"), "en")
        now = 10.0
        decode = index.decode

        def clock():
            return now

        def expire_after_postings(tenant, segment, kind, key, sealed):
            nonlocal now
            result = decode(tenant, segment, kind, key, sealed)
            if kind == index.POSTINGS:
                now += crypto.KEY_CACHE_SECONDS
            return result

        cache = crypto.KeyCache(clock)
        self.addCleanup(cache.close)
        with (patch.object(self.inst.committer, "key_cache", cache), patch.object(self.jobs, "clock", clock),
              patch.object(index, "decode", expire_after_postings), cache.attempt()):
            result = self.jobs.evaluate(snapshot, plan)
        part = result.segments[segment.identity]
        self.assertEqual((part.status, part.reason, result.matches), ("unevaluated", "key_deadline", {}))

    def test_T145_incomplete_protected_index_is_distinct_from_reference_mismatch(self):
        from upms import lexical
        from upms.errors import UpmsError

        needle = word()
        self.put(needle + " synthetic indexed source")
        self.build()
        snapshot = self.snap()
        predicate = lexical.Term(needle)
        self.assertEqual(self.jobs.verify_against_reference(snapshot, predicate, "en").outcome, "agreement")
        with patch.object(self.jobs, "index_key", side_effect=UpmsError("payload_unavailable", reason="index_key")):
            checked = self.jobs.verify_against_reference(snapshot, predicate, "en")
        self.assertEqual(checked.outcome, "incomplete")
        self.assertFalse(checked.execution.matches)
        self.assertEqual(len(checked.expected), 1)

    def test_T145_a_rebuilt_index_and_a_key_that_is_near_its_end(self):
        """The work begins with a key that has time for it. A key that comes near its end during the work ends it."""
        from upms import crypto, index, lexical
        from upms.index_jobs import REBUILD

        needle = "renewalfixture"
        revision = self.put(needle)
        self.build()
        self.build(REBUILD)
        snapshot = self.snap({(revision, 0)})
        end_of_lease = 1.0 + crypto.KEY_CACHE_SECONDS - 0.0005
        decode = index.decode

        def near_expiry_after_postings(tenant, segment, kind, key, sealed):
            nonlocal now
            result = decode(tenant, segment, kind, key, sealed)
            if kind == index.POSTINGS:
                now = end_of_lease
            return result

        for phase, outcome in (("before the work", "agreement"), ("canonical confirmation", "incomplete")):
            with self.subTest(phase=phase):
                now = 1.0
                cache = crypto.KeyCache(lambda: now)
                self.addCleanup(cache.close)
                hook = near_expiry_after_postings if phase == "canonical confirmation" else decode
                with (patch.object(self.inst.committer, "key_cache", cache),
                      patch.object(self.jobs, "clock", lambda: now), patch.object(index, "decode", hook)):
                    self.jobs.index_key(snapshot.conn, self.scope, snapshot.ready[0])
                    if phase == "before the work":
                        now = end_of_lease
                    with cache.attempt():
                        result = self.jobs.verify_against_reference(snapshot, lexical.Term(needle), "en")
                self.assertEqual(result.outcome, outcome)
                self.assertEqual(len(result.execution.matches), outcome == "agreement")
                self.assertEqual(set().union(*(part.pending for part in result.execution.segments.values())),
                                 set() if outcome == "agreement" else {(revision, 0)})


class ContextCases(test_increment11e_db.RetrievalFixture):
    def test_X21_context_reuses_the_empty_retrieval_share_for_hub_lines(self):
        from upms import overview
        from .test_overview import SCAN_CLOCK

        for index in range(20):
            self.put(f"Synthetic hub row {index} with distinct body for context accounting.")
        server, out, _ = self.mcp_server()
        bound = 1500
        with patch.object(overview, "time", SCAN_CLOCK):
            env, body, _ = self.tool(server, out, "get_context", detail="index", max_content=bound)
        self.assertIsNone(env["error"])
        self.assertEqual(body["retrieval"]["items"], [])
        serialized = [json.dumps(line, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
                      for line in body["lines"]]
        # The JSON copies alone exceed even a quarter of the whole bound.
        self.assertGreater(sum(self.sizer.count(line) for line in serialized), bound // 4)
        self.assertGreater(len(body["lines"]), 1)
        self.assertLessEqual(env["sizes"]["content_ref"], bound)


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires real daemon and PostgreSQL Unix sockets")
class CopyCustodyCases(test_deletion.DeletionFixture):
    def test_BK5_managed_copy_exits_compose_for_one_deletion(self):
        from datetime import timedelta
        from pathlib import Path
        import shutil
        from tempfile import mkdtemp

        from upms import archive, archive_ops, backup, backup_worker, deletion, reconcile
        from upms.errors import UpmsError
        from .test_archive_ops import ArchiveDeletion

        if not shutil.which("rclone"):
            self.skipTest("requires the local rclone backend")
        single = ArchiveDeletion.local(self)
        remote = []
        for policy, retention in (("single", {"seconds": 86400}), ("dated", "unknown"), ("single", "unknown")):
            remote.append({"target_id": new_id(), "class": "remote", "policy": policy,
                           **({"keep_latest": 1} if policy == "dated" else {}), "retention": retention,
                           "locator": {"remote": "fixture", "path": mkdtemp(dir=self.root), "backend": "local"}})
        known, unknown, unreachable = remote
        conf_dir = Path(self.cfg.owner_dir, "backup")
        conf_dir.mkdir(exist_ok=True, mode=0o700)
        conf = conf_dir / "rclone.conf"
        archive._write_file(str(conf), b"[fixture]\ntype = local\n")
        self.addCleanup(conf.unlink)
        kit = backup.offer_kit(self.kms, self.tenant)
        kit.activate(self.inst.logged, owner=self.ids["owner"], typed_code=kit.code, targets=[single, *remote])
        self.addCleanup(ArchiveDeletion.clear_backup_targets, self,
                        recovery_public_key=kit.kit.recovery_recipient, signing_public_key=kit.kit.signing_public_key)
        revision = self.put("Synthetic mixed archive custody fixture.")
        self.put("Synthetic retained scope member.")
        direct = self.connection("cli")
        originals = {row["target_id"]: row for row in self.ok(direct, "backup_run")["outcomes"]}
        self.assertEqual(sorted(row["state"] for row in originals.values()), ["current"] * 4)
        local, finite, indefinite, disconnected = (originals[target["target_id"]] for target in [single, *remote])
        hand_copy = Path(self.root, "s8b-hand-copy")
        shutil.copyfile(Path(single["locator"]["path"], local["name"]), hand_copy)

        identity = self.drop([revision], direct)["deletion_id"]
        self.finish_purge(identity, states=("purged_live",))
        native_delete = backup_worker.Remote.delete

        def lose_archive_connection(target, name):
            if target.target_id == unreachable["target_id"] and name == disconnected["name"]:
                raise UpmsError("archive_failed", reason="target_unavailable")
            return native_delete(target, name)

        rotation = backup._now() + timedelta(minutes=2)
        with (patch.object(backup, "_now", return_value=rotation),
              patch.object(archive_ops, "daily_slot", return_value=rotation - timedelta(days=1)),
              patch.object(backup_worker.Remote, "delete", lose_archive_connection)):
            self.inst.archives.tick()           # an old copy that stays is recorded (below) and stops no backup
            self.ok(direct, "backup_run", target=unknown["target_id"])

        def copies():
            status = self.status(identity, direct)
            by_id = {row["copy"]: row for row in status["backups"]}
            return status, [by_id.get(original["backup_id"], {}) for original in (local, finite, indefinite, disconnected)]

        status, rows = copies()
        self.assertEqual(status["state"], "purged_live")
        self.assertEqual([(row.get("state"), row.get("may_exist")) for row in rows],
                         [("replaced", False), ("provider_held", True), ("provider_held", True), ("unreachable", True)])
        due = rotation + timedelta(days=1)
        self.assertEqual(rows[1]["rotation_due"], reconcile.utc(due))
        self.assertIsNone(rows[2]["rotation_due"])
        writer = self.inst.archives.writer()
        with patch.object(backup, "_now", return_value=due - timedelta(microseconds=1)):
            reconcile.expire_due(writer)
        self.assertEqual(copies()[1][1]["state"], "provider_held")
        with patch.object(backup, "_now", return_value=due):
            reconcile.expire_due(writer)
        status, rows = copies()
        self.assertEqual(status["state"], "purged_live")
        self.assertEqual([(row["state"], row["may_exist"]) for row in rows[1:]],
                         [("expired_by_provider_policy", False), ("provider_held", True), ("unreachable", True)])
        self.assertEqual(rows[1]["exit_notice"], reconcile.POLICY_NOTICE)

        for old in (indefinite, disconnected):
            ack = self.send(direct, "deletion_attest", deletion_id=identity, request_id=new_id(),
                            kind="attest_copy", copy=old["backup_id"], **ArchiveDeletion.owner_entry(self))
            self.assertIsNone(self.envelope(ack)["error"])
            self.inst.purge.tick()
            expected = "purged_live" if old is indefinite else "managed_complete"
            self.assertEqual(self.status(identity, direct)["state"], expected)
        self.inst.purge.tick()
        self.assertEqual(self.state_of(identity), "managed_complete")
        self.assertEqual(copies()[0]["outside_notice"], deletion.OUTSIDE)
        self.assertTrue(hand_copy.is_file())
        hand_copy.unlink()
        self.attest_outside(identity, direct)
        self.finish_purge(identity, states=("complete",))
        self.assertIsNone(self.status(identity, direct)["outside_notice"])


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires the real backup transfer and local PostgreSQL sockets")
class ProviderListingCases(test_restore.RestoreCase):
    _writer_for = test_increment16c5_db.CopyClosures._writer_for

    def test_BK5_lost_inventory_lists_a_real_newer_provider_copy_and_keeps_unknown_versions(self):
        import shutil
        from pathlib import Path

        from upms import archive, backup, reconcile

        if not shutil.which("rclone"):
            self.skipTest("requires the local rclone backend")
        location = self.dir("provider")
        config_path = Path(self.dir("provider-config")) / "rclone.conf"
        archive._write_file(str(config_path), b"[fixture]\ntype = local\n")
        target = {"target_id": new_id(), "class": "remote", "policy": "dated", "keep_latest": 9,
                  "retention": "unknown", "locator": {"remote": "fixture", "path": location, "backend": "local"}}
        configured = backup.set_config(self.ops, owner=self.owner, replica_enabled=False, targets=[target],
                                       recovery_public_key=self.kit.recovery_recipient,
                                       signing_public_key=self.kit.signing_public_key)
        self.assertEqual(configured.outcome, "committed")
        writer = self.writer(rclone_config=str(config_path))
        first, = writer.run()
        later, = writer.run()
        self.assertEqual((first.state, later.state), ("current", "current"))
        out = self.restore(str(Path(location) / first.name))
        committer, restored = self._writer_for(out, rclone_config=str(config_path))
        self.assertFalse(any(later.name in row["claimed"] for row in restored.copies(target["target_id"])))
        scanned = reconcile.scan(restored, self.owner, out["restore_id"], [target["target_id"]])
        self.assertEqual(scanned["state"], "reconciled")
        row, = reconcile.provider_entries(committer._connection(), self.tenant)
        self.assertTrue(any(later.name in scan["untracked"] for scan in row["scans"]),
                        "the real later copy was absent from the provider listing witness")
        self.assertTrue(any(item.get("name") == later.name and item["may_exist"]
                            for item in row["residual_entries"]), "the listed copy was lost from custody")
        self.assertTrue(any(item["state"] == "provider_held" and item["may_exist"] and item["rotation_due"] is None
                            for item in row["residual_entries"]), "unknown provider retention was treated as clear")


class VoidReplayCases(test_restore.RestoreCase):
    def source_ops(self):
        from upms import restore
        from upms.logged import LoggedOperations

        return LoggedOperations(self.committer, self.log, restore.handlers(
            self.tenant, committer=self.committer, store=self.store))

    def interrupted_request(self, ops, operation, args, request_id):
        with patch.object(ops.committer, "commit_bound", side_effect=test_backup.Crash("before_canonical")):
            with self.assertRaises(test_backup.Crash):
                ops.run(principal=self.owner, request_id=request_id, operation=operation, args=args)
        return ops.log.head

    def plan_schedule(self):
        from upms import authz, deletion, refsize, release
        scope = self.ids["scope"]
        caller = authz.Caller(self.owner)
        draft = deletion.preview(self.committer, caller, scope, new_id(), {"targets": {"plan": {"scope": scope}}})
        page = deletion.preview_page(delivery.Delivery(self.committer, refsize.StandInTokens()), b"F" * 32,
                                     caller, scope, new_id(), "fixture", {}, "delete_preview",
                                     draft.result_id)
        release.begin_send(self.committer, page.right_id)
        release.end_send(self.committer, page.right_id)
        return ({"preview_id": draft.result_id, "scope_id": scope, "actor_session": None},
                self.committer.open_result(self.committer._connection(), draft.result_id)["preview"]["targets"][0])

    def test_BK10_plan_selected_void_closes_the_archive_prefix_and_does_not_replay(self):
        from pathlib import Path

        from upms import archive, capture

        scope = self.ids["scope"]
        ops = self.source_ops()
        request = new_id()
        args, victim = self.plan_schedule()
        pending = self.interrupted_request(ops, "deletion_schedule", args, request)
        at_wait = []

        def finish_after_observing_head(_):
            self.assertEqual(self.log.head, pending)
            self.assertEqual(at_wait, [])
            added = capture.capture_direct(self.committer, self.store, principal=self.owner, scope=scope,
                                           request_id=new_id(), text=b"Synthetic post-cut plan member.")
            self.assertEqual(added.outcome, "committed")
            at_wait.append(added.result["revision_id"])
            self.assertEqual(ops.resolve_unresolved(), [(pending, "void")])

        prefix = archive.decision_closed_prefix
        with patch.object(archive, "decision_closed_prefix", side_effect=lambda log, **options:
                          prefix(log, **options, sleep=finish_after_observing_head)):
            output, = self.writer(ops=ops).run()
        self.assertEqual(output.state, "current")
        self.assertEqual(len(at_wait), 1)
        self.assertEqual(self.log.resolved()[pending].position, pending + 1)
        path = str(Path(self.target["locator"]["path"], output.name))
        manifest = self.validated(path).manifest
        self.assertEqual(manifest["log"]["last"], pending + 1)
        self.assertEqual(manifest["closure"], {"closure": "closed"})
        out = self.restore(path)
        self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.deletion"), [(0,)])
        self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.event WHERE revision_id=%s",
                                (victim,)), [(1,)])
        self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.event WHERE revision_id=%s",
                                (at_wait[0],)), [(0,)])
        self.assertEqual(self.q(out["core"], "SELECT outcome FROM canonical.idempotency WHERE log_position=%s",
                                (pending,)), [("void",)])

    def test_BK10_reissued_redaction_resumes_its_own_pending_entry_and_quiet_archive_closes(self):
        from pathlib import Path

        from upms import archive, backup, restore
        from upms.logged import LoggedOperations
        from upms.objectstore import ObjectStore

        source = self.archive_cls()
        cut_head = self.log.head

        def reset_fixture_log():
            cut_back(self.log, cut_head)

        self.addCleanup(reset_fixture_log)
        (victim,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        args = {"event_revision": victim, "remove_spans": [{"byte_start": 0, "byte_end": 1}]}
        old_request = new_id()
        pending = self.interrupted_request(self.source_ops(), "redaction", args, old_request)
        out = self.restore(source, surviving=self.log.local.raw(), in_place=True)
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)

        def open_redaction_owner():
            committer, kms, log, _ = self.opened(out)
            ops = LoggedOperations(committer, log, restore.handlers(self.tenant, committer=committer, store=store))
            return committer, kms, log, ops

        committer, kms, log, ops = open_redaction_owner()
        request = new_id()
        owner_args = {**self.entry(out), "position": pending, "choice": "reissue", "request_id": request}
        with patch.object(ops.handlers["redaction"], "hook", test_backup.crash_at("commit.mid_canonical_transaction")):
            with self.assertRaises(test_backup.Crash):
                restore.resolve(ops, **owner_args)
        child = log.head
        self.assertEqual(log.entry(child).body["kind"], "redaction")
        self.assertNotIn(child, log.resolved())
        self.assertEqual(log.resolved()[pending].body["kind"], "disposition")
        self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.tombstone"), [(0,)])
        committer.close()

        committer, kms, log, ops = open_redaction_owner()
        revised = restore.resolve(ops, **owner_args)["reissue"]
        self.assertEqual(revised.outcome, "committed")
        self.assertEqual(log.resolved()[child].body["kind"], "commit")
        head = log.head
        repeated = restore.resolve(ops, **owner_args)["reissue"]
        self.assertTrue(repeated.replayed)
        self.assertTrue(repeated.result_id == revised.result_id, "reissue allocated another result")
        self.assertEqual(log.head, head)
        old = ops.run(principal=self.owner, request_id=old_request, operation="redaction", args=args)
        self.assertEqual((old.outcome, old.result["error"]), ("dispositioned", "unresolved_historical"))
        surviving = log.local.raw()
        before_disposition = self.restore(source, surviving=surviving, in_place=True)
        self.assertEqual(self.q(before_disposition["core"], "SELECT outcome FROM canonical.idempotency"
                                " WHERE log_position=%s", (pending,)), [("dispositioned",)])

        staging = Path(out["data"], "quiet-stage")
        staging.mkdir(mode=0o700)
        writer = backup.Writer(ops=ops, store=store, kms=kms, log_key=test_backup.LOG_KEY, instance=self.instance,
                               data_dir=out["data"], staging_root=str(staging),
                               pg_bin=test_backup.PG_BIN, recovery_principal=self.recovery)
        prefix = archive.decision_closed_prefix

        def quiet_prefix(log, **options):
            ticks = iter((0.0, 601.0))
            return prefix(log, **{**options, "clock": lambda: next(ticks)})

        with patch.object(archive, "decision_closed_prefix", side_effect=quiet_prefix):
            copy, = writer.run()
        self.assertEqual(copy.state, "current")
        path = str(Path(self.target["locator"]["path"], copy.name))
        self.assertEqual(self.validated(path).manifest["closure"], {"closure": "closed"})
        after_disposition = self.restore(path)
        self.assertEqual(after_disposition["unresolved_entries"], [])
        self.assertEqual(self.q(after_disposition["core"], "SELECT outcome FROM canonical.idempotency"
                                " WHERE log_position=%s", (pending,)), [("dispositioned",)])

    def test_BK10_resolution_recovery_keeps_other_entry_and_nested_resolution_unresolved(self):
        from upms import capture, restore
        from upms.errors import UpmsError

        source = self.archive_cls()
        ops = self.source_ops()
        cut_head = self.log.head

        def reset_fixture_log():
            cut_back(self.log, cut_head)

        self.addCleanup(reset_fixture_log)
        scope = self.ids["scope"]
        (current,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id=%s", (scope,))
        first = self.interrupted_request(ops, "permission_revision", test_restore.perm_args(scope, current, "r---"), new_id())
        added = capture.capture_direct(self.committer, self.store, principal=self.owner, scope=scope,
                                       request_id=new_id(), text=b"Synthetic member absent at the archival cut.")
        self.assertEqual(added.outcome, "committed")
        plan, _ = self.plan_schedule()
        second = self.interrupted_request(ops, "deletion_schedule", plan, new_id())
        surviving = self.log.local.raw()
        for crash in ("before resolution decision", "before old disposition", "inside unresolved resolution"):
            with self.subTest(crash=crash):
                out = self.restore(source, surviving=surviving, in_place=True)
                committer, _, log, owner = self.opened(out)
                self.assertEqual(out["unresolved_entries"], [first, second])
                self.assertEqual(self.q(out["core"], "SELECT max(revision_no) FROM canonical.permission_revision"
                                        " WHERE scope_id=%s", (scope,)), [(current,)])
                absent = added.result["revision_id"]
                self.assertTrue(absent in log.entry(second).body["replayable_state"]["targets"], "plan input missing from log")
                self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.event WHERE revision_id=%s",
                                        (absent,)), [(0,)])
                expected = [(first, "restore_unresolved"), (second, "restore_unresolved")]
                head = log.head
                self.assertEqual(owner.resolve_unresolved(), expected)
                self.assertEqual(log.head, head)
                request = new_id()
                details = {"position": first, "choice": "set_aside", "request_id": request}
                entry = self.entry(out)
                if crash == "inside unresolved resolution":
                    with patch.object(committer, "commit_bound", side_effect=test_backup.Crash("before_canonical")):
                        with self.assertRaises(test_backup.Crash):
                            restore.resolve(owner, **entry, **details)
                else:
                    if crash == "before resolution decision":
                        stopping = patch.object(owner, "_decide", side_effect=test_backup.Crash("before_decision"))
                    else:
                        handler = owner.handlers["restore_resolution"]
                        stopping = patch.object(handler, "after_commit", side_effect=test_backup.Crash("before_disposition"))
                    with stopping, self.assertRaises(test_backup.Crash):
                        restore.resolve(owner, **entry, **details)
                resolution = next(e.position for e in reversed(log.entries()) if e.body["kind"] == "restore_resolution")
                self.assertNotIn(first, log.resolved())
                staged_log = log.local.raw()
                committer.close()
                if crash == "inside unresolved resolution":
                    nested = self.restore(source, surviving=staged_log, in_place=True)
                    _, _, nested_log, nested_ops = self.opened(nested)
                    self.assertEqual(nested["unresolved_entries"], [first, second, resolution])
                    head = nested_log.head
                    self.assertEqual(nested_ops.resolve_unresolved(), expected + [(resolution, "restore_unresolved")])
                    self.assertEqual(nested_log.head, head)
                    self.assertTrue(all(i not in nested_log.resolved() for i in (first, second, resolution)))
                    self.assertEqual(self.q(nested["core"], "SELECT unresolved_entries FROM canonical.restore_record"
                                            " ORDER BY commit_position DESC LIMIT 1"), [([first, second, resolution],)])
                    continue

                _, _, restarted_log, restarted = self.opened(out)
                restarted.resolve_unresolved()
                self.assertEqual(restarted_log.resolved()[resolution].body["kind"], "commit")
                self.assertEqual(restarted_log.resolved()[first].body["kind"], "disposition")
                self.assertEqual(restarted.unresolved, {second})
                replayed = self.restore(source, surviving=restarted_log.local.raw(), in_place=True)
                _, _, replayed_log, replayed_ops = self.opened(replayed)
                retry = restore.resolve(replayed_ops, **self.entry(replayed), **details)
                self.assertTrue(retry["resolution"].replayed)
                self.assertEqual(retry["resolution"].outcome, "committed")
                outcomes = self.q(replayed["core"], "SELECT log_position, outcome, result_ref FROM canonical.idempotency"
                                  " WHERE log_position=ANY(%s) ORDER BY log_position", ([first, resolution],))
                self.assertEqual([(p, outcome) for p, outcome, _ in outcomes],
                                 [(first, "dispositioned"), (resolution, "committed")])
                self.assertTrue(outcomes[0][2] != outcomes[1][2], "historical and resolution results were aliased")
                for change in ({"position": second}, {"choice": "reissue"}):
                    with self.subTest(changed_argument=next(iter(change))):
                        with self.assertRaises(UpmsError) as refused:
                            restore.resolve(replayed_ops, **self.entry(replayed), **{**details, **change})
                        self.assertEqual(refused.exception.code, "idempotency_conflict")
                self.assertNotIn(second, replayed_log.resolved())
                self.assertEqual(replayed_ops.unresolved, {second})


class PromotionAuthorityCases(test_restore_assembly.ReplicaRecoveryCommands):
    session_binding = "per_session"

    def test_T13_promotion_preserves_scope_narrowing_and_distinct_resumed_grants(self):
        from upms import bootstrap

        self.enable()
        scope = self.ids["scope"]
        revision = self.capture()["result"]["result"]["revision_id"]
        permission = {"scope_id": scope, "expected_revision": 1,
                      "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}]}
        self.assertEqual(self.call("set_permissions", request_id=new_id(), **permission)["result"]["outcome"],
                         "committed")
        integration = {"name": "fixture", "build": "1"}
        sessions = {}
        for name in ("narrowed", "default"):
            opened = self.call("session_open", conn=self.connection("mcp"), request_id=new_id(),
                               session_key=name, integration=integration)
            sessions[name] = opened["result"]["result"]["session_id"]
        self.make_archive()
        permission["expected_revision"] = 2
        permission["entries"][1]["rights"] = "----"
        self.assertEqual(self.call("set_permissions", request_id=new_id(), **permission)["result"]["outcome"],
                         "committed")
        narrower = {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}
        self.assertEqual(self.call("set_session_grant", request_id=new_id(), session_id=sessions["narrowed"],
                                   expected_revision=0, grant=narrower)["result"]["outcome"], "committed")
        configuration = self.narrow(1, 1 << 28)
        configuration["default_session_grant"] = bootstrap.DEFAULT_SESSION_GRANT
        self.assertEqual(self.call("set_scope_config", **configuration)["result"]["outcome"], "committed")
        self.wait_standby()
        self.secondary.halt()
        self.lose_primary(lose_local=True)
        self.result(self.front("restore", "--fault-class", "node_loss", "--from", self.secondary.data,
                               "--kms", self.second_kms._path, "--mirror", self.mirror.root,
                               "--replica-log", self.service.endpoint))
        self.start()
        with self.client() as client:
            rid = client.call("status")["restore_unproven"]["restore_id"]
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            self.disable_restored_replica(client)
        self.assertEqual(self.sql_target("SELECT entries FROM canonical.permission_revision WHERE scope_id=%s"
                                         " AND revision_no=3", (scope,)), [(permission["entries"][::-1],)])
        self.assertEqual(self.sql_target("SELECT eligible_processors,quota_bytes FROM canonical.scope_config"
                                         " WHERE scope_id=%s AND revision_no=2", (scope,)), [([], 1 << 28)])
        for name, session in sessions.items():
            with self.client("mcp") as client:
                reply = client.call("session_open", request_id=new_id(), integration=integration, session_key=name)
                self.assertTrue(reply["result"]["resumed"] and reply["result"]["session_id"] == session,
                                "a different session was opened after promotion")
                answer = released(client, client.call("expand", revision=revision))
                if name == "narrowed":
                    self.assertEqual(answer.get("error"), "not_found_or_unauthorized")
                else:
                    self.assertTrue(answer["items"][0]["revision_ref"] == revision, "default session lost read access")


class CorruptionCustodyCases(test_restore_assembly.ReplicaRecoveryCommands):
    archive_wal = True

    def test_T13_corruption_cut_replays_deletion_and_reports_live_purge_with_copy_custody(self):
        from threading import Thread

        from upms import daemon, refsize
        from upms.client import Client

        self.enable()
        victim = self.capture()["result"]["result"]["revision_id"]
        self.make_archive()
        preview = self.deletion_preview(victim)
        repository = self.physical_repository()
        entered, proceed = Event(), Event()

        def before_canonical(point):
            if point == "replica.before_canonical":
                entered.set()
                if not proceed.wait(30):
                    raise TimeoutError("deletion cut fixture")

        self.inst.replica.hook = before_canonical
        with ThreadPoolExecutor(max_workers=1) as pool:
            pending = pool.submit(self.confirm_preview, preview)
            try:
                self.assertTrue(entered.wait(15))
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                          (victim,)), [(0,)])
                self.finish_physical_cut(repository)
                cut, = [path for path in repository.root.iterdir() if path.is_dir()]
            finally:
                proceed.set()
            identity = pending.result(timeout=35)
        self.lose_primary(lose_local=False)
        report = self.result(self.front("restore", "--fault-class", "corruption", "--from", str(repository.root),
                                        "--physical-id", cut.name, "--kms", self.second_kms._path,
                                        "--replica-log", self.service.endpoint,
                                        input_text=self.authorization()["credential"] + "\nyes\n"))
        self.assertFalse(report["credentials_replaced"])
        if not daemon.pg_running(self.product_cfg):
            daemon.pg_start(self.product_cfg)
        instance = daemon.Instance(self.product_cfg, sizer=refsize.StandInTokens())
        server = daemon.Daemon(instance)
        instance.start()
        self.addCleanup(instance.close)
        server.bind()
        thread = Thread(target=server.serve_forever, daemon=True)
        self.addCleanup(thread.join, 5)
        self.addCleanup(server.shutdown)
        with patch.object(server, "start_workers", server.recheck_configuration):
            thread.start()
            with Client.from_places(self.product_cfg.socket, self.places(), "cli") as client:
                self.disable_restored_replica(client)
                for _ in range(24):
                    before = self.sql_target("SELECT state FROM canonical.deletion WHERE deletion_id=%s", (identity,))
                    if before == [("purged_live",)]:
                        break
                    instance.purge.tick()
                else:
                    self.fail("replayed deletion did not reach live purge")
                page = released(client, client.call("deletion_status", deletion_id=identity))
                self.assertEqual((page["state"], page["recorded_state"]), ("purged_live", "purged_live"))
                self.assertTrue(page["copies_may_exist"])
                self.assertEqual(released(client, client.call("expand", revision=victim))["error"],
                                 "not_found_or_unauthorized")


class RebuildServingCases(test_increment11e_db.RetrievalFixture):
    def test_X27_cli_rebuild_keeps_public_reads_on_the_old_set_until_each_tier_swaps(self):
        from types import SimpleNamespace

        from upms import cli, index
        from upms.index_jobs import REBUILD

        first = self.put("Rebuild lexical fixture names issue #35179.")
        self.put("Separate fixture for complete rebuild coverage.")
        self.build()
        self.build(tier="E2")
        self.build(tier="A")
        self.jobs.batch_spans = 1
        requests = {
            "E1": {"query_text": "lexical"},
            "E2": {"query_text": "external fixture", "routes": {"structural": ["issue:#35179"]}},
            "A": {"query_text": "quackzard", "semantic_text": "How do I resolve an operational issue?"},
        }
        for tier, request in requests.items():
            with self.subTest(tier=tier):
                def catalog():
                    snapshot = self.snap()
                    return tuple(segment.identity for segment in index.published(snapshot.conn, self.tenant,
                                                                                  self.scope, tier))

                def search_result():
                    fields = {**request, "consequence_class": "explanation", "task_ref": new_id()}
                    envelope, result, _ = self.search(**fields)
                    self.assertIsNone(envelope["error"])
                    return result

                group = "similarity_only" if tier == "A" else "exact"
                before = search_result()["groups"][group]
                if tier == "A":
                    self.assertTrue(before)
                else:
                    self.assertTrue(first in before, "exact route did not find its seeded match")
                incumbent = catalog()
                self.assertTrue(incumbent)
                checkpoints = 0

                def while_building(_):
                    nonlocal checkpoints
                    self.assertTrue(catalog() == incumbent, "a staged rebuild changed the serving catalog")
                    result = search_result()
                    if tier == "A":
                        similarity = result["coverage"]["execution"]["similarity"]
                        self.assertEqual(similarity["reason"], "worker_saturated")
                    else:
                        self.assertTrue(result["groups"][group] == before, "exact results changed during the rebuild")
                    checkpoints += 1

                def execute_next_batch(_):
                    self.assertLess(checkpoints, 8)
                    worker = self.builder()
                    try:
                        worker.build(self.scope, REBUILD, tier=tier, lane="ordinary", scheduled=True,
                                     before_publish=while_building)
                    finally:
                        worker.client.connection.closed()
                    if checkpoints == 1:
                        self.assertTrue(catalog() == incumbent, "an incomplete new set displaced the old set")
                        self.assertTrue(search_result()["groups"][group] == before, "serving changed after a staged batch")

                with patch.object(cli, "time", SimpleNamespace(monotonic=lambda: 0.0, sleep=execute_next_batch)):
                    output, _ = self.direct_cli(["rebuild", "--tier", tier], operation="rebuild")
                self.assertEqual(output.strip(), f"{tier} rebuild published")
                self.assertGreater(checkpoints, 1)
                self.assertTrue(set(catalog()).isdisjoint(incumbent), "old segment survived the completed swap")
                self.assertTrue(search_result()["groups"][group] == before, "completed rebuild changed public results")


class CadenceCases(test_deletion.DeletionFixture):
    def test_X27_actual_span_and_age_limits_keep_append_schedulable(self):
        from contextlib import contextmanager
        from datetime import timedelta
        from types import SimpleNamespace

        from upms import index, lexical, worker
        from .test_index import LocalIndexer

        @contextmanager
        def index_client(*_):
            client = LocalIndexer(self)
            try:
                yield client
            finally:
                client.connection.closed()

        cfg = SimpleNamespace(data_dir=self.cfg.data_dir, owner_dir=self.cfg.owner_dir, service_dir=self.cfg.service_dir,
                              objects=self.cfg.objects, socket=self.cfg.socket, tenant=self.tenant,
                              worker_conninfo=lambda: self.worker_dsn)

        def run_worker_pass(lane):
            with patch.object(worker, "IndexClient", index_client):
                self.assertTrue(worker._serve_lane(cfg, lane))

        incumbent = self.put("Serving incumbent.")
        self.build()
        self.put("q " * 10_000, [("q ", "en", "Latn")] * 10_000)

        def lag(age):
            snap = self.snap()
            oldest = min(span.committed_at for span in snap.spans if span.revision != incumbent)
            return snap.evaluate(lexical.compile_plan(lexical.Term("cadence"), "en"),
                                 index_key=self.jobs.index_key, read=self.jobs.read, clock=self.jobs.clock,
                                 now=lambda: oldest + timedelta(seconds=age), stop=lambda _: "work_budget")

        # The age bounds are injected relative to the oldest eligible delta member.
        at_limits = lag(60)
        self.assertEqual((at_limits.delta.spans, at_limits.delta_age_seconds, at_limits.cadence_target_missed),
                         (10_000, 60.0, False))
        self.put("One extra span.")
        at_size = lag(60)
        self.assertEqual((at_size.delta.spans, at_size.cadence_target_missed), (10_001, True))
        self.jobs.batch_spans = 10_001
        # E2's unbuilt incumbent is the oldest work. The ordinary pass must pick E1.
        run_worker_pass("ordinary")
        snap = self.snap()
        self.assertFalse(index.coverage(snap.spans, snap.segments)[1])

        aged = self.put("Aging delta fixture.")
        self.sql("UPDATE canonical.span SET committed_at = statement_timestamp() - interval '61 seconds'"
                 " WHERE revision_id = %s", (aged,))
        snap = self.snap({(aged, 0)})
        cut = snap.spans[0].committed_at
        execution = snap.evaluate(lexical.compile_plan(lexical.Term("aging"), "en"),
                                  index_key=self.jobs.index_key, read=self.jobs.read, clock=self.jobs.clock,
                                  now=lambda: cut + timedelta(seconds=61))
        self.assertEqual((execution.delta.spans, execution.delta_age_seconds, execution.cadence_target_missed),
                         (1, 61.0, True))
        self.assertTrue((aged, 0) in execution.matches, "over-age delta lost its exact match")
        # Backdating the E1 delta makes it the oldest eligible scheduling item.
        run_worker_pass("sweep")
        snap = self.snap()
        self.assertFalse(index.coverage(snap.spans, snap.segments)[1])


class ChunkStorageCases(test_increment11e_db.RetrievalFixture):
    def test_CH2_stored_vectors_match_independent_onnx_for_the_F_STRUCT_subsection(self):
        from pathlib import Path

        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        from upms import embedding
        from .fstruct import FIXTURES

        fixture = next(item for item in FIXTURES if item.name == "subsection")
        raw = fixture.text.encode()
        revision = self.put(fixture.text, [(raw[lo:hi].decode(), "en", "Latn") for lo, hi in fixture.spans])
        model_dir = Path(self.jobs.model_directory)
        tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        model = ort.InferenceSession(str(model_dir / "model.onnx"), options, providers=["CPUExecutionProvider"])

        for version in (1, 2):
            with self.subTest(version=version):
                segment = self.build(tier="A", embedding_version=version)
                rows = {loc.chunk: (loc, vec) for loc, vec in self.rows(embedding.VERSIONS[version], physical=True)
                        if loc.revision == revision}
                expected_chunks = fixture.v1 if version == 1 else fixture.v2
                self.assertEqual(sorted(rows), list(range(len(expected_chunks))))
                for number, chunk in enumerate(expected_chunks):
                    loc, vector = rows[number]
                    self.assertEqual((loc.start, loc.end), (chunk.byte_start, chunk.byte_end))
                    self.assertEqual(tuple(number for number, _, _ in loc.spans), chunk.spans)
                    self.assertEqual((loc.version, loc.representation, loc.rendering), (version, "original", None))
                    self.assertEqual(loc.window, 0)
                    self.assertIs(type(loc.region), int)
                    if chunk.region is not None:
                        self.assertEqual(loc.region, chunk.region)
                    source = raw[chunk.byte_start:chunk.byte_end].decode()
                    if version == 1:
                        model_input = "query: " + source
                    else:
                        model_input = "passage: direct_entry | " + " > ".join(chunk.heading_path) + "\n" + source.strip()
                    token_ids = np.array([tokenizer.encode(model_input).ids], dtype=np.int64)
                    self.assertLessEqual(token_ids.shape[1], 512)
                    hidden = model.run(None, {"input_ids": token_ids, "attention_mask": np.ones_like(token_ids),
                                              "token_type_ids": np.zeros_like(token_ids)})[0][0]
                    pooled = hidden.astype(np.float64).mean(axis=0)
                    expected = (pooled / np.linalg.norm(pooled)).astype(np.float32)
                    self.assertTrue(np.array_equal(vector, expected), "persisted vector differs from independent ONNX")
                record, = self.sql("SELECT m.input_revisions FROM canonical.input_manifest m JOIN canonical.processing p"
                                   " ON p.input_manifest_ref=m.manifest_id WHERE p.revision_id=%s", (segment.identity,))
                listed, = [item for item in record[0] if item["revision_id"] == revision]
                self.assertEqual(listed["fields"], ["payload"] if version == 1 else ["payload", "channel", "heading_path"])

    def test_CH2_original_and_rendered_postings_equal_the_independent_analyzer(self):
        from upms import analyzer, index, index_reference

        original = self.put("# Recovery\nRecovery remains available.\n")
        rendered = self.applied_rendering(original)
        segment = self.build()
        snap = self.snap()
        key = self.jobs.index_key(snap.conn, self.scope, segment.key_version).use(self.jobs.clock)
        record = next(item for item in snap.segments if item.identity == segment.identity)
        postings, _, _ = index.body(snap.conn, self.tenant, record)
        decoded = index.decode(self.tenant, record, index.POSTINGS, key, postings)
        actual = {ref: entries for ref, entries in index._posting_entries(decoded, decoded).items()
                  if ref[0] in {original, rendered}}
        expected = {}
        for span in snap.spans:
            if span.revision not in (original, rendered):
                continue
            groups = expected.setdefault(span.ref, {})
            payload = self.jobs.read(snap.conn, span)
            for term, stream, pos, end_pos, lo, hi in index_reference._canonical_tokens(span, payload):
                digest = analyzer.keyed_term(key, term, representation=span.representation).hex()
                groups.setdefault(stream, {}).setdefault(pos, []).append((digest, end_pos - pos,
                                                                          span.start + lo, span.start + hi))
        for by_stream in (*actual.values(), *expected.values()):
            for positions in by_stream.values():
                for occurrences in positions.values():
                    occurrences.sort()
        self.assertTrue(actual == expected, "E1 posting terms, positions or offsets differ from independent analysis")
        body_term = analyzer.keyed_term(key, "recovery").hex()
        positions = {pos for pos, values in actual[(original, 0)]["word"].items()
                     if any(term == body_term for term, *_ in values)}
        self.assertEqual(positions, {0, 1})
        for representation in (analyzer.ORIGINAL, analyzer.RENDERING):
            self.assertNotIn(analyzer.keyed_term(key, "direct_entry", representation=representation).hex(), decoded)


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires real daemon and PostgreSQL Unix sockets")
class ArchiveCases(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    archive_command = test_restore_assembly.ArchiveRestoreCommands.archive_command
    undecided_archive = test_restore_assembly.ArchiveRestoreCommands.undecided_archive

    def _fixture_credentials(self):
        from upms import credentials

        places = self.places()
        return {name: credentials.read_credential(places.path(name)) for name in places.places()}

    def _credential_gate(self, active, *, retired=()):
        from pathlib import Path

        from upms import credentials, crypto
        from upms.client import Client, IndexClient
        from upms.errors import UpmsError

        cfg = self.product_cfg
        for name in active:
            path = Path(self.places().path(name))
            self.assertFalse(list(path.parent.glob(path.name + ".pending-*")))
        gate = credentials.Authenticator(cfg.core_conninfo(), crypto.LocalKeyStore(cfg.key_store, create=False))
        gate.start(self.places())
        principals = dict(self.sql_target("SELECT coalesce(service_name, 'owner'), principal_id FROM canonical.principal"))
        self.assertEqual(set(active), set(principals))
        for name in active:
            with self.subTest(place=name):
                for earlier in retired:
                    with self.assertRaises(UpmsError) as error:
                        gate.authenticate(earlier[name])
                    self.assertEqual((error.exception.code, error.exception.fields), ("unauthenticated", {}))
                self.assertTrue(gate.authenticate(active[name]) == principals[name], "credential bound to the wrong principal")
        with self.assertRaises(UpmsError) as error:
            gate.authenticate(b"")
        self.assertEqual((error.exception.code, error.exception.fields), ("unauthenticated", {}))

        # The same at the running daemon. A greeting carries the owner's credential and a transmitter's;
        # the indexer greets alone. The other services open no connection of their own.
        for service in ("cli", "mcp"):
            with Client(cfg.socket, active["owner"], active[service]) as client:
                self.assertEqual((client.hello["principal"], client.hello["transmitter"]),
                                 (principals["owner"], service))
        with IndexClient(cfg.socket, self.places()) as client:
            self.assertEqual(client.hello, {"transmitter": "indexer"})

        def refused(client, label):
            with self.subTest(refused=label), self.assertRaises(UpmsError) as error:
                with client:
                    pass
            self.assertEqual((error.exception.code, error.exception.fields), ("unauthenticated", {}))

        for earlier in ({}, *retired):                          # {}: an absent credential
            refused(Client(cfg.socket, earlier.get("owner", b""), active["cli"]), "owner")
            for service in (name for name in active if name != "owner"):
                refused(Client(cfg.socket, active["owner"], earlier.get(service, b"")), service)
            indexer = IndexClient(cfg.socket, self.places())
            indexer._transmitter = earlier.get("indexer", b"")
            refused(indexer, "indexer")

    def _search_position(self, args, retired=()):
        with self.client() as client:
            for old in retired:
                reply = client.call("search", min_position=old, **args)
                self.assertTrue(reply == {"envelope": reply["envelope"], "right_id": None, "result": None,
                                          "content": None}, "retired position released an extra field or body")
                envelope = json.loads(reply["envelope"])
                self.assertEqual(envelope["error"], {"error": "position_unsatisfied", "reason": "token"})
                self.assertEqual((envelope["status"], envelope["result"], envelope["content_parts"],
                                  envelope["sizes"]["content_ref"]), ("refused", None, [], 0))
                self.assertFalse(set(envelope) - {"operation", "status", "detail", "scope_note", "sizes", "bounds",
                                                  "counts", "next_calls", "release_record_ref", "content_parts",
                                                  "result", "error"})
                self.assertEqual((envelope["operation"], envelope["detail"], envelope["counts"],
                                  envelope["next_calls"]), ("search", None, {}, []))
                self.assertEqual(envelope["scope_note"], "results cover only records you may read")
                self.assertEqual(set(envelope["sizes"]), {"content_ref", "envelope_ref"})
                self.assertEqual(set(envelope["bounds"]), {"class_limit", "requested_limit", "task_remaining"})
                self.assertIsNone(envelope["bounds"]["requested_limit"])
                self.assertTrue(all(type(n) is int and n >= 0 for n in (
                    envelope["sizes"]["envelope_ref"], envelope["bounds"]["class_limit"])))
                remaining = envelope["bounds"]["task_remaining"]
                self.assertTrue(remaining is None or type(remaining) is int and remaining >= 0)
                self.assertRegex(envelope["release_record_ref"], r"^[a-z2-7]{26}$")
                self.assertNotIn(args["query_text"], reply["envelope"])
                self.assertNotIn(old, reply["envelope"])
            if retired:
                with self.index_worker("--once") as process:      # a restore leaves no index
                    process.stderr.read()
            result = released(client, client.call("search", **args))
            if retired:
                # Not in the whole answer: its plan repeats the query (F-RT4-01).
                self.assertTrue(any(args["query_text"] in (item["excerpt"] or "") for item in result["items"]),
                                "the search does not find the source")
            token = result["snapshot_position"]
            same = released(client, client.call("search", min_position=token, **args))
            self.assertIn("groups", same)
        return token

    def _launch_restore_fixture(self, points, *args, manual_archive=False):
        import subprocess
        import sys

        child = """
import sys
from threading import Thread
from upms import daemon, delivery

hit = delivery.Failpoints.hit
def controlled(self, name):
    if self.armed.get(name) == 'hold':
        def release():
            sys.stdin.buffer.read(1)
            self.release(name)
        Thread(target=release, daemon=True).start()
    hit(self, name)

delivery.Failpoints.hit = controlled
if sys.argv[1] == 'manual':
    daemon.Daemon._maintenance = lambda self, observe=False: None
raise SystemExit(daemon.main(sys.argv[2:]))
"""
        mode = "manual" if manual_archive else "scheduled"
        armed = ",".join(point + "=hold" for point in points.split(",")) if points else ""
        return subprocess.Popen([sys.executable, "-c", child, mode, "--config", str(self.path), *args],
                                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                env={**self.child_env(), "UPMS_TEST_FAILPOINTS": armed},
                                bufsize=0, start_new_session=True)

    def _start_manual_archive_fixture(self):
        # Manual publication uses the real daemon owner. Exclude the unrelated
        # scheduled attempt that starts as soon as an archive-only restore opens.
        self.proc = self._launch_restore_fixture(None, manual_archive=True)
        self.proc.stdin.close()
        self.await_line(self.proc, (b"upmsd: serving", b"upmsd: restore_waiting"))

    def _credential_record(self, rid):
        from upms import crypto, recovery_log, restore

        cfg = self.product_cfg
        (record,), = self.sql_target("SELECT credentials_replaced FROM canonical.restore_record WHERE restore_id=%s", (rid,))
        self.assertEqual(set(record), {"at", "principals"})
        ids = {row[0] for row in self.sql_target("SELECT principal_id FROM canonical.principal")}
        self.assertTrue(len(record["principals"]) == len(ids) and set(record["principals"]) == ids,
                        "C3 must name every principal exactly once")
        key = crypto.LocalKeyStore(cfg.key_store, create=False).get_secret(restore.LOG_KEY_SECRET)
        log = recovery_log.RecoveryLog(key, recovery_log.FileLogCopy.open_local(cfg.local_log), None)
        entries = [body for entry in log.entries() if (body := entry.body)["kind"] == "restore"
                   and body["replayable_state"]["restore_id"] == rid]
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]["replayable_state"]["credentials_replaced"] == record,
                        "C3 differs between archive restore record and log")
        with self.client() as client:
            self.assertTrue(any(f"credentials replaced at {record['at']}" in line and rid in line
                                for line in client.call("status")["restore_lines"]))

    def _secret_scan(self, owned):
        """``scan(data, label)`` and ``scan_files()`` for the fixture secrets in ``owned`` (path: secret).
        Each secret may stand only in its own file, of mode 0600."""
        import re

        from .test_credentials import encodings

        markers = {encoding: path for path, secret in owned.items() for encoding in encodings(secret)}
        matcher = re.compile(b"|".join(re.escape(needle) for needle in markers))
        overlap = max(map(len, markers)) - 1

        def scan(data, label, allowed=None):
            self.assertFalse(any(markers[match[0]] != allowed for match in matcher.finditer(data)),
                             "fixture credential leaked to " + label)

        def scan_files():
            for path in self.root.rglob("*"):
                if not path.is_file() or path.is_symlink():
                    continue
                if path in owned:
                    self.assertTrue(matcher.search(path.read_bytes()) is not None, "allowed path lacked its fixture secret")
                    self.assertEqual(path.stat().st_mode & 0o777, 0o600)
                try:
                    file = path.open("rb")
                except FileNotFoundError:                 # a running cluster removed it
                    continue
                with file:
                    remaining = b""
                    for block in iter(lambda: file.read(1 << 20), b""):
                        scan(remaining + block, "retained instance file", allowed=path if path in owned else None)
                        remaining = block[-overlap:]

        return scan, scan_files

    def test_BK11_archive_only_interrupted_then_repeated_restore_rotates_search_epochs(self):
        import shutil
        from pathlib import Path

        from upms.errors import UpmsError

        args = {"query_text": "restore" + new_id(), "consequence_class": "explanation"}
        with self.client("mcp") as client:
            session = client.call("session_open", request_id=new_id(),
                                  integration={"name": "fixture", "build": "1"})["result"]["session_id"]
        with self.client() as client:
            self.capture(client, args["query_text"])
            source = self.backup(client)
        token = self._search_position(args)
        first = self._fixture_credentials()
        self._credential_gate(first)
        self.stop()
        data = Path(self.product_cfg.data_dir)
        shutil.rmtree(data)
        owner_path = Path(self.places().path("owner"))
        surviving_owner = owner_path.read_bytes()
        interrupted = self.archive_command(source, input_text="yes\n", failpoint="restore.mid_load")
        self.assertNotEqual(interrupted.returncode, 0)
        self.assertTrue("name=restore.mid_load" in interrupted.stderr)
        self.assertFalse(data.exists(), "an interrupted archive load published a live instance")
        self.assertTrue(owner_path.read_bytes() == surviving_owner, "interrupted load touched the provisioned owner")
        self.assertFalse(list(owner_path.parent.glob("*.pending-*")))
        earlier = [first]
        retired_tokens = [token]
        for attempt in (1, 2):
            with self.subTest(attempt=attempt):
                staged = self.result(self.archive_command(source, input_text="yes\n"))
                self.assertEqual(staged["state"], "restore_unproven")
                self._start_manual_archive_fixture()
                rid = staged["restore_id"]
                with self.client() as client:
                    fields = {"restore_id": rid, "confirmed": True, **self.authorization()}
                    with self.assertRaises(UpmsError) as error:
                        client.call("restore_acknowledge", **{**fields, "credential": earlier[-1]["owner"].hex()})
                    self.assertEqual(error.exception.code, "forbidden")
                    self.assertEqual(client.call("restore_acknowledge", **fields)["proof"], "unproven_acknowledged")
                self._credential_record(rid)
                if attempt == 1:
                    self.assertEqual(self.sql_target("SELECT ended_by_restore IS NOT NULL FROM canonical.session"
                                                     " WHERE session_id=%s", (session,)), [(True,)])
                current = self._fixture_credentials()
                self._credential_gate(current, retired=earlier)
                next_token = self._search_position(args, retired_tokens)
                earlier.append(current)
                retired_tokens.append(next_token)
                if attempt == 1:
                    with self.client() as client:
                        source = self.backup(client)
                    self.stop()
                    shutil.rmtree(data)

    def test_BK11b_proven_in_place_replay_keeps_session_and_rotates_the_same_search(self):
        from pathlib import Path

        from upms import bootstrap, config
        from upms.client import Client
        from upms.errors import UpmsError

        self.stop()
        settings = Path(self.path)
        settings.write_text(settings.read_text().replace('binding = "conservative"', 'binding = "per_session"'))
        self.product_cfg = config.load(self.path)
        self.assertEqual(self.product_cfg.binding, "per_session")
        self.start()
        with self.client() as client:
            applied = client.call("config_apply", request_id=new_id(), digest=self.product_cfg.digest)
            self.assertEqual(applied["outcome"], "committed")
        args = {"query_text": "restore" + new_id(), "consequence_class": "explanation"}
        session = {"session_key": "bk11restorefixture", "integration": {"name": "fixture", "build": "1"}}
        with self.client("mcp") as client:
            original = client.call("session_open", request_id=new_id(), **session)["result"]
        with self.client() as client:
            revision = self.capture(client, args["query_text"])
            (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (revision,))
            grant = bootstrap.DEFAULT_SESSION_GRANT
            grant_args = {"session_id": original["session_id"]}
            self.assertEqual(client.call("set_session_grant", request_id=new_id(), expected_revision=0,
                                         grant=grant, **grant_args)["outcome"], "committed")
            source = self.backup(client)
        principal_query = ("SELECT to_jsonb(p) - 'credential_hmac', credential_hmac"
                           " FROM canonical.principal p ORDER BY principal_id")
        policy_queries = [
            "SELECT to_jsonb(p) - 'restore_ref' FROM canonical.permission_revision p ORDER BY 1",
            "SELECT to_jsonb(c) - 'restore_ref' FROM canonical.scope_config c ORDER BY 1",
            "SELECT to_jsonb(g) FROM canonical.session_grant g ORDER BY 1",
        ]
        source_principals = self.sql_target(principal_query)
        source_policy = [self.sql_target(query) for query in policy_queries]
        self.assertTrue(all(source_policy), "the archive cut must exercise each policy table")
        (previous,), = self.sql_target("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id=%s", (scope,))
        narrower = {**grant, "read": False}
        entries = [{"who": "other", "rights": "r---"}, {"who": "owner", "rights": "rwcm"}]
        with self.client() as client:
            self.assertEqual(client.call("set_permissions", request_id=new_id(), scope_id=scope,
                                         expected_revision=previous, entries=entries)["outcome"], "committed")
            self.assertEqual(client.call("set_session_grant", request_id=new_id(), expected_revision=1,
                                         grant=narrower, **grant_args)["outcome"], "committed")
        earlier = self._fixture_credentials()
        token = self._search_position(args)
        self.stop()
        staged = self.result(self.archive_command(source, "--reason", "fixture",
                                                  input_text="yes\n" + earlier["owner"].hex() + "\nyes\n"))
        self.assertEqual(staged["state"], "replaying")
        self.proc = self._launch_restore_fixture("restore.before_log_apply,restore.after_replay")
        try:
            self.await_line(self.proc, (b"name=restore.before_log_apply",))
            loaded = self.sql_target(principal_query)
            self.assertTrue([p for p, _ in loaded] == [p for p, _ in source_principals],
                            "C1 changed a principal field other than its credential hash")
            self.assertTrue(all(new != old for (_, new), (_, old) in zip(loaded, source_principals, strict=True)),
                            "C1 retained an archived credential hash")
            self.assertTrue([self.sql_target(query) for query in policy_queries] == source_policy,
                            "C1 changed a permission, configuration, or grant row")
            self.proc.stdin.write(b"r")
            self.await_line(self.proc, (b"name=restore.after_replay",))
            self.assertEqual(self.sql_target("SELECT revision_no,entries FROM canonical.permission_revision"
                                             " WHERE scope_id=%s ORDER BY revision_no DESC LIMIT 1", (scope,)),
                             [(previous + 1, entries)])
            self.assertEqual(self.sql_target("SELECT revision_no,grant_rights FROM canonical.session_grant WHERE session_id=%s"
                                             " ORDER BY revision_no DESC LIMIT 1", (original["session_id"],)),
                             [(2, narrower)])
            self.assertTrue(self.sql_target(principal_query) == loaded, "C2 changed the loaded principals")
        finally:
            self.proc.stdin.close()
        self.await_line(self.proc, (b"upmsd: serving",))
        rid = staged["restore_id"]
        self._credential_record(rid)
        self.assertEqual(self.sql_target("SELECT proof FROM canonical.restore_record WHERE restore_id=%s", (rid,)),
                         [("proven",)])
        self._credential_gate(self._fixture_credentials(), retired=[earlier])
        with self.assertRaises(UpmsError) as error:
            with Client(self.product_cfg.socket, earlier["owner"], earlier["mcp"]):
                self.fail("the restored daemon accepted the earlier transmitter")
        self.assertEqual(error.exception.code, "unauthenticated")
        with self.client("mcp") as client:
            resumed = client.call("session_open", request_id=new_id(), **session)["result"]
            self.assertTrue(resumed["resumed"] and resumed["session_id"] == original["session_id"])
        self._search_position(args, [token])

    def test_BK11a_cut_keeps_an_undecided_permission_until_owner_dispositions_and_reviews(self):
        import shutil

        from upms import crypto, recovery_log, restore

        query = {"query_text": "permission" + new_id(), "consequence_class": "explanation"}
        with self.client() as client:
            revision = self.capture(client, query["query_text"])
        token = self._search_position(query)
        (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (revision,))
        (previous, entries), = self.sql_target("SELECT revision_no, entries FROM canonical.permission_revision"
                                               " WHERE scope_id=%s ORDER BY revision_no DESC LIMIT 1", (scope,))
        cfg = self.product_cfg
        key = crypto.LocalKeyStore(cfg.key_store, create=False).get_secret(restore.LOG_KEY_SECRET)
        self.stop()
        self.proc = self._launch_restore_fixture("log.after_local_append", manual_archive=True)
        self.await_line(self.proc, (b"upmsd: serving",))

        def change_permissions():
            with self.client() as client:
                return client.call("set_permissions", request_id=new_id(), scope_id=scope,
                                   expected_revision=previous, entries=entries)

        with ThreadPoolExecutor(max_workers=1) as pool:
            pending = pool.submit(change_permissions)
            try:
                self.await_line(self.proc, (b"name=log.after_local_append",))
                chain = recovery_log.RecoveryLog(key, recovery_log.FileLogCopy.open_local(cfg.local_log), None)
                operation = chain.entry(chain.head)
                self.assertEqual(operation.body["kind"], "permission_revision")
                self.assertNotIn(operation.position, chain.resolved())
                request_ref = bytes.fromhex(operation.body["request_binding"]["request_ref"])
                source = self.undecided_archive([operation.position])
                self.assertFalse(pending.done())
            finally:
                self.proc.stdin.close()
            self.assertEqual(pending.result(timeout=30)["outcome"], "committed")
        self.stop()
        shutil.rmtree(cfg.data_dir)
        staged = self.result(self.archive_command(source, input_text="yes\n"))
        rid = staged["restore_id"]
        self._start_manual_archive_fixture()
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.idempotency WHERE request_ref=%s",
                                         (request_ref,)), [(0,)])
        with self.client() as client:
            self.assertEqual(client.call("restore_acknowledge", restore_id=rid, confirmed=True,
                                         **self.authorization())["proof"], "unproven_acknowledged")
            self.assertEqual(self.sql_target("SELECT unresolved_entries FROM canonical.restore_record WHERE restore_id=%s",
                                             (rid,)), [([operation.position],)])
            resolution = client.call("restore_resolve", position=operation.position, choice="set_aside",
                                     request_id=new_id(), **self.authorization())
            self.assertEqual(resolution["resolution"]["outcome"], "committed")
            self.assertEqual(self.sql_target("SELECT outcome FROM canonical.idempotency WHERE request_ref=%s",
                                             (request_ref,)), [("dispositioned",)])
            items = client.call("restore_review", scope=scope, **self.authorization())
            reviewed = client.call("restore_review", scope=scope, restore_id=rid, request_id=new_id(),
                                   entries=items["permission_entries"], eligible_processors=items["eligible_processors"],
                                   default_session_grant=items["default_session_grant"], **self.authorization())
            self.assertEqual(reviewed["outcome"], "committed")
        for table in ("scope_config", "permission_revision"):
            self.assertEqual(self.sql_target(f"SELECT count(*) FROM canonical.{table} WHERE scope_id=%s AND restore_ref=%s",
                                             (scope, rid)), [(1,)])
        reviewed_token = self._search_position(query, [token])
        reviewed_credentials = self._fixture_credentials()
        with self.client() as client:
            reviewed_archive = self.backup(client)
        self.stop()
        shutil.rmtree(cfg.data_dir)
        second = self.result(self.archive_command(reviewed_archive, input_text="yes\n"))
        self._start_manual_archive_fixture()
        with self.client() as client:
            self.assertEqual(client.call("restore_acknowledge", restore_id=second["restore_id"], confirmed=True,
                                         **self.authorization())["proof"], "unproven_acknowledged")
        self._credential_record(second["restore_id"])
        self._credential_gate(self._fixture_credentials(), retired=[reviewed_credentials])
        self._search_position(query, [token, reviewed_token])

    def test_BK11d_real_daemon_refuses_connections_until_pending_renames_complete(self):
        import shutil
        import socket
        from pathlib import Path

        from upms import credentials

        args = {"query_text": "restore" + new_id(), "consequence_class": "explanation"}
        with self.client() as client:
            self.capture(client, args["query_text"])
            source = self.backup(client)
        earlier = self._fixture_credentials()
        token = self._search_position(args)
        self.stop()
        shutil.rmtree(self.product_cfg.data_dir)
        staged = self.result(self.archive_command(source, input_text="yes\n"))
        rid = staged["restore_id"]
        places = self.places()

        # Leave the staged instance in the same partial-rename state as the
        # library's mid_credential_rename stop. Start the actual serving daemon.
        def interrupt_after_owner():
            raise test_backup.Crash("restore.mid_credential_rename")

        with self.assertRaises(test_backup.Crash):
            credentials.complete_renames(places, rid, after_owner=interrupt_after_owner)
        self.assertTrue(credentials.read_credential(places.path("owner")) != earlier["owner"])
        self.proc = self._launch_restore_fixture("restore.hold_startup_rename")
        try:
            self.await_line(self.proc, (b"name=restore.hold_startup_rename",))
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as attempt:
                self.assertNotEqual(attempt.connect_ex(self.product_cfg.socket), 0,
                                    "the UPMS listener opened before credential replacement completed")
            for name in places.places()[1:]:
                self.assertTrue(Path(credentials.pending_name(places.path(name), rid)).is_file())
            self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.restore_record"), [(0,)])
            self.proc.stdin.write(b"r")
            self.await_line(self.proc, (b"upmsd: restore_waiting",))
        finally:
            self.proc.stdin.close()
        with self.client() as client:
            self.assertEqual(client.call("restore_acknowledge", restore_id=rid, confirmed=True,
                                         **self.authorization())["proof"], "unproven_acknowledged")
        self._credential_record(rid)
        self._credential_gate(self._fixture_credentials(), retired=[earlier])
        self._search_position(args, [token])

    def test_BK11g_scratch_restore_preserves_every_live_credential_during_load_and_after_rerun(self):
        import os
        import signal
        from dataclasses import replace
        from pathlib import Path

        from upms import credentials, crypto, daemon

        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
        cfg = self.product_cfg
        root = Path(cfg.data_dir).with_name(".d.restore-tests")
        places = self.places()
        active = self._fixture_credentials()
        live_files = {name: Path(places.path(name)).read_bytes() for name in active}

        def live_unchanged():
            for name, value in live_files.items():
                path = Path(places.path(name))
                self.assertTrue(path.read_bytes() == value, "scratch restore replaced a live credential")
                self.assertFalse(list(path.parent.glob(path.name + ".pending-*")),
                                 "scratch restore staged a credential in a live directory")
            self._credential_gate(active)
            for service in ("cli", "mcp"):
                with self.client(service) as client:
                    self.assertTrue(client.call("ping")["configured"])

        def stop_scratch():
            for item in root.glob("job-*/data"):
                daemon.pg_stop(replace(cfg, data_dir=str(item)))

        self.addCleanup(stop_scratch)
        live_unchanged()
        owned = {}                                            # the scratch secrets of both runs
        for interrupted in (True, False):
            with self.subTest(interrupted=interrupted):
                job = self._launch_restore_fixture("restore.mid_load", "--restore-job", "--test",
                                                   "--archive", str(source), "--kit", str(self.kit_file))
                try:
                    self.await_line(job, (b"name=restore.mid_load",))
                    live_unchanged()
                    scratch, = root.glob("job-*/data")
                    store = crypto.LocalKeyStore(str(scratch / "keys" / "kms.json"), create=False)
                    self.assertTrue(credentials.server_key(store) != credentials.server_key(
                        crypto.LocalKeyStore(cfg.key_store, create=False)))
                    scratch_places = credentials.CredentialPlaces(str(scratch / "restore-owner"),
                                                                  str(scratch / "credentials"))
                    for name in active:
                        path = Path(scratch_places.path(name))
                        pending = list(path.parent.glob(path.name + ".pending-*"))
                        self.assertEqual(len(pending), 1, "scratch must stage all fixture credentials")
                        self.assertEqual(pending[0].stat().st_mode & 0o777, 0o600)
                        self.assertFalse(path.exists())
                        owned[pending[0]] = credentials.read_credential(pending[0])
                    owned[scratch / "keys" / "kms.json"] = credentials.server_key(store)
                    self._secret_scan(owned)[1]()
                    # PostgreSQL has its own scratch socket, never a UPMS listener.
                    self.assertFalse(any(path.name == Path(cfg.socket).name for path in scratch.parent.rglob("*")))
                    if interrupted:
                        os.killpg(job.pid, signal.SIGKILL)
                        self.assertEqual(job.wait(30), -signal.SIGKILL)
                    else:
                        job.stdin.write(b"r")
                        observed, deadline = 0, monotonic() + 60
                        while job.poll() is None and monotonic() < deadline:
                            live_unchanged()                      # while the load runs
                            observed += 1
                        self.assertGreater(observed, 0)
                        self.assertEqual(job.wait(30), 0, "scratch restore failed after the load checkpoint")
                finally:
                    if job.poll() is None:
                        os.killpg(job.pid, signal.SIGKILL)
                        job.wait(30)
                    job.stdin.close()
                    job.stderr.close()
                live_unchanged()
                if not interrupted:
                    self._secret_scan(owned)[1]()                 # nothing of the scratch instance is left
        self.assertEqual([item.name for item in root.iterdir()], ["lock"])

    def test_T04_T156_BK11e_old_archive_search_respects_redaction_and_token_epoch(self):
        retained = "s08retainedsource"
        removed = "s08removedsource"
        with self.client() as client:
            original = self.capture(client, retained + " " + removed)
            redacted = released(client, client.call(
                "redact", request_id=new_id(), event_revision=original,
                remove_spans=[{"byte_start": len(retained), "byte_end": len(retained) + 1 + len(removed)}]))
            replacement = redacted["revision_id"]
            search_args = {"query_text": removed, "consequence_class": "explanation"}
            before = released(client, client.call("search", **search_args))
            old_token = before["snapshot_position"]
            self.assertIn("groups", released(client, client.call("search", min_position=old_token, **search_args)))
            source = self.backup(client)
            self.assertFalse(removed.encode() in source.read_bytes(), "plaintext found in the archive")
            self.capture(client, "Later archive-boundary fixture.")
        earlier = self._fixture_credentials()
        self._credential_gate(earlier)
        proof = self.authorization()["credential"]
        report = self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + proof + "\nyes\n"))
        self.assertEqual(report["state"], "replaying")
        self.stop()
        self.start()
        self._credential_record(report["restore_id"])
        self._credential_gate(self._fixture_credentials(), retired=[earlier])
        with self.client() as client:
            stale = released(client, client.call("search", min_position=old_token, **search_args))
            self.assertEqual(stale["error"], "position_unsatisfied")
            result = released(client, client.call("search", **search_args))
            self.assertEqual(result["groups"]["exact"], [])
            self.assertIsNone(result["absence"])
            skipped = result["coverage"]["execution"]["skipped"]
            self.assertTrue(any(part["part"] == "E1" and part["reason"] == "e1_unbuilt" for part in skipped))
            new_token = result["snapshot_position"]
            served = released(client, client.call("search", min_position=new_token, **search_args))
            self.assertEqual(served["groups"]["exact"], [])
            targeted = client.call("expand", revision=replacement, detail="full")
            self.assertIn(retained, targeted["content"])
            self.assertNotIn(removed, targeted["content"])
            released(client, targeted)
        for table in ("e1_body", "e2_body", "a_body"):
            count, = self.sql_target(f"SELECT count(*) FROM serving.{table}")[0]
            self.assertEqual(count, 0)

    def test_T04_rebuilt_exact_tiers_only_serve_the_retained_replacement(self):
        from upms.client import IndexClient
        from upms.index_jobs import REBUILD
        from upms.objectstore import ObjectStore
        from upms.worker import Worker

        retained = "s08retainedfixture"
        removed = "s08removedfixture src/removed_fixture.py"
        with self.client() as client:
            original = self.capture(client, retained + " " + removed)
            result = released(client, client.call(
                "redact", request_id=new_id(), event_revision=original,
                remove_spans=[{"byte_start": len(retained), "byte_end": len(retained) + 1 + len(removed)}]))
            replacement = result["revision_id"]
            source = self.backup(client)
            self.capture(client, "Later archive fixture boundary.")
        proof = self.authorization()["credential"]
        self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + proof + "\nyes\n"))
        self.stop()
        self.start()
        (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (replacement,))
        # The redaction's purge takes priority over index builds (``purge_priority``) and may still be
        # queued (``serving_blocked``) or running after the restart: wait, bounded, until the scope has
        # none unfinished. Waiting for ``purging`` alone let a queued purge start during the build.
        import time
        deadline = time.monotonic() + 120
        while self.sql_target("SELECT 1 FROM canonical.deletion WHERE state IN"
                              " ('requested', 'serving_blocked', 'purging', 'purge_failed')"
                              " AND barrier_cutoff ? %s", (scope,)):
            self.assertLess(time.monotonic(), deadline, "the redaction's purge did not finish")
            time.sleep(0.5)
        cfg = self.product_cfg
        with IndexClient(cfg.socket, self.places()) as client:
            store = ObjectStore(cfg.objects)
            try:
                worker = Worker(cfg.tenant, cfg.worker_conninfo(), store, client, admit_staging=True)
                for tier in ("E1", "E2"):
                    segment = worker.build(scope, REBUILD, tier=tier)
                    self.assertIsNotNone(segment)
                    self.assertTrue(replacement in segment.span_ranges, "exact rebuild omitted the retained span")
                    self.assertFalse(original in segment.span_ranges, "exact rebuild selected the superseded span")
            finally:
                store.close()
        with self.client() as client:
            args = {"consequence_class": "explanation"}
            remaining = released(client, client.call("search", query_text=retained, **args))
            self.assertTrue(remaining["groups"]["exact"] == [replacement], "retained span did not resolve")
            for term in removed.split():
                answer = released(client, client.call("search", query_text=term, **args))
                self.assertEqual(answer["groups"]["exact"], [])
                self.assertFalse(any(part["reason"] in {"e1_unbuilt", "e2_unbuilt"}
                                     for part in answer["coverage"]["execution"]["skipped"]))

    def test_X23_worker_parser_exit_leaves_daemon_and_canonical_input_intact(self):
        from contextlib import closing
        import subprocess
        import sys

        import psycopg

        from upms.client import IndexClient
        from upms.index_jobs import REBUILD, worker_lock
        from upms.objectstore import ObjectStore
        from upms.worker import Worker

        fixture = "s08parsercrashfixture"
        with self.client() as client:
            revision = self.capture(client, fixture)
        (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (revision,))
        before = self.sql_target("SELECT revision_id,payload_ref FROM canonical.event")
        child = """
import os
import sys
from upms import config, lexical, worker

def exit_in_parser(*args):
    os._exit(67)

cfg = config.load(sys.argv[1])
lexical.analyze_span = exit_in_parser
with worker.IndexClient(cfg.socket, worker.credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)) as client:
    job = worker.Worker(cfg.tenant, cfg.worker_conninfo(), worker.ObjectStore(cfg.objects), client)
    job.build(sys.argv[2], 'rebuild', lane='ordinary')
"""
        crashed = subprocess.run([sys.executable, "-c", child, str(self.path), scope],
                                 env=self.child_env(), capture_output=True, timeout=30)
        self.assertEqual(crashed.returncode, 67, "worker did not reach the parser failpoint")
        self.assertIsNone(self.proc.poll())
        self.assertTrue(self.sql_target("SELECT revision_id,payload_ref FROM canonical.event") == before,
                        "canonical input changed after the worker exit")
        self.assertEqual(self.sql_target("SELECT count(*) FROM serving.e1_body"), [(0,)])
        cfg = self.product_cfg
        with psycopg.connect(cfg.core_conninfo()) as conn:
            conn.execute("SET LOCAL lock_timeout='5s'")
            conn.execute("SELECT pg_advisory_xact_lock(%s)", (worker_lock(cfg.tenant, scope, "E1/daemon"),))
        with IndexClient(cfg.socket, self.places()) as client, closing(ObjectStore(cfg.objects)) as store:
            self.assertIsNotNone(Worker(cfg.tenant, cfg.worker_conninfo(), store, client).build(scope, REBUILD))
        with self.client() as client:
            answer = released(client, client.call("search", query_text=fixture, consequence_class="explanation"))
            self.assertTrue(answer["groups"]["exact"] == [revision], "committed input could not be served")

    def test_BK6_archive_status_and_hub_agree_for_old_verified_and_failed_latest(self):
        import datetime
        import shutil
        from pathlib import Path

        from upms import archive

        if not shutil.which("rclone"):
            self.skipTest("requires the local rclone backend")
        conf = Path(self.product_cfg.owner_dir) / "backup" / "rclone.conf"
        archive._write_file(str(conf), b"[s8bfixture]\ntype = local\n")
        remote = self.root / "s8b-remote"
        remote.mkdir()
        target = new_id()
        with self.client() as client:
            state = client.call("backup_config_set", **self.authorization(), request_id=new_id(),
                                targets=[{"target_id": target, "class": "remote", "policy": "dated",
                                          "locator": {"remote": "s8bfixture", "path": str(remote),
                                                      "backend": "local"}}])
            self.assertEqual(state["revision_no"], 2)
            self.capture(client)
            verified, = client.call("backup_run", target=target)["outcomes"]
            self.assertEqual(verified["state"], "current")
            status = client.call("status")["protection"]
            self.assertEqual(status["mode"], "archive")
            self.assertIn("no_verified_off_machine_copy", status["warnings"])
            row = next(row for row in status["targets"] if row["target_id"] == target)
            self.assertEqual(row["last_verified_success"]["name"], verified["name"])
            self.assertFalse(row["verified_off_machine"])
            self.assertTrue((remote / verified["name"]).is_file())
            # The remote is a separate local directory. Remove its credentials
            # from this attempt by replacing only the fixture backend config.
            conf.unlink()
            archive._write_file(str(conf), b"[anotherfixture]\ntype = local\n")
            failed, = client.call("backup_run", target=target)["outcomes"]
            self.assertEqual(failed["state"], "failed")
            status = client.call("status")["protection"]
            self.assertIn("last_attempt_failed", status["warnings"])
            hub = client.call("get_overview", level="L0", detail="excerpt")
            self.assertIn("last archive attempt failed", hub["content"])
            released(client, hub)


    def test_BK7_remote_config_marker_stays_out_of_instance_and_archive_files(self):
        import shutil
        from pathlib import Path

        from upms import archive

        if not shutil.which("rclone"):
            self.skipTest("requires rclone's non-networked local backend")
        marker = b"synthetic-s8b-rclone-config-secret-marker"
        conf = Path(self.product_cfg.owner_dir) / "backup" / "rclone.conf"
        archive._write_file(str(conf), b"[s8bfixture]\ntype = local\n# " + marker + b"\n")
        target = self.root / "s8b-privacy"
        target.mkdir()
        target_id = new_id()
        with self.client() as client:
            installed = client.call("backup_config_set", **self.authorization(), request_id=new_id(),
                                    targets=[{"target_id": target_id, "class": "remote", "policy": "dated",
                                              "locator": {"remote": "s8bfixture", "path": str(target),
                                                          "backend": "local"}}])
            self.assertEqual(installed["revision_no"], 2)
            self.capture(client)
            outcome, = client.call("backup_run", target=target_id)["outcomes"]
            self.assertEqual(outcome["state"], "current")
        self.assertIn(marker, conf.read_bytes())
        self.assertTrue((target / outcome["name"]).is_file())
        paths = [*Path(self.product_cfg.data_dir).rglob("*"), *target.iterdir()]
        for path in paths:
            if not path.is_symlink() and path.is_file():
                with path.open("rb") as file:
                    previous = b""
                    for data in iter(lambda: file.read(1 << 20), b""):
                        self.assertFalse(marker in previous + data, "rclone configuration copied into retained data")
                        previous = data[-len(marker):]



@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN and shutil.which("rclone"),
                     "requires real daemon and PostgreSQL Unix sockets, and rclone's local backend")
class RotatedSecrets(test_restore_assembly.ProcessFixture, unittest.TestCase):
    """BK-11's scan. Every program of the instance is started through ``ChildEnvironments``."""
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    archive_command = test_restore_assembly.ArchiveRestoreCommands.archive_command
    _fixture_credentials = ArchiveCases._fixture_credentials
    _launch_restore_fixture = ArchiveCases._launch_restore_fixture
    _start_manual_archive_fixture = ArchiveCases._start_manual_archive_fixture
    _secret_scan = ArchiveCases._secret_scan

    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="uce-")
        self.addCleanup(folder.cleanup)
        self.children = ChildEnvironments(folder.name, test_restore_assembly.PG_BIN)
        self.enterContext(self.children.observed(test_restore_assembly))
        test_restore_assembly.ArchiveRestoreCommands.setUp(self)

    def test_BK11_rotated_secrets_stay_out_of_live_storage_and_the_decrypted_archive(self):
        import getpass
        import os
        import selectors
        import subprocess
        from pathlib import Path

        from upms import archive, credentials, crypto, recovery_log, restore

        from .test_credentials import encodings

        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
        self.stop()
        shutil.rmtree(self.product_cfg.data_dir)
        self.children.seen()                                      # only the restore's children count below
        restored = self.archive_command(source, input_text="yes\n")
        rid = self.result(restored)["restore_id"]
        cfg = self.product_cfg
        places = self.places()
        issued = {name: credentials.read_credential(credentials.pending_name(places.path(name), rid))
                  for name in places.places()}
        kms = crypto.LocalKeyStore(cfg.key_store, create=False)
        owned = {Path(places.path(name)): secret for name, secret in issued.items()}
        owned[Path(cfg.key_store)] = credentials.server_key(kms)
        needles = [encoding for secret in owned.values() for encoding in encodings(secret)]
        self.children.check(self, needles, [
            ("python", "--restore-job"), ("initdb", "--data-checksums"), ("pg_ctl", "start"),
            ("pg_restore", "--single-transaction")])

        self._start_manual_archive_fixture()
        self.assertTrue(self._fixture_credentials() == issued, "start-up placed other secrets than the restore issued")
        remote = self.root / "remote"
        remote.mkdir()
        archive._write_file(str(Path(cfg.owner_dir) / "backup" / "rclone.conf"), b"[fixture]\ntype = local\n")
        with self.client() as client:
            self.assertEqual(client.call("restore_acknowledge", restore_id=rid, confirmed=True,
                                         **self.authorization())["proof"], "unproven_acknowledged")
            client.call("backup_config_set", **self.authorization(), request_id=new_id(), targets=[
                {"target_id": self.tid, "class": "local", "policy": "dated", "locator": {"path": str(self.target)}},
                {"target_id": new_id(), "class": "remote", "policy": "dated",
                 "locator": {"remote": "fixture", "path": str(remote), "backend": "local"}}])
            outcomes = client.call("backup_run")["outcomes"]
            self.assertEqual([item["state"] for item in outcomes], ["current", "current"])
            client.call("hostcheck")
        self.children.check(self, needles, [
            ("python", "manual"), ("pg_ctl", "start"), ("python", "--serve"), ("pg_dump", "--data-only"),
            ("python", "upms.backup_worker"), ("rclone", "copyto")])

        scan, scan_files = self._secret_scan(owned)
        for name, output in (("output", restored.stdout), ("diagnostics", restored.stderr)):
            scan(output.encode(), "restore command " + name)
        second = next(path for item in outcomes if (path := self.target / item["name"]).is_file())
        validated = archive.validate(str(second), archive.Kit.parse(self.kit_file.read_text()),
                                     str(self.root / "decrypted"), pg_bin=cfg.pg_bin)
        scan(json.dumps(validated.keys()).encode(), "decrypted archive key part")
        dumps = [part for part in validated.manifest["parts"] if part.endswith(".dump")]
        self.assertIn("db/canonical.dump", dumps)
        for part in dumps:                                        # its rows are compressed in the archive
            text = subprocess.run([os.path.join(cfg.pg_bin, "pg_restore"), "-f", "-", validated.part(part)],
                                  capture_output=True, timeout=30, check=True)
            scan(text.stdout, "decrypted archive database part")
        log = recovery_log.RecoveryLog(kms.get_secret(restore.LOG_KEY_SECRET),
                                       recovery_log.FileLogCopy.open_local(cfg.local_log), None)
        scan(json.dumps([entry.body for entry in log.entries()]).encode(), "recovery log entries")
        scan_files()
        dump = subprocess.run([os.path.join(cfg.pg_bin, "pg_dump"), "-d", cfg.super_conninfo(getpass.getuser())],
                              capture_output=True, timeout=30)
        self.assertEqual(dump.returncode, 0, "retained cluster's database export failed")
        scan(dump.stdout, "database export")
        scan(dump.stderr, "database export diagnostics")
        with selectors.DefaultSelector() as ready:
            ready.register(self.proc.stderr, selectors.EVENT_READ)
            while ready.select(0):
                log = os.read(self.proc.stderr.fileno(), 1 << 20)
                if not log:
                    break
                scan(log, "daemon diagnostics")


class RestoreIdentityCases(InjectedClock, test_restore.RestoreCase):
    record = test_increment16c6b_db.Recovery.record
    restored_jobs = test_increment16c6b_db.Recovery.restored_jobs
    _due = test_increment16c5_db.RestoreParts._due
    _operations = test_increment16c5_db.RestoreParts._operations

    def test_X30_new_capture_keeps_fresh_revision_and_logical_id_after_deletion_and_restore(self):
        from upms import authz, reads
        from upms.errors import UpmsError

        payload = "Synthetic capture with identical bytes across deletion and restore."
        original = self.record(self.committer, self.store, payload)
        identity_sql = "SELECT logical_id FROM canonical.record WHERE revision_id=%s"
        logical, = self.sql(identity_sql, (original,))[0]
        cut = self.archive_cls()
        ops = self._operations()
        args = self._due(ops, {"scope": self.ids["scope"], "logical_id": logical})
        committed = ops.run(principal=self.owner, request_id=new_id(), operation="deletion_barrier", args=args)
        self.assertEqual(committed.outcome, "committed")
        live = self.record(self.committer, self.store, payload)
        live_logical, = self.sql(identity_sql, (live,))[0]
        out = self.restore(cut, surviving=self.local_log.raw(), in_place=True)
        jobs, _ = self.restored_jobs(out)
        with reads.read_snapshot(out["core"]) as conn:
            with self.assertRaisesRegex(UpmsError, "not_found_or_unauthorized"):
                reads.target(conn, authz.Caller(self.owner), self.tenant, original)
        current = self.record(jobs.committer, jobs.store, payload)
        current_logical, = self.q(out["core"], identity_sql, (current,))[0]
        self.assertEqual(len({original, live, current, logical, live_logical, current_logical}), 6)
        with reads.read_snapshot(out["core"]) as conn:
            target = reads.target(conn, authz.Caller(self.owner), self.tenant, current)
            self.assertTrue(reads._text(jobs.committer, jobs.store, target) == payload.encode())


class RestoreRestrictionCases(InjectedClock, test_restore.RestoreCase):
    record = test_increment16c6b_db.Recovery.record
    restored_jobs = test_increment16c6b_db.Recovery.restored_jobs
    _due = test_increment16c5_db.RestoreParts._due
    _operations = test_increment16c5_db.RestoreParts._operations

    def test_BK3_proven_archive_replays_four_restrictions_and_never_admits_removed_local_processors(self):
        import os

        from upms import authz, bootstrap, capture, deferred_language, embedding, lang, language_worker, reads, sessions
        from upms.errors import UpmsError
        from upms.resources import Processing

        scope = self.ids["scope"]
        ops = self._operations()

        def reconfigure(eligible):
            revision, = self.sql("SELECT config_revision FROM canonical.scope WHERE scope_id=%s", (scope,))[0]
            changed = ops.run(principal=self.owner, request_id=new_id(), operation="scope_config", args={
                "scope_id": scope, "expected_revision": revision, "eligible_processors": eligible,
                "quota_bytes": 1 << 30, "default_session_grant": bootstrap.DEFAULT_SESSION_GRANT})
            self.assertEqual(changed.outcome, "committed")

        processors = [capture.LANGUAGE_PROCESSOR, embedding.PROCESSOR]
        reconfigure(processors)
        deleted = self.record(self.committer, self.store, "Synthetic old candidate slated for removal.")
        tagged = self.record(self.committer, self.store, "Synthetic old candidate slated for tagging.")
        kept = self.record(self.committer, self.store, "Synthetic unchanged record in the recovered scope.")
        session = sessions.session_open(
            self.committer, owner=self.owner, transmitter=self.ids["services"]["mcp"], request_id=new_id(),
            integration_name="fixture", integration_build="1", binding="conservative").result["session_id"]
        cut = self.archive_cls()
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id=%s", (deleted,))[0]
        due = self._due(ops, {"scope": scope, "logical_id": logical})
        for operation, args in (
                ("deletion_barrier", due),
                ("session_grant", {"scope_id": scope, "session_id": session, "expected_revision": 0,
                                   "grant": {**bootstrap.DEFAULT_SESSION_GRANT, "read": False},
                                   "transmitter": self.ids["services"]["cli"]}),
                ("restriction_tag", {"target": tagged, "tag": "embargo"})):
            outcome = ops.run(principal=self.owner, request_id=new_id(), operation=operation, args=args,
                              transmitter=args.get("transmitter"))
            self.assertEqual(outcome.outcome, "committed")
        reconfigure([])
        out = self.restore(cut, surviving=self.local_log.raw(), in_place=True)
        self.assertEqual(out["proof"], "proven")
        jobs, _ = self.restored_jobs(out)
        jobs.model_directory = os.environ["UPMS_E5_DIR"]
        self.assertEqual(self.q(out["core"], "SELECT grant_rights->>'read' FROM canonical.session_grant"
                                " WHERE session_id=%s AND scope_id=%s", (session, scope)), [("false",)])
        self.assertEqual(self.q(out["core"], "SELECT restriction_tags FROM canonical.record WHERE revision_id=%s",
                                (tagged,)), [(["embargo"],)])
        self.assertEqual(self.q(out["core"], "SELECT c.eligible_processors FROM canonical.scope s"
                                " JOIN canonical.scope_config c ON c.scope_id=s.scope_id"
                                " AND c.revision_no=s.config_revision WHERE s.scope_id=%s", (scope,)), [([],)])
        with reads.read_snapshot(out["core"]) as conn:
            self.assertIsNone(embedding.policy(conn, self.tenant, scope))
            with self.assertRaisesRegex(UpmsError, "not_found_or_unauthorized"):
                reads.target(conn, authz.Caller(self.owner), self.tenant, deleted)
            self.assertIsNotNone(reads.target(conn, authz.Caller(self.owner), self.tenant, kept))
            with self.assertRaisesRegex(UpmsError, "not_found_or_unauthorized"):
                reads.target(conn, authz.Caller(self.owner, session), self.tenant, kept)
        counts = "SELECT count(*) FROM canonical.processing WHERE tenant_id=%s"
        before = self.q(out["core"], counts, (self.tenant,))
        with (patch.object(lang, "tag", side_effect=AssertionError("removed language processor received input")),
              patch.object(language_worker, "call_each", side_effect=AssertionError("removed language processor received input")),
              patch.object(embedding.LocalModel, "get", side_effect=AssertionError("removed model was loaded"))):
            live = self.record(jobs.committer, jobs.store, "A synthetic capture on the recovered instance.")
            self.assertEqual(jobs.schedule(tier="A"), [])
            with self.assertRaisesRegex(UpmsError, "processor_ineligible"):
                jobs.queue(scope, new_id(), "A")
            self.assertFalse(deferred_language.run_once(jobs, Processing(), lambda _: None))
        self.assertEqual(self.q(out["core"], counts, (self.tenant,)), before)
        self.assertEqual(self.q(out["core"], "SELECT language FROM canonical.span WHERE revision_id=%s", (live,)),
                         [("und",)])


class RestoreCases(InjectedClock, test_restore.RestoreCase):
    record = test_increment16c6b_db.Recovery.record
    reviewed = test_increment16c6b_db.Recovery.reviewed
    restored_jobs = test_increment16c6b_db.Recovery.restored_jobs
    _due = test_increment16c5_db.RestoreParts._due
    _operations = test_increment16c5_db.RestoreParts._operations

    def test_F1_man_BK3_tagged_source_stays_deferred_even_after_review(self):
        from upms import authz, deferred_language, language_worker, reads
        from upms.errors import UpmsError
        from upms.resources import Processing
        from .fretrieval import F_TAG

        out = self.restore(self.archive_cls())
        jobs, ops = self.restored_jobs(out)
        tagged = [self.record(jobs.committer, jobs.store, F_TAG.text) for _ in range(2)]
        for revision in tagged:
            tag = ops.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                          args={"target": revision, "tag": F_TAG.tag})
            self.assertEqual(tag.outcome, "committed")
        lanes = Processing()

        def manifests():
            return self.q(out["core"], "SELECT m.input_revisions,m.input_coverage,p.outcome,"
                          " r.restriction_tags,p.revision_id"
                          " FROM canonical.input_manifest m JOIN canonical.processing p"
                          " ON p.input_manifest_ref=m.manifest_id JOIN canonical.record r USING (revision_id)"
                          " WHERE p.invoker='indexer'"
                          " AND p.processing_kind='language_tags' ORDER BY m.commit_position,p.commit_position")

        with patch.object(language_worker, "call_each", wraps=language_worker.call_each) as detect:
            self.assertFalse(deferred_language.run_once(jobs, lanes, lambda _: None))
            detect.assert_not_called()
            self.reviewed(out, jobs.committer, ops)
            for ordinal, revision in enumerate(tagged, 1):
                self.assertTrue(deferred_language.run_once(jobs, lanes, lambda _: None))
                rows = manifests()
                self.assertEqual(len(rows), ordinal)
                self.assertTrue(rows[-1][:3] == ([], {"excluded": [
                    {"revision_id": revision, "reason": "processor_ineligible"}]}, "cancelled"),
                    "a tagged-only attempt must record one exclusion and no input")
                _, _, _, tags, attempt = rows[-1]
                self.assertEqual(tags, [F_TAG.tag])
                with reads.read_snapshot(out["core"]) as conn:
                    with self.assertRaises(UpmsError) as denied:
                        authz.require(conn, authz.Caller(self.owner), attempt, "r")
                    self.assertEqual(denied.exception.code, "not_found_or_unauthorized")
            self.assertFalse(deferred_language.run_once(jobs, lanes, lambda _: None))
            detect.assert_not_called()
            visible = self.record(jobs.committer, jobs.store, F_TAG.note)
            with jobs.committer._connection() as conn:
                restored_scope = conn.execute("SELECT restore_ref FROM canonical.scope_config"
                                              " WHERE scope_id=%s AND restore_ref IS NOT NULL"
                                              " ORDER BY revision_no DESC LIMIT 1", (self.ids["scope"],)).fetchone()[0]
                conn.execute("UPDATE canonical.span SET language='und',language_confidence=NULL,language_deferred=%s"
                             " WHERE revision_id=%s", (restored_scope, visible))
            detect.reset_mock()
            fired = []

            def at_manifest(point):
                if point == "language.after_manifest":
                    detect.assert_not_called()
                    inputs, coverage, outcome, tags, attempt = manifests()[-1]
                    self.assertTrue([row["revision_id"] for row in inputs] == [visible])
                    self.assertFalse(coverage.get("excluded"))
                    self.assertEqual(outcome, "uncertain")
                    self.assertEqual(tags, [])
                    with reads.read_snapshot(out["core"]) as conn:
                        authz.require(conn, authz.Caller(self.owner), attempt, "r")
                    fired.append(point)

            self.assertTrue(deferred_language.run_once(jobs, lanes, at_manifest))
            self.assertEqual(fired, ["language.after_manifest"])
            self.assertFalse(deferred_language.run_once(jobs, lanes, lambda _: None))
            detect.assert_called_once()

        inspected = self.q(out["core"], "SELECT revision_id,analysis_generation,language_deferred IS NOT NULL"
                           " FROM canonical.span WHERE revision_id = ANY(%s)", ([visible, *tagged],))
        actual = {revision: (generation, deferred) for revision, generation, deferred in inspected}
        self.assertTrue(actual == {visible: (1, False), **dict.fromkeys(tagged, (0, True))})
        excluded = [row["revision_id"] for _, coverage, *_ in manifests() for row in coverage.get("excluded", [])]
        self.assertTrue(excluded == tagged, "each excluded revision must appear exactly once")

    def test_F_R3_03_deferred_manifest_exclusion_has_an_indexed_lookup(self):
        from upms import capture, deferred_language

        with self.committer._connection().transaction():
            conn = self.committer._connection()
            conn.execute("SET LOCAL enable_seqscan=off")
            plan = conn.execute(
                "EXPLAIN (COSTS OFF) SELECT r.revision_id FROM canonical.record r WHERE r.tenant_id=%s"
                + deferred_language._UNRECORDED, (self.tenant, capture.LANGUAGE_PROCESSOR)).fetchall()
        self.assertTrue(any("Bitmap Index Scan on input_manifest_excluded_gin" in line for line, in plan),
                        "the correlated exclusion lookup has no usable GIN index")

    def test_F_R3_02_second_human_is_rejected_by_the_unchanged_tenant_constraint(self):
        import psycopg

        conn = self.committer._connection()
        with self.assertRaises(psycopg.errors.UniqueViolation) as denied, conn.transaction():
            conn.execute("INSERT INTO canonical.principal"
                         " (principal_id,tenant_id,commit_position,committed_at,principal_kind,credential_hmac)"
                         " SELECT %s,tenant_id,commit_position,committed_at,principal_kind,credential_hmac"
                         " FROM canonical.principal WHERE principal_id=%s", (new_id(), self.owner))
            self.fail("the same-tenant second human was accepted")
        self.assertEqual(denied.exception.diag.constraint_name, "principal_one_human")

    def test_Q4_1_restart_resolves_a_still_valid_operation_once(self):
        from upms import recovery_log
        from .test_backup import Crash

        revision = self.record(self.committer, self.store, "Synthetic valid restart and replay fixture.")
        ref, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id=%s", (revision,))[0]
        ops = self._operations()
        args = self._due(ops, {"scope": self.ids["scope"], "logical_id": ref})
        request = new_id()
        head = self.log.head
        with patch.object(self.committer, "commit_bound", side_effect=Crash("before canonical transaction")):
            with self.assertRaises(Crash):
                ops.run(principal=self.owner, request_id=request, operation="deletion_barrier", args=args)
        pending = self.log.head
        self.assertGreater(pending, head)
        self.assertNotIn(pending, self.log.resolved())
        self.assertEqual(self.sql("SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id=%s", (ref,)), [])
        restarted = recovery_log.RecoveryLog(self.log.key, self.log.local, None)
        new_ops = self._operations(restarted)
        self.assertEqual(new_ops.resolve_unresolved(), [(pending, "committed")])
        decided = restarted.head
        self.assertEqual(new_ops.resolve_unresolved(), [])
        self.assertEqual(restarted.head, decided)
        self.assertTrue(new_ops.run(principal=self.owner, request_id=request,
                                    operation="deletion_barrier", args=args).replayed)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                  (revision,)), [(1,)])

    def test_Q4_1_restart_after_durable_decision_does_not_run_deletion_again(self):
        from upms import recovery_log
        from .test_backup import Crash

        revision = self.record(self.committer, self.store, "Synthetic durable decision fixture.")
        (logical,), = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id=%s", (revision,))
        ops = self._operations()
        args = self._due(ops, {"scope": self.ids["scope"], "logical_id": logical})
        request = new_id()
        append = self.log.append

        def after_append(body, **options):
            entry = append(body, **options)
            if body["kind"] == "commit":
                raise Crash("after durable decision")
            return entry

        with patch.object(self.log, "append", side_effect=after_append):
            with self.assertRaises(Crash):
                ops.run(principal=self.owner, request_id=request, operation="deletion_barrier", args=args)
        decided = self.log.head
        self.assertEqual(self.log.entry(decided).body["kind"], "commit")
        restarted = recovery_log.RecoveryLog(self.log.key, self.log.local, None)
        new_ops = self._operations(restarted)
        with patch.object(new_ops, "_resolve", side_effect=AssertionError("decided operation was run again")):
            self.assertEqual(new_ops.resolve_unresolved(), [])
            retry = new_ops.run(principal=self.owner, request_id=request, operation="deletion_barrier", args=args)
            self.assertTrue(retry.replayed)
        self.assertEqual(restarted.head, decided)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                  (revision,)), [(1,)])


class RemoteCopyCases(test_backup.BackupCase):
    def test_BK2_remote_crash_points_preserve_a_verified_copy_with_or_without_rename(self):
        import os
        import shutil
        from upms import archive, backup

        if not shutil.which("rclone"):
            self.skipTest("requires rclone with the non-networked local backend")
        self.rclone_conf = os.path.join(self.dir("rclone"), "rclone.conf")
        archive._write_file(self.rclone_conf, b"[s8bfixture]\ntype = local\n")
        points = ("archive.after_partial", "archive.after_verify", "archive.after_move",
                  "archive.after_record", "archive.before_old_delete")
        for can_move in (True, False):
            target = {"target_id": new_id(), "class": "remote", "policy": "single",
                      "locator": {"remote": "s8bfixture", "path": self.dir("remote"), "backend": "local",
                                  "can_move": can_move}}
            kit = self.enable([target])
            self.assertEqual(self.writer().run()[0].state, "current")
            for point in points:
                with self.subTest(can_move=can_move, point=point):
                    fired = []

                    def crash(name):
                        if name == point:
                            fired.append(name)
                            raise test_backup.Crash(name)

                    with self.assertRaises(test_backup.Crash):
                        self.writer(hook=crash).run()
                    self.assertEqual(fired, [point])
                    adapter = backup.open_target(target, rclone_config=self.rclone_conf)
                    current = {name for name, state in self.state_of(target["target_id"]) if state == "current"}
                    self.assertTrue(current)
                    self.assertTrue(current <= set(adapter.names()))
                    best, _ = backup.discover(adapter, kit, self.dir("proof"), pg_bin=test_backup.PG_BIN)
                    self.assertIsNotNone(best)
            final, = self.writer().run()
            self.assertEqual(final.state, "current")
            self.assertEqual(os.listdir(target["locator"]["path"]), [final.name])


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires local PostgreSQL and replica log sockets")
class PhysicalCopyCases(test_restore_assembly.ReplicaRecoveryCommands):
    archive_wal = True

    def test_X18_WAL_and_archive_copy_do_not_hold_plaintext(self):
        from pathlib import Path

        from upms import replica_backup

        self.enable()
        text = "Synthetic private copy marker c16c8b-32900."
        captured = self.call("capture_direct", request_id=new_id(), text=text)
        self.assertEqual(captured["result"]["outcome"], "committed")
        archive_path, _ = self.make_archive()
        repo = self.physical_repository()
        # A restore-point label is deliberately clear in PostgreSQL's WAL format.
        # This tests the copy encryption independently of UPMS's unit encryption.
        wal_marker = b"synthetic-wal-positive-control-16c8b"
        name, = self.sql("SELECT pg_walfile_name(pg_create_restore_point(%s))", (wal_marker.decode(),))[0]
        self.sql("SELECT pg_switch_wal()")
        replica_backup.spool(Path(self.primary.data) / "pg_wal" / name, name, repo.spool)

        def contains(path, marker):
            with path.open("rb") as stream:
                previous = b""
                for data in iter(lambda: stream.read(1 << 20), b""):
                    if marker in previous + data:
                        return True
                    previous = data[-(len(marker) - 1):]
            return False

        self.assertTrue(contains(repo.spool / name, wal_marker), "raw WAL lacks the plaintext witness")
        self.finish_physical_cut(repo)
        encrypted = list(repo.root.rglob("*.age"))
        self.assertTrue(encrypted)
        wal = [path for path in encrypted if path.parent == repo.root]
        self.assertTrue(wal)
        self.assertTrue((repo.root / (name + ".age")).is_file(), "the witnessed segment was not copied")
        for path in (archive_path, *encrypted):
            self.assertFalse(contains(path, wal_marker), "retained replica WAL exposes the plaintext witness")
            self.assertFalse(contains(path, text.encode()), "fixture plaintext in a retained copy")
        for path in wal:
            with path.open("rb") as stream:
                header = b"age-encryption.org/v1"
                self.assertEqual(stream.read(len(header)), header)
