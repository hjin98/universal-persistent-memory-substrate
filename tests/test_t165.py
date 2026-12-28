"""Boost T165: steps, states and assertions of evidence rows that their named tests leave out.

Each test names its row and the missing part. The expected results come from the evidence specification
1.90, D4 0.86 with Amendment 1 and the annex, not from the program. No test here closes a row by itself."""
from __future__ import annotations

import concurrent.futures
import json
import threading
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from itertools import combinations
from unittest.mock import patch

import psycopg

from upms import capture, delivery, lexical, lifecycle, overview, release
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD

from tools.study import reports

from . import test_contained_restore_db, test_increment11e_db, test_increment16c8c_db, test_lifecycle
from .dbclock import InjectedClock
from .test_increment11a_db import word
from .test_overview import SCAN_CLOCK
from .test_session_capture import NONE, fields

AFTER_COMMIT = "release.after_commit_before_send"


class HeldReads(test_increment11e_db.RetrievalFixture):
    """T02 (D1), case (a): "delete and, separately, correct a record while reads of it are held"."""
    change = test_lifecycle.BarrierFixture.change
    prepare_delete = test_lifecycle.BarrierFixture.prepare_delete
    wait_until = test_lifecycle.BarrierFixture.wait_until

    def test_T02a_every_content_read_held_after_its_commit_writes_nothing_of_the_changed_record(self):
        """The named tests hold ``expand`` only. The oracle is the bytes on the agent's stream."""
        for change in ("delete", "correct"):
            for operation in ("search", "get_evidence", "get_history", "get_overview", "get_context"):
                with self.subTest(change=change, operation=operation):
                    marker = word()
                    target = self.put(f"Held {marker} statement.")
                    self.build(APPEND)
                    args = {"search": {"query_text": marker}, "get_evidence": {"item": target},
                            "get_history": {"logical_id": self.logical(target), "detail": "full"},
                            "get_overview": {"level": "L1"}, "get_context": {"task_ref": marker}}[operation]
                    with patch.object(overview, "time", SCAN_CLOCK):
                        server, out, _ = self.mcp_server()
                        control = self.rpc(server, out, "tools/call", {"name": "upms_" + operation, "arguments": args})
                        # The same read, not held, does carry the record.
                        self.assertIn(target, json.dumps(control))
                        token = self.prepare_delete(target) if change == "delete" else None
                        server, out, _ = self.mcp_server()
                        out.seek(0)
                        out.truncate()
                        hold = self.inst.delivery.failpoints = delivery.Failpoints({AFTER_COMMIT: "hold"})
                        with concurrent.futures.ThreadPoolExecutor() as pool:
                            held = pool.submit(server.tool_call, 7, {"name": "upms_" + operation, "arguments": args})
                            try:
                                self.wait_until(lambda: hold.fired == [AFTER_COMMIT])
                                self.assertEqual(out.getvalue(), b"")
                                done = self.change(change, target, token=token)
                                self.assertEqual((done["error"], done["result"]["status"]),
                                                 (None, "serving_blocked" if change == "delete" else "applied"))
                                self.assertEqual(out.getvalue(), b"")
                            finally:
                                hold.release(AFTER_COMMIT)
                                self.inst.delivery.failpoints = delivery.Failpoints()
                            held.result(10)
                    self.assertEqual(json.loads(out.getvalue())["result"],
                                     {"content": [{"type": "text", "text": '{"error":"release_revoked"}'}],
                                      "isError": True})
                    self.assertNotIn(marker.encode(), out.getvalue())
                    self.assertNotIn(target.encode(), out.getvalue())


