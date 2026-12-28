"""D4 0.86 §§9.3, 10.1–10.5 and annex R3–R6: resolution, coverage and count status."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import replace
from datetime import timedelta
import json
from pathlib import Path
from threading import Event
from unittest.mock import patch

from upms import analyzer, bootstrap, capture, coordination, discover, e2, embedding, eq, index, index_jobs, lexical, resources, search, similarity, tokens
from upms.errors import UpmsError
from upms.ids import new_id
from upms.reads import read_snapshot

from . import test_increment11a_db
from .dbclock import InjectedClock
from .test_increment10b_db import ChunkAmendment
from .test_increment11a_db import SearchCase, word
from .test_index import LocalIndexer
from .test_search_waiting_db import WaitingFixture


class Identifiers(SearchCase):
    def answer(self, **args):
        envelope, result, _ = self.search(**args)
        self.assertIsNone(envelope["error"], envelope)
        self.assertIsNotNone(result, envelope)
        return result

    def assert_lexical(self, result, query, exact):
        self.assertEqual(set(result["groups"]["exact"]), set(exact))
        self.assertEqual(result["coverage"]["execution"]["total"]["value"], len(exact))
        self.assertEqual(result["plan"]["unresolved"], [query])
        self.assertFalse(result["plan"]["resolved"])

    def put_at(self, revision):
        ids = iter((revision,))
        with patch.object(capture, "new_id", side_effect=lambda: next(ids, None) or new_id()):
            self.assertEqual(self.put("An unrelated readable target"), revision)

    def test_p86_unresolved_identifiers_are_lexical(self):
        ref, term = new_id(), word()
        cited = self.put(f"{term} {ref} mention")
        self.put(f"{term} decoy")
        self.build()
        for query in (ref, f"{term} {ref}"):
            with self.subTest(query=query):
                self.assert_lexical(self.answer(query_text=query), query, [cited])

    def test_p86_unreadable_target_matches_absent_projection(self):
        ref = new_id()
        cited = self.put(f"Notes refer to {ref} for the repair")
        self.build()
        absent = self.answer(query_text=ref)
        self.put_at(ref)
        self.embargo(ref)
        hidden = self.answer(query_text=ref)
        for answer in (hidden, absent):
            self.assert_lexical(answer, ref, [cited])
            answer["plan"].get("timing", {}).pop("segment_decryption_ms", None)
        for field in ("plan", "groups", "budget"):
            self.assertEqual(absent[field], hidden[field], field)
        for field in ("execution", "availability", "interpretation"):
            self.assertEqual(absent["coverage"][field], hidden["coverage"][field], field)

        with read_snapshot(self.core_dsn) as conn:
            for answer in (absent, hidden):
                fields, sealed = conn.execute(
                    "SELECT fields, sealed FROM canonical.plan WHERE tenant_id = %s AND plan_id = %s",
                    (self.tenant, answer["plan_ref"])).fetchone()
                self.assertEqual(fields["identifiers"], [])
                self.assertEqual(fields["resolved"], [])
                self.assertEqual(fields["members"], [{"name": "query_text", "group": "lexical"}])
                with self.inst.committer.reading():
                    stored = coordination._open(conn, self.inst.committer, answer["plan_ref"], "plan", sealed)
                self.assertEqual(stored["unresolved"], [ref])
                self.assertEqual(stored["resolved"], [])

    def test_p86_reissue_keeps_the_recorded_resolution(self):
        ref = new_id()
        cited = {self.put(f"{ref} alpha"), self.put(f"{ref} beta")}
        self.build()
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            first = self.answer(query_text=ref, page_size=1)
            self.assertEqual(first["plan"]["unresolved"], [ref])
            self.put_at(ref)
            repeated = self.answer(query_text=ref)
            self.assertEqual(repeated["groups"]["exact"], [ref])
            self.assertEqual(repeated["plan"]["resolved"][0]["basis"], "exact identifier")
            page = self.answer(continuation_token=first["continuation_token"])
            reissued = self.answer(plan_ref=first["plan_ref"], page_size=10)
        self.assertEqual(page["plan"]["unresolved"], [ref])
        self.assertEqual(set(first["groups"]["exact"] + page["groups"]["exact"]), cited)
        self.assert_lexical(reissued, ref, cited)

    def test_p86_formulas_phrases_alternatives_and_semantic_text(self):
        ref = self.put("Readable target words")
        term = word()
        quoted = self.put(f"{term} {ref} note")
        separated = self.put(f"{ref} something {term}")
        other = self.put(f"{term} decoy")
        self.build()
        for formula, expected in (
            (f'"{term} {ref}"', {quoted}),
            (f"{term} AND NOT {ref}", {other}),
            (f'"{term} {ref}" OR ({term} AND NOT {ref})', {quoted, other}),
            (ref, {quoted, separated}),
        ):
            with self.subTest(formula=formula):
                result = self.answer(query_text=ref, routes={"lexical": formula})
                self.assertEqual(set(result["groups"]["exact"]), expected)
                self.assertEqual(result["plan"]["resolved"], [])
        absent = new_id()
        alternative = self.put(f"{term} {absent} note")
        self.build()
        result = self.answer(query_text=word(), alternatives=[f"{term} {absent}"])
        self.assertEqual(result["groups"]["exact"], [alternative])
        self.assertIn(f"{term} {absent}", result["plan"]["unresolved"])
        self.build(tier="A")
        with patch.object(search, "_query_vector", wraps=search._query_vector) as embed:
            result = self.answer(query_text=word(), semantic_text=ref)
        self.assertEqual(embed.call_args.args[2], ref)
        self.assertEqual(result["plan"]["semantic_text"], ref)
        self.assertEqual(result["groups"]["exact"], [])

    def test_p86_continuation_after_identifier_becomes_unreadable(self):
        term = word()
        self.put(f"{term} notes")
        self.put(f"{term} minutes")
        target = self.put("A separately named target")
        self.build()
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)), \
                patch.object(search, "CANDIDATE_CAP", 1):
            first = self.answer(query_text=f"{term} {target}")
            self.assertTrue(first["continuation_token"])
            self.embargo(target)
            envelope, _, _ = self.search(continuation_token=first["continuation_token"])
        self.assertEqual(envelope["error"], {"error": "position_unsatisfied", "reason": "search_projection_changed"})

    def test_p86_resolution_cut_does_not_release_a_guessed_exact_item(self):
        ref = new_id()
        self.put(f"The repair cites {ref}")
        self.build()
        with patch.object(search, "_resolved_identifiers", side_effect=search.MetadataBudget):
            result = self.answer(query_text=ref)
        self.assertEqual(result["groups"]["exact"], [])
        self.assertIsNone(result["absence"])
        self.assertIn("identifier_resolution", [p["route"] for p in result["coverage"]["execution"]["skipped"]])

    def test_p86_offered_reissue_finishes_identifier_resolution(self):
        cited = self.put("Readable target with a citation")
        uncited = self.put("Readable target without a citation")
        self.put(f"Notes refer to {cited}")
        self.build()
        self.build(tier="A")
        load_plan = search.load_plan
        with patch.dict(search.CLASS_CAPS, orientation=(1.0, *search.CLASS_CAPS["orientation"][1:])):
            for target, legacy in ((uncited, False), (cited, True)):
                with self.subTest(legacy=legacy):
                    with patch.object(search, "_resolved_identifiers", side_effect=search.MetadataBudget):
                        envelope, cut, _ = self.search(query_text=target, consequence_class="orientation")
                    self.assertIsNone(cut["absence"])
                    self.assertEqual(cut["coverage"]["execution"]["total"]["status"], "lower_bound")
                    [offer] = envelope["next_calls"]
                    self.assertEqual(offer["args"]["plan_ref"], cut["plan_ref"])
                    # Old sealed plans did not record whether this resolution ran to completion.
                    with patch.object(search, "load_plan", side_effect=lambda *args: replace(
                            load_plan(*args), pending_identifiers=None) if legacy else load_plan(*args)):
                        retried = self.answer(**offer["args"])
                    self.assertIsNone(retried["absence"])
                    self.assertEqual(retried["groups"]["exact"], [target])
                    self.assertEqual(retried["coverage"]["execution"]["total"],
                                     {"value": 1, "unit": "item", "status": "exact"})

    def test_p86_retry_preserves_prior_lexical_resolution(self):
        exact = self.put("Readable exact target")
        late = new_id()
        citing = self.put(f"Notes refer to {late}")
        self.build()
        with patch.dict(search.CLASS_CAPS, orientation=(1.0, *search.CLASS_CAPS["orientation"][1:])):
            first = self.answer(query_text=f"{exact} {late}")
            self.assertEqual(set(first["groups"]["exact"]), {exact, citing})
            self.put_at(late)
            with patch.object(search, "_resolved_identifiers", side_effect=search.MetadataBudget):
                envelope, cut, _ = self.search(plan_ref=first["plan_ref"], consequence_class="orientation")
            self.assertIsNone(cut["absence"])
            [offer] = envelope["next_calls"]
            retried = self.answer(**offer["args"])
            self.assertEqual(set(retried["groups"]["exact"]), {exact, citing})
            self.assertEqual(retried["plan"]["unresolved"], [late])

    def test_p86_cites_records_without_searchable_text(self):
        source = self.put("Source text")
        self.applied("suppress", source, conn=self.owner)
        envelope, _, _ = self.search(query_text=word())
        refs = {"release": envelope["release_record_ref"]}
        refs.update(self.sql("SELECT DISTINCT ON (kind) kind, revision_id FROM canonical.record"
                             " WHERE tenant_id = %s AND kind IN ('processing', 'control')"
                             " ORDER BY kind, commit_position DESC", (self.tenant,)))
        self.assertEqual(set(refs), {"release", "processing", "control"})
        citations = {kind: self.put(f"Notes cite {ref} in the report") for kind, ref in refs.items()}
        self.build()
        for kind, ref in refs.items():
            with self.subTest(kind=kind):
                self.assert_lexical(self.answer(query_text=ref), ref, [citations[kind]])

    def test_p86_continuation_reports_identifier_budget_cut(self):
        term = word()
        target = self.put(f"{term} separately named")
        self.put(f"{term} notes")
        self.build()
        first = self.answer(query_text=f"{term} {target}", page_size=1)
        self.assertTrue(first["continuation_token"])
        with patch.object(search, "_resolved_identifiers", side_effect=search.MetadataBudget):
            envelope, page, _ = self.search(continuation_token=first["continuation_token"])
        self.assertIsNone(page)
        self.assertEqual(envelope["error"], {"error": "position_unsatisfied", "reason": "work_budget"})

    def test_p86_compiler_change_refuses_continuation_and_reissues(self):
        term = word()
        self.put(f"{term} notes")
        self.put(f"{term} minutes")
        self.build()
        first = self.answer(query_text=term, page_size=1)
        self.assertTrue(first["continuation_token"])
        next_version = str(int(search.COMPILER_VERSION) + 1)
        with patch.object(search, "COMPILER_VERSION", next_version):
            self.assertEqual(self.refusal(continuation_token=first["continuation_token"]),
                             {"error": "position_unsatisfied", "reason": "compiler_changed"})
            page = self.answer(plan_ref=first["plan_ref"])
        self.assertEqual(page["projection_versions"]["compiler"], next_version)
        self.assertEqual(page["coverage"]["execution"]["total"], first["coverage"]["execution"]["total"])

    def test_p86_reads_round_one_fingerprints(self):
        term = word()
        target = self.put(f"{term} separately named")
        self.put(f"{term} notes")
        self.build()
        render = search.render
        load_plan = search.load_plan

        def round_one_render(value):
            if isinstance(value, dict) and {"cursor", "exact", "matches"} <= value.keys():
                value = {**value, "identifiers": [target]}
            return render(value)

        with patch.object(search, "render", side_effect=round_one_render):
            first = self.answer(query_text=f"{term} {target}", page_size=1)
        self.assertTrue(first["continuation_token"])
        with patch.object(search, "load_plan", side_effect=lambda *args: replace(
                load_plan(*args), pending_identifiers=None)):
            page = self.answer(continuation_token=first["continuation_token"])
        self.assertEqual(page["coverage"]["execution"]["total"], first["coverage"]["execution"]["total"])

    def test_p86_withheld_revisions_remain_lexical(self):
        for operation in ("redact", "delete"):
            with self.subTest(operation=operation):
                target = self.put(f"unrelated {word()} target")
                cited = self.put(f"notes refer to {target}")
                self.assertEqual(self.answer(query_text=target)["groups"]["exact"], [target])
                if operation == "redact":
                    self.applied("redact", target, conn=self.owner, remove_spans=[{"byte_start": 0, "byte_end": 10}])
                else:
                    token, _, _ = self.preview([target])
                    self.assertIsNone(self.envelope(self.confirm(token))["error"])
                self.assert_lexical(self.answer(query_text=target), target, [cited])


class Counts(SearchCase):
    def test_p86_population_and_language_counts_at_eligibility_cut(self):
        term = word()
        self.put(term, tags=((term, "und", "Latn"),))
        self.put(term, tags=((term, "ko", "Kore"),))
        _, full, _ = self.search(query_text=term)
        with patch.object(search, "WORK_BUDGET", 0):
            _, limited, _ = self.search(query_text=term)
        full, limited = full["coverage"], limited["coverage"]
        self.assertEqual(full["execution"]["population"]["status"], "exact")
        self.assertEqual(limited["execution"]["population"], {"value": 0, "unit": "span", "status": "lower_bound"})
        self.assertEqual(full["processing"]["unprocessed"]["n_gram_only_count_status"], "exact")
        self.assertEqual(limited["processing"]["unprocessed"]["n_gram_only_count_status"], "lower_bound")
        self.assertEqual(limited["processing"]["unprocessed"]["n_gram_only_unit"], "span")
        for field in ("und_share", "confidence_range"):
            with self.subTest(field=field):
                self.assertIsNotNone(full["processing"][field])
                self.assertEqual(full["processing"][field + "_status"], "exact")
                self.assertIsNone(limited["processing"][field])
                self.assertEqual(limited["processing"][field + "_status"], "unknown")

    def test_p86_unavailable_coordination_count_at_its_own_cut(self):
        term = word()
        self.put(f"{term} a note")
        self.create(key=f"obligation {term}", value=f"{term} due next week")
        _, full, _ = self.search(query_text=term)
        with patch.object(coordination, "pages", side_effect=search.MetadataBudget):
            _, limited, _ = self.search(query_text=term)
        full, limited = full["coverage"], limited["coverage"]
        self.assertEqual(limited["execution"]["population"]["status"], "exact")
        self.assertEqual(full["availability"]["unavailable_coordination_records"]["status"], "exact")
        self.assertEqual(limited["availability"]["unavailable_coordination_records"],
                         {"value": 0, "unit": "record", "status": "lower_bound"})

    def test_p86_interpretation_count_at_candidate_cap(self):
        term = word()
        for i in range(3):
            source = self.put(f"He fixed it yesterday {i}.")
            rendering = self.envelope(self.ok(
                self.mcp, "add_rendering", request_id=new_id(), of_revision=source, of_span=0,
                declarations=[{"kind": "none"}],
                edits=[{"insert_at": 2, "text": f" [{term}]", "link_ref": source, "basis": "Author"}]))
            self.assertIsNone(rendering["error"], rendering)
        self.build()
        _, full, _ = self.search(query_text=term, page_size=1)
        with patch.object(search, "CANDIDATE_CAP", 2):
            _, limited, _ = self.search(query_text=term)
        full, limited = full["coverage"], limited["coverage"]
        self.assertEqual(full["interpretation"]["interpretation_only_matches"],
                         {"value": 3, "unit": "item", "status": "exact"})
        self.assertEqual(limited["interpretation"]["interpretation_only_matches"],
                         {"value": 2, "unit": "item", "status": "lower_bound"})
        self.assertEqual(limited["execution"]["population"]["status"], "exact")

    def test_p86_coordination_population_includes_unavailable_values(self):
        term = word()
        record = self.create(key=f"action {term}", value=f"finish {term}")
        _, before, _ = self.search(query_text=term)
        native = coordination._open

        def open_value(conn, committer, ref, kind, sealed):
            if ref == record["revision_id"] and kind == "coordination":
                raise UpmsError("payload_unavailable")
            return native(conn, committer, ref, kind, sealed)

        with patch.object(coordination, "_open", side_effect=open_value):
            _, after, _ = self.search(query_text=term)
        self.assertEqual(after["coverage"]["execution"]["coordination_records"],
                         before["coverage"]["execution"]["coordination_records"])
        self.assertEqual(after["coverage"]["availability"]["unavailable_coordination_records"],
                         {"value": 1, "unit": "record", "status": "exact"})

    def test_p86_envelope_only_search_has_the_total_status(self):
        term = word()
        self.put(f"{term} first note")
        self.put(f"{term} second note")
        self.build()
        with patch.dict(search.STRUCTURE_LIMITS, {"orientation": 1000}), patch.object(search, "CANDIDATE_CAP", 1):
            envelope, result, _ = self.search(query_text=term, consequence_class="orientation")
        self.assertIsNone(result)
        self.assertEqual(envelope["counts"], {"returned": 0, "total": 1, "total_status": "lower_bound"})

    def test_p86_discover_cell_total_at_its_own_cut(self):
        rows = [{"scope": "visible", "month": "2026-12", "kind": "event",
                 "count": {"value": 1, "unit": "record", "status": "lower_bound"}}]
        unknown = {"value": 0, "unit": "span", "status": "lower_bound"}
        for skipped, status in (([], "exact"), ([{"part": "scope", "reason": "work_budget"}], "lower_bound")):
            with self.subTest(status=status):
                result, text = discover._page(rows, 0, 1, unknown, {}, "plan", "release", "snapshot",
                                              skipped, ["visible"], None, {})
                result = json.loads(result)
                self.assertEqual(result["total"], {"value": 1, "unit": "cell", "status": status})
                self.assertEqual(result["returned"], {"value": 1, "unit": "cell", "status": "exact"})
                self.assertEqual("of at least 1" in text, bool(skipped))

    def test_p86_expand_does_not_count_unexamined_evidence(self):
        revision = self.put("The selected text is available")
        out = self.send(self.mcp, "expand", revision=revision)
        self.assertIsNone(self.envelope(out)["error"])
        coverage = json.loads(out["result"])["coverage"]
        not_evaluated = {"value": None, "unit": None, "status": "not_evaluated"}
        self.assertEqual(coverage["availability"]["private_source_endpoints"], not_evaluated)
        self.assertEqual(coverage["interpretation"]["ambiguous_sources"], not_evaluated)
        self.assertEqual(coverage["availability"]["unavailable_bytes"], {"value": 0, "unit": "byte", "status": "exact"})


class Versions(ChunkAmendment):
    def test_p86_other_versions_only_report_gaps_in_the_served_version(self):
        shared = self.put("The harbor crane rollback is planned.")
        self.build()
        self.build(tier="A", embedding_version=1)
        self.build(tier="A", embedding_version=2)
        query = word()
        for configuration in (1, 2):
            with self.subTest(configuration=configuration), patch.object(
                    self.inst, "cfg", replace(self.inst.cfg, retrieval_configuration=configuration)):
                error, full = self.answer(query_text=query)
                self.assertIsNone(error)
                self.assertEqual(full["coverage"]["execution"]["similarity"]["status"], "evaluated")
                self.assertEqual(full["absence"], search.ABSENCE)
        self.put("Fresh material embedded only under configuration two")
        self.build()
        self.build(tier="A", embedding_version=2)
        with patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_configuration=1)):
            error, incomplete = self.answer(query_text=query)
        self.assertIsNone(error)
        execution = incomplete["coverage"]["execution"]
        self.assertEqual(execution["similarity"]["status"], "partial")
        self.assertEqual([p["parts"] for p in execution["skipped"] if p["reason"] == "version"], [1])
        self.assertIsNone(incomplete["absence"])
        mark = tokens.verify(self.inst.server_key, incomplete["index_watermarks"][self.scope]["A"],
                             kind="watermark", tenant=self.tenant, principal=self.ids["owner"])
        [(position,)] = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id = %s", (shared,))
        self.assertEqual(mark.position, position)


class ProcessingFixture(InjectedClock, SearchCase):
    frozen = test_increment11a_db.RepairsFive.frozen

    def search_checked(self, **args):
        envelope, answer, text = self.search(task_ref=new_id(), **args)
        self.assertIsNone(envelope["error"], envelope)
        self.assertIsNotNone(answer, envelope)
        return envelope, answer, text


class DailyProcessing(ProcessingFixture):
    def test_W103_one_principal_gets_150_local_query_vectors_beside_indexing(self):
        term = "Cobalt dispatch arrived at the harbor."
        target = self.put(term)
        self.build()
        self.build(tier="A")
        plans, tasks = set(), set()
        day, = self.sql("SELECT statement_timestamp()::date")[0]

        def run_query():
            task = new_id()
            envelope, answer, text = self.search(query_text=term, task_ref=task, consequence_class="recall")
            self.assertIsNone(envelope["error"], envelope)
            self.assertIsNotNone(answer, envelope)
            self.assertIn(answer["coverage"]["execution"]["similarity"]["status"], ("evaluated", "partial"))
            self.assertGreater(answer["budget"]["internal_tokens"]["value"], 0)
            item, = [item for item in answer["items"] if item["revision_ref"] == target]
            self.assertIn("similarity", [match["route"] for match in item["exact_facts"]["route_matches"]])
            self.assertNotRegex((text + json.dumps(answer) + json.dumps(envelope)).lower(), r"daily.limit|daily.quota")
            plans.add(answer["plan_ref"])
            tasks.add(task)

        for n in range(150):
            with self.subTest(query=n + 1):
                if n not in (0, 50, 100):
                    run_query()
                    continue
                # Put only exact work in flight. The query and its vector complete before publication.
                self.put(f"An unrelated sweep input number {n}")
                staged, publish = Event(), Event()

                def hold(_):
                    staged.set()
                    self.assertTrue(publish.wait(12), "the search did not release the index worker")

                with ThreadPoolExecutor(max_workers=1) as workers:
                    job = workers.submit(self.build, "append", before_publish=hold, tier="E2")
                    try:
                        self.assertTrue(staged.wait(10), "the worker never staged a part")
                        run_query()
                    finally:
                        publish.set()
                    self.assertIsNotNone(job.result(12))
                    self.build(tier="A", mode="append")
        self.assertEqual((len(tasks), len(plans)), (150, 150))
        days, = self.sql("SELECT array_agg(DISTINCT committed_at::date)"
                         " FROM canonical.plan WHERE plan_id = ANY(%s)", (list(plans),))[0]
        self.assertEqual(days, [day])
        self.assertEqual(self.sql("SELECT count(DISTINCT task_key), array_agg(DISTINCT principal)"
                                  " FROM canonical.release WHERE operation = 'search' AND plan_ref = ANY(%s)",
                                  (list(plans),)), [(150, [self.ids["owner"]])])
        processors, = self.sql(
            "SELECT eligible_processors FROM canonical.scope_config WHERE scope_id = %s"
            " ORDER BY revision_no DESC LIMIT 1", (self.scope,))[0]
        self.assertEqual(set(processors), {"upms.lang", embedding.PROCESSOR})

    def test_W103_query_tokens_and_second_build_respect_their_caps(self):
        self.put("Cobalt dispatch arrived at the harbor.")
        self.build()
        self.build(tier="A")
        term = "cobalt dispatch arrived at the harbor"
        _, first, _ = self.search_checked(query_text=term, consequence_class="recall")
        self.assertEqual(first["coverage"]["execution"]["similarity"]["status"], "evaluated")
        count = self.model_binding.get().count(term)
        self.assertEqual(first["budget"]["internal_tokens"]["value"], count)
        with patch.dict(search.CLASS_CAPS, recall=(2.0, count - 1, 4000)), \
                patch.object(embedding, "request_vector", wraps=embedding.request_vector) as inference:
            _, clipped, _ = self.search_checked(query_text=term, consequence_class="recall")
            inference.assert_not_called()
        self.assertEqual(clipped["coverage"]["execution"]["similarity"]["reason"], "internal_tokens")
        self.assertEqual(clipped["budget"]["internal_tokens"]["value"], 0)

        now, clock = self.frozen()
        received = []

        def slow(binding, processing, text, version=None, remaining=None):
            received.append(remaining)
            now[0] += remaining if remaining is not None else 1.0
            raise UpmsError("processing_deferred", reason="embedding_timeout")

        with patch.object(search, "time", clock), patch.dict(search.CLASS_CAPS, recall=(0.2, 6000, 4000)), \
                patch.object(embedding, "request_vector", slow):
            envelope, rebuilt, _ = self.search_checked(plan_ref=first["plan_ref"])
        self.assertTrue(received and all(seconds is not None and 0 < seconds <= 0.2 for seconds in received),
                        received)
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertEqual(rebuilt["coverage"]["execution"]["similarity"]["reason"], "work_budget")
        self.assertIsNone(rebuilt["absence"])

    def test_W103_first_retrieval_precedes_sweep(self):
        seed = self.put("An already embedded control.")
        self.build(tier="A")
        sweep = self.put("A span waiting in the sweep.")
        term = word()
        reached = self.put(f"{term} a different span reached by retrieval")
        self.build()
        _, answer, _ = self.search_checked(query_text=term)
        self.assertIn(reached, answer["groups"]["exact"])
        self.assertNotIn(sweep, answer["groups"]["exact"])
        with patch.object(self.jobs, "batch_spans", 1):
            first = self.build(tier="A", mode="append", lane="ordinary")
        self.assertIsNotNone(first)
        self.assertNotIn(seed, first.span_ranges)
        selected = sweep in first.span_ranges, reached in first.span_ranges
        print(f"\nW-103 first embedding batch: sweep={selected[0]}, reached={selected[1]}", flush=True)
        self.assertEqual(selected, (False, True),
                         "the span reached by search precedes the sweep")
        with patch.object(self.jobs, "batch_spans", 1):
            second = self.build(tier="A", mode="append", lane="sweep")
        self.assertEqual(set(second.span_ranges), {sweep}, "a priority batch must leave the older seek prefix reachable")

    def test_W103_both_lanes_progress_with_retrieval_backlog(self):
        self.put("Already embedded control.")
        self.build(tier="A")
        sweep_inputs = {self.put(f"Old age-sweep span {i}.") for i in range(10)}
        terms = [word() for _ in range(10)]
        reached = {term: self.put(f"{term} newer retrieval span.") for term in terms}
        self.build()
        self.build(tier="E2")
        now = [0.]
        processing = resources.Processing(clock=lambda: now[0])
        ordinary, sweep = LocalIndexer(self), LocalIndexer(self)
        workers = {"ordinary": ordinary, "sweep": sweep}
        completed = {"ordinary": set(), "sweep": set()}

        with patch.object(self.d, "processing", processing), patch.object(self.jobs, "batch_spans", 1):
            for minute in range(10):
                _, answer, _ = self.search_checked(query_text=terms[minute])
                self.assertIn(reached[terms[minute]], answer["groups"]["exact"])
                for lane in workers:
                    jobs = workers[lane].call("index_schedule", lane=lane)["work"]
                    if not jobs:
                        continue
                    job, = jobs
                    self.assertEqual(job["tier"], "A")
                    attempt = self.builder()
                    started = now[0]

                    def work_time(_):
                        now[0] = started + 60

                    segment = attempt.build(**job, lane=lane, scheduled=True, before_publish=work_time)
                    completed[lane].update(segment.span_ranges)
                    break
                else:
                    self.fail("both lanes passed while work was waiting")
        window = processing.window()
        self.assertEqual(window["end"] - window["start"], 600)
        self.assertGreaterEqual(window["sweep_share"], .20, "search demand starved the reserved age sweep")
        self.assertTrue(completed["ordinary"] and completed["ordinary"] <= set(reached.values()), completed)
        self.assertTrue(completed["sweep"] and completed["sweep"] <= sweep_inputs, completed)
        print(f"  W-103 contended embedding: ordinary={len(completed['ordinary'])}, "
              f"sweep={len(completed['sweep'])}, sweep_share={window['sweep_share']:.3f}", flush=True)

    def test_W103_aged_bound_work_is_reported_overdue(self):
        target = self.put("Pending lexical indexing past its processing window.")
        self.build(tier="E2")
        self.build(tier="A")
        committed, = self.sql("SELECT committed_at FROM canonical.span WHERE revision_id = %s", (target,))[0]
        self.addCleanup(self.sql, "UPDATE upms_testclock.shift SET held = NULL")
        self.hold(committed + timedelta(days=30))
        sweep = self.ok(self.owner, "status")["processing"]["due_work"]["sweep"]
        self.assertEqual(sweep["oldest_due_seconds"], 30 * 86400)
        self.assertNotIn("overdue", sweep)
        self.hold(committed + timedelta(days=31))
        processing = self.ok(self.owner, "status")["processing"]
        sweep = processing["due_work"]["sweep"]
        print(f"\nW-103 processing status at 31 days: {sweep}", flush=True)
        self.assertTrue(sweep.get("overdue"), sweep)
        self.build(tier="E1")
        self.assertNotIn("sweep", self.ok(self.owner, "status")["processing"]["due_work"])

    def test_W103_sweep_keeps_its_remaining_time_near_window_end(self):
        now = [0.]
        processing = resources.Processing(clock=lambda: now[0])
        processing.enter("sweep", phase="sweep")
        now[0] = 222.
        processing.leave("sweep", 222.)
        now[0] = 550.
        processing.asked("ordinary")
        self.assertGreater(processing.window()["sweep_share"], .20)
        self.assertFalse(processing.sweep_can_yield(), "elapsed share cannot spend the window-end reservation")
        held = {"scope": self.scope, "oldest": self.sql("SELECT statement_timestamp()")[0][0],
                "requested": index_jobs.RETRIEVAL_WITH_CREDIT}
        self.assertEqual(self.jobs.lane([held], "sweep", held={self.scope}), [held])

    def test_W103_the_notes_that_one_search_reached_share_a_batch(self):
        self.put("Already indexed control.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        self.put("An older ordinary input.")
        term = word()
        reached = {self.put(f"{term} short note number {n}.") for n in range(12)}
        self.search_checked(query_text=term)
        for tier in ("E1", "E2", "A"):
            with self.subTest(tier=tier):
                part = self.build(tier=tier, mode="append", lane="ordinary")
                self.assertEqual(set(part.span_ranges), reached)

    def test_W103_search_demand_is_private(self):
        from .test_increment16c6a_db import CrossScope

        term = word()
        target = self.put(f"{term} a private retrieval choice")
        self.put("Control text available to both sessions.")
        self.build()
        listener = self.session()
        with patch("tests.test_increment16c6a_db.new_id", side_effect=["z" * 25 + "y", new_id()]):
            _, peer = CrossScope.second_scope(self)
        self.inst.committer.internal(lambda txn: txn.insert("permission_revision", {
            "scope_id": self.scope, "revision_no": 2,
            "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}]}))
        other = self.connection("cli")
        other.owner = peer                  # as hello sets it from that person's credential
        stamp, = self.sql("SELECT statement_timestamp()")[0]
        self.addCleanup(self.sql, "UPDATE upms_testclock.shift SET held = NULL")
        self.hold(stamp)

        def observe(conn):
            envelope, answer, text = self.search(conn=conn, query_text=word(), task_ref=new_id())
            self.assertIsNone(envelope["error"], envelope)
            self.assertNotIn(term, json.dumps((envelope, answer, text)))
            return answer["coverage"]["processing"]["unprocessed"]

        observers = listener, other
        before = [observe(conn) for conn in observers]
        before_status = self.ok(self.owner, "status")
        _, hit, _ = self.search_checked(query_text=term)
        self.assertEqual(hit["groups"]["exact"], [target])
        for conn, waiting in zip(observers, before):
            self.assertEqual(observe(conn), waiting, "another reader can see a search's scheduling hints")
        self.assertEqual(self.envelope(self.ok(listener, "status"))["error"],
                         {"error": "forbidden", "reason": "transmitter"})
        self.assertNotIn("due_work", self.ok(other, "status")["processing"])
        after_status = self.ok(self.owner, "status")
        self.assertEqual(after_status["queue_depth"], before_status["queue_depth"])
        self.assertEqual(after_status["processing"]["due_work"].keys(), before_status["processing"]["due_work"].keys())

    def test_W103_revoked_session_cannot_read_but_the_local_processor_is_still_bound(self):
        self.put("Already embedded control.")
        self.build(tier="A")
        self.put("An older ordinary input.")
        term = word()
        target = self.put(f"{term} reached before the grant was withdrawn.")
        self.build()
        _, hit, _ = self.search_checked(query_text=term)
        self.assertEqual(hit["groups"]["exact"], [target])
        revoked = self.ok(self.owner, "set_session_grant", session_id=self.mcp.session_id,
                          expected_revision=0, grant={**bootstrap.DEFAULT_SESSION_GRANT, "read": False},
                          request_id=new_id())
        self.assertEqual(revoked["outcome"], "committed")
        _, after, _ = self.search(query_text=term, task_ref=new_id())
        self.assertNotIn(target, (after or {}).get("groups", {}).get("exact", []))
        with patch.object(self.jobs, "batch_spans", 1):
            segment = self.build(tier="A", mode="append", lane="ordinary")
        self.assertEqual(set(segment.span_ranges), {target}, "scope policy still binds this local work")

    def test_W103_explicit_request_precedes_retrieval(self):
        self.put("An older input, first in an explicit rebuild.")
        target = self.put("A more recent input reached by identifier.")
        preceding, = self.sql("SELECT revision_id FROM canonical.span WHERE tenant_id = %s "
                              "ORDER BY commit_position, revision_id, span_no LIMIT 1", (self.tenant,))[0]
        _, hit, _ = self.search_checked(query_text=target)
        self.assertEqual(hit["groups"]["exact"], [target])
        self.jobs.queue(self.scope, new_id(), "A")
        with patch.object(self.jobs, "batch_spans", 1):
            segment = self.build(tier="A", mode="rebuild", lane="ordinary", scheduled=True)
        self.assertEqual(set(segment.span_ranges), {preceding})
        self.build(tier="A")

    def test_W103_identifier_hit_prioritizes_both_exact_tiers(self):
        for tier in ("E1", "E2"):
            self.build(tier=tier)
        older = self.put("An older input waiting for exact indexing.")
        reached = self.put("A newer input waiting for exact indexing.")
        _, hit, _ = self.search_checked(query_text=reached)
        self.assertEqual(hit["groups"]["exact"], [reached])
        for tier in ("E1", "E2"):
            with self.subTest(tier=tier), patch.object(self.jobs, "batch_spans", 1):
                primary = self.build(tier=tier, mode="append", lane="ordinary")
                background = self.build(tier=tier, mode="append", lane="sweep")
                self.assertEqual(set(primary.span_ranges), {reached})
                self.assertEqual(set(background.span_ranges), {older})

    def test_W103_retrieval_priority_belongs_to_the_searched_version(self):
        self.build(tier="A", embedding_version=2)
        older = self.put("An older input for the second embedding version.")
        reached = self.put("A more recent input reached under embedding version one.")
        _, hit, _ = self.search_checked(query_text=reached)
        self.assertEqual(hit["groups"]["exact"], [reached])
        with patch.object(self.jobs, "batch_spans", 1):
            segment = self.build(tier="A", mode="append", lane="ordinary", embedding_version=2)
        self.assertEqual(set(segment.span_ranges), {older})

    def test_W103_changed_inputs_are_rechecked(self):
        self.put("Already embedded control.")
        self.build(tier="A")
        older = self.put("An older input waiting for embedding.")
        tagged, removed, corrected = [self.put(f"A reached input to be {action}.")
                                     for action in ("tagged", "removed", "corrected")]
        for target in (tagged, removed, corrected):
            _, hit, _ = self.search_checked(query_text=target)
            self.assertEqual(hit["groups"]["exact"], [target])
        self.embargo(tagged)
        self.finish_purge(self.drop([removed])["deletion_id"])
        self.applied("correct", corrected, conn=self.owner, language_tag={"span": 0, "tag": "de"})
        with patch.object(self.jobs, "batch_spans", 1):
            segment = self.build(tier="A", mode="append", lane="ordinary")
        self.assertEqual(set(segment.span_ranges), {older})


class RetrievalBatches(ProcessingFixture):
    def test_RP112_01_a_hit_preserves_e1_borders(self):
        self.put("Already indexed control.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        term = word()
        parts = ((term, "en", "Latn"), ("コンテナ", "ja", "Kana"), ("の移行", "ja", "Hira"))
        note = self.put("".join(part[0] for part in parts), parts)
        self.assertEqual(self.search_checked(query_text=term)[1]["groups"]["exact"], [note])
        with patch.object(self.jobs, "batch_spans", 1), patch.object(self.jobs, "batch_bytes", len(term)):
            first = self.build(tier="E1", mode="append", lane="ordinary")
        try:
            self.build(tier="E1", mode="append", lane="sweep")
        except UpmsError as error:
            self.assertEqual(error.fields["reason"], "index_not_due")
        for tier in ("E2", "A"):
            self.build(tier=tier, mode="append", lane="sweep")
        result = self.search_checked(query_text="wolfram")[1]
        waiting = result["coverage"]["processing"]["unprocessed"]
        self.assertEqual((waiting["indexing"]["total"], waiting["embedding"]["total"]), (0, 0))
        self.assertEqual(result["absence"], search.ABSENCE, "the completed E1 run must support absence")
        self.assertEqual(first.span_ranges[note], [[0, 3]], "a hit must keep the whole healthy E1 run together")

    def test_RP112_01_e2_and_a_resume_a_note_larger_than_the_batch(self):
        self.put("Already indexed control.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier, **({"embedding_version": 2} if tier == "A" else {}))
        term = word()
        parts = tuple((part, "en", "Latn") for part in
                      ("Harbor work ticket #317. ", "Proceed by daylight. ", "Harbor work ticket #319. ", term))
        note = self.put("".join(part[0] for part in parts), parts)
        with patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_configuration=2)):
            self.assertEqual(self.search_checked(query_text=term)[1]["groups"]["exact"], [note])
            old = self.jobs
            for tier in ("E2", "A"):
                options = {"embedding_version": 2} if tier == "A" else {}
                with patch.object(old, "batch_spans", 2):
                    first = self.build(tier=tier, mode="append", lane="ordinary", **options)
                self.assertEqual(first.span_ranges[note], [[0, 2]], "the hit gives the note the same prefix as ordinary work")
            fresh = index_jobs.IndexJobs(old.committer, old.store, model_directory=old.model_directory,
                                         batch_spans=2, served=embedding.VERSIONS[2])
            with patch.object(self.inst, "index_jobs", fresh):
                for tier in ("E2", "A"):
                    options = {"embedding_version": 2} if tier == "A" else {}
                    second = self.build(tier=tier, mode="append", lane="sweep", **options)
                    self.assertEqual(second.span_ranges[note], [[2, 4]])
                self.build(tier="E1", mode="append", lane="sweep")
                result = self.search_checked(query_text="wolfram", routes={"structural": ["issue:#319"]})[1]
                self.assertEqual(result["groups"]["exact"], [note])
                with fresh.committer.reading({self.scope}), read_snapshot(self.core_dsn) as conn:
                    catalog = index.published(conn, self.tenant, self.scope, "A")
                    chunks = [locator for part in catalog if note in part.span_ranges
                              for locator, _ in similarity.vectors(
                                  self.tenant, part, similarity.segment_body(conn, self.tenant, part),
                                  fresh.segment_key(conn, part), fresh.clock) if locator.revision == note]
                self.assertTrue(any(len(chunk.spans) > 1 for chunk in chunks), "cross-span chunk survives the restart")
                self.assertEqual({number for chunk in chunks for number, _, _ in chunk.spans}, set(range(4)))

    def test_RP112_02_credit_does_not_sweep_younger_work(self):
        stamp, = self.sql("SELECT statement_timestamp()")[0]
        older = {"scope": "older", "oldest": stamp, "requested": index_jobs.RETRIEVAL_WITH_CREDIT}
        younger = {"scope": "younger", "oldest": stamp + timedelta(days=1), "requested": False}
        self.assertEqual(self.jobs.lane([younger, older], "sweep"), [],
                         "the reserved sweep cannot switch to a younger job")
        self.assertEqual(self.jobs.lane([younger, older], "ordinary")[0], older)
        older["requested"] = index_jobs.RETRIEVAL
        self.assertEqual(self.jobs.lane([younger, older], "sweep"), [older])

    def test_RP112_02_a_busy_ordinary_worker_can_receive_the_next_turn(self):
        now = [0.]
        processing = resources.Processing(clock=lambda: now[0])
        processing.asked("ordinary")
        processing.enter("ordinary", phase="ordinary")
        processing.enter("sweep", phase="sweep")
        now[0] = 30
        processing.leave("sweep", 30)
        self.assertTrue(processing.sweep_can_yield(), "a long-running worker still counts as present")
        processing.leave("ordinary", 30)
        self.assertTrue(processing.sweep_can_yield(), "a completed worker can ask again")
        now[0] += processing.CLAIM_SECONDS + 1
        self.assertFalse(processing.sweep_can_yield(), "an absent worker cannot hold the sweep")

    def test_RP112_04_built_hints_leave_the_round(self):
        target = self.put("Synthetic search-reached input for all three tiers.")
        self.assertEqual(self.search_checked(query_text=target)[1]["groups"]["exact"], [target])
        key = self.scope, (target, 0)
        self.build(tier="E1", mode="append", lane="ordinary")
        self.assertNotIn("E1", self.jobs._retrieval[key][1], "published coverage must retire that tier's hint")
        for tier in ("E2", "A"):
            self.build(tier=tier, mode="append", lane="ordinary")
        self.assertNotIn(key, self.jobs._retrieval)
        self.search_checked(query_text=target)
        self.put("New ordinary input makes all three lanes check the old hint.")
        self.jobs.work()
        self.assertNotIn(key, self.jobs._retrieval, "a round must discard newly seen hints already served")
        earliest, = self.sql("SELECT revision_id FROM canonical.span ORDER BY commit_position, span_no LIMIT 1")[0]
        self.search_checked(query_text=earliest)
        with patch.object(self.jobs, "batch_spans", 1):
            stage = self.build(tier="E2")
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id = %s", (stage.identity,)),
                         [("building",)])
        remaining = self.jobs._retrieval.get((self.scope, (earliest, 0)), (0, {}))[1]
        self.assertNotIn("E2", remaining, "committed staged coverage must also retire its hint")
        self.build(tier="E2")

    def test_RP112_06_hint_cannot_authorize_an_ineligible_processor(self):
        target = self.put("A locally eligible input reached before its policy changes.")
        self.assertEqual(self.search_checked(query_text=target)[1]["groups"]["exact"], [target])
        self.policy(["upms.lang"])
        try:
            with self.assertRaises(UpmsError, msg="a hint cannot authorize local embedding") as refused:
                self.jobs.begin(self.scope, "append", tier="A")
            self.assertEqual(refused.exception.code, "processor_ineligible")
        finally:
            self.policy(["upms.lang", embedding.PROCESSOR])

    def test_RP112_07_status_readme_names_overdue(self):
        lines = Path(index_jobs.__file__).with_name("README.md").read_text().splitlines()
        due = next(line for line in lines if line.startswith("`processing.due_work` lists"))
        self.assertIn("`overdue: true`", due, "status guide must name the overdue field")


class OverdueProof(ProcessingFixture):
    def start(self):
        stamp, = self.sql("SELECT statement_timestamp()")[0]
        self.addCleanup(self.sql, "UPDATE upms_testclock.shift SET held = NULL")
        self.hold(stamp)
        return stamp

    def due(self):
        return self.ok(self.owner, "status")["processing"]["due_work"]["sweep"]

    def test_RP112_03_a_restart_caps_embedding_wait_at_observed_uptime(self):
        stamp = self.start()
        self.put("Embedding is pending with an old capture date.")
        for tier in ("E1", "E2"):
            self.build(tier=tier)
        self.hold(stamp + timedelta(days=40))
        clock = [0.]
        restarted = resources.Processing(clock=lambda: clock[0])
        with patch.object(self.d, "processing", restarted):
            clock[0] = 3600
            line = self.due()
            self.assertEqual(line["oldest_due_seconds"], 3600, "pre-restart model availability is unproved")
            self.assertTrue(line["oldest_due_at_least"])
            self.assertNotIn("overdue", line, "pre-restart model availability is unproved")
            clock[0] = 31 * 86400
            self.assertTrue(self.due()["overdue"])
        self.build(tier="A")

    def test_RP112_05_a_provisional_change_date_cannot_prove_overdue(self):
        stamp = self.start()
        note = self.put("Known text in a part which was later lost.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        self.applied("correct", note, conn=self.owner, language_tag={"span": 0, "tag": "de"})
        self.sql("UPDATE canonical.segment SET state='retired' WHERE tenant_id=%s AND tier='E1' AND state='published'",
                 (self.tenant,))
        self.build(tier="E2")
        self.hold(stamp + timedelta(days=40))
        line = self.due()
        self.assertEqual(line["oldest_due_seconds"], 40 * 86400)
        self.assertTrue(line["oldest_due_at_least"])
        self.assertNotIn("overdue", line, "a provisional change date cannot prove overdue")
        self.build(tier="E1")

    def test_RP112_05_embedding_wait_starts_when_permission_returns(self):
        stamp = self.start()
        self.put("The processor will be permitted again after this capture.")
        for tier in ("E1", "E2"):
            self.build(tier=tier)
        self.policy(["upms.lang"])
        self.hold(stamp + timedelta(days=35))
        self.policy(["upms.lang", embedding.PROCESSOR])
        self.hold(stamp + timedelta(days=40))
        clock = [0.]
        running = resources.Processing(clock=lambda: clock[0])
        clock[0] = 40 * 86400
        with patch.object(self.d, "processing", running):
            line = self.due()
        self.assertEqual(line["oldest_due_seconds"], 5 * 86400)
        self.assertNotIn("overdue", line, "the new processor permission resets the wait")
        self.build(tier="A")

    def test_RP112_05_restore_date_bounds_proved_wait(self):
        stamp = self.start()
        self.put("A span whose lexical service before restore is unknown.")
        for tier in ("E2", "A"):
            self.build(tier=tier)
        self.hold(stamp + timedelta(days=35))
        identity = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": identity, "fault_class": "machine_loss", "log_position_applied": 0, "proof": "proven"}))
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id = %s", (identity,))
        self.hold(stamp + timedelta(days=40))
        line = self.due()
        self.assertEqual(line["oldest_due_seconds"], 5 * 86400)
        self.assertNotIn("overdue", line, "a restore resets what can be proved")
        self.build(tier="E1")


class W106Fixture(WaitingFixture):
    def w106_search(self, **args):
        envelope, answer, _ = self.search(task_ref=new_id(), consequence_class="explanation", page_size=30, **args)
        self.assertIsNone(envelope["error"], envelope)
        self.assertIsNotNone(answer, envelope)
        return answer

    def w106_cut(self, answer):
        run = answer["coverage"]["execution"]
        return (answer["effective_scope"], run["population"], run["evaluated"], run["total"],
                run["similarity"], run["skipped"], answer["absence"])


class PartsOfAnotherVersion(W106Fixture):
    def test_W106_two_scopes_while_each_tier_builds_a_second_version(self):
        first, second = self.b, self.a
        refs = {scope: [self.put_spans(scope, 1, n, f"Harbor work ticket #{817 + n}.")
                        for n in (10, 20, 30)] for scope in (first, second)}
        for scope in (first, second):
            for tier in ("E1", "E2", "A"):
                self.publish(scope, tier, refs[scope], embedding_version=1)
        # Give the peer a usable A version 2 catalog, with zero coverage of the queried window.
        outside = self.put_spans(second, 1, -1, "Control outside the query's time window.")
        self.publish(second, "A", [outside], embedding_version=2)
        query = {"query_text": "ornithological zeugma", "routes": {"structural": ["issue:#9999"]},
                 "filters": self.window}
        with patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_configuration=1)):
            baseline = self.w106_search(**query)
            self.assertEqual(baseline["absence"], search.ABSENCE, baseline["coverage"]["execution"])
            self.assertEqual(set(baseline["effective_scope"]), {first, second})
            self.assertEqual(baseline["coverage"]["execution"]["skipped"], [])

            for tier, module in (("E1", analyzer), ("E2", eq), ("A", None)):
                with self.subTest(tier=tier):
                    later_version = "fixture-next" if module else embedding.VERSIONS[2].identity

                    def exact_version():
                        context = ExitStack()
                        if module is not None:
                            context.enter_context(patch.object(module, "VERSION", later_version))
                            context.enter_context(patch.dict(index_jobs.VERSIONS, {tier: later_version}))
                            if tier == "E1":
                                compile_plan = lexical.compile_plan
                                context.enter_context(patch.object(
                                    lexical, "compile_plan",
                                    lambda *args, **kwargs: replace(compile_plan(*args, **kwargs),
                                                                    version=later_version)))
                            if tier == "E2":
                                # The installed reader's default hash binding is fixed at import.
                                # Give this fixture reader the matching binding of the next extractor.
                                hash_term = e2.term_hash
                                context.enter_context(patch.object(
                                    e2, "term_hash",
                                    lambda key, kind, value, version=later_version: hash_term(key, kind, value, version)))
                        return context

                    parts = []
                    for ref in refs[first][:2]:
                        with exact_version():
                            part = self.publish(first, tier, [ref], embedding_version=2)
                        self.assertEqual(part.version, later_version)
                        parts.append(part)
                        self.assertEqual(self.w106_cut(self.w106_search(**query)), self.w106_cut(baseline))

                    options = (replace(self.inst.cfg, retrieval_configuration=2)
                               if tier == "A" else self.inst.cfg)
                    with exact_version(), patch.object(self.inst, "cfg", options):
                        for damaged in (False, True):
                            with self.subTest(damaged=damaged):
                                if damaged:
                                    self.sql(f"DELETE FROM serving.{tier.lower()}_body WHERE segment_id = %s",
                                             (parts[0].identity,))
                                result = self.w106_search(**query)
                                run = result["coverage"]["execution"]
                                skips = [part for part in run["skipped"] if part["part"].startswith(tier)]
                                if tier == "E1":
                                    match = self.w106_search(query_text="Harbor", filters=self.window)
                                    expected = set(refs[first] + refs[second])
                                    if damaged and skips:
                                        self.assertIsNone(result["absence"])
                                        self.assertEqual({part["scope"] for part in skips}, {first}, run)
                                        self.assertEqual(sum(part["spans"] or 0 for part in skips), 1, skips)
                                        expected.remove(refs[first][0])
                                    else:
                                        self.assertEqual(skips, [], run)
                                        self.assertEqual(result["absence"], search.ABSENCE)
                                    self.assertEqual(set(match["groups"]["exact"]), expected)
                                else:
                                    self.assertEqual({part["scope"] for part in skips}, {first, second}, run)
                                    self.assertIsNone(result["absence"])
                                    self.assertTrue(all(part["spans"] or part["parts"] or part["chunks"]
                                                        for part in skips), skips)
                                    if tier == "E2":
                                        self.assertEqual({scope: sum(part["spans"] or 0 for part in skips
                                                                     if part["scope"] == scope)
                                                          for scope in (first, second)},
                                                         {first: 2 if damaged else 1, second: 3})
                                        match = self.w106_search(query_text="ornithological zeugma",
                                                                 routes={"structural": ["issue:#827"]}, filters=self.window)
                                        self.assertEqual(set(match["groups"]["exact"]),
                                                         set() if damaged else {refs[first][0]})
                                    else:
                                        waiting = result["coverage"]["processing"]["unprocessed"]["scopes"]
                                        self.assertEqual({row["scope"]: row["embedding"]["spans"] for row in waiting},
                                                         {first: 2 if damaged else 1, second: 3})
                                self.assertEqual(set(result["effective_scope"]), {first, second})


class W106Inference(W106Fixture):
    def test_W106_failed_embedding_with_complete_tiers_suppresses_absence(self):
        self.put_spans(self.b, 1, 10, "A readable dispatch from the harbor.")
        peer = self.put_spans(self.a, 1, 10, "An independently readable scope.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier, **({"embedding_version": 2} if tier == "A" else {}))
            self.publish(self.a, tier, [peer])
        query = {"query_text": "ornithological zeugma"}
        self.assertEqual(self.w106_search(**query)["absence"], search.ABSENCE)
        refusal = UpmsError("processing_deferred", reason="embedding_inference")
        with patch.object(embedding, "request_vector", side_effect=refusal) as embed:
            failed = self.w106_search(**query)
        embed.assert_called_once()
        self.assertEqual(failed["coverage"]["execution"]["similarity"]["reason"], "embedding_inference")
        self.assertIsNone(failed["absence"])


class W106LostText(W106Fixture):
    def test_W106_a_lost_text_stays_unevaluated_after_rebuild(self):
        lost = self.put_spans(self.b, 1, 10, "A text that will be lost.")
        kept = self.put_spans(self.b, 1, 20, "A text whose payload stays available.")
        peer = self.put_spans(self.a, 1, 10, "A readable text in the other scope.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier, **({"embedding_version": 2} if tier == "A" else {}))
            self.publish(self.a, tier, [peer])
        query = {"query_text": "ornithological zeugma", "filters": self.window}
        baseline = self.w106_search(**query)
        self.assertEqual(baseline["absence"], search.ABSENCE, baseline["coverage"]["execution"])
        path = Path(self.inst.store.objects) / lost[:2] / lost
        aside = Path(self.root) / "w106-lost"
        path.rename(aside)
        self.addCleanup(aside.rename, path)
        for _ in range(4):
            self.sql("UPDATE serving.index_retry SET retry_at = to_timestamp(attempts)")
            self.build(tier="E1")
        result = self.w106_search(**query)
        waiting = result["coverage"]["processing"]["unprocessed"]["indexing"]
        self.assertIn([lost, 0], waiting["spans"])
        self.assertNotIn([kept, 0], waiting["spans"])
        self.assertIsNone(result["absence"])
