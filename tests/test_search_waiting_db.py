"""D-209 waiting-span evidence through the registered search and send operations."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
import re
import time
import unittest
from unittest.mock import patch

from upms import (analyzer, bootstrap, capture, crypto, delivery, embedding, escalation, lang, lexical, opening, release, rendering,
                  search, sessions, similarity)
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, REBUILD

from .test_increment11e_db import RetrievalFixture
from . import test_increment16c6a_db


KINDS = {"indexing": "E1", "embedding": "A"}
AFTER_ASSEMBLY = "release.after_assemble_before_commit"
AFTER_COMMIT = "release.after_commit_before_send"
NO_VECTOR = (None, "embedding_model", 0)


class WaitingFixture(RetrievalFixture):
    serial = 0

    def setUp(self):
        super().setUp()
        cls = type(self)
        cls.serial += 1
        self.start = datetime(2031, 1, 1, tzinfo=timezone.utc) + timedelta(days=cls.serial)
        self.now = self.start + timedelta(hours=2)
        self.window = {"time": {"from": self.start.isoformat(), "to": self.now.isoformat()}}
        self.refs = {}
        if not hasattr(cls, "peer_scope"):
            with patch.object(test_increment16c6a_db, "new_id", side_effect=["z" * 25 + "y", new_id()]):
                cls.peer_scope, cls.peer = test_increment16c6a_db.CrossScope.second_scope(self)
        self.a, self.b = cls.peer_scope, self.scope
        self.sql("UPDATE canonical.scope_config SET eligible_processors = %s::jsonb WHERE scope_id = %s",
                 (json.dumps([embedding.PROCESSOR, "upms.lang"]), self.a))
        patcher = patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_configuration=2))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.grant(True)
        self.native_clock = search._waiting_scope
        patcher = self.fixed_clock()
        patcher.start()
        self.addCleanup(patcher.stop)

    def fixed_clock(self):
        native = search._waiting_scope

        def fixed(conn, tenant, scope, spans, version, evaluated_at, deadline, **kwargs):
            return native(conn, tenant, scope, spans, version, self.now, deadline, **kwargs)

        return patch.object(search, "_waiting_scope", fixed)

    def grant(self, read, conn=None):
        session = (conn or self.mcp).session_id
        grant = {**bootstrap.DEFAULT_SESSION_GRANT, "read": read}

        def write(txn):
            revision = txn.conn.execute("SELECT coalesce(max(revision_no), 0) + 1 FROM canonical.session_grant"
                                        " WHERE session_id = %s AND scope_id = %s", (session, self.a)).fetchone()[0]
            txn.insert("session_grant", {"session_id": session, "scope_id": self.a,
                                         "revision_no": revision, "grant_rights": grant})

        self.inst.committer.internal(write)
        self.assertEqual(self.sql("SELECT grant_rights->'read' FROM canonical.session_grant"
                                  " WHERE session_id=%s AND scope_id=%s ORDER BY revision_no DESC LIMIT 1",
                                  (session, self.a)), [(read,)])

    def stamp(self, scope, ref, seconds, visible=True):
        for table in ("record", "span"):
            self.sql(f"UPDATE canonical.{table} SET committed_at = %s WHERE revision_id = %s",
                     (self.start + timedelta(seconds=seconds), ref))
        self.refs[ref] = (scope, visible)
        return ref

    def put_spans(self, scope, n, seconds, fragment="Ordinary material. ", *, visible=True):
        text = fragment.encode() * n
        length = len(fragment.encode())
        tags = [(i * length, (i + 1) * length, "A",
                 lang.TaggedSpan(i * length, (i + 1) * length, "en", "Latn", .9)) for i in range(n)]
        with patch.object(capture, "spans_for", return_value=tags):
            out = capture.capture_direct(self.inst.committer, self.inst.store,
                                         principal=self.peer if scope == self.a else self.ids["owner"],
                                         scope=scope, request_id=new_id(), text=text)
        self.assertEqual(out.outcome, "committed")
        return self.stamp(scope, out.result["revision_id"], seconds, visible)

    def publish(self, scope, tier, refs, *, ordinals=None, embedding_version=2):
        # Select the named E0 inputs at the scheduler. The real worker builds and commits the tier.
        def choose(conn, scope, tier, program, used, barrier, **kwargs):
            return [span for revision in refs for span in lexical.spans(
                conn, self.tenant, scope, 1, 2**63 - 1, revision=revision)
                    if ordinals is None or span.number in ordinals]

        # Install this fixture's exact catalog cut through the ordinary selector.
        with (patch.object(self.jobs, "_missing", side_effect=choose),
              patch.object(self.jobs, "_retrieval_batch", return_value={})):
            segment = self.builder().build(scope, APPEND, tier=tier, embedding_version=embedding_version)
        self.assertIsNotNone(segment)
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id = %s",
                                  (segment.identity,)), [("published",)])
        self.assertFalse(set(refs) - self.published(scope, tier), (scope, tier, segment.span_ranges))
        return segment

    def published(self, scope, tier):
        rows = self.sql("SELECT span_ranges FROM canonical.segment WHERE tenant_id=%s AND scope_id=%s"
                        " AND tier=%s AND state='published'", (self.tenant, scope, tier))
        return {revision for ranges, in rows for revision in (ranges or {})}

    def base(self, *, match=True):
        cases = {}
        for scope, offset in [(self.a, 0), (self.b, 100)]:
            origin = self.put_spans(scope, 1, offset + 20)
            index_wait = self.put_spans(scope, 12, offset + 30)
            embed_wait = self.put_spans(scope, 12, offset + 40)
            self.publish(scope, "A", [origin, index_wait])
            if scope == self.b:
                rendered = self.applied_rendering(origin)
            else:
                peer_session = sessions.session_open(self.inst.committer, owner=self.peer,
                    transmitter=self.ids["services"]["mcp"], request_id=new_id(), integration_name="fixture",
                    integration_build="test", binding="conservative")
                self.assertEqual(peer_session.outcome, "committed", peer_session)
                edit = rendering.parse(origin, 0, [{"insert_at": 0, "text": "Topic ", "link_ref": origin,
                                                     "basis": "author context"}], [])
                response = capture.add_rendering(self.inst.committer, self.inst.store, principal=self.peer,
                    session_id=peer_session.result["session_id"], request_id=new_id(), scope=scope, edit=edit,
                    marks=[], declarations=[{"kind": "none"}])
                self.assertEqual(response.outcome, "committed", response)
                rendered = response.result["revision_id"]
            self.stamp(scope, rendered, offset + 50)
            self.publish(scope, "E1", [origin, embed_wait, rendered])
            self.publish(scope, "E2", [origin, index_wait, embed_wait, rendered])
            self.assertNotIn(index_wait, self.published(scope, "E1"))
            self.assertFalse({embed_wait, rendered} & self.published(scope, "A"))
            cases[scope] = (index_wait, embed_wait, rendered)
        target = None
        if match:
            target = self.put_spans(self.b, 1, 200, "Cobalt fixture match.")
            for tier in ("E1", "E2", "A"):
                self.publish(self.b, tier, [target])
        return cases, target

    def reference(self, scope, tier):
        # Oracle over E0 and the publication receipts. No search helper or catalog SQL predicate.
        rows = self.sql("SELECT revision_id, span_no, commit_position, committed_at FROM canonical.span"
                        " WHERE tenant_id=%s AND revision_id = ANY(%s)", (self.tenant, list(self.refs)))
        published = self.published(scope, tier)
        return [(pos, ref, no, at) for ref, no, pos, at in rows
                if self.refs[ref] == (scope, True) and self.start <= at <= self.now and ref not in published]

    def answer(self, *, raw=False, conn=None, **args):
        options = dict(query_text="cobalt", filters=self.window, consequence_class="recall",
                       task_ref=new_id()[:12], page_size=1)
        if "continuation_token" in args:
            options.pop("filters")
        options.update(args)
        handler = self.ok if raw else self.send
        out = handler(conn or self.mcp, "search", **options)
        return self.envelope(out), json.loads(out["result"]) if out["result"] else None, out

    def summary(self, result):
        self.assertIsNotNone(result)
        return result["coverage"]["processing"]["unprocessed"]

    def check_reference(self, result, *, scopes=None, unknown=()):
        scopes = sorted(scopes or [self.a, self.b])
        self.assertEqual(result["effective_scope"], scopes)
        summary = self.summary(result)
        self.assertEqual([entry["scope"] for entry in summary["scopes"]], scopes)
        for kind, tier in KINDS.items():
            overall = []
            for row in summary["scopes"]:
                scope = row["scope"]
                if scope in unknown:
                    self.assertEqual(row[kind], {"spans": None, "oldest_seconds": None, "status": "unknown"})
                    continue
                spans = self.reference(scope, tier)
                overall.extend(spans)
                self.assertEqual(row[kind], {"spans": len(spans), "oldest_seconds": self.age(spans), "status": "exact"})
            names = [[ref, no] for _, ref, no, _ in sorted(overall, key=lambda row: (-row[0], row[1], row[2]))[:10]]
            all_unknown = len(unknown) == len(scopes)
            self.assertEqual(summary[kind], {"total": None if all_unknown else len(overall),
                                             "oldest_seconds": self.age(overall), "named": len(names),
                                             "spans": names, "status": "unknown" if all_unknown else
                                             "lower_bound" if unknown else "exact"})

    def age(self, spans):
        return int((self.now - min(span[-1] for span in spans)).total_seconds()) if spans else None

    def line(self, out):
        lines = [line for line in out["content"].splitlines() if line.startswith("Waiting spans")]
        self.assertEqual(len(lines), 1, out["content"])
        return lines[0]

    def released(self, env):
        rows = self.sql("SELECT entry_kind, released_revisions, released_spans, c_ref, g_ref, e_ref"
                        " FROM canonical.release WHERE release_id=%s", (env["release_record_ref"],))
        self.assertEqual(len(rows), 1)
        return rows[0]

    def crossing(self, point, action):
        fired = delivery.Failpoints({point: "hold"}, log=lambda _: action() if len(fired.fired) == 1 else None)
        fired.release(point)
        return fired, patch.object(self.inst.delivery, "failpoints", fired)

    def estimate(self, conn, tenant, caller, scopes, request, compiled, sizer):
        return {"engine_ms": 90_000 + 1_000 * len(scopes), "internal_tokens": 37, "content_ref": 80}


    def embedding_entry(self, **options):
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            _, page, _ = self.answer(**options)
        return next(row["embedding"] for row in self.summary(page)["scopes"] if row["scope"] == self.b)


class SkippedCoverage(unittest.TestCase):
    def test_groups_count_distinct_parts_and_spans(self):
        def skipped(scope, reason, parts, spans):
            return {"route": "formula", "scope": scope, "part": "E2 segment", "reason": reason,
                    "_ids": parts, "_refs": spans}

        a, b, c = ("revision", 0), ("revision", 1), ("peer-revision", 0)
        outcome = search.Outcome(1, ["home", "peer"], skipped=[
            skipped("home", "body_missing", ("one",), {a}),
            skipped("home", "body_missing", ("one", "two"), {a, b}),
            skipped("home", "work_budget", ("one",), {a}),
            skipped("peer", "body_missing", ("peer-part",), {c}),
            {**skipped("home", "segment_integrity", ("one",), {a}), "route": "alternative:1"},
        ])
        search._group_skipped(outcome)
        self.assertEqual([(row["scope"], row["reason"], row["parts"], row["spans"]) for row in outcome.skipped],
                         [("home", "body_missing", 2, 2), ("home", "work_budget", 1, 1),
                          ("peer", "body_missing", 1, 1), ("home", "segment_integrity", 1, 1)])
        self.assertEqual(outcome.skipped_exact_spans, 3)
        self.assertEqual(outcome.unavailable_parts, 3)

    def test_availability_keeps_named_components_and_embedding_damage(self):
        outcome = search.Outcome(1, ["home"], skipped=[
            {"route": "query_text", "scope": "home", "part": tier, "reason": "index_key"}
            for tier in ("E1", "E2")
        ] + [{"route": "similarity", "scope": "home", "part": "A segment",
              "reason": "embedding_segment", "_ids": ("damaged",)}])
        search._group_skipped(outcome)
        self.assertEqual(outcome.unavailable_parts, 3)


class SkippedParts(WaitingFixture):
    def many_parts(self, tier, count=80):
        self.grant(False)
        matches = [self.put_spans(self.b, 1, 20 + i, "Cobalt note for issue #4711 and #4712.")
                   for i in range(6)]
        self.publish(self.b, tier, matches)
        if tier != "E1":
            self.publish(self.b, "E1", matches)
        bad = {}
        for n in range(count):
            ref = self.put_spans(self.b, 1, 100 + n, "Ordinary note.")
            self.publish(self.b, tier, [ref])
            part, = self.sql("SELECT segment_id FROM canonical.segment WHERE scope_id=%s AND tier=%s"
                             " AND state='published' AND span_ranges ? %s", (self.b, tier, ref))
            bad[part[0]] = ref
        return matches, bad

    def check_group(self, result, route, tier, reason, count, spans=None):
        entries = [row for row in result["coverage"]["execution"]["skipped"]
                   if (row["route"], row["scope"], row["part"], row["reason"]) ==
                   (route, self.b, f"{tier} segment", reason)]
        self.assertEqual([(row.get("parts"), row["spans"]) for row in entries], [(count, spans)])

    def page_with_matches(self, matches, *, min_items=5, **kwargs):
        env, page, raw = self.answer(page_size=5, **kwargs)
        self.assertIsNone(env["error"])
        self.assertIsNotNone(page)
        self.assertLessEqual(min_items, len(page["items"]))
        self.assertLessEqual(len(page["items"]), 5)
        self.assertTrue(page["continuation_token"])
        self.assertTrue(set(page["groups"]["exact"]) <= set(matches))
        self.assertEqual(page["coverage"]["execution"]["total"]["value"], len(matches))
        return page, raw["content"]

    def test_many_a_parts(self):
        from numpy import zeros

        matches, bad = self.many_parts("A")
        for part in list(bad)[:60]:
            self.sql("DELETE FROM serving.a_body WHERE segment_id=%s", (part,))
        native = self.jobs.segment_key

        def unavailable(conn, segment, **kwargs):
            if segment.identity in bad:
                raise UpmsError("payload_unavailable", reason="key")
            return native(conn, segment, **kwargs)

        with patch.object(self.jobs, "segment_key", unavailable), patch.object(
                search, "_query_vector", return_value=(zeros(embedding.DIMENSIONS), None, 1)):
            # Its structure takes 5,890 to 6,000 of the 6,000 tokens, by the random identifiers.
            page, content = self.page_with_matches(matches, min_items=4)
        self.check_group(page, "similarity", "A", "missing", 60)
        self.check_group(page, "similarity", "A", "key", 20)
        self.assertIn("60 parts", content)
        self.assertIn("20 parts", content)
        self.assertEqual(page["coverage"]["availability"]["unavailable_parts"]["value"], len(bad))
        self.assertEqual(page["coverage"]["execution"]["total"]["value"], 6)
        self.assertEqual(self.summary(page)["embedding"]["total"], 60)

    def exact_parts(self, tier):
        matches, bad = self.many_parts(tier)
        if tier == "E2":
            query = {"routes": {"lexical": "issue:#4711 AND issue:#4712", "structural": ["issue:#4711"]}}
        else:
            query = {"alternatives": ["cobalt note"]}
        return matches, bad, query

    def test_many_e1_parts(self):
        matches, bad, query = self.exact_parts("E1")
        self.sql("DELETE FROM serving.e1_body WHERE segment_id=ANY(%s)", (list(bad),))
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            # The random identifiers decide whether the fifth item still fits.
            page, _ = self.page_with_matches(matches, min_items=4, **query)
            self.assertEqual(page["coverage"]["execution"]["total"]["value"], 6)
            native = self.jobs.read
            lost = set(bad.values())

            def unavailable(conn, span):
                if span.revision in lost:
                    raise UpmsError("payload_unavailable", reason="payload_io")
                return native(conn, span)

            with patch.object(self.jobs, "read", unavailable):
                page, content = self.page_with_matches(matches, min_items=4, **query)
        for route in ("query_text", "alternative:1"):
            self.check_group(page, route, "E1", "canonical_or_key_unavailable", len(bad), len(bad))
        self.assertIn("80 parts", content)
        self.assertIn("80 spans", content)
        self.assertEqual(page["coverage"]["availability"]["unavailable_parts"]["value"], len(bad))
        self.assertEqual(page["coverage"]["execution"]["evaluated"]["value"], len(matches))

    def test_many_e2_parts(self):
        matches, bad, query = self.exact_parts("E2")
        self.sql("DELETE FROM serving.e2_body WHERE segment_id=ANY(%s)", (list(bad),))
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            page, content = self.page_with_matches(matches, min_items=1, **query)
        execution = page["coverage"]["execution"]
        routes = [entry["member"] for entry in page["plan"]["routes"] if entry["group"] == "structural"]
        self.assertEqual(len(routes), 2)
        for route in routes:
            self.check_group(page, route, "E2", "body_missing", len(bad), len(bad))
        self.assertIn("80 parts", content)
        self.assertEqual(page["coverage"]["availability"]["unavailable_parts"]["value"], len(bad))
        self.assertEqual(execution["evaluated"]["value"], len(matches))

    def budget_leaves_parts(self, tier):
        matches, bad, query = self.exact_parts(tier)
        native = self.jobs.evaluate

        def stop_after_matches(snapshot, plan, *, stop):
            return native(snapshot, plan, stop=lambda checked: "work_budget" if len(checked) == 6 else stop())

        with patch.object(search, "_query_vector", return_value=NO_VECTOR), \
                patch.object(self.jobs, "evaluate", stop_after_matches):
            page, content = self.page_with_matches(matches,
                                                   min_items=1 if tier == "E2" else 4, **query)
        group = "lexical" if tier == "E1" else "structural"
        routes = [entry["member"] for entry in page["plan"]["routes"] if entry["group"] == group]
        for route in routes:
            self.check_group(page, route, tier, "work_budget", len(bad), len(bad))
        self.assertIn("80 parts", content)
        self.assertEqual(page["coverage"]["execution"]["evaluated"]["value"], len(matches))

    def test_budget_leaves_many_e1_parts(self):
        self.budget_leaves_parts("E1")

    def test_budget_leaves_many_e2_parts(self):
        self.budget_leaves_parts("E2")


class SkippedBoundaries(WaitingFixture):
    check_group = SkippedParts.check_group

    def partial_e1_outage(self, missing, expected_route, missed_spans):
        self.grant(False)
        source = self.put_spans(self.b, 1, 20, "Cobalt note.")
        other = self.put_spans(self.b, 1, 21, "Another cobalt note.")
        rendered = self.stamp(self.b, self.applied_rendering(source), 22)
        self.publish(self.b, "E1", [source, other, rendered])
        native = search.index.Snapshot._evaluate

        def evaluate(snapshot, plan, spans, **options):
            if plan.representation == missing:
                def refuse(*args, **kwargs):
                    raise UpmsError("payload_unavailable", reason="index_key")

                options["index_key"] = refuse
            return native(snapshot, plan, spans, **options)

        with (patch.object(search, "_query_vector", return_value=NO_VECTOR),
              patch.object(search.index.Snapshot, "_evaluate", evaluate)):
            _, page, _ = self.answer(page_size=3)
        execution = page["coverage"]["execution"]
        self.assertEqual(execution["population"]["value"], 3)
        self.assertEqual(execution["evaluated"],
                         {"value": 3 - missed_spans, "unit": "span", "status": "lower_bound"})
        self.assertEqual([(row["route"], row["scope"], row["part"], row["spans"])
                          for row in execution["skipped"] if row["reason"] == "index_key"],
                         [(expected_route, self.b, "E1", missed_spans)])

    def test_partial_e1_outage_misses_only_originals(self):
        self.partial_e1_outage(analyzer.ORIGINAL, "query_text", 2)

    def test_partial_e1_outage_misses_only_renderings(self):
        self.partial_e1_outage(analyzer.RENDERING, "query_text (rendering)", 1)

    def test_whole_e1_outage_counts_all_spans_once_per_phrasing_and_scope(self):
        peer_refs = [self.put_spans(self.a, 2, 20, "Cobalt note. ")]
        source = self.put_spans(self.b, 1, 21, "Cobalt note.")
        rendered = self.stamp(self.b, self.applied_rendering(source), 22)
        self.publish(self.a, "E1", peer_refs)
        self.publish(self.b, "E1", [source, rendered])
        self.publish(self.a, "A", peer_refs)  # exercise a real query failure beside the E1 failure
        index_key = self.jobs.index_key
        unavailable = {self.b}

        def key(conn, scope, version, **kwargs):
            if scope in unavailable:
                raise UpmsError("payload_unavailable", reason="index_key")
            return index_key(conn, scope, version, **kwargs)

        with (patch.object(search, "_query_vector", return_value=NO_VECTOR) as query,
              patch.object(self.jobs, "index_key", side_effect=key)):
            for missed in (1, 2):
                with self.subTest(scopes=missed):
                    _, page, _ = self.answer(alternatives=["cobalt note"])
                    self.assertEqual(query.call_count, missed)
                    execution = page["coverage"]["execution"]
                    self.assertEqual(execution["population"]["value"], 4)
                    self.assertEqual(execution["evaluated"]["value"], 4 - 2 * missed)
                    self.assertCountEqual(
                        [(row["route"], row["scope"], row["part"], row["spans"])
                         for row in execution["skipped"] if row["reason"] == "index_key"],
                        [(route, scope, "E1", 2) for route in ("query_text", "alternative:1")
                         for scope in unavailable])
                    self.assertEqual(page["coverage"]["availability"]["unavailable_parts"],
                                     {"value": missed, "unit": "part", "status": "lower_bound"})
                unavailable.add(self.a)

    def test_availability_counts_one_part_across_blocks_and_routes(self):
        self.grant(False)
        refs = [self.put_spans(self.b, 1, 20 + i, "Cobalt issue #4711 and #4712.") for i in range(4)]
        for tier in ("E1", "E2"):
            self.publish(self.b, tier, refs)
        self.sql("DELETE FROM serving.e2_body WHERE segment_id IN (SELECT segment_id FROM canonical.segment"
                 " WHERE tier='E2' AND span_ranges ? %s)", (refs[0],))
        routes = {"lexical": "issue:#4711 AND issue:#4712", "structural": ["issue:#4711"]}
        with (patch.object(search, "_query_vector", return_value=NO_VECTOR),
              patch.object(search, "FIRST_BLOCK_ITEMS", 1)):
            _, page, _ = self.answer(routes=routes)
        self.assertEqual(page["coverage"]["availability"]["unavailable_parts"]["value"], 1)
        names = [route["member"] for route in page["plan"]["routes"] if route["group"] == "structural"]
        self.assertEqual(len(names), 2)
        for name in names:
            self.check_group(page, name, "E2", "body_missing", 1, 4)

    def test_exact_routes_that_did_not_run_evaluate_zero_spans(self):
        self.grant(False)
        ref = self.put_spans(self.b, 3, 20, "Cobalt issue #4711. ")
        self.publish(self.b, "E1", [ref])
        self.sql("DELETE FROM serving.e2_ready WHERE scope_id=%s", (self.b,))
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            _, page, _ = self.answer(routes={"structural": ["issue:#4711"]})
            self.assert_whole_route_skipped(page, "E2", "e2_unbuilt")
            with patch.object(self.jobs, "index_key", side_effect=UpmsError("payload_unavailable", reason="index_key")):
                _, page, _ = self.answer()
            self.assert_whole_route_skipped(page, "E1", "index_key")

    def assert_whole_route_skipped(self, page, tier, reason):
        coverage = page["coverage"]["execution"]
        self.assertEqual(coverage["population"]["value"], 3)
        self.assertEqual(coverage["evaluated"], {"value": 0, "unit": "span", "status": "lower_bound"})
        self.assertEqual(coverage["total"]["status"], "unknown")
        self.assertEqual([(row["spans"], row["parts"]) for row in coverage["skipped"]
                          if (row["part"], row["reason"]) == (tier, reason)], [(3, None)])
        self.assertTrue(all("parts" in row for row in coverage["skipped"]))

    def test_next_window_does_not_claim_spans_skipped_in_an_earlier_window(self):
        self.grant(False)
        refs = [self.put_spans(self.b, 1, 20 + i, "Cobalt issue #4711.") for i in range(3)]
        self.publish(self.b, "E1", refs)
        self.sql("DELETE FROM serving.e2_ready WHERE scope_id=%s", (self.b,))
        with (patch.object(search, "_query_vector", return_value=NO_VECTOR),
              patch.object(search, "CANDIDATE_CAP", 1),
              patch.object(search, "FIRST_BLOCK_ITEMS", 1)):
            _, first, _ = self.answer(routes={"structural": ["issue:#4711"]})
            self.assertEqual(first["coverage"]["execution"]["evaluated"]["value"], 0)
            self.assertIsNotNone(first["continuation_token"])
            _, second, _ = self.answer(continuation_token=first["continuation_token"])
        self.assertEqual(second["coverage"]["execution"]["evaluated"],
                         {"value": None, "unit": "span", "status": "unknown"})

    def test_e2_delta_reduces_evaluated_count(self):
        self.grant(False)
        indexed = self.put_spans(self.b, 1, 20, "Cobalt issue #4711.")
        waiting = self.put_spans(self.b, 1, 21, "Cobalt issue #4711.")
        self.publish(self.b, "E1", [indexed, waiting])
        self.publish(self.b, "E2", [indexed])
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            _, page, _ = self.answer(routes={"structural": ["issue:#4711"]})
        coverage = page["coverage"]["execution"]
        self.assertEqual(coverage["evaluated"]["value"], 1)
        self.assertIn((1, None), [(row["spans"], row["parts"]) for row in coverage["skipped"]
                                 if row["part"] == "E2 delta"])

    def partial_exact_budget(self, tier, *, later_blocks=False):
        self.grant(False)
        refs = [self.put_spans(self.b, 1, 20 + n, "Cobalt issue #4711.") for n in range(4 if later_blocks else 2)]
        self.publish(self.b, "E1", refs)
        if tier == "E2":
            self.publish(self.b, "E2", refs)
        native = self.jobs.evaluate

        def stop_after_one(snapshot, plan, *, stop):
            return native(snapshot, plan, stop=lambda checked: "work_budget" if checked else stop())

        options = {"query_text": "#4711", "routes": {"structural": ["issue:#4711"]}} if tier == "E2" else {}
        with (patch.object(search, "_query_vector", return_value=NO_VECTOR),
              patch.object(search, "FIRST_BLOCK_ITEMS", 2),
              patch.object(self.jobs, "evaluate", stop_after_one)):
            _, page, _ = self.answer(**options)
        execution = page["coverage"]["execution"]
        self.assertEqual(execution["evaluated"]["value"], 1)
        self.assertIn((1, 1), [(row["spans"], row["parts"]) for row in execution["skipped"]
                              if row["part"] == f"{tier} segment" and row["reason"] == "work_budget"])
        if later_blocks:
            self.assertIn(2, [row["spans"] for row in execution["skipped"] if row["part"] == "population blocks"])

    def test_budget_inside_e1_part_names_later_blocks(self):
        self.partial_exact_budget("E1", later_blocks=True)

    def test_budget_inside_e2_part_counts_only_pending_spans(self):
        self.partial_exact_budget("E2")

    def test_similarity_budget_names_interrupted_part_and_later_parts(self):
        self.similarity_budget("inside")

    def test_similarity_budget_counts_parts_in_stopped_scope(self):
        self.similarity_budget("scope")

    def test_similarity_budget_names_scope_without_snapshot(self):
        self.similarity_budget("before_snapshot")

    def similarity_budget(self, boundary):
        from numpy import zeros

        if boundary == "before_snapshot":
            self.grant(True)
        else:
            self.grant(False)
        refs = [self.put_spans(self.b, 1, 20 + i, "Cobalt note.") for i in range(2)]
        self.publish(self.b, "E1", refs)
        for ref in refs:
            self.publish(self.b, "A", [ref])
        now = [0.0]
        clock = type("Clock", (), {"monotonic": staticmethod(lambda: now[0])})
        native_vectors = similarity.published_vectors
        native_snapshot = search.index.Snapshot

        def streams(*args, **kwargs):
            for row in native_vectors(*args, **kwargs):
                if boundary == "inside":
                    now[0] = 1e6
                yield row

        def query(*args, **kwargs):
            if boundary == "scope":
                now[0] = 1e6
            return zeros(embedding.DIMENSIONS), None, 1

        def snapshot(*args, **kwargs):
            result = native_snapshot(*args, **kwargs)
            if boundary == "before_snapshot" and result.scope == self.b:
                now[0] = 1e6
            return result

        with (patch.object(search, "time", clock), patch.object(search, "_query_vector", query),
              patch.object(search.index, "Snapshot", snapshot),
              patch.object(similarity, "published_vectors", streams)):
            _, page, _ = self.answer()
        if boundary == "before_snapshot":
            self.assertIn(("A", None), [(row["part"], row["parts"])
                                       for row in page["coverage"]["execution"]["skipped"]
                                       if (row["route"], row["scope"], row["reason"]) ==
                                       ("similarity", self.a, "work_budget")])
        else:
            self.check_group(page, "similarity", "A", "work_budget", 2)
        self.assertEqual(page["coverage"]["availability"]["unavailable_parts"]["status"], "lower_bound")


class AvailabilityWindows(WaitingFixture):
    def remove_a_body(self, ref):
        row, = self.sql("DELETE FROM serving.a_body WHERE segment_id IN (SELECT segment_id FROM canonical.segment"
                        " WHERE tier='A' AND span_ranges ? %s)"
                        " RETURNING segment_id, tenant_id, scope_id, postings, summary, statistics", (ref,))
        self.addCleanup(self.sql, "INSERT INTO serving.a_body"
                        " (segment_id, tenant_id, scope_id, postings, summary, statistics)"
                        " VALUES (%s,%s,%s,%s,%s,%s)", row)

    def test_a_part_that_the_kms_keeps_shut_counts_as_unavailable(self):
        self.grant(False)
        notes = [self.put_spans(self.b, 1, 20 + i, "Cobalt note for issue #4711.") for i in range(2)]
        for tier in ("A", "E1"):
            self.publish(self.b, tier, notes)
        native = self.jobs.committer.kms.unwrap
        parts = {identity for identity, in self.sql("SELECT segment_id FROM canonical.segment WHERE tier = 'A'")}
        for error, reason in ((crypto.KmsUnavailable(), "kms"), (crypto.ScopeKeyAbsent(), "key")):
            def unwrap(ref, wrapped, context):
                if any(part.encode() in context for part in parts):
                    raise error
                return native(ref, wrapped, context)

            with self.subTest(reason=reason), patch.object(self.jobs.committer.kms, "unwrap", unwrap), patch.object(
                    search, "_query_vector", return_value=([0.0] * embedding.DIMENSIONS, None, 1)):
                env, page, _ = self.answer(page_size=5)
                self.assertIsNone(env["error"])
                self.assertEqual([(row["reason"], row["parts"]) for row in page["coverage"]["execution"]["skipped"]
                                  if row["route"] == "similarity"], [(reason, 1)])
                unavailable = page["coverage"]["availability"]["unavailable_parts"]
                self.assertEqual((unavailable["status"], unavailable["value"]), ("exact", 1))

    def test_availability_is_a_lower_bound_across_candidate_windows(self):
        from numpy import zeros

        self.grant(False)
        refs = [self.put_spans(self.b, 1, 20 + n, "Cobalt note.") for n in range(2)]
        self.publish(self.b, "E1", refs)
        for ref in refs:
            self.publish(self.b, "A", [ref])
        self.remove_a_body(refs[0])

        def availability(page):
            return page["coverage"]["availability"]["unavailable_parts"]

        with patch.object(search, "_query_vector", return_value=(zeros(embedding.DIMENSIONS), None, 1)):
            _, complete, _ = self.answer(page_size=2)
            self.assertEqual(availability(complete), {"value": 1, "unit": "part", "status": "exact"})
            with patch.object(search, "CANDIDATE_CAP", 1), patch.object(search, "FIRST_BLOCK_ITEMS", 1):
                _, first, _ = self.answer()
                self.assertEqual(availability(first), {"value": 1, "unit": "part", "status": "lower_bound"})
                _, later, _ = self.answer(continuation_token=first["continuation_token"])
                self.assertEqual(availability(later), {"value": 0, "unit": "part", "status": "lower_bound"})
                self.assertIsNone(later["continuation_token"])

    def test_availability_is_a_lower_bound_without_similarity(self):
        self.grant(False)
        ref = self.put_spans(self.b, 1, 20, "Cobalt note.")
        for tier in ("E1", "A"):
            self.publish(self.b, tier, [ref])
        with patch.object(search, "_query_vector", return_value=NO_VECTOR) as query:
            _, page, _ = self.answer()
        query.assert_called_once()
        self.assertEqual(len(page["items"]), 1)
        self.assertIsNone(page["continuation_token"])
        self.assertEqual(page["coverage"]["execution"]["similarity"]["status"], "unevaluated")
        self.assertEqual(page["coverage"]["availability"]["unavailable_parts"],
                         {"value": 0, "unit": "part", "status": "lower_bound"})

        # A missing body is now known at selection, even without a query.
        self.remove_a_body(ref)
        with patch.object(search, "_query_vector", side_effect=AssertionError("missing body")):
            _, page, _ = self.answer()
        self.assertEqual(len(page["items"]), 1)
        self.assertIsNone(page["continuation_token"])
        self.assertEqual(page["coverage"]["execution"]["similarity"]["status"], "partial")
        self.assertEqual(page["coverage"]["availability"]["unavailable_parts"],
                         {"value": 1, "unit": "part", "status": "exact"})

    def test_availability_is_a_lower_bound_on_each_page_of_one_window(self):
        from numpy import zeros

        self.grant(False)
        refs = [self.put_spans(self.b, 1, 20 + n, "Cobalt note.") for n in range(2)]
        for tier in ("E1", "A"):
            self.publish(self.b, tier, refs)
        with patch.object(search, "_query_vector", return_value=(zeros(embedding.DIMENSIONS), None, 1)):
            _, first, _ = self.answer()
            self.assertIsNotNone(first["continuation_token"])
            _, last, _ = self.answer(continuation_token=first["continuation_token"])
        self.assertIsNone(last["continuation_token"])
        self.assertCountEqual([page["items"][0]["revision_ref"] for page in (first, last)], refs)
        for page in (first, last):
            self.assertEqual(page["coverage"]["execution"]["similarity"]["status"], "evaluated")
            self.assertEqual(page["coverage"]["availability"]["unavailable_parts"],
                             {"value": 0, "unit": "part", "status": "lower_bound"})

    def test_unrepresentable_atom_can_hide_an_unavailable_source(self):
        from numpy import zeros

        self.grant(False)
        korean = self.put_spans(self.b, 1, 20, "서울에서 만나요")
        self.sql("UPDATE canonical.span SET language='ko', script='Hang' WHERE revision_id=%s", (korean,))
        unreadable = self.put_spans(self.b, 1, 21, "Cobalt note.")
        self.publish(self.b, "A", [korean, unreadable])
        native = search.index.Snapshot._evaluate
        refused = set()

        def evaluate(snapshot, plan, spans, **options):
            read = options["read"]

            def fail_during_exact_scan(conn, span):
                if span.revision == unreadable:
                    refused.add(span.revision)
                    raise UpmsError("payload_unavailable", reason="body_missing")
                return read(conn, span)

            return native(snapshot, plan, spans, **{**options, "read": fail_during_exact_scan})

        with (patch.object(search, "_query_vector", return_value=(zeros(embedding.DIMENSIONS), None, 1)),
              patch.object(search.index.Snapshot, "_evaluate", evaluate)):
            _, page, _ = self.answer(query_text="서울", page_size=3)
        self.assertEqual(refused, {unreadable})
        execution = page["coverage"]["execution"]
        self.assertEqual(execution["similarity"]["status"], "evaluated")
        self.assertIsNone(page["continuation_token"])
        reasons = {row["reason"] for row in execution["skipped"]}
        self.assertIn("atom_not_representable", reasons)
        self.assertNotIn("body_missing", reasons)
        self.assertEqual(page["coverage"]["availability"]["unavailable_parts"],
                         {"value": 0, "unit": "part", "status": "lower_bound"})


class WaitingSizes(WaitingFixture):
    def test_Q4_7a(self):
        self.grant(False)
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            for size, addition, seconds in [(0, 0, 0), (1, 1, 0), (10, 9, 100), (11, 1, 110),
                                             (300, 289, 120), (10_289, 9989, 60)]:
                with self.subTest(size=size):
                    if addition:
                        ref = self.put_spans(self.b, addition, seconds)
                        if size == 10_289:
                            # This whole event is older by position than the previous newest ten.
                            old, = self.sql("SELECT min(commit_position) FROM canonical.span"
                                            " WHERE revision_id = ANY(%s)", (list(self.refs),))[0]
                            for table in ("record", "span"):
                                self.sql(f"UPDATE canonical.{table} SET commit_position=%s WHERE revision_id=%s",
                                         (old + 1, ref))
                    self.assertEqual(len(self.reference(self.b, "A")), size)
                    self.assertEqual(len(self.reference(self.b, "E1")), size)
                    _, result, _ = self.answer(consequence_class="decision_basis")
                    self.check_reference(result, scopes=[self.b])
                    if size == 300:
                        before = self.summary(result)
                    if size == 10_289:
                        after = self.summary(result)
                        for kind in KINDS:
                            self.assertEqual(after[kind], {**before[kind], "total": size})


class WaitingPublication(WaitingFixture):
    def test_pointer_only_part_supplies_earlier_chunks(self):
        from upms.errors import UpmsError

        self.grant(False)
        while True:
            try:
                self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
            except UpmsError as error:
                self.assertEqual(error.fields.get("reason"), "index_not_due")
                break
        left = "# First\n" + "garden " * 900 + "\n"
        right = "# Second\nA separate note.\n"
        raw = (left + right).encode()
        cut = len(left.encode())
        spans = [(lo, hi, "A", lang.TaggedSpan(lo, hi, "en", "Latn", .9))
                 for lo, hi in [(0, cut), (cut, len(raw))]]
        with patch.object(capture, "spans_for", return_value=spans):
            ref = self.stamp(self.b, self.capture_text(raw.decode()), 20)
        with patch.object(self.jobs, "batch_spans", 1):
            with patch.object(self.jobs, "body_cap", 3000):
                prefix = self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
            self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        prefix = next(part for part in self.descriptors() if part.identity == prefix.identity)
        self.assertEqual(prefix.continuation[:2], [ref, 0])
        self.assertNotIn(ref, prefix.span_ranges)
        # The first span's coverage mark is in the second part, but its first
        # vector is in the pointer-only part. Only the second span waits.
        self.assertEqual(self.embedding_entry()["spans"], 1)
        self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        self.assertEqual(self.embedding_entry()["spans"], 0)

    def test_missing_original_stays_missing_with_other_version_and_rendering(self):
        from upms.errors import UpmsError

        self.grant(False)
        left = "# Amber seed\nThe first note.\n"
        text = left + "# Silver seed\nThe second note.\n"
        spans = [(lo, hi, "A", lang.TaggedSpan(lo, hi, "en", "Latn", .9))
                 for lo, hi in [(0, len(left)), (len(left), len(text))]]
        with patch.object(capture, "spans_for", return_value=spans):
            ref = self.stamp(self.b, self.capture_text(text), 20)
        rendered = self.stamp(self.b, self.applied_rendering(ref), 30)
        model = self.model_binding.get()
        native = model.passage

        def fail_original_first_chunk(source, *args):
            if source.startswith("# Amber seed"):
                raise UpmsError("payload_unavailable", reason="embedding_inference")
            return native(source, *args)

        with patch.object(model, "passage", side_effect=fail_original_first_chunk):
            part = self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        part = next(stored for stored in self.descriptors() if stored.identity == part.identity)
        self.assertEqual(part.span_ranges[ref], [[1, 2]])
        self.assertIn(rendered, part.span_ranges)
        self.assertEqual({(loc.chunk, loc.rendering) for loc, _ in self.rows(embedding.VERSIONS[2], physical=True)
                          if loc.revision == ref}, {(1, None), (0, rendered)})
        self.assertEqual(self.embedding_entry()["spans"], 1)
        self.builder().build(self.b, REBUILD, tier="A", embedding_version=1)
        self.assertEqual(self.embedding_entry()["spans"], 1)
        with patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_configuration=1)):
            self.assertEqual(self.embedding_entry()["spans"], 0)
        self.sql("UPDATE serving.index_retry SET retry_at='-infinity' WHERE revision_id=%s AND program=%s",
                 (ref, embedding.VERSIONS[2].identity))
        self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        self.assertEqual(self.embedding_entry()["spans"], 0)

    def test_locator_deadline_interrupts_vector_and_chunk_loops(self):
        from upms import chunks, similarity

        self.grant(False)
        ref = self.put_spans(self.b, 2, 20, "# Independent section\nOrdinary material.\n")
        self.publish(self.b, "A", [ref], ordinals=[0])
        original = search._missing_chunks
        real_clock = search.accounting_clock
        for module, field, count, stop_at in ((similarity, "vectors", 300, 257), (chunks, "split", 5, 2)):
            with self.subTest(loop=field):
                progress = []
                native = getattr(module, field)

                def slow(*args):
                    for ordinal in range(count):
                        item = next(native(*args))
                        progress.append(ordinal)
                        yield item

                def count_locators(*args):
                    deadline = args[-1]
                    with patch.object(module, field, slow), patch.object(
                            search, "accounting_clock",
                            side_effect=lambda: deadline + 1 if len(progress) >= 2 else real_clock()):
                        return original(*args)

                with patch.object(search, "_missing_chunks", count_locators), patch.object(
                        search, "_query_vector", return_value=NO_VECTOR):
                    _, result, _ = self.answer()
                self.assertEqual(len(progress), stop_at)
                self.assertEqual(self.summary(result)["embedding"]["status"], "unknown")
                self.assertEqual(self.summary(result)["indexing"]["status"], "exact")

    def test_locator_deadline_checks_after_the_last_chunk(self):
        from upms import chunks

        self.grant(False)
        ref = self.put_spans(self.b, 2, 20, "# Independent section\nOrdinary material.\n")
        self.publish(self.b, "A", [ref], ordinals=[0])
        native = chunks.split
        clock = search.accounting_clock
        finished = []

        def exhaust(*args):
            yield from native(*args)
            if len(args[2]) == 2:
                finished.append(True)

        with patch.object(chunks, "split", exhaust), patch.object(search, "_query_vector", return_value=NO_VECTOR), \
                patch.object(search, "accounting_clock", side_effect=lambda: clock() + 120 * bool(finished)):
            _, result, _ = self.answer()
        self.assertEqual(finished, [True])
        self.assertEqual(self.summary(result)["embedding"]["status"], "unknown")

    def test_partial_multispan_vector_catalog_needs_locators(self):
        from upms import index, reads, similarity
        from upms.errors import UpmsError

        self.grant(False)
        try:
            self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        except UpmsError as error:
            self.assertEqual(error.fields.get("reason"), "index_not_due")
        ref = self.put_spans(self.b, 2, 20)
        with patch.object(self.jobs, "batch_spans", 1):
            self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        with reads.read_snapshot(self.core_dsn) as conn:
            segment = next(part for part in index.published(conn, self.tenant, self.b, tier="A")
                           if ref in (part.span_ranges or {}))
            self.assertEqual(segment.span_ranges[ref], [[0, 1]])
            vectors = list(similarity.vectors(
                self.tenant, segment, similarity.segment_body(conn, self.tenant, segment),
                self.jobs.segment_key(conn, segment), self.jobs.clock))
        locator, _ = vectors[0]
        self.assertEqual(len(vectors), 1)
        self.assertEqual([number for number, *_ in locator.spans], [0, 1])
        _, result, _ = self.answer()
        entry, = [row for row in self.summary(result)["scopes"] if row["scope"] == self.b]
        self.assertEqual(entry["embedding"], {"oldest_seconds": None, "spans": 0, "status": "exact"})
        self.assertEqual(entry["indexing"]["spans"], 2)
        self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        self.assertIn([[1, 2]], [s.span_ranges.get(ref) for s in self.descriptors() if s.span_ranges])
        _, final, _ = self.answer()
        self.assertEqual(self.summary(final)["embedding"]["total"], 0)


    def test_two_default_embedding_batches_finish_the_scope(self):
        from upms import chunks, reads, similarity
        from upms.errors import UpmsError

        self.grant(False)
        version = embedding.VERSIONS[2]
        text = "".join(f"# Section {i}\nOrdinary material about gardens and bread.\n" for i in range(200))
        text += "".join(f"# 제목 {i}\n정원과 빵에 관한 평범한 내용입니다.\n" for i in range(200))
        ref = self.stamp(self.b, self.capture_text(text), 30)
        with reads.read_snapshot(self.core_dsn) as conn:
            spans = lexical.spans(conn, self.tenant, self.b, 1, 2**63 - 1, revision=ref)
        self.assertEqual(len(spans), 3)
        expected = {c.number for c in chunks.split(self.model_binding.get(), text.encode(),
                    [(s.number, s.start, s.end) for s in spans], version)}
        self.assertEqual(len(expected), 400)
        first = self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        first = next(part for part in self.descriptors() if part.identity == first.identity)
        self.assertEqual(first.continuation[0], ref)
        self.assertGreater(self.embedding_entry()["spans"], 0)
        self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        self.assertIn(first, self.descriptors())
        self.assertEqual({loc.chunk for loc, _ in self.rows(version, physical=True)
                          if loc.revision == ref}, expected)
        with self.assertRaises(UpmsError) as exhausted:
            self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        self.assertEqual(exhausted.exception.fields.get("reason"), "index_not_due")
        with patch.object(search, "WORK_BUDGET", 2.0), patch.dict(search.CLASS_CAPS, recall=(1.0, 6_000, 4_000)):
            self.assertEqual(self.embedding_entry(), {"spans": 0, "oldest_seconds": None, "status": "exact"})


    def test_filtered_neighbour_and_failed_owner_need_stored_locators(self):
        from upms import chunks
        from upms.errors import UpmsError

        self.grant(False)
        # One chunk crosses the first boundary. Only the second chunk, owned by span 1,
        # fails. The unseen owner must not make the selected first span wait.
        left = b"# First\nOrdinary material. "
        middle = b"Content that crosses the boundary.\n"
        right = b"# Retry\nSeparate material.\n"
        raw = left + middle + right
        cut = len(left)
        tags = [(0, cut, "A", lang.TaggedSpan(0, cut, "en", "Latn", .9)),
                (cut, len(raw), "A", lang.TaggedSpan(cut, len(raw), "fr", "Latn", .9))]
        with patch.object(capture, "spans_for", return_value=tags):
            ref = self.stamp(self.b, self.capture_text(raw.decode()), 30)
        model = self.model_binding.get()
        version = embedding.VERSIONS[2]
        first, second = chunks.split(model, raw, [(0, 0, cut), (1, cut, len(raw))], version)
        self.assertEqual([[x[0] for x in c.spans] for c in (first, second)], [[0, 1], [1]])
        native = model.passage

        def fail_second(text, *args):
            if text.startswith("# Retry"):
                raise UpmsError("payload_unavailable", reason="embedding_inference")
            return native(text, *args)

        with patch.object(model, "passage", side_effect=fail_second):
            self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
            self.sql("UPDATE serving.index_retry SET retry_at=statement_timestamp() WHERE revision_id=%s", (ref,))
            self.assertIsNone(self.builder().build(self.b, APPEND, tier="A", embedding_version=2))
        self.assertEqual(self.sql("SELECT span_no, attempts FROM serving.index_retry WHERE revision_id=%s", (ref,)),
                         [(1, 2)])
        self.assertEqual(self.embedding_entry()["spans"], 1)
        # Filtering out the published owner still requires its locator to prove which
        # chunks of span 1 are missing. Key loss makes only embedding unknown.
        with patch.object(self.jobs, "segment_key", side_effect=UpmsError("payload_unavailable", reason="key")):
            self.assertEqual(self.embedding_entry(filters={**self.window, "languages": ["fr"]})["status"], "unknown")
        from upms import similarity
        with patch.object(similarity, "segment_body", return_value=None), patch.object(
                search, "_query_vector", return_value=NO_VECTOR):
            _, result, _ = self.answer(filters={**self.window, "languages": ["en"]})
        waiting = self.summary(result)
        self.assertEqual((waiting["indexing"]["status"], waiting["indexing"]["total"]), ("exact", 1))
        self.assertEqual(waiting["embedding"]["status"], "unknown")
        self.assertEqual(self.embedding_entry(filters={**self.window, "languages": ["en"]})["spans"], 0)
        self.sql("UPDATE serving.index_retry SET retry_at=statement_timestamp() WHERE revision_id=%s", (ref,))
        # D4 §9.5 as amended (D-245): only a text that cannot be opened lets a rebuild with a gap take over. This
        # text opens; its embedding fails. The old segments keep serving, and the span still waits.
        serving = {part.identity for part in self.descriptors()}
        with patch.object(model, "passage", side_effect=fail_second):
            rebuilt = self.builder().build(self.b, REBUILD, tier="A", embedding_version=2)
        self.assertNotIn(rebuilt.identity, serving)
        self.assertEqual({part.identity for part in self.descriptors()}, serving)
        self.assertEqual(self.embedding_entry()["spans"], 1)
        self.sql("UPDATE serving.index_retry SET retry_at=statement_timestamp() WHERE revision_id=%s", (ref,))
        self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        self.assertEqual(self.embedding_entry()["spans"], 0)


    def test_embedding_body_boundary_without_continuation_finishes(self):
        from upms.errors import UpmsError

        self.grant(False)
        try:
            self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        except UpmsError as error:
            self.assertEqual(error.fields.get("reason"), "index_not_due")
        ref = self.put_spans(self.b, 2, 20, "# Independent section\nOrdinary material.\n")
        original = self.jobs.body_cap
        self.jobs.body_cap = 3_000
        try:
            first = self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
            first = next(part for part in self.descriptors() if part.identity == first.identity)
            self.assertIsNone(first.continuation)
            self.assertEqual(first.span_ranges[ref], [[0, 1]])
            self.assertEqual(self.embedding_entry()["spans"], 1)
            self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
            self.assertEqual(self.embedding_entry()["spans"], 0)
        finally:
            self.jobs.body_cap = original


    def test_missing_overlapping_window_keeps_both_spans_waiting(self):
        from upms import chunks
        from upms.errors import UpmsError

        self.grant(False)
        try:
            self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        except UpmsError as error:
            self.assertEqual(error.fields.get("reason"), "index_not_due")
        raw = b"garden " * 270
        version = embedding.VERSIONS[2]
        first, second = chunks.split(self.model_binding.get(), raw, [(0, 0, len(raw))], version)
        cut = second.start + 14
        self.assertLess(cut, first.end)
        tags = [(lo, hi, "A", lang.TaggedSpan(lo, hi, "en", "Latn", .9))
                for lo, hi in [(0, cut), (cut, len(raw))]]
        with patch.object(capture, "spans_for", return_value=tags):
            ref = self.stamp(self.b, self.capture_text(raw.decode()), 20)
        with patch.object(self.jobs, "body_cap", 3_000):
            part = self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        part = next(s for s in self.descriptors() if s.identity == part.identity)
        self.assertEqual(part.continuation, [ref, 0, second.number])
        self.assertEqual(self.embedding_entry()["spans"], 2)
        self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        self.assertEqual(self.embedding_entry()["spans"], 0)


    def test_rendering_locator_check_requires_every_window(self):
        from upms import reads, similarity

        self.grant(False)
        origin = self.put_spans(self.b, 1, 20, "A short original.")
        answer = self.ok(self.mcp, "add_rendering", request_id=new_id(), of_revision=origin, of_span=0,
                         edits=[{"insert_at": 0, "text": "garden water bread " * 200,
                                 "link_ref": origin, "basis": "author context"}], declarations=[{"kind": "none"}])
        rendered = self.stamp(self.b, self.envelope(answer)["result"]["revision_id"], 30)
        self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        version = embedding.VERSIONS[2]
        with reads.read_snapshot(self.core_dsn) as conn:
            parts = self.descriptors()
            spans = lexical.spans(conn, self.tenant, self.b, 1, 2**63 - 1, revision=rendered)
            self.assertTrue(any(loc.rendering == rendered and loc.window > 0
                                for loc, _ in self.rows(version, physical=True)))
            self.assertEqual(search._missing_chunks(conn, self.jobs, {rendered: spans}, parts, version, None), set())

            native = similarity.vectors

            def lose_window(*args):
                return ((loc, vec) for loc, vec in native(*args) if not (loc.rendering == rendered and loc.window))

            with patch.object(similarity, "vectors", lose_window):
                self.assertEqual(search._missing_chunks(conn, self.jobs, {rendered: spans}, parts, version, None),
                                 {(rendered, 0)})

    def test_partial_rendering_publishes_its_remaining_vectors(self):
        self.grant(False)
        ref = self.stamp(self.b, self.capture_text("He fixed it yesterday. " +
                                                  "The deployment continued as planned. " * 100), 20)
        self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        rendered = self.stamp(self.b, self.applied_rendering(ref), 30)
        with patch.object(self.jobs, "body_cap", 3_000):
            part = self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        part = next(s for s in self.descriptors() if s.identity == part.identity)
        self.assertEqual(part.continuation[:2], [rendered, 0])
        self.assertNotIn(rendered, part.span_ranges)
        self.assertEqual(self.embedding_entry()["spans"], 1)
        self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        self.assertIn(rendered, self.published(self.b, "A"))
        self.assertEqual(self.embedding_entry()["spans"], 0)



class WaitingCases(WaitingFixture):
    @staticmethod
    def spend_route_window(*args, remaining):
        time.sleep(max(0, remaining()) + 0.005)
        if remaining() > 0:
            raise AssertionError("similarity did not spend the engine window")
        return None, "work_budget", 0

    def test_waiting_counts_survive_spent_route_cap(self):
        self.base()
        with patch.object(search, "WORK_BUDGET", 0.6), patch.object(
                search, "_query_vector", side_effect=self.spend_route_window):
            for two_scopes in (True, False):
                with self.subTest(two_scopes=two_scopes):
                    self.grant(two_scopes)
                    _, page, _ = self.answer()
                    execution = page["coverage"]["execution"]
                    self.assertEqual(execution["similarity"]["reason"], "work_budget")
                    self.check_reference(page, scopes=[self.a, self.b] if two_scopes else [self.b])

    def test_spent_route_cap_stops_only_locator_count(self):
        self.grant(False)
        ref = self.put_spans(self.b, 2, 20, "# Independent section\nOrdinary material.\n")
        self.publish(self.b, "A", [ref], ordinals=[0])
        with patch.object(search, "WORK_BUDGET", 0.6), patch.object(
                search, "_query_vector", side_effect=self.spend_route_window):
            _, page, _ = self.answer()
        self.assertEqual(page["coverage"]["execution"]["similarity"]["reason"], "work_budget")
        self.assertEqual(self.summary(page)["indexing"]["total"], 2)
        self.assertEqual(self.summary(page)["indexing"]["status"], "exact")
        self.assertEqual(self.summary(page)["embedding"]["status"], "unknown")

    def test_old_analyzer_catalog_cannot_count_as_indexed(self):
        _, target = self.base()
        self.sql("UPDATE canonical.segment SET analyzer_version='old' WHERE tier='E1' AND span_ranges ? %s",
                 (target,))
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            _, page, _ = self.answer()
        self.assertIn([target, 0], self.summary(page)["indexing"]["spans"])

    def test_waiting_uses_current_analysis_generation(self):
        _, target = self.base()
        self.sql("UPDATE canonical.span SET analysis_generation = analysis_generation + 1 WHERE revision_id=%s",
                 (target,))
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            _, body, _ = self.answer()
        self.assertIn([target, 0], self.summary(body)["indexing"]["spans"])

    def test_pre_window_rendering_waits(self):
        cases, _ = self.base()
        rendered = cases[self.b][2]
        self.publish(self.b, "A", [rendered])
        self.assertEqual(self.embedding_entry()["spans"], 12)
        self.sql("UPDATE canonical.segment SET windowed_renderings=false WHERE tier='A' AND span_ranges ? %s",
                 (rendered,))
        self.assertEqual(self.embedding_entry()["spans"], 13)

    def test_excluded_embedding_record_waits_with_catalog_coverage(self):
        _, target = self.base()
        self.sql("INSERT INTO serving.a_unprocessed VALUES (%s,%s,%s,%s,'processor_ineligible')",
                 (self.tenant, self.b, embedding.VERSIONS[1].identity, target))
        self.assertEqual(self.embedding_entry()["spans"], 13)
        self.sql("INSERT INTO serving.a_unprocessed VALUES (%s,%s,%s,%s,'processor_ineligible')",
                 (self.tenant, self.b, embedding.VERSIONS[2].identity, target))
        self.assertEqual(self.embedding_entry()["spans"], 14)

    def test_waiting_age_uses_database_clock(self):
        ref = self.put_spans(self.b, 1, 20)
        self.sql("UPDATE canonical.span SET committed_at=statement_timestamp() - interval '30 s'"
                 " WHERE revision_id=%s", (ref,))
        at, = self.sql("SELECT committed_at FROM canonical.span WHERE revision_id=%s", (ref,))[0]
        query = ("SELECT floor(extract(epoch FROM (statement_timestamp() - committed_at)))"
                 " FROM canonical.span WHERE revision_id=%s")
        low, = self.sql(query, (ref,))[0]
        with patch.object(search, "_waiting_scope", self.native_clock), patch.object(
                search, "_query_vector", return_value=NO_VECTOR):
            _, page, _ = self.answer(filters={"time": dict.fromkeys(("from", "to"), at.isoformat())})
        high, = self.sql(query, (ref,))[0]
        row = next(r for r in self.summary(page)["scopes"] if r["scope"] == self.b)
        self.assertIn([ref, 0], self.summary(page)["embedding"]["spans"])
        self.assertGreaterEqual(row["embedding"]["oldest_seconds"], low)
        self.assertLessEqual(row["embedding"]["oldest_seconds"], high)

    def test_waiting_count_keeps_original_position_on_next_page(self):
        self.grant(False)
        for _ in range(3):
            self.put_spans(self.b, 1, 20, "Cobalt fixture match.")
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            _, first, _ = self.answer()
            later = self.put_spans(self.b, 1, 30)
            _, next_page, _ = self.answer(continuation_token=first["continuation_token"])
        self.assertEqual(self.summary(first), self.summary(next_page))
        self.assertNotIn([later, 0], self.summary(next_page)["embedding"]["spans"])

    def test_Q4_7b(self):
        _, target = self.base()
        for cls in search.CLASSES:
            with self.subTest(cls=cls), patch.object(search, "_query_vector", return_value=NO_VECTOR):
                _, result, out = self.answer(conn=self.owner, consequence_class=cls)
                self.assertEqual(result["groups"]["exact"], [target])
                self.check_reference(result)
                self.assertNotEqual(self.summary(result)["indexing"]["spans"], self.summary(result)["embedding"]["spans"])
                self.assertRegex(self.line(out), r"indexing: 24 spans, oldest \d+ s; embedding: 26 spans, oldest \d+ s")
        srv, sink, conn = self.mcp_server()
        self.grant(True, conn)
        for limit in range(2500, 5001, 500):
            with patch.dict(search.STRUCTURE_LIMITS, orientation=limit), patch.object(
                    search, "_query_vector", return_value=NO_VECTOR):
                env, result, text = self.tool(srv, sink, "search", query_text="cobalt", filters=self.window,
                                              consequence_class="orientation", page_size=1, task_ref=new_id()[:12])
            if result is not None:
                break
        self.assertIsNotNone(result, env)
        self.assertEqual(result["groups"]["exact"], [target])
        self.check_reference(result)
        self.assertIn("embedding: 26 spans", self.line({"content": text}))

    def test_Q4_7c(self):
        cases, _ = self.base(match=False)
        env, result, out = self.answer(query_text="quasar", consequence_class="decision_basis")
        self.assertIsNone(env["error"])
        self.assertEqual(result["coverage"]["execution"]["similarity"]["status"], "evaluated")
        self.assertIsNone(result["absence"])
        self.assertIn("border_note", result["coverage"]["processing"])
        self.check_reference(result)
        for scope, (index_wait, _, _) in cases.items():
            self.publish(scope, "E1", [index_wait])
        env, result, out = self.answer(query_text="quasar", consequence_class="decision_basis")
        self.assertIsNone(env["error"])
        self.assertEqual(result["absence"], search.ABSENCE)
        self.check_reference(result)
        line = self.line(out)
        self.assertIn("10 of 26", line)
        for ref, number in self.summary(result)["embedding"]["spans"]:
            self.assertIn(f"{ref} span {number}", line)

    def test_Q4_7d(self):
        cases, target = self.base()
        for scope, (index_wait, _, _) in cases.items():
            self.publish(scope, "E1", [index_wait])
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            _, before, _ = self.answer()
            for seconds in (1, 500):
                ref = self.put_spans(self.b, 1, seconds, visible=False)
                self.embargo(ref)
            self.put_spans(self.b, 1, -500)
            self.assertEqual(len(self.refs), 12)
            _, after, _ = self.answer()
        for result in (before, after):
            self.assertEqual(result["coverage"]["execution"]["total"], {"status": "exact", "unit": "item", "value": 1})
            self.assertNotIn("border_note", result["coverage"]["processing"])
            self.assertEqual(result["groups"]["exact"], [target])
        self.assertEqual(before["groups"], after["groups"])
        self.check_reference(after)
        self.assertEqual(self.summary(before), self.summary(after))

    def test_Q4_7e(self):
        self.base()
        self.put_spans(self.a, 1, 0)
        self.put_spans(self.a, 1, 500)
        native = search._waiting_scope

        for unknown in ([self.a], [self.a, self.b], []):
            with self.subTest(unknown=unknown):
                touched = []
                cut = False

                def stop(conn, tenant, scope, *args, **kwargs):
                    nonlocal cut
                    touched.append(scope)
                    if scope in unknown:
                        raise search.MetadataBudget()
                    counted = native(conn, tenant, scope, *args, **kwargs)
                    if not unknown and len(touched) == 2:
                        cut = True
                    return counted

                gaps = search._capture_gaps

                def stop_after_counts(*args, **kwargs):
                    if cut:
                        raise search.MetadataBudget()
                    return gaps(*args, **kwargs)

                with patch.object(search, "_waiting_scope", stop), patch.object(
                        search, "_capture_gaps", stop_after_counts):
                    _, result, out = self.answer()
                self.assertCountEqual(touched, [self.a, self.b])
                if not unknown:
                    self.assertTrue(cut)
                    self.assertIn("work_budget", result["coverage"]["execution"]["events"])
                self.check_reference(result, unknown=unknown)
                line = self.line(out)
                if len(unknown) == 1:
                    self.assertIn("at least", line)
                    self.assertIn("omit scopes", line)
                if len(unknown) == 2:
                    self.assertIn("indexing: unknown; embedding: unknown", line)
                    self.assertNotRegex(line, r"oldest \d")
        for tier in KINDS.values():
            pending = {r for _, r, _, _ in self.reference(self.b, tier)}
            self.assertTrue(pending)
            self.publish(self.b, tier, pending)
        with patch.object(search, "_waiting_scope", stop), patch.object(search, "_query_vector", return_value=NO_VECTOR):
            unknown = [self.a]
            _, result, out = self.answer()
        self.assertGreater(len(self.reference(self.a, "A")), 0)
        self.check_reference(result, unknown=unknown)
        self.assertIn("at least 0 spans", self.line(out))

    def test_Q4_7f(self):
        self.base()
        self.sql("UPDATE canonical.scope_config SET eligible_processors = '[]'::jsonb WHERE scope_id=%s", (self.a,))
        self.assertEqual(self.sql("SELECT eligible_processors FROM canonical.scope_config WHERE scope_id=%s",
                                  (self.a,)), [([],)])
        _, result, out = self.answer()
        self.check_reference(result)
        entry = next(row for row in self.summary(result)["scopes"] if row["scope"] == self.a)
        self.assertEqual(entry["reason"], "processor_ineligible")
        self.assertIn(f"{self.a}: processor_ineligible", self.line(out))

    def test_Q4_8a(self):
        _, target = self.base()
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            for query, expected in [("cobalt", [target]), ("quasar", [])]:
                env, result, _ = self.answer(query_text=query)
                self.assertEqual(result["groups"], {"exact": expected, "similarity_only": []})
                self.check_reference(result)
                names = {tuple(span) for kind in KINDS for span in self.summary(result)[kind]["spans"]}
                self.assertTrue(names)
                pairs = names | {(ref, 0) for ref in expected}
                bounds = {(ref, start, end) for ref, no, start, end in self.sql(
                    "SELECT revision_id,span_no,byte_start,byte_end FROM canonical.span WHERE tenant_id=%s",
                    (self.tenant,)) if (ref, no) in pairs}
                kind, revisions, spans, *_ = self.released(env)
                self.assertEqual(kind, "content")
                self.assertEqual(set(revisions), {ref for ref, _ in pairs})
                self.assertEqual({(s["revision_id"], *s["bytes"]) for s in spans}, bounds)

    def test_Q4_8b(self):
        self.base()
        self.put_spans(self.a, 1, 0)
        native = search._waiting_scope
        for unknown in (False, True):
            with self.subTest(unknown=unknown):
                self.grant(True)
                observed = []

                def stop(conn, tenant, scope, *args, **kwargs):
                    observed.append(scope)
                    if scope == self.a and unknown:
                        raise search.MetadataBudget()
                    return native(conn, tenant, scope, *args, **kwargs)

                point, context = self.crossing(AFTER_ASSEMBLY, lambda: self.grant(False))
                with context, patch.object(search, "_waiting_scope", stop), patch.object(
                        search, "_query_vector", return_value=NO_VECTOR):
                    _, result, _ = self.answer()
                self.assertEqual(point.fired, [AFTER_ASSEMBLY] * 2)
                self.assertEqual(observed.count(self.a), 1)
                self.assertEqual(observed.count(self.b), 2)
                self.check_reference(result, scopes=[self.b])
                with patch.object(search, "_query_vector", return_value=NO_VECTOR):
                    _, fresh, _ = self.answer()
                self.assertEqual(self.summary(result), self.summary(fresh))
                self.assertEqual(result["groups"], fresh["groups"])

    def test_Q4_8c(self):
        fixture = patch.object(search, "STRUCTURE_PER_SCOPE", 0)
        fixture.start()
        self.addCleanup(fixture.stop)
        import re

        native_count = self.sizer.count

        def fixed_id_sizes(text):
            text = re.sub(r'("(?:plan_ref|query_id|release_record_ref)"):"[a-z2-7]{26}"',
                          r':"fixed-token"', text)
            text = re.sub(r"\[search plan [a-z2-7]{26};", "[search plan fixed-token;", text)
            return native_count(text)

        for patcher in (patch.object(search.tokens, "issue", return_value="fixed-token"),
                        patch.object(self.sizer, "count", side_effect=fixed_id_sizes)):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.base()
        self.put_spans(self.a, 1, 0)
        with patch.dict(search.STRUCTURE_LIMITS, orientation=500), patch.object(
                search, "_query_vector", return_value=NO_VECTOR):
            both, _, _ = self.answer(consequence_class="orientation")
            self.grant(False)
            single, _, _ = self.answer(consequence_class="orientation")
            self.grant(True)
        both_size = both["next_calls"][0]["estimated_structure_ref"]
        single_size = single["next_calls"][0]["estimated_structure_ref"]
        recall = single_size + search.reissue_margin(single_size)
        self.assertLess(recall, both_size + search.reissue_margin(both_size))
        real_limits = {"orientation": 500, "recall": recall, "explanation": recall, "decision_basis": 12000}
        with patch.dict(search.STRUCTURE_LIMITS, real_limits), patch.object(
                search, "_query_vector", return_value=NO_VECTOR):
            initial, result, _ = self.answer(consequence_class="orientation")
            self.assertIsNone(result)
            self.assertEqual(initial["next_calls"][0]["args"]["consequence_class"], "decision_basis")
            point, context = self.crossing(AFTER_ASSEMBLY, lambda: self.grant(False))
            with context:
                actual, _, _ = self.answer(consequence_class="orientation")
            self.assertEqual(point.fired, [AFTER_ASSEMBLY] * 2)
            fresh, _, _ = self.answer(consequence_class="orientation")
        actual_call, = actual["next_calls"]
        fresh_call, = fresh["next_calls"]
        self.assertEqual(actual_call["args"]["consequence_class"], "recall")
        self.assertEqual((actual_call["tool"], actual_call["args"]["page_size"]),
                         (fresh_call["tool"], fresh_call["args"]["page_size"]))
        self.assertEqual(actual_call["estimated_content_ref"], fresh_call["estimated_content_ref"])
        self.assertEqual(actual_call["estimated_structure_ref"], fresh_call["estimated_structure_ref"])
        self.assertEqual(self.released(actual)[:3], ("content", [], []))

    def test_Q4_8h(self):
        self.base()
        with patch.object(escalation, "estimate", side_effect=self.estimate):
            initial, _, _ = self.answer(consequence_class="decision_basis")
            self.assertEqual(initial["error"]["estimate"]["engine_ms"], 92_000)
            point, context = self.crossing(AFTER_ASSEMBLY, lambda: self.grant(False))
            with context:
                actual, _, _ = self.answer(consequence_class="decision_basis")
            fresh, _, _ = self.answer(consequence_class="decision_basis")
        self.assertEqual(point.fired, [AFTER_ASSEMBLY] * 2)
        self.assertEqual(actual["error"]["error"], "escalation_required")
        self.assertEqual(actual["error"]["estimate"], fresh["error"]["estimate"])
        self.assertEqual(actual["error"]["estimate"]["engine_ms"], 91_000)
        self.assertEqual(self.released(actual)[:3], ("content", [], []))

    def test_spent_escalation_is_reestimated_and_reservation_refusal_survives_rebuild(self):
        from upms import authz

        self.base()
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)

        def estimate(conn, tenant, caller, scopes, request, compiled, sizer):
            return {"engine_ms": 5_000 + 1_000 * len(scopes), "internal_tokens": 37, "content_ref": 80}

        native = escalation.consume
        for race in (False, True):
            with self.subTest(reservation_race=race), patch.object(escalation, "estimate", side_effect=estimate), patch.object(
                    search, "_query_vector", return_value=NO_VECTOR), patch.object(search, "WORK_BUDGET", 2):
                self.grant(True)
                task = new_id()[:12]
                allowance = self.inst.delivery.allowance(caller, task)

                def spend():
                    escalation.reserve_engine(self.inst.delivery, caller, allowance, 29_000)

                def spend_after_consume(*args, **kwargs):
                    state = native(*args, **kwargs)
                    self.assertIsNotNone(state)
                    spend()
                    return state

                initial, _, _ = self.answer(consequence_class="decision_basis", task_ref=task)
                offer = next(c for c in initial["next_calls"] if c["args"].get("escalate"))
                point, crossing = self.crossing(AFTER_ASSEMBLY, lambda: self.grant(False))
                if not race:
                    spend()
                with crossing, patch.object(escalation, "consume", spend_after_consume if race else native):
                    raw = self.ok(self.mcp, "search", **offer["args"])
                envelope = self.envelope(raw)
                self.assertEqual(point.fired, [AFTER_ASSEMBLY] * 2)
                self.assertIsNone(raw["result"])
                self.assertEqual(envelope["error"]["error"], "escalation_required")
                self.assertEqual(envelope["error"]["estimate"], estimate(None, None, None, [self.b], None, None, None))
                self.assertEqual(self.released(envelope)[:3], ("content", [], []))
                self.assertEqual(self.sql("SELECT release_scope_set FROM canonical.release_right WHERE right_id=%s",
                                          (raw["right_id"],)), [([self.b],)])
                self.assertEqual(self.engine_used(self.mcp, task), 29_000)
                if not race:
                    self.assertEqual(self.grant_state(offer["args"]["plan_ref"])[0], escalation.REQUEST)
                    pending = self.sql("SELECT count(*) FROM canonical.retrieval_escalation WHERE phase=%s",
                                       (escalation.REQUEST,))
                    repeated = self.envelope(self.ok(self.mcp, "search", **offer["args"]))
                    self.assertEqual(repeated["error"], envelope["error"])
                    self.assertEqual(self.sql("SELECT count(*) FROM canonical.retrieval_escalation WHERE phase=%s",
                                              (escalation.REQUEST,)), pending)

    def test_reestimated_offer_retries_reservation_when_it_fits(self):
        from upms import authz

        self.base()
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)

        def estimate(conn, tenant, caller, scopes, *args):
            return {"engine_ms": 5000 + 1000 * len(scopes), "internal_tokens": 37, "content_ref": 80}

        consume = escalation.consume
        for race in (False, True):
            with self.subTest(race=race), patch.object(search, "_query_vector", return_value=NO_VECTOR), \
                    patch.object(search, "WORK_BUDGET", 2), patch.object(escalation, "estimate", side_effect=estimate):
                self.grant(True)
                task = new_id()[:12]
                allowance = self.inst.delivery.allowance(caller, task)
                initial, _, _ = self.answer(consequence_class="decision_basis", task_ref=task)
                args = next(c["args"] for c in initial["next_calls"] if c["args"].get("escalate"))

                def spend():
                    escalation.reserve_engine(self.inst.delivery, caller, allowance, 23_500)
                    self.grant(False)

                def spend_after_consume(*args, **kwargs):
                    state = consume(*args, **kwargs)
                    self.assertIsNotNone(state)
                    spend()
                    return state

                if not race:
                    spend()
                with patch.object(escalation, "consume", spend_after_consume if race else consume):
                    env, page, _ = self.search(**args)
                self.assertIsNone(env["error"])
                self.assertEqual(page["effective_scope"], [self.b])
                self.assertEqual(page["plan"]["escalation"]["estimate"]["engine_ms"], 6000)
                self.assertEqual(self.grant_state(args["plan_ref"])[0], escalation.USED)
                self.assertGreater(self.engine_used(self.mcp, task), 23_500)
                self.assertLessEqual(self.engine_used(self.mcp, task), 29_500)
                repeated, _, _ = self.search(**args)
                self.assertEqual(repeated["error"]["error"], "not_found_or_unauthorized")

    def test_every_fresh_build_pays_for_execution_and_assembly(self):
        from upms import authz

        self.base()
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        task = new_id()[:12]
        estimate = {"engine_ms": 7000, "internal_tokens": 37, "content_ref": 80}
        clock = [1000.0]
        calls, token_limits = [], []
        execute, ordering, compile_request = search.execute, search._ordering, search.compile_request
        compiled = []

        def compile_with_cost(*args, **kwargs):
            compiled.append(True)
            if len(compiled) == 2:  # after the recorded plan was loaded, inside the new compile window
                clock[0] += .125
            return compile_request(*args, **kwargs)

        def run(*args, **kwargs):
            calls.append((kwargs["budget"], kwargs["metadata_deadline"] - clock[0]))
            result = execute(*args, **kwargs)
            clock[0] += .25
            return result

        def order(*args, **kwargs):
            clock[0] += .25
            return ordering(*args, **kwargs)

        def query(committer, processing, text, limit, version, *, remaining):
            token_limits.append(limit)
            return NO_VECTOR

        with patch.object(search, "WORK_BUDGET", 2), patch.object(search, "_query_vector", query), \
                patch.object(escalation, "estimate", return_value=estimate):
            initial, _, _ = self.answer(consequence_class="decision_basis", task_ref=task)
            args = next(c["args"] for c in initial["next_calls"] if c["args"].get("escalate"))
            allowance = self.inst.delivery.allowance(caller, task)
            escalation.reserve_engine(self.inst.delivery, caller, allowance, 23_500)
            point, context = self.crossing(AFTER_ASSEMBLY, lambda: self.grant(False))
            with context, patch.object(search, "execute", run), patch.object(search, "_ordering", order), \
                    patch.object(search, "compile_request", compile_with_cost), \
                    patch.object(search, "accounting_clock", side_effect=lambda: clock[0]), \
                    patch.object(escalation, "estimate", return_value={**estimate, "engine_ms": 6000,
                                                                       "internal_tokens": 59}):
                env, page, _ = self.search(**args)
        self.assertIsNone(env["error"])
        self.assertEqual(page["effective_scope"], [self.b])
        self.assertEqual(point.fired, [AFTER_ASSEMBLY] * 2)
        self.assertEqual(calls, [(6, 5.875), (6, 6)])
        self.assertEqual(token_limits[-2:], [59, 59])
        self.assertEqual(self.engine_used(self.mcp, task), 24_625)
        self.assertEqual(self.grant_state(args["plan_ref"])[0], escalation.USED)

    def test_fresh_estimate_must_fit_content_allowance(self):
        from upms import authz

        self.base()
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        task = new_id()[:12]
        estimate = {"engine_ms": 7000, "internal_tokens": 37, "content_ref": 80}
        consume = escalation.consume
        allowance = self.inst.delivery.allowance(caller, task)

        def spend_after_consume(*args, **kwargs):
            state = consume(*args, **kwargs)
            self.assertIsNotNone(state)
            escalation.reserve_engine(self.inst.delivery, caller, allowance, 23_500)
            return state

        with patch.object(search, "WORK_BUDGET", 2), patch.object(search, "_query_vector", return_value=NO_VECTOR), \
                patch.object(escalation, "estimate", return_value=estimate):
            initial, _, _ = self.answer(consequence_class="decision_basis", task_ref=task)
            args = next(c["args"] for c in initial["next_calls"] if c["args"].get("escalate"))
            fresh = {**estimate, "engine_ms": 6000, "content_ref": self.inst.delivery.initial_allowance + 1}
            # The consumed-offer path reserves engine time on its own. It
            # cannot rely on consume() to reject the fresh estimate's content.
            with patch.object(escalation, "estimate", return_value=fresh), \
                    patch.object(escalation, "consume", spend_after_consume):
                env, page, _ = self.search(**args)
        self.assertIsNone(page)
        self.assertEqual(env["error"]["error"], "escalation_required")
        self.assertEqual(env["error"]["estimate"], fresh)
        self.assertEqual(self.engine_used(self.mcp, task), 23_500)
        self.assertEqual(self.grant_state(args["plan_ref"])[0], escalation.USED)

    def test_spent_offer_without_estimate_offers_plain_search(self):
        from upms import authz

        self.base()
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        task = new_id()[:12]
        with patch.object(search, "WORK_BUDGET", 2), patch.object(search, "_query_vector", return_value=NO_VECTOR):
            with patch.object(escalation, "estimate", return_value={
                    "engine_ms": 5000, "internal_tokens": 37, "content_ref": 80}):
                initial, _, _ = self.answer(consequence_class="decision_basis", task_ref=task)
            args = next(c["args"] for c in initial["next_calls"] if c["args"].get("escalate"))
            escalation.reserve_engine(self.inst.delivery, caller, self.inst.delivery.allowance(caller, task), 29_000)
            with patch.object(search, "execute", side_effect=AssertionError("ran without a deep budget")):
                env, page, _ = self.search(**args)
            self.assertIsNone(page)
            self.assertIsNone(env["error"])
            self.assertIsNone(env.get("recovery_unavailable"))
            self.assertEqual(env["status"], "budget_limited")
            plain = env["next_calls"][0]["args"]
            self.assertEqual(plain, {"plan_ref": args["plan_ref"], "task_ref": task})
            self.assertEqual(self.engine_used(self.mcp, task), 29_000)
            self.assertEqual(self.grant_state(args["plan_ref"])[0], escalation.REQUEST)
            _, page, _ = self.search(**plain)
            self.assertIsNotNone(page)

    def test_refusal_checks_epoch_of_scope_it_only_estimates(self):
        before, = self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id=%s", (self.a,))[0]

        def estimate(conn, *args):
            epoch, = conn.execute("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id=%s", (self.a,)).fetchone()
            return {"engine_ms": 90_000 + epoch - before, "internal_tokens": 37, "content_ref": 80}

        def advance():
            self.sql("UPDATE canonical.epoch SET barrier_epoch=barrier_epoch+1 WHERE scope_id=%s", (self.a,))

        point, crossing = self.crossing(AFTER_ASSEMBLY, advance)
        native = release._epochs
        masked = False

        def general_epochs(conn, tenant, scopes):
            nonlocal masked
            epochs = native(conn, tenant, scopes)
            # Isolate the search-specific release check from the earlier right check.
            if not masked and point.fired == [AFTER_ASSEMBLY]:
                epochs[self.a] = before
                masked = True
            return epochs

        with crossing, patch.object(release, "_epochs", general_epochs), patch.object(
                escalation, "estimate", side_effect=estimate):
            env, _, _ = self.answer(consequence_class="decision_basis", raw=True)
        self.assertEqual(point.fired, [AFTER_ASSEMBLY] * 2)
        self.assertEqual(env["error"]["estimate"]["engine_ms"], 90_001)
        self.assertEqual(self.released(env)[:3], ("content", [], []))

    def test_barrier_before_commit_rebuilds(self):
        self.base()
        victim = self.put_spans(self.a, 1, 0)
        peer = self.connection("cli")
        peer.owner = self.peer
        token, request = self.preview([victim], peer)[0], new_id()

        def drop():
            with patch.object(self.inst.delivery, "failpoints", delivery.Failpoints()):
                # The deletion holds at once; its answer waits for the open page (§13.2).
                self.assertEqual(self.call(peer, "delete_confirm", confirmation_token=token, request_id=request),
                                 {"id": 7, "error": "barrier_deadline_failed"})
            self.refs.pop(victim)

        point, crossing = self.crossing(AFTER_ASSEMBLY, drop)
        with crossing, patch.object(search, "_query_vector", return_value=NO_VECTOR):
            envelope, body, _ = self.answer()
        self.assertEqual(point.fired, [AFTER_ASSEMBLY] * 2)
        self.assertIsNone(envelope["error"])
        self.check_reference(body)
        self.assertIsNone(self.envelope(self.confirm(token, peer, request))["error"])

    def test_suppressing_search_right_is_fenced(self):
        _, target = self.base()
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            envelope, page, raw = self.answer(raw=True, intent="current_state")
        self.assertIn(target, page["groups"]["exact"])
        self.applied("suppress", target, conn=self.owner)
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id=%s",
                                  (raw["right_id"],)), [("fenced",)])
        self.assertEqual(self.sql("SELECT state FROM canonical.control WHERE control_kind='release_revocation'"
                                  " AND target_refs ? %s", (envelope["release_record_ref"],)), [("revoked",)])

    def test_additional_matched_spans_are_recorded(self):
        self.grant(False)
        ref = self.put_spans(self.b, 2, 20, "Cobalt fixture match. " + "garden " * 100)
        for tier in ("E1", "A"):
            self.publish(self.b, tier, [ref])
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            env, page, _ = self.answer()
        self.assertEqual(page["groups"]["exact"], [ref])
        start, end = self.sql("SELECT byte_start,byte_end FROM canonical.span WHERE revision_id=%s AND span_no=1",
                              (ref,))[0]
        self.assertIn([start, end], [item["bytes"] for item in self.released(env)[2]
                                     if item["revision_id"] == ref])

    def test_proposal_records_chunk_spans_outside_excerpt(self):
        self.grant(False)
        ref = self.put_spans(self.b, 2, 20, "Ordinary garden bread. " + "garden " * 64)
        for tier in ("E1", "A"):
            self.publish(self.b, tier, [ref])
        (locator, vector), = [(loc, vec) for loc, vec in self.rows(embedding.VERSIONS[2]) if loc.revision == ref]
        self.assertEqual([number for number, *_ in locator.spans], [0, 1])
        with patch.object(search, "_query_vector", return_value=(vector, None, 1)):
            env, page, _ = self.answer(query_text="quasar")
        self.assertTrue(page["groups"]["similarity_only"])
        self.assertIn(ref, [item["revision_id"] for item in self.released(env)[2]])
        _, start, end = locator.spans[1]
        self.assertIn([start, end], [item["bytes"] for item in self.released(env)[2]
                                     if item["revision_id"] == ref])

    def test_approval_binding_distinguishes_search_budgets(self):
        from upms import authz

        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            _, page, _ = self.answer()
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        args = {"plan_ref": page["plan_ref"]}
        task = new_id()[:12]
        first = self.four_seconds()
        second = {**first, "engine_ms": first["engine_ms"] + 1}
        refs = [escalation.offer(self.inst.delivery, caller, self.b, "search", task, budget, args)
                for budget in (first, second, first)]
        self.assertNotEqual(refs[0], refs[1])
        self.assertEqual(refs[0], refs[2])
        self.assertEqual([self.grant_state(ref)[1]["budget"] for ref in refs[:2]], [first, second])

    def test_refusal_states_the_two_scope_structure_limit(self):
        self.base()
        with patch.object(escalation, "estimate", side_effect=self.estimate):
            envelope, _, _ = self.answer(consequence_class="decision_basis")
        self.assertEqual(envelope["error"]["error"], "escalation_required")
        self.assertEqual(envelope["bounds"]["structure_limit"],
                         search.STRUCTURE_LIMITS["decision_basis"] + search.STRUCTURE_PER_SCOPE)

    def test_Q4_8d(self):
        import io
        from upms import mcp
        from .test_skeleton import FakeClient

        self.base()
        reader = self.mcp
        native = search._waiting_scope

        def unknown_a(conn, tenant, scope, *args, **kwargs):
            if scope == self.a:
                raise search.MetadataBudget()
            return native(conn, tenant, scope, *args, **kwargs)

        for mode in ("body", "recovery", "over_limits", "no_names", "estimate", "unknown"):
            with self.subTest(mode=mode):
                target = self.put_spans(self.a, 1, 0)
                earliest, = self.sql("SELECT min(commit_position) FROM canonical.span WHERE revision_id=ANY(%s)",
                                     (list(self.refs),))[0]
                for table in ("record", "span"):
                    self.sql(f"UPDATE canonical.{table} SET commit_position=%s WHERE revision_id=%s",
                             (earliest - 1, target))
                options = {}
                limits = {}
                if mode == "recovery":
                    options["consequence_class"] = "orientation"
                    limits["orientation"] = 500
                if mode == "over_limits":
                    limits = dict.fromkeys(search.CLASSES, 500)
                if mode == "no_names":
                    options["filters"] = {"time": {"from": self.now.isoformat()}}
                if mode == "estimate":
                    options["consequence_class"] = "decision_basis"
                point, pending = self.crossing(AFTER_COMMIT, lambda: None)
                with pending, patch.dict(search.STRUCTURE_LIMITS, limits), patch.object(
                        search, "_query_vector", return_value=NO_VECTOR), patch.object(
                        search, "_waiting_scope", unknown_a if mode == "unknown" else native), patch.object(
                        escalation, "estimate", side_effect=self.estimate if mode == "estimate" else None,
                        return_value=None):
                    env, result, raw = self.answer(raw=True, **options)
                self.assertEqual(point.fired, [AFTER_COMMIT])
                right = raw["right_id"]
                self.assertIsNotNone(right)
                self.assertEqual(self.sql("SELECT state,release_scope_set FROM canonical.release_right"
                                          " WHERE right_id=%s", (right,)), [("committed", sorted([self.a, self.b]))])
                self.assertNotIn(target, self.released(env)[1])
                if mode == "recovery":
                    self.assertTrue(env["next_calls"])
                elif mode == "over_limits":
                    self.assertEqual(env["recovery_unavailable"], {"reason": "page_over_limits"})
                elif mode == "estimate":
                    self.assertEqual(env["error"]["error"], "escalation_required")
                elif mode == "no_names":
                    self.check_reference_empty(result)
                else:
                    self.check_reference(result, unknown=[self.a] if mode == "unknown" else [])
                # Delete through its actual canonical barrier and verify the send owner is refused.
                with patch.object(self.inst.delivery, "failpoints", delivery.Failpoints()):
                    self.barrier_delete(target)
                self.refs.pop(target)
                self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id=%s", (right,)),
                                 [("fenced",)])
                self.assertEqual(self.sql("SELECT state FROM canonical.control WHERE control_kind='release_revocation'"
                                          " AND target_refs ? %s", (env["release_record_ref"],)), [("revoked",)])
                sink = io.BytesIO()
                client = FakeClient(self, reader)
                server = mcp.Server(client, sink, exit=self.fail_exit)
                server.session_id = reader.session_id
                call = client.call
                with patch.object(client, "call", side_effect=lambda op, **args:
                                  raw if op == "search" else call(op, **args)):
                    reply = self.rpc(server, sink, "tools/call", {"name": "upms_search", "arguments": options})
                self.assertEqual(client.calls, ["begin_send"])
                self.assertEqual([json.loads(part["text"]) for part in reply["result"]["content"]],
                                 [{"error": "release_revoked"}])

    def barrier_delete(self, target):
        peer = self.connection("cli")
        peer.owner = self.peer
        token, _, _ = self.preview([target], peer)
        result = self.envelope(self.confirm(token, peer))
        self.assertIsNone(result["error"], result)
        self.assertTrue(self.sql("SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id=%s", (target,)))

    def check_reference_empty(self, result, scopes=None):
        self.assertIsNotNone(result)
        self.assertFalse(result["items"])
        waiting = self.summary(result)
        self.assertEqual(result["effective_scope"], sorted(scopes or [self.a, self.b]))
        for kind in KINDS:
            self.assertEqual(waiting[kind], {"total": 0, "named": 0, "spans": [],
                                            "oldest_seconds": None, "status": "exact"})

    def test_Q4_8e(self):
        base, _ = self.base()
        # Fifty identical chunks of exact items fill A's unchanged top fifty.
        # Its vector is the controlled query; the catalog and scorer serve the real vectors.
        ballast = [self.put_spans(self.b, n, 2_000, "# Cobalt fixture match.\n") for n in [8, 7, 7, 7, 7, 7, 7]]
        self.publish(self.b, "A", ballast)
        vectors = [vec for loc, vec in self.rows(embedding.VERSIONS[2]) if loc.revision in ballast]
        self.assertEqual(len(vectors), 50)
        index_wait, embed_wait, rendered = base[self.a]
        for kind, tier, revision in [("indexing", "E1", index_wait), ("embedding", "A", rendered)]:
            with self.subTest(tier=tier), patch.object(search, "CANDIDATE_CAP", 3), patch.object(
                    search, "_query_vector", return_value=(vectors[0], None, 1)):
                _, first, _ = self.answer()
                self.assertIn("candidate_cap", first["coverage"]["execution"]["events"])
                self.assertEqual(first["coverage"]["execution"]["similarity"]["status"], "evaluated")
                self.check_reference(first)
                before = self.summary(first)[kind]["total"]
                self.assertNotIn(revision, self.published(self.a, tier))
                self.publish(self.a, tier, [revision])
                _, second, _ = self.answer(continuation_token=first["continuation_token"])
                self.assertEqual(second["plan_ref"], first["plan_ref"])
                self.assertEqual(second["plan"]["answered_before"], 0)
                self.check_reference(second)
                self.assertLess(self.summary(second)[kind]["total"], before)
                page = second
                for _ in range(4):
                    if page["plan"]["answered_before"]:
                        break
                    envelope, page, _ = self.answer(continuation_token=page["continuation_token"])
                    self.assertIsNotNone(page, envelope)
                self.assertGreater(page["plan"]["answered_before"], 0)
                self.assertIn(embed_wait, {ref for _, ref, _, _ in self.reference(self.a, "A")})
                self.check_reference(page)
        for _ in range(7):
            self.put_spans(self.b, 1, 250, "Cobalt fixture match.")
        without_ballast = {"time": {**self.window["time"], "to": (self.start + timedelta(seconds=1000)).isoformat()}}
        with patch.object(search, "CANDIDATE_CAP", 3):
            _, pending, _ = self.answer(filters=without_ballast)
            self.assertEqual(pending["coverage"]["execution"]["similarity"]["status"], "partial")
            self.assertIn("exact_status_unknown", {part["reason"] for part in pending["coverage"]["execution"]["skipped"]})
            self.assertIn("border_note", pending["coverage"]["processing"])
            self.publish(self.b, "E1", [base[self.b][0]])
            _, first, _ = self.answer(filters=without_ballast)
            self.assertEqual(first["coverage"]["execution"]["similarity"]["status"], "evaluated")
            self.assertIsNotNone(first["continuation_token"])
            _, control, _ = self.answer(continuation_token=first["continuation_token"])
            self.assertIsNotNone(control)
            self.assertNotIn(embed_wait, self.published(self.a, "A"))
            self.publish(self.a, "A", [embed_wait])
            env, content, _ = self.answer(continuation_token=first["continuation_token"])
            self.assertIsNone(content)
            self.assertEqual(env["error"], {"error": "position_unsatisfied", "reason": "search_projection_changed"})
            self.assertEqual(self.released(env)[:3], ("content", [], []))

    def test_Q4_8f(self):
        self.base()
        import re

        def fixed_tokens(*args, **kwargs):
            return "fixed-token"

        native_count = self.sizer.count

        def fixed_id_sizes(text):
            # Freeze the in-body plan and release identities alongside the opaque tokens.
            text = re.sub(r'("(?:plan_ref|query_id|release_record_ref)"):"[a-z2-7]{26}"',
                          r'\1:"fixed-token"', text)
            text = re.sub(r"\[search plan [a-z2-7]{26};", "[search plan fixed-token;", text)
            return native_count(text)

        with patch.object(search.tokens, "issue", fixed_tokens), patch.object(
                search, "_query_vector", return_value=NO_VECTOR), patch.object(
                self.sizer, "count", side_effect=fixed_id_sizes):
            env, body, out = self.answer()
            self.assertEqual(len(body["items"]), 1)
            self.check_reference(body)
            self.assertEqual([self.summary(body)[kind]["named"] for kind in KINDS], [10, 10])
            size = env["sizes"]["structure_ref"]
            summary = self.summary(body)["indexing"]
            summary["spans"].pop()
            summary["named"] -= 1
            shorter = self.sizer.count(delivery.render(body)) + self.sizer.count(out["content"])
            self.assertLessEqual(shorter - env["sizes"]["content_ref"], size - 1)
            with patch.dict(search.STRUCTURE_LIMITS, dict.fromkeys(search.CLASSES, size - 601)):
                envelope, result, _ = self.answer()
        self.assertIsNone(result)
        self.assertEqual(envelope["bounds"]["structure_limit"], size - 1)
        self.assertEqual(envelope["recovery_unavailable"], {"reason": "page_over_limits"})

    def test_Q4_8g(self):
        self.base()
        options = {"filters": {"time": {"from": self.now.isoformat()}}}
        point, context = self.crossing(AFTER_ASSEMBLY, lambda: self.grant(False))
        with context:
            env, body, out = self.answer(**options)
        self.assertEqual(point.fired, [AFTER_ASSEMBLY] * 2)
        self.check_reference_empty(body, scopes=[self.b])
        self.assertEqual(self.released(env), ("content", [], [], 0,
                         self.sizer.count(out["result"]) + self.sizer.count(out["content"]),
                         self.sizer.count(out["envelope"])))
        self.grant(True)
        other = self.session()
        self.grant(True, other)
        # Use two connection owners with the same session and durable task allowance.
        other.session_id = self.mcp.session_id
        probe, result, _ = self.answer(**options)
        self.check_reference_empty(result)
        required = probe["sizes"]["structure_ref"]
        task = new_id()[:12]
        from upms import authz
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        allowance = self.inst.delivery.allowance(caller, task)
        with patch.object(self.inst.delivery, "initial_allowance", required + 128), ThreadPoolExecutor(2) as pool:
            answers = [pool.submit(self.answer, conn=conn, task_ref=task, **options) for conn in [self.mcp, other]]
            measured = [answer.result(30) for answer in answers]
            debits = [env["sizes"]["structure_ref"] for env, body, _ in measured if body is not None]
            self.assertEqual(len(debits), 1, measured)
            self.assertEqual(self.inst.delivery.remaining(caller, allowance), required + 128 - debits[0])

    def test_Q4_8g_crash_after_every_search_commit(self):
        import multiprocessing
        import os
        import signal
        from upms import authz

        options = {"filters": {"time": {"from": self.now.isoformat()}}}
        with patch.object(search, "_query_vector", return_value=NO_VECTOR):
            _, probe, _ = self.answer(**options)
        self.check_reference_empty(probe)
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        committer = self.inst.committer

        def daemon_call(task, cut):
            inherited_connection, committer._conn = committer._conn, None
            native = committer.internal
            commits = 0

            def cut_after_commit(work, **options):
                nonlocal commits
                result = native(work, **options)
                commits += 1
                if commits == cut:
                    os.kill(os.getpid(), signal.SIGKILL)
                return result

            with patch.object(committer, "internal", cut_after_commit), patch.object(
                    search, "_query_vector", return_value=NO_VECTOR):
                self.answer(task_ref=task, **options)
            self.assertIsNotNone(inherited_connection)
            os._exit(commits)

        # The three search commits are plan, held right, release. The send owner then
        # commits begin_send and end_send. A call surviving the sixth cut confirms the census.
        for cut in range(1, 7):
            with self.subTest(cut=cut):
                task = new_id()[:12]
                allowance = self.inst.delivery.allowance(caller, task)
                child = multiprocessing.get_context("fork").Process(target=daemon_call, args=(task, cut))
                child.start()
                try:
                    child.join(20)
                    self.assertEqual(child.exitcode, -signal.SIGKILL if cut <= 5 else 5)
                finally:
                    if child.is_alive():
                        child.kill()
                        child.join()
                debits = self.sql("SELECT g_ref, released_spans FROM canonical.release"
                                  " WHERE tenant_id=%s AND session_id=%s AND task_key=%s",
                                  (self.tenant, caller.session_id, allowance.task_key))
                self.assertEqual(len(debits), int(cut >= 3))
                debit = 0
                if debits:
                    debit, spans = debits[0]
                    self.assertGreater(debit, 0)
                    self.assertFalse(spans)
                self.assertEqual(self.inst.delivery.remaining(caller, allowance),
                                 self.inst.delivery.initial_allowance - debit)
                if cut == 4:
                    right, = self.sql("SELECT right_id FROM canonical.release_right"
                                      " WHERE send_owner_connection=%s AND state='sending'",
                                      (self.mcp.connection_id,))[0]
                    release.process_exited(committer, right)

    def test_F085_05_partial_estimate_is_recorded_as_exposure(self):
        import os
        import subprocess
        import sys
        import threading
        import time
        from . import test_lifecycle

        if not test_lifecycle._bound_peer_handle():
            self.skipTest("requires Unix sockets and a kernel-bound peer process handle")
        self.d.bind()
        server = threading.Thread(target=self.d.serve_forever, daemon=True)
        server.start()
        self.addCleanup(test_lifecycle.SocketBarrier.stop_daemon, self, server)
        program = """