class Exposure(test_increment11e_db.RetrievalFixture):
    """T63 (F5): "Each write is `exposed_to` exactly the releases before it"."""

    def open(self, **options):
        conn = self.connection("mcp")
        receipt = self.ok(conn, "session_open", request_id=new_id(),
                          integration={"name": "codex", "build": "fixture"}, **options)
        self.assertEqual(receipt["outcome"], "committed")
        return conn

    def exposed(self, revision):
        """The context-sharing group and the releases of a write's one exposure edge."""
        (parent,), = self.sql("SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision = %s"
                              " AND edge_kind = 'exposed_to_session_releases'", (revision,))
        group, _, position = parent.removeprefix("releases:").rpartition("@")
        with psycopg.connect(self.core_dsn) as conn:
            return group, release.releases_covered(conn, group, int(position), self.tenant)

    def test_T63_every_write_of_one_session_names_exactly_the_releases_before_it(self):
        """The named tests look at one release or one class each. Here the harness keeps its own ordered list
        over the whole script: hub, reads, a failed record, a committed release that is not sent, a deletion,
        a resume."""
        first, second = (self.put(f"Released source {word()}.") for _ in range(2))
        key = "t63-" + word()
        with patch.object(self.inst, "cfg", replace(self.inst.cfg, binding="per_session")):
            conn, released = self.open(session_key=key), []

            def answered(out):
                env = self.envelope(out)
                self.assertIsNone(env["error"], env)
                released.append(env["release_record_ref"])
                return env

            def written(out):
                """The write's own acknowledgement comes after it."""
                before = list(released)
                revision = answered(out)["result"]["revision_id"]
                self.assertEqual(self.exposed(revision)[1], before)
                return revision

            def note(text):
                return written(self.send(conn, "save_note", text=text, marks=[], declarations=NONE, request_id=new_id()))

            answered(self.send(conn, "expand", revision=first))
            with patch.object(overview, "time", SCAN_CLOCK):
                answered(self.send(conn, "get_overview", level="L0"))
            text = f"A note after the hub {word()}."
            early = note(text)
            for point, stands in (("release.before_commit", False), (AFTER_COMMIT, True)):
                count = self.sql("SELECT count(*) FROM canonical.release")[0][0]
                with patch.object(self.inst.delivery, "failpoints", delivery.Failpoints({point: "fail"})):
                    if stands:
                        with self.assertRaises(delivery._Injected):
                            self.call(conn, "expand", revision=second)
                    else:       # "a release whose record fails is not sent"
                        self.assertEqual(self.call(conn, "expand", revision=second),
                                         {"id": 7, "error": "release_unavailable"})
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.release")[0][0], count + stands)
                if stands:
                    (ref,), = self.sql("SELECT release_id FROM canonical.release WHERE session_id = %s"
                                       " AND operation = 'expand' AND released_revisions ? %s", (conn.session_id, second))
                    released.append(ref)
                note(f"A note after {point}.")
            written(self.send(conn, "save_checkpoint", **fields(key), declarations=NONE, request_id=new_id()))
            self.drop([first], self.owner)
            self.assertEqual(self.envelope(self.send(self.owner, "expand", revision=first))["error"],
                             {"error": "not_found_or_unauthorized"})
            out = self.send(conn, "expand", revision=early, detail="full")
            answered(out)
            self.assertIn(text, out["content"])            # "notes written from a deleted record stay readable"
            session = conn.session_id
            conn = self.open(session_key=key)
            self.assertEqual(conn.session_id, session)     # "resume keeps `session_id`"
            note("A note after the resume.")
        direct = self.put("A direct entry of the owner.")
        self.assertEqual(self.sql("SELECT edge_kind FROM canonical.ancestry_edge WHERE child_revision = %s", (direct,)),
                         [])

    def test_T63_under_the_conservative_binding_every_agent_session_shares_one_group(self):
        source, key = self.put(f"Shared source {word()}."), "t63-" + word()
        self.assertEqual(self.inst.cfg.binding, "conservative")
        old, new = self.open(session_key=key), self.open()
        resumed = self.open(session_key=key)
        groups = set()
        for reader in (old, new, resumed):
            ref = self.envelope(self.send(reader, "expand", revision=source))["release_record_ref"]
            for writer in (old, new, resumed):
                group, covered = self.exposed(self.own("A note in the shared group.", conn=writer))
                groups.add(group)
                self.assertIn(ref, covered)
        self.assertEqual(len(groups), 1)


class Unconfirmed(InjectedClock, test_increment11e_db.RetrievalFixture):
    """T84 (TE-12): "do not confirm" ... "nothing happens without confirmation"."""

    def test_T84_an_unconfirmed_preview_deletes_nothing_however_long_the_maintenance_runs(self):
        """The named test looks once, right after the preview. A year of the daemon's periodic work follows here."""
        text = f"Kept statement {word()}."
        target = self.put(text)
        self.build()

        def state():
            tables = {name: self.sql(f"SELECT * FROM canonical.{name} WHERE {column} = %s", (target,))
                      for name, column in (("tombstone", "logical_or_revision_id"), ("event", "revision_id"),
                                           ("key_inventory", "subject_ref"), ("span", "revision_id"))}
            return (tables, self.sql("SELECT count(*) FROM canonical.deletion"),
                    self.sql("SELECT revision_id FROM canonical.control WHERE target_refs ? %s", (target,)),
                    [entry.body for entry in self.inst.logged.log.entries()], self.inst.store.exists(target))

        before = state()
        self.assertTrue(before[-1])
        token, _, _ = self.preview([target], self.owner)
        self.assertEqual(state(), before)
        start = datetime(2032, 1, 1, tzinfo=timezone.utc)
        for days in (1, 2, 40, 400):
            self.at(start + timedelta(days=days))
            for _ in range(3):
                self.inst.purge.tick()
            self.inst.index_outbox.drain_ready(128)
            self.inst.projection.run(limit=128)
            capture.expire_uncommitted(self.inst.committer, self.inst.store)
            lifecycle.expire_stages(self.inst.logged)
            self.assertEqual(state(), before, days)
            self.assertIn(text, self.send(self.owner, "expand", revision=target, detail="full")["content"])
        # The same preview's explicit confirmation is what deletes.
        self.assertIsNone(self.envelope(self.confirm(token, self.owner))["error"])
        self.assertEqual(self.envelope(self.send(self.owner, "expand", revision=target))["error"],
                         {"error": "not_found_or_unauthorized"})
        self.assertNotEqual(state(), before)


class Declared(test_increment11e_db.RetrievalFixture):
    """T150 (RT7): "with a wrong but readable referent ... accepted and labeled the agent's"."""

    def test_T150_a_wrong_but_readable_referent_is_accepted_and_shown_as_the_writers_own(self):
        """The named test checks the author of a coordination line, not where the declaration itself is shown.
        D4 §8.4: "Declarations are labeled as the speaker's"; annex R7: interpretations never replace text."""
        mention = word()
        wrong = self.put("An unrelated recipe for soup.")
        declared = [{"kind": "referent", "mention": mention, "referent_ref": wrong}]
        text = f"He signed {mention} on Tuesday."
        note = self.own(text, declarations=declared)
        record = self.create(value=text, declarations=declared)["revision_id"]
        for revision in (note, record):
            with self.subTest(kind="note" if revision == note else "coordination"):
                out = self.send(self.mcp, "get_evidence", item=revision)
                body = json.loads(out["result"])
                shown, = [row for row in body["evidence"] if row["kind"] == "declaration"]
                self.assertEqual((shown["mention"], shown["referent"]), (mention, wrong))
                # Whose declaration it is: the writing agent's record, of the model's class and not the owner's words.
                self.assertIn("M", body["source_classes"])
                self.assertNotIn("A", body["source_classes"])
                self.assertIn(body["attribution"]["channel"], ("agent_note", "coordination"))
                self.assertIn(body["attribution"]["channel"], out["content"])
                self.assertEqual(self.sql("SELECT session_id FROM canonical.event WHERE revision_id = %s"
                                          " UNION SELECT session_id FROM canonical.coordination WHERE revision_id = %s",
                                          (revision, revision)), [(self.mcp.session_id,)])
        self.build()
        result, rendering = self.visible_search(mention)
        self.assertIn({"mention": mention, "resolved_to": wrong, "basis": "declaration", "member": "query_text"},
                      result["plan"]["resolved"])
        items = {item["revision_ref"]: item for item in result["items"]}
        self.assertEqual(items[note]["excerpt"], text)         # the text stands as written, beside the declaration
        self.assertIn(text, rendering)
        for item in items.values():                             # and nothing calls the declaration right
            self.assertEqual(item["assessments"], [])
        self.assertEqual(result["coverage"]["answer_support"]["assessed"], 0)