import json, sys
from upms import delivery, mcp
from upms.client import Client
path, owner, service, arguments = json.loads(sys.stdin.buffer.readline())
def parked(name):
    print(name, file=sys.stderr, flush=True)
points = delivery.Failpoints({"release.mid_send": "hold"}, log=parked)
with Client(path, bytes.fromhex(owner), bytes.fromhex(service)) as client:
    server = mcp.Server(client, sys.stdout.buffer, failpoints=points)
    server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                   "params": {"name": "upms_search", "arguments": arguments}})
"""
        arguments = dict(query_text="cobalt", consequence_class="decision_basis",
                         task_ref=new_id()[:12], filters=self.window)
        with patch.object(escalation, "estimate", side_effect=self.estimate):
            child = subprocess.Popen([sys.executable, "-B", "-c", program],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.addCleanup(test_lifecycle.SocketBarrier.finish_child, child)
            self.addCleanup(child.stderr.close)
            child.stdin.write((json.dumps([self.cfg.socket, self.secret["owner"].hex(),
                                           self.secret["mcp"].hex(), arguments]) + "\n").encode())
            child.stdin.flush()
            import select
            readable, _, _ = select.select([child.stderr], [], [], 10)
            self.assertTrue(readable)
            self.assertEqual(child.stderr.readline(), b"release.mid_send\n")
            prefix = os.read(child.stdout.fileno(), 65536)
            self.assertIn(b'"id":2', prefix)
            self.assertFalse(prefix.endswith(b"\n"))
            rows = self.sql("SELECT rr.right_id, rr.state, r.release_id, r.released_spans, r.released_revisions,"
                            " r.session_id, r.commit_position FROM canonical.release_right rr"
                            " JOIN canonical.release r USING (tenant_id,release_id)"
                            " WHERE r.tenant_id=%s AND r.operation='search' AND rr.state='sending'", (self.tenant,))
            self.assertEqual(len(rows), 1)
            right, _, exposure, spans, revisions, session, position = rows[0]
            self.assertFalse(spans or revisions)
            child.kill()
            child.wait(5)
        for _ in range(100):
            state = self.sql("SELECT state FROM canonical.release_right WHERE right_id=%s", (right,))[0][0]
            if state == "aborted":
                break
            time.sleep(.02)
        self.assertEqual(state, "aborted")
        from upms import reads
        with reads.read_snapshot(self.core_dsn) as conn:
            group = sessions.group_of(conn, session, position, self.tenant)
            self.assertIn(exposure, release.releases_covered(conn, group, position, self.tenant))


class WaitingToOpen(WaitingFixture):
    def test_p68r_the_text_names_records_that_wait_to_open(self):
        """Amendment 18, 12.5: a reader sees "saved, waiting to open" with the age and the reason, beside the text of
        what was found. A scope that was not looked through to its end makes the number a lower bound (10.5)."""
        found = self.put_spans(self.b, 1, 10, "Cobalt fixture match. ")
        native = search.opening_population

        def one_scope(conn, tenant, caller, scope, *rest):
            return ([], False) if scope == self.a else native(conn, tenant, caller, scope, *rest)

        def no_scope(*args):
            return [], False

        def lines(population, total, status, records, reasons):
            with patch.object(search, "opening_population", population):
                envelope, result, out = self.answer(filters={})
            self.assertIsNone(envelope["error"])
            self.assertEqual(result["groups"]["exact"], [found])
            census = result["coverage"]["processing"]["unprocessed"]["opening"]
            self.assertEqual([census[name] for name in ("total", "status", "records", "reasons")],
                             [total, status, records, reasons])
            return [line for line in out["content"].splitlines() if "waiting to open" in line]

        self.assertEqual(lines(native, 0, "exact", [], {}), [])
        waiting = []
        for reason in ("queued", "kms"):
            with patch.object(opening, "LIMIT", 3):
                original = self.put_spans(self.b, 4, 20)
                answer = self.envelope(self.send(self.connection("cli"), "redact", event_revision=original,
                                                 request_id=new_id(), remove_spans=[{"byte_start": 0, "byte_end": 8}]))
                self.assertIsNone(answer["error"], answer)
            waiting.insert(0, answer["result"]["revision_id"])
            self.sql("UPDATE canonical.opening SET reason = %s WHERE revision_id = %s", (reason, waiting[0]))
        for population, status, amount in ((native, "exact", ""), (one_scope, "lower_bound", "at least ")):
            with self.subTest(status=status):
                line, = lines(population, 2, status, waiting, {"kms": 1, "queued": 1})
                self.assertRegex(line, rf"^Saved, waiting to open: {amount}2 records \(oldest \d+ s; reason: kms 1, queued 1\)\."
                                       rf" Named records: {', '.join(waiting)}\.$")
        with self.subTest("unknown reason"):
            self.sql("UPDATE canonical.opening SET reason = 'unknown' WHERE revision_id = ANY(%s)", (waiting,))
            line, = lines(native, 2, "exact", waiting, {"unknown": 2})
            self.assertIn("; reason: unknown 2).", line)
        with self.subTest("unknown number"):
            self.assertEqual(lines(no_scope, None, "unknown", [], None),
                             ["Saved, waiting to open: an unknown number of records (reason: unknown)."])