class Statements(test_increment11e_db.RetrievalFixture):
    """T160 (RT6): "Every statement in the text rendering cites spans with support state `unassessed`"."""

    def test_T160_each_statement_names_its_own_record_and_the_classes_keep_their_limitations(self):
        """The named tests ask that a citation stands on each line, not that it is the one of the text beside it."""
        shared = word()
        texts = {self.put(text): text for text in (f"Statement {k} on {shared} {word()}." for k in range(3))}
        self.build()
        server, out, _ = self.mcp_server()

        def cited(rendering, wanted):
            """Every line that shows a stored text cites that record and span, unassessed, on it or on the line above."""
            lines, seen = rendering.splitlines(), set()
            for number, line in enumerate(lines):
                for revision, text in texts.items():
                    if text in line:
                        head = line if "[record " in line else lines[number - 1]
                        self.assertIn(f"record {revision} span 0", head)
                        self.assertIn("support unassessed", head)
                        self.assertFalse([other for other in texts if other != revision and other in head])
                        seen.add(revision)
            self.assertEqual(seen, set(wanted))

        # D4 §10.5: "for `recall` and above, the execution status, skipped parts, capture gaps and the scope note".
        for cls in ("recall", "explanation", "decision_basis"):
            with self.subTest(cls=cls):
                _, body, rendering = self.tool(server, out, "search", query_text=shared, consequence_class=cls)
                cited(rendering, texts)
                coverage = body["coverage"]
                last = rendering.splitlines()[-1]
                self.assertIn(f"[execution: {coverage['execution']['total']['status']};", last)
                for skipped in coverage["execution"]["skipped"]:
                    self.assertIn(skipped["reason"], last)
                self.assertTrue(coverage["execution"]["skipped"])       # the similarity tier is not built here
                self.assertTrue(coverage["capture"]["known_gaps"])
                for gap in coverage["capture"]["known_gaps"]:
                    self.assertIn(gap, last)
                self.assertIn("results cover only records you may read", last)
        with patch.object(overview, "time", SCAN_CLOCK):
            _, _, rendering = self.tool(server, out, "get_overview", level="L1")
        cited(rendering, texts)


class Narrowing(test_increment11e_db.RetrievalFixture):
    """T159 (RT10): "narrow twice ... lists unexplored parts with sizes, each equal to the reference's"."""

    def test_T159_the_final_answer_sizes_what_each_of_two_narrowings_left_out(self):
        """In the named F-ENV run the first narrowing leaves nothing out. Here each one leaves a part of its own."""
        topic = word()
        for month, events, records, hidden in ((1, 3, 1, 1), (2, 2, 2, 0), (5, 4, 0, 2), (6, 1, 3, 0)):
            made = [self.put(f"{topic} event {month} {k}.") for k in range(events + hidden)]
            for revision in made[events:]:
                self.embargo(revision)
            made += [self.create(value=f"{topic} record {month} {k}")["revision_id"] for k in range(records)]
            for table in ("record", "span", "coordination"):
                self.sql(f"UPDATE canonical.{table} SET committed_at = %s WHERE revision_id = ANY(%s)",
                         (datetime(2030, month, 10, tzinfo=timezone.utc), made))
        self.build()
        year = {"from": "2030-01-01T00:00:00+00:00", "to": "2030-12-31T00:00:00+00:00"}
        out = self.send(self.mcp, "discover", filters={"time": year})
        root = json.loads(out["result"])["plan_ref"]
        _, first, _ = self.search(query_text=topic, filters={"time": year, "kinds": ["event"]}, refines_plan=root)
        quarter = {**year, "to": "2030-03-31T00:00:00+00:00"}
        _, second, rendering = self.search(query_text=topic, filters={"time": quarter, "kinds": ["event"]},
                                           refines_plan=first["plan_ref"])
        kinds = {("2030-01", "coordination"): 1, ("2030-02", "coordination"): 2, ("2030-06", "coordination"): 3}
        for step, expected in ((first, kinds), (second, {**kinds, ("2030-05", "event"): 4, ("2030-06", "event"): 1})):
            left = step["coverage"]["execution"]["unexplored"]
            self.assertEqual((left["root_plan"], left["status"], left["cells_total"]), (root, "complete", len(expected)))
            self.assertEqual({(cell["month"], cell["kind"]): cell["size"] for cell in left["cells"]},
                             {cell: {"value": size, "unit": "record", "status": "exact"}
                              for cell, size in expected.items()})
        self.assertIn(f"{self.scope} event 5 record (exact)", rendering)
        self.assertIn(f"{self.scope} coordination 6 record (exact)", rendering)


class HeldMerge(test_increment11e_db.RetrievalFixture):
    """T144 (RT3): "control ... merge completion independently; ... add a rendering to an old span"."""
    wait_until = test_lifecycle.BarrierFixture.wait_until

    def test_T144_a_new_span_and_a_rendering_of_an_old_one_are_found_while_a_merge_is_held(self):
        """The named run inserts new texts beside a held merge. The interpretation of an old span, whose own
        segment is being merged, is the missing case."""
        source = self.put("He fixed it yesterday.")
        self.build()
        self.put("Another covered statement.")
        self.build(APPEND)
        pinned = self.snap()
        staged, go = threading.Event(), threading.Event()

        def hold(_):
            staged.set()
            self.assertTrue(go.wait(30))

        def found(text):
            return set(self.visible_search(f'"{text}"', consequence_class="explanation")[0]["groups"]["exact"])

        name, new = lexical.Phrase("bob lee"), lexical.Term("quarterly")
        with concurrent.futures.ThreadPoolExecutor() as pool:
            merge = pool.submit(self.build, MERGE, before_publish=hold)
            try:
                self.assertTrue(staged.wait(30))
                late = self.put("A quarterly statement.")
                rendered = self.rendering(source)
                during = self.snap()
                self.assertEqual({seg.identity for seg in during.segments}, {seg.identity for seg in pinned.segments})
                self.assertEqual((found("Bob Lee"), found("quarterly")), ({rendered}, {late}))
            finally:
                go.set()
            merged = merge.result(60)
        after = self.snap()
        self.assertEqual([seg.identity for seg in after.segments], [merged.identity])
        self.assertEqual((found("Bob Lee"), found("quarterly")), ({rendered}, {late}))
        for snapshot in (pinned, during, after):
            for predicate in (name, new):
                self.same_as_reference(snapshot, predicate)
        for predicate in (name, new):                      # the pinned query sees neither
            self.assertFalse(self.evaluate(lexical.compile_plan(predicate, "en"), pinned).matches)


class Refetch(test_increment11e_db.RetrievalFixture):
    """CM-2 (core T170, T149): "The span is sent every time ... every refetch respects eligibility and the allowance"."""

    def tap(self):
        """The transport tap of increment 16c-8c. It counts every answer anew and holds it to the task's allowance."""
        server, out, conn = self.mcp_server()
        return test_increment16c8c_db.Tap(self, server, out, conn, "t170-" + word(), word())

    def test_CM_2_every_refetch_is_charged_until_the_budget_ends_and_no_reference_ever_stands_in(self):
        """The named tests repeat a read, but none reaches the allowance. The tap gives no session key, so the
        product knows nothing of this window; a result that the agent's code threw away is asked for again."""
        source = f"Exact source {word()}: the fixture was moved on Tuesday."
        revision = self.put(source)
        self.build()
        tap = self.tap()
        reads = {"search": {"query_text": source, "consequence_class": "recall"},
                 "expand": {"revision": revision, "detail": "full"}, "get_evidence": {"item": revision},
                 "get_history": {"logical_id": self.logical(revision), "detail": "full"}}
        for operation, args in reads.items():
            with self.subTest(operation=operation):
                sent, cost = [], None
                for _ in range(3):
                    before = tap.spent
                    env, body = tap.call(operation, args, known=4000, consequence="recall")
                    self.assertEqual((env["error"], env["status"]), (None, "complete"))
                    self.assertIn(revision, json.dumps(body))
                    self.assertFalse([ref for ref in sent if ref in json.dumps([env, body])])
                    sent.append(env["release_record_ref"])
                    cost = cost or tap.spent - before
                    # Charged whole each time; the tokens and times in an answer differ by a little.
                    self.assertGreater(tap.spent - before, cost * 0.9)
                tap.leave(0)
                env, body = tap.call(operation, args, known=4000, consequence="recall")
                self.assertEqual((env["status"], body), ("budget_limited", None))
                self.assertFalse([ref for ref in sent if ref in json.dumps(env)])
                tap.leave(50_000)
        self.assertEqual(tap.accounted(), (tap.spent, tap.envelopes))

    def test_CM_2_every_kind_of_refetch_checks_the_current_eligibility(self):
        """The named test asks this of search alone."""
        for change in ("embargo", "delete"):
            with self.subTest(change=change):
                asked, secret = word(), word()
                revision = self.put(f"Exact source {asked} {secret}.")
                self.build(APPEND)
                reads = {"search": {"query_text": asked}, "expand": {"revision": revision, "detail": "full"},
                         "get_evidence": {"item": revision},
                         "get_history": {"logical_id": self.logical(revision), "detail": "full"}}
                server, out, _ = self.mcp_server()
                for operation, args in reads.items():
                    self.assertIn(revision, json.dumps(self.tool(server, out, operation, **args)[1]))
                if change == "embargo":
                    self.embargo(revision)
                else:
                    self.drop([revision], self.owner)
                for operation, args in reads.items():
                    env, body, text = self.tool(server, out, operation, **args)
                    if operation == "search":
                        self.assertEqual(body["groups"]["exact"], [])
                    elif (operation, change) == ("get_history", "delete"):     # the deletion itself is history, §10.8
                        shown, = body["revisions"]
                        self.assertEqual((shown["revision_id"], shown["status"], shown.get("text")), (revision, "deleted", None))
                    else:
                        self.assertEqual((env["error"], body), ({"error": "not_found_or_unauthorized"}, None))
                    self.assertNotIn(secret, json.dumps(body) + (text or ""))


class TaskTotals(test_increment11e_db.RetrievalFixture):
    """CM-5 with core T173: "`X` per task computed from those records equals the oracle's sum over every captured result"."""

    def test_T173_the_report_of_two_mixed_tasks_equals_what_the_tap_captured(self):
        """The product's records and the study's report are each tested, the report with invented numbers only."""
        mixed = f"The cache 配置缓存 expires; `ttl = 60` {word()}."
        revision = self.put(mixed)
        self.build()
        server, out, conn = self.mcp_server()
        taps, rows = {}, []
        for name, reads in (("explain", (("search", {"query_text": "ttl", "consequence_class": "recall"}, 4000),
                                         ("expand", {"revision": revision, "detail": "full"}, 4000),
                                         ("get_history", {"logical_id": self.logical(revision)}, 4000))),
                            ("resume", (("expand", {"revision": revision}, 4000),))):
            tap = taps[name] = test_increment16c8c_db.Tap(self, server, out, conn, name + "-" + word(), word())
            for operation, args, known in reads:
                tap.call(operation, args, known=known, consequence="recall")
            tap.call("save_note", {"text": "任务 done", "marks": [], "declarations": NONE, "request_id": new_id()}, known=0)
            releases = [{"release": ref, "C_ref": c, "G_ref": g, "E_ref": e, "model_tokens": "unknown"}
                        for ref, c, g, e in self.sql(
                            "SELECT release_id, coalesce(c_ref, 0), g_ref, e_ref FROM canonical.release"
                            " WHERE session_id = %s AND task_key = %s", (conn.session_id, tap.key))]
            rows.append({"condition": "UPMS", "session": conn.session_id, "task": name, "class": "recall",
                         "family": "exact", "language": "mixed", "mode": "tool-mediated", "runtime": "scripted",
                         "budget": {"reference_tokens": 50_000}, "releases": releases, "n_call": len(reads) + 1,
                         "n_comp": "unknown", "indicators": {"done": name == "explain"}})
        report = reports.context_report(rows, [{"condition": "UPMS", "session": conn.session_id, "first_task": "explain",
                                                "push": None, "S": 0}],
                                        roster={"conditions": ["UPMS"], "tasks": {
                                            row["task"]: {k: row[k] for k in ("class", "family", "language", "budget")} for row in rows}},
                                        versions={"tokenizer": self.sizer.identity})
        for unit, (name, tap) in zip(report["tasks"], taps.items(), strict=True):
            self.assertGreater(tap.spent, 0)
            self.assertEqual(unit["X"], tap.spent + tap.envelopes)
            self.assertEqual(len(unit["source"]["releases"]), unit["source"]["n_call"])     # no answer without a record
            self.assertEqual((unit["X_mod"], unit["source"]["n_comp"]), ("unknown", "unknown"))   # never zero
            self.assertEqual(unit["source"]["indicators"], {"done": name == "explain"})    # beside its outcome
        self.assertEqual(report["breakdown"][0]["n_comp"]["unknown"], 2)


class MissedTarget(test_increment16c8c_db.EnvironmentFixture):
    """T168 (purge evidence): "in both, a crash during a rewrite leaves no deleted content served" (annex R16)."""
    advance = test_increment16c8c_db.PurgeWorkload.advance
    live_members = test_increment16c8c_db.PurgeWorkload.live_members

    def test_T168_a_crash_after_the_missed_target_serves_nothing_and_stays_reported(self):
        """The named crash test is within the workload. Here the target is missed before the crash."""
        shared, secret = word(), word()
        target, keep = self.put(f"Synthetic {shared} late target {secret}."), self.put(f"Synthetic {shared} survivor.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        identity = self.drop([target], self.owner)["deletion_id"]
        self.advance(test_increment16c8c_db.TARGET + 60)

        def crash():
            fault = self.inst.failpoints = delivery.Failpoints({"purge.mid_rewrite": "fail"})
            with self.assertRaises(delivery._Injected):
                for _ in range(8):
                    self.inst.purge.tick()
            self.assertEqual(fault.fired, ["purge.mid_rewrite"])

        def reported():
            """"Missed targets reported as `purging`" is the row's negative control."""
            status = self.status(identity)
            self.assertEqual((status["state"], self.state_of(identity)), ("purge_failed", "purge_failed"))
            self.assertEqual(self.sql("SELECT missed_target FROM canonical.deletion WHERE deletion_id = %s", (identity,)),
                             [(True,)])
            self.assertGreater(self.ok(self.owner, "status")["purge_debt"]["bytes"], 0)
            result, text = self.visible_search(shared, semantic_text=f"Synthetic {shared} late target")
            self.assertEqual(result["groups"]["exact"], [keep])
            self.assertNotIn(target, json.dumps(result) + text)
            self.assertNotIn(secret, json.dumps(result) + text)
            self.assertEqual(self.envelope(self.expand(revision=target, detail="full"))["error"],
                             {"error": "not_found_or_unauthorized"})

        for _ in range(2):
            crash()
            reported()
            self.restart()
            self.mcp, self.owner = self.session(), self.connection("cli")
            reported()
        self.finish_purge(identity)
        self.assertFalse({target} & set().union(*self.live_members().values()))


class Replayed(test_contained_restore_db.ContainedRestore):
    """T13 (O2), with the core's canonical replay: "No model calls, external queries, actions or erased bytes"."""

    def test_T13_the_replay_of_logged_changes_calls_no_model_and_sends_nothing(self):
        """The restore tests compare the state after a replay. None watches the processors while it runs."""
        with test_contained_restore_db.processor_calls() as calls:
            corrected, redacted, retagged, deleted = (self.capture_text(f"Synthetic {name} statement {word()}.")
                                                      for name in ("corrected", "redacted", "retagged", "deleted"))
            self.build(REBUILD, tier="A")
        self.assertTrue({"tag", "passage"} <= {name for name, _ in calls})          # the observer works
        path = self.archived(self.enable_archives())
        self.applied("correct", corrected, conn=self.owner, replacement="Synthetic replacement.")
        self.applied("redact", redacted, conn=self.owner, remove_spans=[{"byte_start": 0, "byte_end": 9}])
        self.applied("correct", retagged, conn=self.owner, language_tag={"span": 0, "tag": "zh"})
        self.drop([deleted], self.owner)
        copied = self.inst.logged.log.local.raw()
        with test_contained_restore_db.processor_calls() as calls, patch("builtins.input", return_value="yes"):
            self.lose_and_restore(path, copied_log=copied, live=True)
            self.assertEqual(calls, [])
        # The replay itself worked on nothing by a model and released nothing.
        since = " WHERE commit_position > (SELECT backup_position FROM canonical.restore_record WHERE restore_id = %s)"
        self.assertEqual(self.sql("SELECT operation FROM canonical.release" + since, (self.restore_id,)), [])
        self.assertEqual(self.sql("SELECT processing_kind FROM canonical.processing" + since, (self.restore_id,)), [])
        self.start_restored()
        for revision in (corrected, redacted, deleted):
            self.assertEqual(self.envelope(self.expand(self.owner, revision=revision))["error"],
                             {"error": "not_found_or_unauthorized"})
        self.assertEqual(self.sql("SELECT language, language_corrected FROM canonical.span WHERE revision_id = %s",
                                  (retagged,)), [("zh", True)])


class Closed(test_contained_restore_db.ContainedRestore):
    """T13 (restore evidence), cases (a) and (b)."""

    def test_T13_a_and_b_a_closed_restore_derives_nothing(self):
        """"(a) and (b) stay closed: no serving or derivation". The named test asks for a committer only."""
        source = self.capture_text(f"Synthetic source {word()}.")
        path = self.archived(self.enable_archives())
        stale = self.inst.logged.log.local.raw()               # (b): a copy from before the deletion below
        self.drop([source], self.owner)
        for case, log in (("a", None), ("b", stale)):
            with self.subTest(case=case):
                self.lose_and_restore(path, copied_log=log)
                self.start_restored()

                def state():
                    names = self.sql("SELECT schemaname || '.' || tablename FROM pg_tables WHERE schemaname IN"
                                     " ('canonical', 'serving') AND tablename <> 'release' ORDER BY 1")
                    return {name: self.sql(f"SELECT count(*) FROM {name}")[0][0] for name, in names}

                self.assertEqual(self.inst.restore_pending, self.restore_id)    # so ``upmsd`` starts no worker
                before = state()
                with test_contained_restore_db.processor_calls() as calls:
                    for tier in ("E1", "E2", "A"):
                        with self.assertRaises(UpmsError) as refused:
                            self.build(REBUILD, tier=tier)
                        self.assertEqual(refused.exception.code, "restore_unproven", tier)
                    refused = self.call(self.owner, "expand", revision=source)
                self.assertEqual(refused["error"], "restore_unproven")
                self.assertEqual(calls, [])
                self.assertEqual(state(), before)


class Registries(unittest.TestCase):
    """T16(a) U5 (O2): "every kind of registry that the table rejects for that action, among them each admitted one
    with a single step left out where the rest is not admitted"."""

    def test_T16a_U5_every_admitted_registry_without_one_of_its_steps_is_refused(self):
        """The named test leaves single steps out of the registries of step 40 and 44 only. Admitted sets by D4 §5.4."""
        applied = {step.version: (step.digest(), "applied") for step in migrate.MIGRATIONS}
        upto = {n: frozenset(v for v in applied if v <= n) for n in applied}
        whole = frozenset(applied)
        upgraded = {upto[40] | set(extra) for size in range(4) for extra in combinations((41, 43, 44), size)}
        upgraded |= {steps for n, steps in upto.items() if n >= 45} - {whole}
        admitted = {"start": {whole}, "upgrade": upgraded | {whole},
                    "restore": upgraded | {whole} | {steps for n, steps in upto.items() if n < 40}}
        refused = 0
        for action, registries in admitted.items():
            for steps in registries:
                for left_out in steps:
                    rest = steps - {left_out}
                    if rest and rest not in registries:
                        found = migrate.admission({version: applied[version] for version in rest}, action)
                        self.assertEqual(found, "REJECT", (action, max(steps), left_out))
                        refused += 1
        self.assertGreater(refused, 500)
        for steps in upto.values():                             # a start asks for the whole registry
            if steps != whole:
                self.assertEqual(migrate.admission({version: applied[version] for version in steps}, "start"), "REJECT")
