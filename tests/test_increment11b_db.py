"""Increment 11b: ``expand``'s section rule and chunks (D4 §10.8, EXP-1, CM-6), through the daemon."""
from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from upms import chunks, embedding, search

from .test_increment10b import MODEL_DIR, NO_MODEL
from .test_increment11a_db import SearchCase, word

FILLER = ("Paragraph {k} of the release notes records what the team agreed about the schedule, "
          "the staging checks, the people on call and the order in which services restart. ")


def document(w):
    """A long root section (over the recall limit) with a short subsection: one span per paragraph."""
    parts = ["# Release plan\n\n"]
    parts += [FILLER.format(k=k) * 3 + "\n\n" for k in range(40)]
    parts += ["## Risks\n\n", f"The database migration may run long. {w} has a rollback script.\n\n"]
    parts += ["## People\n\n", "Sam approves the release. Lee runs the migration.\n"]
    return parts


@unittest.skipUnless(MODEL_DIR, NO_MODEL)
class Expand(SearchCase):
    def expand(self, **args):
        out = self.send(self.mcp, "expand", **args)
        envelope = self.envelope(out)
        result = json.loads(out["result"]) if out.get("result") else None
        return envelope, result, out.get("content")

    def sectioned(self):
        parts = document(word())
        revision = self.put("".join(parts), tags=tuple((part, "en", "Latn") for part in parts))
        return revision, "".join(parts).encode("utf-8")

    def section_of(self, raw, heading):
        start = raw.index(heading.encode())
        nxt = raw.find(b"\n## ", start + 1)
        return start, (len(raw) if nxt < 0 else nxt + 1)

    def spans_of(self, revision):
        return [tuple(r) for r in self.sql("SELECT span_no, byte_start, byte_end FROM canonical.span"
                                            " WHERE revision_id = %s ORDER BY span_no", (revision,))]

    def test_EXP_1_a_span_in_a_section_that_fits_returns_the_section(self):
        revision, raw = self.sectioned()
        spans = self.spans_of(revision)
        lo, hi = self.section_of(raw, "## Risks")
        inside = next(n for n, a, b in spans if lo <= a and b <= hi)
        _, result, _ = self.expand(revision=revision, span=inside)
        expansion = result["items"][0]["expansion"]
        self.assertEqual(expansion["rule"], "section")
        self.assertEqual(expansion["byte_range"], [lo, hi])

    def test_EXP_1_a_section_that_does_not_fit_returns_the_target_with_its_neighbours(self):
        revision, raw = self.sectioned()
        spans = self.spans_of(revision)
        target = 5                                   # a filler paragraph: only the root section holds it
        widths = []
        for neighbors in (0, 1, 2):
            with self.subTest(neighbors=neighbors):
                _, result, _ = self.expand(revision=revision, span=target, neighbors=neighbors)
                expansion = result["items"][0]["expansion"]
                self.assertEqual(expansion["rule"], "neighbors")      # the root section is over the limit
                a, b = expansion["byte_range"]
                self.assertTrue(a <= spans[target][1] and spans[target][2] <= b, (a, b))
                widths.append(b - a)
        self.assertLess(widths[0], widths[1])
        self.assertLess(widths[1], widths[2])

    def test_EXP_1_a_proposal_chunk_expands_to_its_section_and_its_bytes(self):
        revision, raw = self.sectioned()
        self.build()
        self.build(tier="A")
        _, result, _ = self.search(query_text=word(), semantic_text="the database migration may run long")
        handles = [h for h in result["groups"]["similarity_only"] if h.startswith(revision + ":")]
        self.assertTrue(handles, result["groups"])
        number = int(handles[0].split(":")[1])
        model = embedding.Model(MODEL_DIR)
        pieces = list(chunks.split(model, raw, self.spans_of(revision),
                                   embedding.served(self.tenant)))
        _, expanded, _ = self.expand(revision=revision, chunk=number)
        self.assertEqual(expanded["coverage"]["availability"]["deletion_markers"],
                         {"unit": None, "value": None, "status": "not_evaluated"})
        expansion = expanded["items"][0]["expansion"]
        self.assertEqual(expansion["chunk"], number)
        a, b = expansion["byte_range"]
        self.assertTrue(a <= pieces[number].start and pieces[number].end <= b, (a, b, pieces[number]))
        # The chunk lies in "## Risks", a section that fits: exactly that section, nothing wider (F-11B-12).
        lo, hi = self.section_of(raw, "## Risks")
        self.assertTrue(lo <= pieces[number].start and pieces[number].end <= hi, (lo, hi, pieces[number]))
        self.assertEqual((expansion["rule"], [a, b]), ("section", [lo, hi]))

    def test_EXP_1_refusals_full_and_layers(self):
        revision, raw = self.sectioned()
        for args, reason in (({"chunk": 10 ** 6}, "chunk"), ({"chunk": 0, "span": 0}, "span_and_chunk"),
                             ({"chunk": -1}, "chunk")):
            with self.subTest(args=args):
                envelope, _, _ = self.expand(revision=revision, **args)
                self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": reason})
        envelope, result, _ = self.expand(revision=revision, detail="full")
        self.assertEqual(result["items"][0]["selected_span"]["of"], [0, len(raw)])
        self.assertNotIn("expansion", result["items"][0])        # the whole revision, no rule
        envelope, result, _ = self.expand(revision=revision, detail="index")     # CM-6: served at excerpt
        self.assertEqual(envelope["detail"], "excerpt")

    def test_EXP_1_without_a_model_a_chunk_is_refused_and_spans_are_the_neighbours(self):
        revision, raw = self.sectioned()
        with patch.object(self.inst.committer, "label_model", None):
            envelope, _, _ = self.expand(revision=revision, chunk=0)
            self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": "chunk_unavailable"})
            _, result, _ = self.expand(revision=revision, span=5)
        self.assertEqual(result["items"][0]["expansion"]["rule"], "neighbor_spans")

    def chunk_pieces(self, raw, revision, version):
        return list(chunks.split(embedding.Model(MODEL_DIR), raw, self.spans_of(revision), version))

    def in_root(self, raw, pieces):
        """Chunk numbers that lie in the long root section, before "## Risks"."""
        risks = raw.index(b"## Risks")
        return [n for n, p in enumerate(pieces) if p.end <= risks]

    def test_EXP_1_a_chunk_in_a_section_that_does_not_fit_returns_the_chunk_with_its_neighbours(self):
        revision, raw = self.sectioned()
        pieces = self.chunk_pieces(raw, revision, embedding.served(self.tenant))
        number = self.in_root(raw, pieces)[1]
        _, result, _ = self.expand(revision=revision, chunk=number, neighbors=0)
        expansion = result["items"][0]["expansion"]
        # The root section is over the limit: the chunk alone, by its own bytes (D4 §10.8).
        self.assertEqual((expansion["rule"], expansion["chunk"]), ("neighbors", number))
        self.assertEqual(expansion["byte_range"], [pieces[number].start, pieces[number].end])

    def test_EXP_1_a_chunk_of_a_revision_that_became_unreadable_is_refused_like_any_unreadable_target(self):
        from upms.ids import new_id
        revision, raw = self.sectioned()
        self.assertIsNotNone(self.expand(revision=revision, chunk=0)[1])
        self.embargo(revision)
        refusals = [self.expand(revision=revision, chunk=0)[0]["error"],
                    self.expand(revision=revision, chunk=10 ** 6)[0]["error"],
                    self.expand(revision=revision, span=0)[0]["error"],
                    self.expand(revision=new_id(), chunk=0)[0]["error"]]
        # The same refusal for a chunk in range, out of range, a span and an absent revision: the
        # chunk number reveals nothing of a revision the reader cannot read.
        self.assertIsNotNone(refusals[0])
        self.assertEqual(refusals, [refusals[0]] * 4)

    def test_EXP_1_chunk_identity_follows_the_served_embedding_version(self):
        revision, raw = self.sectioned()
        one = self.chunk_pieces(raw, revision, embedding.VERSIONS[1])
        two = self.chunk_pieces(raw, revision, embedding.VERSIONS[2])
        differing = [n for n in self.in_root(raw, two) if n < len(one)
                     and (one[n].start, one[n].end) != (two[n].start, two[n].end)]
        self.assertTrue(differing, "the two chunkers agree on every root chunk")
        number = differing[0]
        with patch.dict(embedding._SERVED_BY_TENANT, {self.tenant: embedding.VERSIONS[2]}):
            _, result, _ = self.expand(revision=revision, chunk=number, neighbors=0)
        # A proposal's chunk number names version 2's bytes when version 2 is served (I-210).
        self.assertEqual(result["items"][0]["expansion"]["byte_range"], [two[number].start, two[number].end])

    def test_EXP_1_a_continuation_keeps_the_first_pages_range(self):
        revision, raw = self.sectioned()
        first = None
        for bound in range(300, 4000, 100):          # the smallest bound that returns a cut page
            _, first, _ = self.expand(revision=revision, span=10, neighbors=8, max_content=bound)
            if first is not None and first["continuation_token"]:
                break
        self.assertTrue(first and first["continuation_token"], "no bound gave a cut page")
        expansion = first["items"][0]["expansion"]
        token, pages = first["continuation_token"], 0
        while token and pages < 40:
            out = self.send(self.mcp, "expand", continuation=token)
            page = json.loads(out["result"])
            self.assertEqual(page["items"][0]["expansion"]["byte_range"], expansion["byte_range"])
            token = page["continuation_token"]
            pages += 1
        self.assertIsNone(token)


class Discover(SearchCase):
    def discover(self, conn=None, **args):
        out = self.send(conn or self.mcp, "discover", **args)
        envelope = self.envelope(out)
        result = json.loads(out["result"]) if out.get("result") else None
        return envelope, result, out.get("content")

    def test_T159_counts_by_scope_month_and_kind_with_units_and_a_snapshot(self):
        w = word()
        for k in range(3):
            self.put(f"{w} event {k}")
        self.create(key=f"label {w}", kind="commitment", value=f"deliver the {w} report")
        self.build()
        envelope, result, text = self.discover()
        self.assertIsNone(envelope["error"], envelope)
        cells = {(c["scope"], c["kind"]): c["count"] for c in result["counts"]}
        events = cells[(self.scope, "event")]
        self.assertEqual((events["unit"], events["status"]), ("record", "exact"))
        self.assertGreaterEqual(events["value"], 3)
        self.assertGreaterEqual(cells[(self.scope, "coordination")]["value"], 1)
        self.assertTrue(all(len(c["month"]) == 7 for c in result["counts"]))
        self.assertTrue(result["snapshot"])
        self.assertEqual(result["unknown_structure"]["unit"], "span")
        # T159 as evidence 1.63 states it (D-196): no proposal, similarity not evaluated for want of
        # query text, and get_overview named as hub orientation.
        self.assertEqual(result["proposals"], [])
        self.assertEqual(result["similarity"], {"status": "not_evaluated", "reason": "no_query_text", "k": 0})
        self.assertEqual(result["hub_orientation"], {"served_by": "upms_get_overview"})
        self.assertIn("eligible records", text)

    def test_T159_counts_only_eligible_records(self):
        w = word()
        visible = self.put(f"{w} visible")
        hidden = self.put(f"{w} hidden")
        self.build()
        _, before, _ = self.discover()
        self.embargo(hidden)
        _, after, _ = self.discover()
        total = lambda r: sum(c["count"]["value"] for c in r["counts"] if c["kind"] == "event")
        self.assertEqual(total(after), total(before) - 1)       # the embargoed record is not counted
        self.assertTrue(visible)

    def test_T159_a_narrowing_search_reports_the_unexplored_cells_with_their_sizes(self):
        w = word()
        self.put(f"{w} an event")
        self.create(key=f"label {w}", kind="commitment", value=f"deliver the {w} report")
        self.build()
        _, found, _ = self.discover()
        plan = found["plan_ref"]
        _, narrowed, _ = self.search(query_text=w, filters={"kinds": ["event"]}, refines_plan=plan)
        execution = narrowed["coverage"]["execution"]
        self.assertEqual(execution["refines_plan"], plan)
        left = {(u["scope"], u["kind"]): u["size"] for u in execution["unexplored"]["cells"]}
        self.assertIn((self.scope, "coordination"), left)
        self.assertEqual(left[(self.scope, "coordination")]["unit"], "record")
        self.assertNotIn((self.scope, "event"), left)
        fields, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (narrowed["plan_ref"],))[0]
        self.assertEqual(fields["refines_plan"], plan)

    def test_C_10_7_5_only_the_callers_own_plan_can_be_refined(self):
        w = word()
        self.put(f"{w} an event")
        self.build()
        _, found, _ = self.discover()
        other = self.session()
        for plan in (found["plan_ref"], "not-an-id"):
            with self.subTest(plan=plan):
                envelope, _, _ = self.search(conn=other, query_text=w, refines_plan=plan)
                self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": "refines_plan"})

    def test_T17_discover_is_an_mcp_tool_and_refuses_unknown_arguments(self):
        from upms import mcp
        self.assertEqual(mcp.TOOL_OPERATIONS["upms_discover"], "discover")
        envelope, _, _ = self.discover(query_text="no")
        self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": "argument"})


class RepairsOne(SearchCase):
    """Repairs from the Claude review of 11b (not independent): F-11B-01 to -07, -12."""

    def discover(self, **args):
        out = self.send(self.mcp, "discover", **args)
        return self.envelope(out), (json.loads(out["result"]) if out.get("result") else None), out.get("content")

    def expand(self, **args):
        out = self.send(self.mcp, "expand", **args)
        return self.envelope(out), (json.loads(out["result"]) if out.get("result") else None)

    def dated(self, revision, when, table="span"):
        self.sql(f"UPDATE canonical.{table} SET committed_at = %s WHERE revision_id = %s", (when, revision))

    def test_F01_a_second_narrowing_still_reports_what_the_first_left_out(self):
        w = word()
        self.put(f"{w} an event")
        coordination = self.create(key=f"label {w}", kind="commitment", value=f"deliver the {w} report")
        self.build()
        _, root, _ = self.discover()
        _, first, _ = self.search(query_text=w, filters={"kinds": ["event"]}, refines_plan=root["plan_ref"])
        _, second, text = self.search(query_text=w, filters={"kinds": ["event"], "languages": ["en"]},
                                      refines_plan=first["plan_ref"])
        execution = second["coverage"]["execution"]
        kinds = {u["kind"] for u in execution["unexplored"]["cells"]}
        self.assertIn("coordination", kinds)
        fields, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (second["plan_ref"],))[0]
        self.assertEqual(fields["root_plan"], root["plan_ref"])
        self.assertIn("unexplored after narrowing", text)          # F-11B-04: in the text the agent reads
        self.assertTrue(coordination)

    def test_F02_a_filter_inside_a_cell_reports_what_it_left_out_and_F03_counts_now(self):
        w = word()
        kept = [self.put(f"{w} kept {k}") for k in range(3)]
        self.build()
        _, root, _ = self.discover()
        self.embargo(kept[0])                                   # now hidden: counted no more (F-11B-03)
        _, narrowed, _ = self.search(query_text=w, filters={"languages": ["de"]}, refines_plan=root["plan_ref"])
        events = [u for u in narrowed["coverage"]["execution"]["unexplored"]["cells"] if u["kind"] == "event"]
        _, now, _ = self.discover()
        expected = sum(c["count"]["value"] for c in now["counts"] if c["kind"] == "event")
        self.assertEqual(sum(u["size"]["value"] for u in events), expected)
        self.assertTrue(all(u["size"]["unit"] == "record" for u in events))

    def test_F05_neighbours_count_chunks_on_one_long_span(self):
        from upms import chunks, embedding
        text = " ".join(f"Sentence {k} of a long note about the deployment, its checks and its owners."
                        for k in range(120))
        revision = self.put(text)
        model = embedding.Model(MODEL_DIR)
        pieces = list(chunks.split(model, text.encode(), [(0, 0, len(text.encode()))],
                                   embedding.served(self.tenant)))
        self.assertGreaterEqual(len(pieces), 4)
        _, zero = self.expand(revision=revision, chunk=1, neighbors=0)
        self.assertEqual(zero["items"][0]["expansion"]["byte_range"], [pieces[1].start, pieces[1].end])
        _, one = self.expand(revision=revision, chunk=1, neighbors=1)
        self.assertEqual(one["items"][0]["expansion"]["byte_range"], [pieces[0].start, pieces[2].end])

    def test_F06_a_chunk_at_full_returns_the_revision(self):
        revision = self.put("A short note.")
        envelope, result = self.expand(revision=revision, chunk=0, detail="full")
        self.assertIsNone(envelope["error"], envelope)
        self.assertEqual(result["items"][0]["selected_span"]["of"], [0, len("A short note.")])

    def test_F07_discover_pages_its_cells_with_a_continuation(self):
        w = word()
        expected = set()
        for k in range(30):
            revision = self.put(f"{w} month {k}")
            month = f"20{20 + k // 12}-{k % 12 + 1:02d}"
            self.dated(revision, f"{month}-15T12:00:00+00:00")
            expected.add((self.scope, month, "event"))
        # The orientation class bounds every page; the cells come in pages, each once (T17).
        seen, pages = [], 0
        _, page, _ = self.discover()
        while page is not None and pages < 60:
            seen += [(c["scope"], c["month"], c["kind"]) for c in page["counts"]]
            pages += 1
            if not page["continuation_token"]:
                break
            _, page, _ = self.discover(continuation_token=page["continuation_token"])
        self.assertGreater(pages, 1)
        self.assertEqual(len(seen), len(set(seen)))
        self.assertTrue(expected <= set(seen), expected - set(seen))
        self.assertEqual(page["total"]["value"], len(seen))

    def test_V46_three_months_by_two_kinds_against_a_reference(self):
        w = word()
        reference = {}
        for month, events, records in (("2026-08", 2, 1), ("2026-09", 1, 2), ("2026-10", 3, 1)):
            for k in range(events):
                revision = self.put(f"{w} {month} event {k}")
                self.dated(revision, f"{month}-10T09:00:00+00:00")
            for k in range(records):
                revision = self.create(key=f"label {w} {month} {k}", kind="commitment",
                                       value=f"item {k}")["revision_id"]
                self.dated(revision, f"{month}-11T09:00:00+00:00", table="coordination")
            reference[(month, "event")], reference[(month, "coordination")] = events, records
        _, result, _ = self.discover(filters={"time": {"from": "2026-08-01T00:00:00+00:00",
                                                       "to": "2026-10-31T23:59:59+00:00"}}, max_content=100000)
        got = {(c["month"], c["kind"]): c["count"]["value"] for c in result["counts"] if c["scope"] == self.scope}
        self.assertEqual(got, reference)

    def test_F12_the_unknown_structure_count_has_its_value(self):
        self.put("An English note about deployment.")
        self.put("zzq vvx kkp", tags=(("zzq vvx kkp", "und", "Latn"),))
        self.build()
        self.build(tier="A")
        _, result, _ = self.discover(max_content=100000)
        und = self.sql("SELECT count(*) FROM canonical.span WHERE language = 'und'")[0][0]
        self.assertEqual(result["unknown_structure"]["value"], und)


class RepairsTwo(SearchCase):
    """Repairs from the second Claude review of 11b (not independent): F-11B-R2-01 to -08."""

    def discover(self, **args):
        out = self.send(self.mcp, "discover", **args)
        return self.envelope(out), (json.loads(out["result"]) if out.get("result") else None), out.get("content")

    def dated(self, revision, when, table="span"):
        self.sql(f"UPDATE canonical.{table} SET committed_at = %s WHERE revision_id = %s", (when, revision))

    def test_R2_01_a_narrowing_over_many_cells_still_fits_and_summarizes(self):
        w = word()
        for k in range(40):
            revision = self.put(f"{w} month {k}")
            self.dated(revision, f"20{20 + k // 12}-{k % 12 + 1:02d}-15T12:00:00+00:00")
        _, root, _ = self.discover()
        # At recall: a search answer with even one hit does not fit orientation's 1,500 tokens,
        # narrowing or not (11a's result size), which tests/README.md records.
        envelope, narrowed, text = self.search(query_text=w,
                                               filters={"time": {"from": "2023-01-01T00:00:00+00:00"}},
                                               refines_plan=root["plan_ref"])
        self.assertIsNotNone(narrowed, envelope)                 # released, not envelope-only
        left = narrowed["coverage"]["execution"]["unexplored"]
        self.assertGreaterEqual(left["cells_total"], 36)
        self.assertLessEqual(len(left["cells"]), 5)
        events = [u for u in left["by_scope_kind"] if u["kind"] == "event"]
        self.assertGreaterEqual(events[0]["size"]["value"], 36)
        self.assertEqual(left["next_calls"][0]["tool"], "upms_discover")
        self.assertIn("by scope and kind", text)

    def test_R2_02_every_page_counts_the_unexplored_parts_again(self):
        w = word()
        old = [self.put(f"{w} october {k}") for k in range(3)]
        for revision in old:
            self.dated(revision, "2026-10-10T09:00:00+00:00")
        for k in range(8):
            self.put(f"{w} november {k}")
        self.build()
        _, root, _ = self.discover(filters={"time": {"from": "2026-10-01T00:00:00+00:00"}})
        _, first, _ = self.search(query_text=w, page_size=2, filters={"time": {"from": "2026-11-01T00:00:00+00:00"}},
                                  refines_plan=root["plan_ref"])
        october = lambda r: sum(u["size"]["value"] for u in r["coverage"]["execution"]["unexplored"]["cells"]
                                if u["month"] == "2026-10" and u["kind"] == "event")
        before = october(first)
        self.embargo(old[0])                                 # now hidden from this reader
        _, second, _ = self.search(query_text="ignored", continuation_token=first["continuation_token"])
        self.assertEqual(october(second), before - 1)

    def test_R2_04_a_budget_stop_in_the_unexplored_counts_is_named(self):
        from upms import discover
        w = word()
        self.put(f"{w} an event")
        self.build()
        _, root, _ = self.discover()
        native = discover.count

        def stopped(*args, **kwargs):
            kwargs["stop"] = lambda _refs=(): "work_budget"
            return native(*args, **kwargs)
        with patch.object(discover, "count", side_effect=stopped):
            _, narrowed, _ = self.search(query_text=w, filters={"kinds": ["event"]}, refines_plan=root["plan_ref"])
        skipped = narrowed["coverage"]["execution"]["skipped"]
        self.assertTrue(any(s["route"] == "unexplored" and s["reason"] == "work_budget" for s in skipped), skipped)
        left = narrowed["coverage"]["execution"]["unexplored"]
        self.assertTrue(all(c["size"]["status"] != "exact" for c in left["cells"]), left)

    def test_R2_05_a_narrowing_inside_a_filtered_root_and_utc_months(self):
        w = word()
        late = self.put(f"{w} late evening")
        self.dated(late, "2026-10-31T20:00:00-10:00")          # 2026-11-01 06:00 UTC
        self.put(f"{w} english")
        self.build()
        _, root, _ = self.discover(filters={"kinds": ["event"], "languages": ["en"],
                                            "time": {"from": "2026-10-01T00:00:00+00:00"}})
        months = {c["month"] for c in root["counts"]}
        self.assertIn("2026-11", months)
        _, narrowed, _ = self.search(query_text=w, filters={"languages": ["EN"]}, refines_plan=root["plan_ref"])
        # The root's kind and language filters hold inside the narrowing, and EN matches en (the
        # merge folds case, as the population does): nothing left out.
        self.assertEqual(narrowed["coverage"]["execution"]["unexplored"]["cells_total"], 0)

    def test_R2_05_unknown_structure_counts_spans_not_yet_indexed(self):
        self.put("An unindexed English note.")
        self.build(tier="A")                # its vectors are there: only the lexical index is missing
        _, result, _ = self.discover()
        self.assertEqual(result["unknown_structure"]["value"], 1)
        self.build()
        _, result, _ = self.discover()
        self.assertEqual(result["unknown_structure"]["value"], 0)

    def test_R2_06_a_discover_page_after_an_eligibility_change_is_refused_but_not_after_a_write(self):
        w = word()
        revisions = []
        for k in range(30):
            revision = self.put(f"{w} month {k}")
            self.dated(revision, f"20{20 + k // 12}-{k % 12 + 1:02d}-15T12:00:00+00:00")
            revisions.append(revision)
        _, first, _ = self.discover()
        token = first["continuation_token"]
        self.assertTrue(token)
        self.put(f"{w} written between pages")                  # a later commit does not refuse
        envelope, second, _ = self.discover(continuation_token=token)
        self.assertIsNone(envelope["error"], envelope)
        self.embargo(revisions[0])                               # an eligibility change does
        envelope, _, _ = self.discover(continuation_token=token)
        self.assertEqual(envelope["error"], {"error": "position_unsatisfied", "reason": "discover_projection_changed"})



class RepairsThree(SearchCase):
    """Repairs from the third Claude review of 11b (not independent): F-11B-R3-01 and -03, and
    F-I11AR2-01's rule in ``discover``'s coordination count. A tenant of its own, so the dated
    months below hold only these records."""

    discover = RepairsTwo.discover
    dated = RepairsTwo.dated

    def cell(self, narrowed, month, kind="event"):
        left = narrowed["coverage"]["execution"]["unexplored"]
        found = [c for c in left["cells"] if c["month"] == month and c["kind"] == kind]
        return found[0]["size"] if found else None

    def test_R3_01_a_narrowing_keeps_the_roots_filters_inside_its_cells(self):
        w = word()
        early = self.put(f"{w} early march")
        self.dated(early, "2019-03-05T12:00:00+00:00")        # outside the root's time
        late = self.put(f"{w} late march")
        self.dated(late, "2019-03-25T12:00:00+00:00")          # inside the root, outside the request
        self.build()
        _, root, _ = self.discover(filters={"time": {"from": "2019-03-15T00:00:00+00:00",
                                                     "to": "2019-03-31T23:59:59+00:00"}})
        _, narrowed, _ = self.search(query_text=w, filters={"time": {"to": "2019-03-20T00:00:00+00:00"}},
                                     refines_plan=root["plan_ref"])
        # Root March: the late record. Under the root's time and the request's, nothing: one left out.
        # Under the request's alone, the early record would count as pursued and hide it.
        self.assertEqual(self.cell(narrowed, "2019-03"), {"value": 1, "unit": "record", "status": "exact"})

    def test_R3_01_a_narrowing_takes_the_later_start_and_the_earlier_end(self):
        w = word()
        for day in (5, 15, 25):
            revision = self.put(f"{w} may {day}")
            self.dated(revision, f"2019-05-{day:02d}T12:00:00+00:00")
        self.build()
        _, root, _ = self.discover(filters={"time": {"from": "2019-05-01T00:00:00+00:00",
                                                     "to": "2019-05-31T23:59:59+00:00"}})
        _, narrowed, _ = self.search(query_text=w, filters={"time": {"from": "2019-05-10T00:00:00+00:00",
                                                                     "to": "2019-05-20T00:00:00+00:00"}},
                                     refines_plan=root["plan_ref"])
        # Only the 15th is pursued: the 5th and the 25th are left out.
        self.assertEqual(self.cell(narrowed, "2019-05"), {"value": 2, "unit": "record", "status": "exact"})

    def test_R3_01_months_are_utc_months(self):
        from datetime import datetime, timedelta, timezone
        from upms import discover
        # 21:00 on 31 July at UTC-6 is 03:00 on 1 August in UTC, and the reverse east of UTC.
        self.assertEqual(discover._month(datetime(2019, 7, 31, 21, tzinfo=timezone(timedelta(hours=-6)))), "2019-08")
        self.assertEqual(discover._month(datetime(2019, 8, 1, 2, tzinfo=timezone(timedelta(hours=5)))), "2019-07")

    def test_R3_01_a_partly_stopped_narrowed_count_keeps_its_counted_cells(self):
        from upms import discover
        w = word()
        event = self.put(f"{w} september note")
        self.dated(event, "2019-09-10T12:00:00+00:00")
        made = self.create(key=f"label {w}", kind="commitment", value=f"the {w} september commitment")
        self.dated(made["revision_id"], "2019-09-12T12:00:00+00:00", table="coordination")
        self.build()
        window = {"time": {"from": "2019-09-01T00:00:00+00:00", "to": "2019-09-30T23:59:59+00:00"}}
        _, root, _ = self.discover(filters=window)
        native = discover._coordination

        def stopped(*args, visit, **kwargs):
            # Both filters have been checked for the first coordination record when the cap expires.
            called = []

            def counted(scope, month, matched):
                called.append(matched)
                visit(scope, month, matched)

            native(*args, visit=counted, **kwargs)
            self.assertTrue(any(called))
            return [], "work_budget"

        with patch.object(discover, "_coordination", side_effect=stopped):
            _, narrowed, _ = self.search(query_text=w, refines_plan=root["plan_ref"])
        zero = {"value": 0, "unit": "record", "status": "lower_bound"}
        self.assertEqual(self.cell(narrowed, "2019-09"), zero)
        self.assertEqual(self.cell(narrowed, "2019-09", "coordination"), zero)

    def test_R3_03_past_the_listed_cells_both_counts_are_offered(self):
        w = word()
        for k in range(8):
            revision = self.put(f"{w} month {k}")
            self.dated(revision, f"2018-{k + 1:02d}-15T12:00:00+00:00")
        self.build()
        window = {"time": {"from": "2018-01-01T00:00:00+00:00", "to": "2018-12-31T23:59:59+00:00"}}
        _, root, _ = self.discover(filters=window)
        _, narrowed, _ = self.search(query_text=w, filters={"languages": ["de"]}, refines_plan=root["plan_ref"])
        calls = narrowed["coverage"]["execution"]["unexplored"]["next_calls"]
        self.assertEqual([c["args"]["filters"] for c in calls],
                         [root["filters"], {**root["filters"], "languages": ["de"]}])


class RepairsThreeHidden(SearchCase):
    """F-I11AR2-01's rule in ``discover``: a tenant of its own, since it adds 257 coordination records."""

    discover = RepairsTwo.discover

    def stopped_counts(self, readable):
        from upms import discover
        now = [0.0]
        fake = type("Clock", (), {"monotonic": staticmethod(lambda: now[0])})
        native = discover.authz.readable_revisions

        def judged(conn, caller, revisions, *args):
            if readable in revisions:
                now[0] = 10 ** 6     # the deadline passes at the batch of the readable record, nowhere else
            return native(conn, caller, revisions, *args)
        with patch.object(discover, "time", fake), patch.object(discover.authz, "readable_revisions", judged):
            _, result, _ = self.discover(filters={"kinds": ["coordination"]})
        return result["counts"], result["coverage"]["execution"]

    def test_F_I11AR2_01_trailing_hidden_rows_leave_a_stopped_count_unchanged(self):
        w = word()
        readable = self.create(key=f"label {w}", kind="commitment", value=f"deliver the {w} report")
        without = self.stopped_counts(readable["revision_id"])
        for k in range(256):
            hidden = self.create(self.owner, key=f"hidden {w} {k}", kind="commitment", value=f"hidden {k}")
            self.embargo(hidden["revision_id"])
        with_hidden = self.stopped_counts(readable["revision_id"])
        self.assertEqual(without, with_hidden)
        self.assertEqual(without[1]["status"], "budget_limited", without)


class RepairsThreeSearch(SearchCase):
    """The search-side repairs of the third Claude review of 11b (not independent), after 11a was
    merged (D-189): F-11B-R3-01 items 3 and 5, F-11B-R3-04 and F-11B-R3-06."""

    discover = RepairsTwo.discover
    dated = RepairsTwo.dated

    def narrowed_after(self, spent, share):
        """A narrowing whose ``execute`` reports ``spent`` seconds of engine time, and whose counts have
        ``share`` of the engine cap for themselves."""
        from upms import search as search_module
        w = word()
        self.put(f"{w} an event")
        self.build()
        self.build(tier="A")             # the similarity tier too, so the search itself is complete
        _, root, _ = self.discover()
        native = search_module.execute

        def timed(*args, **kwargs):
            outcome = native(*args, **kwargs)
            outcome.elapsed = spent
            return outcome
        with patch.object(search_module, "execute", side_effect=timed), \
                patch.object(search_module, "UNEXPLORED_SHARE", share):
            return self.search(query_text=w, filters={"kinds": ["event"]}, refines_plan=root["plan_ref"])

    def test_R3_01_the_unexplored_counts_get_only_the_engine_time_the_search_left(self):
        # Beyond their share (none here; F-FS7-02) the counts have only what the search left. It spent the
        # class's whole cap: they stop at once (F-11B-R2-03), and the stop is reported as R3-04 asks:
        # status, every field, the search's own coverage kept.
        envelope, narrowed, text = self.narrowed_after(1e6, share=0)
        execution = narrowed["coverage"]["execution"]
        self.assertEqual(execution["unexplored"]["status"], "budget_limited")
        stops = [s for s in execution["skipped"] if s["route"] == "unexplored"]
        self.assertEqual({s["part"] for s in stops}, {"root counts", "narrowed counts"})
        for part in stops:
            self.assertEqual(set(part), {"route", "scope", "part", "spans", "parts", "records", "chunks", "candidates",
                                         "reason"})
            self.assertIsNone(part["parts"])
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertEqual(execution["evaluated"]["status"], "exact")      # the search evaluated everything
        self.assertNotIn("work_budget", execution["events"])           # the search's own events
        self.assertNotIn("work_budget", narrowed["budget"]["omissions"])
        self.assertIn("counts budget_limited", text)

    def test_R3_04_unstopped_counts_are_complete(self):
        # Counted within their share, whatever the search spent; or, past it, in the time the search left.
        for spent, share in ((1e6, 0.25), (0.0, 0)):
            with self.subTest(spent=spent, share=share):
                envelope, narrowed, _ = self.narrowed_after(spent, share)
                execution = narrowed["coverage"]["execution"]
                self.assertEqual(execution["unexplored"]["status"], "complete")
                self.assertEqual(envelope["status"], "complete")
                self.assertEqual(execution["evaluated"]["status"], "exact")

    def test_FS7_02_a_search_that_uses_its_whole_budget_still_states_the_unexplored_sizes(self):
        """D4 §10.7: the final answer lists the unexplored parts with their sizes. The search's own clock
        passes its deadline once the population is fixed, before any route runs."""
        from types import SimpleNamespace
        from upms import search as search_module
        w = word()
        for month, records in (("2016-10", 3), ("2016-11", 4), ("2016-12", 2)):
            for k in range(records):
                self.dated(self.put(f"{w} {month} {k}"), f"{month}-10T09:00:00+00:00")
        _, root, _ = self.discover(filters={"time": {"from": "2016-10-01T00:00:00+00:00",
                                                     "to": "2016-12-31T00:00:00+00:00"}})
        clock, population = [0.0], search_module.index.Snapshot

        def slow(*args, **kwargs):
            snapshot = population(*args, **kwargs)
            clock[0] = 1e6
            return snapshot
        with patch.object(search_module, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                patch.object(search_module, "index", SimpleNamespace(**{**vars(search_module.index), "Snapshot": slow})):
            envelope, narrowed, _ = self.search(query_text=w, refines_plan=root["plan_ref"],
                                                filters={"time": {"from": "2016-12-01T00:00:00+00:00"}})
        execution = narrowed["coverage"]["execution"]
        self.assertIn("work_budget", execution["events"])
        self.assertEqual(envelope["status"], "budget_limited")            # the search's own stop
        self.assertEqual({c["month"]: c["size"] for c in execution["unexplored"]["cells"]},
                         {"2016-10": {"value": 3, "unit": "record", "status": "exact"},
                          "2016-11": {"value": 4, "unit": "record", "status": "exact"}})
        self.assertEqual(execution["unexplored"]["status"], "complete")
        self.assertFalse([s for s in execution["skipped"] if s["route"] == "unexplored"])

    def test_F54_a_record_of_several_spans_counts_once_and_by_any_of_its_spans(self):
        """D1 F-54, D4 §10.7: sizes are counts of records. Each span is read in a batch of its own here."""
        from upms import discover
        w = word()
        for spans in ((("English ", "en"), ("Deutsch ", "de"), ("noch mehr", "de")),
                      (("English ", "en"), ("and more", "en"))):
            text = f"{w} " + "".join(part for part, _ in spans)
            pieces = [(f"{w} " + spans[0][0], spans[0][1], "Latn"), *((part, lang, "Latn") for part, lang in spans[1:])]
            self.dated(self.put(text, pieces), "2016-05-10T09:00:00+00:00")
        self.build()
        _, root, _ = self.discover(filters={"time": {"from": "2016-05-01T00:00:00+00:00",
                                                     "to": "2016-05-31T00:00:00+00:00"}})
        with patch.object(discover._CountConnection, "batch_size", return_value=1):
            _, narrowed, _ = self.search(query_text=w, refines_plan=root["plan_ref"], filters={"languages": ["de"]})
        # Of the two records, the one without German text is left out.
        self.assertEqual([(c["month"], c["size"]) for c in narrowed["coverage"]["execution"]["unexplored"]["cells"]],
                         [("2016-05", {"value": 1, "unit": "record", "status": "exact"})])

    def test_P13_setup_consumes_the_same_build_cap(self):
        from upms import search as engine
        term = word()
        self.put(f"{term} record")
        self.build()
        _, root, _ = self.discover()
        now, observed = [1000.0], []
        access, execute = engine._release_access, engine.execute

        def slow_access(*args, **kwargs):
            rows = access(*args, **kwargs)
            now[0] += 0.3
            return rows

        def measured(*args, **kwargs):
            observed.append(kwargs["metadata_deadline"] - now[0])
            return execute(*args, **kwargs)

        with patch.object(engine, "_release_access", slow_access), patch.object(
                engine, "accounting_clock", side_effect=lambda: now[0]), patch.object(
                engine, "WORK_BUDGET", 1.0), patch.object(engine, "execute", measured):
            env, result, _ = self.search(query_text=term, refines_plan=root["plan_ref"])
        self.assertIsNotNone(result, env)
        self.assertTrue(observed)
        self.assertLessEqual(observed[0], 0.701)

    def test_P13_native_count_timeout_preserves_the_search_snapshot(self):
        import time
        from upms import discover, search as engine
        term = word()
        ref = self.put(f"{term} exact")
        self.build()
        _, root, _ = self.discover()
        elapsed = []
        native = discover.readable_scopes

        def slow(conn, tenant, caller):
            if isinstance(conn, discover._CountConnection):
                start = time.monotonic()
                try:
                    conn.execute("SELECT pg_sleep(20)")
                finally:
                    elapsed.append(time.monotonic() - start)
            return native(conn, tenant, caller)

        with patch.object(discover, "readable_scopes", slow), patch.object(engine, "WORK_BUDGET", 3.0), \
                patch.object(engine, "UNEXPLORED_SHARE", 0.2 / 3.0):
            env, result, _ = self.search(query_text=term, refines_plan=root["plan_ref"])
        self.assertIsNotNone(result, env)
        self.assertTrue(elapsed)
        self.assertLess(elapsed[0], 1.5)        # 0.2 s are given; a loaded machine may take longer to cancel
        self.assertIn(ref, result["groups"]["exact"])
        left = result["coverage"]["execution"]["unexplored"]
        self.assertTrue(left["cells"])
        for row in left["cells"] + left["by_scope_kind"]:
            self.assertEqual(row["size"], {"value": None, "unit": "record", "status": "unknown"})
        self.assertEqual(result["coverage"]["execution"]["unexplored"]["status"], "budget_limited")

    def test_FS7_02_the_counts_and_the_search_share_one_engine_cap(self):
        """D4 §§10.3 step 7, 10.6: one cap bounds the build. Counts that never end take their share and no
        more, the search gets the rest, and only time that it leaves goes to the counts again."""
        from types import SimpleNamespace
        from upms import discover, search as search_module
        w = word()
        self.put(f"{w} an event")
        self.build()
        _, root, _ = self.discover()
        cap = 2.0
        native, execute = discover.unexplored, search_module.execute
        for spent, again in ((1.5, False), (1.2, False), (0.1, True)):
            clock, given, searched = [1000.0], [], []

            def endless(*args, stop, **kwargs):
                began = clock[0]
                while stop() is None and clock[0] < began + 10 * cap:
                    clock[0] += 0.01
                given.append(clock[0] - began)
                return native(*args, stop=stop, **kwargs)

            def timed(*args, **kwargs):
                searched.append(min(kwargs["budget"], kwargs["metadata_deadline"] - clock[0]))
                outcome = execute(*args, **kwargs)
                clock[0] += spent
                outcome.elapsed = spent
                return outcome
            with self.subTest(spent=spent), \
                    patch.object(search_module, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                    patch.object(search_module, "accounting_clock", lambda: clock[0]), \
                    patch.object(search_module, "WORK_BUDGET", cap), \
                    patch.object(discover, "unexplored", endless), patch.object(search_module, "execute", timed):
                envelope, narrowed, _ = self.search(query_text=w, filters={"kinds": ["event"]},
                                                    refines_plan=root["plan_ref"])
                share = search_module.UNEXPLORED_SHARE * cap
                self.assertAlmostEqual(given[0], share, delta=0.02)
                self.assertAlmostEqual(searched[0], cap - given[0], delta=0.001)
                self.assertEqual(len(given), 2 if again else 1)
                self.assertLessEqual(clock[0] - 1000.0, max(cap, share + spent) + 0.03)
                self.assertEqual((envelope["status"], narrowed["coverage"]["execution"]["unexplored"]["status"]),
                                 ("budget_limited", "budget_limited"))

    def test_R3_01_a_write_between_pages_leaves_the_unexplored_size_unchanged(self):
        w = word()
        for k in range(3):
            self.dated(self.put(f"{w} october {k}"), "2017-10-10T09:00:00+00:00")
        for k in range(4):
            self.dated(self.put(f"{w} november {k}"), "2017-11-10T09:00:00+00:00")
        self.build()
        _, root, _ = self.discover(filters={"time": {"from": "2017-10-01T00:00:00+00:00",
                                                     "to": "2017-11-30T23:59:59+00:00"}})
        _, first, _ = self.search(query_text=w, page_size=2, filters={"time": {"from": "2017-11-01T00:00:00+00:00"}},
                                  refines_plan=root["plan_ref"])
        october = lambda r: [c["size"] for c in r["coverage"]["execution"]["unexplored"]["cells"]
                             if c["month"] == "2017-10" and c["kind"] == "event"]
        self.assertEqual(october(first), [{"value": 3, "unit": "record", "status": "exact"}])
        # A record committed into the left-out cell after the first page: later pages count to
        # the first page's position, so the size stays (bound=outcome.position).
        self.dated(self.put(f"unrelated {word()} october"), "2017-10-20T09:00:00+00:00")
        _, second, _ = self.search(query_text="ignored", continuation_token=first["continuation_token"])
        self.assertEqual(october(second), october(first))

    LATE = "scope-readable-late"

    def late_scope(self, module, *, first_native=False):
        """A scope readable when the answer is built but outside the held right: F-11B-R3-06's
        window. Slice 1a-core has one scope per tenant, so the scope is a name only; a count that
        honours the held set never reaches it."""
        from upms import reads
        native, calls = reads.readable_scopes, []

        def readable(*args, **kwargs):
            calls.append(1)
            scopes = native(*args, **kwargs)
            return scopes if first_native and len(calls) == 1 else scopes + [self.LATE]
        return patch.object(module, "readable_scopes", side_effect=readable)

    def test_R3_06_discover_counts_only_the_scopes_its_right_holds(self):
        from upms import discover
        self.put(f"{word()} a note")
        with self.late_scope(discover, first_native=True):        # the pre-check is the first call
            envelope, held, _ = self.discover()
        self.assertIsNotNone(held, envelope)
        self.assertNotIn(self.LATE, held["coverage"]["execution"]["scopes"])
        self.assertEqual(held["coverage"]["execution"]["scopes"], [self.ids["scope"]])

    def test_R3_06_search_counts_only_the_scopes_its_right_holds(self):
        from upms import search as search_module
        w = word()
        self.put(f"{w} a note")
        self.build()
        native = search_module._scopes_of
        with self.late_scope(search_module), \
                patch.object(search_module, "_scopes_of", side_effect=lambda committer, caller: [
                    s for s in native(committer, caller) if s != self.LATE]):
            envelope, held, _ = self.search(query_text=w)
        self.assertIsNotNone(held, envelope)
        self.assertEqual(held["effective_scope"], [self.ids["scope"]])
        self.assertTrue(held["groups"]["exact"])


class RepairsFour(SearchCase):
    """The repairs of the fourth Claude review of 11b (not independent): F-11B-R4-01 (every call
    `discover` or a narrowing's unexplored part offers keeps the task, D4 0.58 §10.3), F-11B-R4-02
    (discover's recovery) and F-11B-R4-03 (the unexplored counts' own ``within``)."""

    discover = RepairsTwo.discover
    dated = RepairsTwo.dated
    late_scope = RepairsThreeSearch.late_scope
    LATE = RepairsThreeSearch.LATE

    def task_key(self, envelope):
        row, = self.sql("SELECT task_key FROM canonical.release WHERE release_id = %s",
                        (envelope["release_record_ref"],))
        return row[0]

    def months(self, n):
        w = word()
        for k in range(n):
            self.dated(self.put(f"{w} month {k}"), f"20{20 + k // 12}-{k % 12 + 1:02d}-15T12:00:00+00:00")
        return w

    def test_R4_01_discover_offers_its_template_and_continuation_with_the_task(self):
        from upms.ids import new_id
        self.months(30)
        task = new_id()
        envelope, page, _ = self.discover(task_ref=task)
        self.assertIsNotNone(page, envelope)
        self.assertTrue(page["continuation_token"])                 # a cut page (T17)
        template, = page["next_calls"]
        self.assertEqual(template["args"], {"refines_plan": page["plan_ref"], "task_ref": task})
        # The continuation call keeps the task where the envelope holds it; else it is counted as
        # dropped and the token stays in the result (D4 0.58 §10.3 step 9).
        calls = [c for c in envelope["next_calls"] if "continuation_token" in c.get("args", {})]
        if calls:
            self.assertEqual(calls[0]["args"]["task_ref"], task)
        else:
            self.assertGreaterEqual(envelope.get("next_calls_omitted", 0), 1, envelope)
        followed, second, _ = self.discover(continuation_token=page["continuation_token"], task_ref=task)
        self.assertIsNotNone(second, followed)
        self.assertEqual(self.task_key(followed), self.task_key(envelope))
        self.assertNotEqual(self.task_key(followed), "default")

    def test_R4_01_a_recovery_keeps_the_task(self):
        from upms.ids import new_id
        self.months(1)
        task = new_id()
        reference, _, _ = self.discover(task_ref=task)
        envelope, result, _ = self.discover(task_ref=task, max_content=1)
        self.assertIsNone(result)
        call, = envelope["next_calls"]
        self.assertEqual(call["tool"], "upms_discover")
        need = call["estimated_content_ref"]
        # The page is assembled again with new identities: the call allows the re-issue margin (R-36),
        # and names the recorded plan rather than copying its filters (F-I11B-01).
        self.assertEqual(set(call["args"]), {"plan_ref", "max_content", "task_ref"})
        self.assertEqual((call["args"]["max_content"], call["args"]["task_ref"]),
                         (need + search.reissue_margin(need), task))
        followed, page, _ = self.discover(**call["args"])
        self.assertIsNotNone(page, followed)
        self.assertEqual(self.task_key(followed), self.task_key(reference))
        self.assertNotEqual(self.task_key(followed), "default")

        zero, result, _ = self.discover(task_ref=task, max_content=0)
        self.assertIsNone(result)
        call, = zero["next_calls"]
        self.assertEqual(call["args"]["max_content"], zero["bounds"]["class_limit"])
        self.assertEqual(call["args"]["task_ref"], task)
        followed, page, _ = self.discover(**call["args"])
        self.assertIsNotNone(page, followed)

    def test_R4_02_a_page_the_task_allowance_cannot_hold_is_the_owners_escalation(self):
        from upms.ids import new_id
        self.months(1)
        # An allowance below any one-cell page (the class's records share one tenant).
        with patch.object(self.inst.delivery, "initial_allowance", 50):
            envelope, result, _ = self.discover(task_ref=new_id())
        self.assertIsNone(result)
        self.assertEqual(envelope["status"], "budget_limited")
        call, = envelope["next_calls"]
        self.assertEqual(call["call"], "escalate", call)

    def test_R4_02_a_page_over_the_class_limit_offers_no_call(self):
        from upms.ids import new_id
        self.months(1)
        # A one-cell page over orientation's limit: no executable call exists, since discover has
        # one class. Bounded filters (D-194) no longer reach it, so the limit is lowered here.
        with patch.dict(search.CLASS_CAPS, {"orientation": (0.2, 2_000, 200)}):
            envelope, result, _ = self.discover(task_ref=new_id(), max_content=1)
        self.assertIsNone(result)
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertEqual(envelope["next_calls"], [])
        self.assertEqual(envelope["recovery_unavailable"], {"reason": "page_over_limits"})
        self.assertFalse(envelope.get("next_calls_omitted"), envelope)

    def test_R4_01_a_narrowings_unexplored_calls_keep_the_task(self):
        from upms.ids import new_id
        w = word()
        for k in range(8):
            self.dated(self.put(f"{w} month {k}"), f"2018-{k + 1:02d}-15T12:00:00+00:00")
        self.build()
        _, root, _ = self.discover()
        task = new_id()
        _, narrowed, _ = self.search(query_text=w, filters={"languages": ["de"]}, refines_plan=root["plan_ref"],
                                     task_ref=task)
        calls = narrowed["coverage"]["execution"]["unexplored"]["next_calls"]
        self.assertEqual(len(calls), 2)
        self.assertEqual([c["args"]["task_ref"] for c in calls], [task, task])

    def test_R4_03_a_narrowings_unexplored_counts_stay_within_the_held_right(self):
        from upms import discover as discover_module, search as search_module
        w = word()
        self.put(f"{w} an event")
        self.build()
        _, root, _ = self.discover()
        native_count, within = discover_module.count, []

        def counted(*args, **kwargs):
            within.append(kwargs.get("within"))
            return native_count(*args, **kwargs)
        native = search_module._scopes_of
        with self.late_scope(search_module), \
                patch.object(search_module, "_scopes_of", side_effect=lambda committer, caller: [
                    s for s in native(committer, caller) if s != self.LATE]), \
                patch.object(discover_module, "count", side_effect=counted):
            envelope, narrowed, _ = self.search(query_text=w, filters={"kinds": ["event"]},
                                                refines_plan=root["plan_ref"])
        self.assertIsNotNone(narrowed, envelope)
        # One traversal serves both counts inside the held right.
        self.assertEqual(within, [frozenset([self.ids["scope"]])])


class RepairsAstraOne(SearchCase):
    """The repairs of Astra's independent round one of 11b: F-I11B-01 (a recovery that fits the
    envelope whatever the filters), F-I11B-02 (unknown structure counts what the served version
    excluded) and F-I11B-03 (the count checks its deadline while counting and on every path)."""

    discover = Discover.discover            # takes another session's connection
    months = RepairsFour.months
    dated = RepairsTwo.dated

    def at_bound(self, unit):
        from upms import delivery
        task = unit
        while delivery.task_ref_fits(self.sizer, task + unit) and len(task) < 128:
            task += unit
        return task

    def test_I11B_01_a_recovery_fits_the_envelope_whatever_the_filters(self):
        self.months(1)
        filters = OwnerD193D194.at_filter_bound(self)
        task = self.at_bound("\U0001f9ec")
        complete, page, _ = self.discover(filters=filters, task_ref=task)
        self.assertIsNotNone(page, complete)                  # the page itself fits orientation
        envelope, result, _ = self.discover(filters=filters, task_ref=task, max_content=1)
        self.assertIsNone(result)
        self.assertFalse(envelope.get("next_calls_omitted"), envelope)
        call, = envelope["next_calls"]
        self.assertEqual((call["tool"], set(call["args"])), ("upms_discover", {"plan_ref", "max_content", "task_ref"}))
        followed, again, _ = self.discover(**call["args"])
        self.assertIsNotNone(again, followed)
        self.assertEqual(again["filters"], page["filters"])   # the recorded plan's filters
        self.assertNotEqual(again["plan_ref"], call["args"]["plan_ref"])   # counted afresh
        # The new plan records the plan it re-issues, as a search re-issue does (Astra round two).
        fields, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (again["plan_ref"],))[0]
        self.assertEqual(fields["reissue_of"], call["args"]["plan_ref"])

    def test_I11B_01_a_plan_reference_names_a_discover_plan_of_the_session_by_itself(self):
        from upms.ids import new_id
        self.months(1)
        w = word()
        self.put(f"{w} a note")
        self.build()
        _, page, _ = self.discover()
        _, found, _ = self.search(query_text=w)
        other = self.session()
        for conn, args in ((None, {"plan_ref": new_id()}), (None, {"plan_ref": found["plan_ref"]}),
                           (None, {"plan_ref": "not an id"}), (other, {"plan_ref": page["plan_ref"]}),
                           (None, {"plan_ref": page["plan_ref"], "filters": {}}),
                           (None, {"plan_ref": page["plan_ref"], "filters": {"bogus": []}}),
                           (None, {"plan_ref": new_id(), "filters": {"bogus": []}}),
                           (None, {"plan_ref": page["plan_ref"], "continuation_token": "x"})):
            with self.subTest(conn=conn is not None, args=args):
                envelope, _, _ = self.discover(conn, **args)
                self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": "plan_ref"})
        # The session's own plan is re-issued.
        self.assertIsNotNone(self.discover(plan_ref=page["plan_ref"])[1])

    @unittest.skipUnless(MODEL_DIR, NO_MODEL)
    def test_I11B_02_a_record_the_served_version_excluded_is_unknown_structure(self):
        revision = self.put(f"{word()} a note the model cannot embed")
        self.build()
        self.build(tier="A")
        before = self.discover()[1]["unknown_structure"]
        spans = self.sql("SELECT count(*) FROM canonical.span WHERE revision_id = %s", (revision,))[0][0]
        self.sql("INSERT INTO serving.a_unprocessed (tenant_id, scope_id, embedding_version, revision_id, reason)"
                 " VALUES (%s, %s, %s, %s, 'embedding_input_too_long')",
                 (self.tenant, self.scope, embedding.served(self.tenant).identity, revision))
        after = self.discover()[1]["unknown_structure"]
        # Below every published watermark, yet not embedded: its spans are unknown structure.
        self.assertEqual(after["value"] - before["value"], spans)
        self.assertEqual(after["status"], "exact")

    def crossing(self, repeat=1):
        """A discover whose clock passes the deadline while its events are counted."""
        from upms import discover as discover_module, search as search_module
        now = [0.0]
        native_count, native_filter = discover_module.count, search_module._filter_spans

        def counted(*args, **kwargs):
            return native_count(*args, clock=lambda: now[0], **kwargs)

        def population(*args, **kwargs):
            spans = native_filter(*args, **kwargs)
            if spans:
                now[0] = 1e6                 # the work of counting them takes the budget (any cap)
            return tuple(spans) * repeat
        with patch.object(discover_module, "count", side_effect=counted), \
                patch.object(search_module, "_filter_spans", side_effect=population):
            return self.discover(filters={"kinds": ["event"]})

    def test_I11B_03_an_event_only_count_past_its_deadline_is_budget_limited(self):
        self.months(1)
        envelope, page, _ = self.crossing()
        self.assertIsNotNone(page, envelope)
        execution = page["coverage"]["execution"]
        self.assertEqual(execution["status"], "budget_limited")
        self.assertIn({"scope": None, "part": "counts", "parts": None, "reason": "work_budget"},
                      execution["skipped"])
        self.assertEqual(page["unknown_structure"]["status"], "lower_bound")

    def test_I11B_03_the_count_checks_its_deadline_while_counting(self):
        self.months(1)
        envelope, page, _ = self.crossing(repeat=300)
        self.assertIsNotNone(page, envelope)
        # Stopped inside the scope's span loop, at the 256th span: named with its scope.
        self.assertIn({"scope": self.scope, "part": "counts", "parts": None, "reason": "work_budget"},
                      page["coverage"]["execution"]["skipped"])


class OwnerD193D194(SearchCase):
    """The owner's decisions on increment 11b (D-193, D-194; D4 0.59 §10.7, evidence Q3-8):
    ``discover``'s filters are bounded at 256 reference tokens as echoed, refused beyond as
    ``plan_invalid{reason: filters}``; a narrowing offers its merged-filter call only within the
    bound; and the recovery judges the task allowance first, within the re-issue margin."""

    discover = Discover.discover
    months = RepairsFour.months
    dated = RepairsTwo.dated

    def at_filter_bound(self, base=("direct_entry",), name="channels", room=None):
        """The longest list of distinct strings after ``base`` whose filters fit the bound, beside
        ``room``, filters the measure includes but the result leaves out."""
        from upms import discover as discover_module
        from upms.ids import new_id
        values = sorted(base)
        for _ in range(64):                             # a list holds at most 64 entries
            more = sorted(values + [new_id()])          # as normalized: sorted and distinct
            if not discover_module.filters_fit(self.sizer, {**(room or {}), name: more}):
                break
            values = more
        else:
            self.fail("64 entries never reached the filter bound")
        return {name: values}

    def plans(self):
        return self.sql("SELECT count(*) FROM canonical.plan")[0][0]

    LIMIT = 256          # D-194's bound, fixed here rather than read from the code under test

    def exact(self, tokens):
        """A raw filter object with duplicates and escaped text whose normalized JSON (sorted, distinct,
        compact, unescaped Unicode) measures exactly ``tokens`` pinned reference tokens, built and
        measured by the test itself (F-I11BR3-04)."""
        for k in range(400):
            pad = 'q"\\\t' + " x" * k                 # a quote, a backslash and a tab, escaped in JSON
            normalized = {"channels": sorted({"direct_entry", pad})}
            text = json.dumps(normalized, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            if self.sizer.count(text) == tokens:
                return {"channels": [pad, "direct_entry", pad, "direct_entry"]}, normalized
        self.fail(f"no fixture of exactly {tokens} tokens")

    def test_D194_filters_at_the_bound_run_and_over_it_are_refused_before_the_operation(self):
        from upms.ids import new_id
        self.months(1)
        at, normalized = self.exact(self.LIMIT)
        over, _ = self.exact(self.LIMIT + 1)
        envelope, page, _ = self.discover(filters=at)
        self.assertIsNotNone(page, envelope)
        self.assertEqual(page["filters"], normalized)         # echoed as normalized: duplicates gone
        before = self.plans()
        envelope, page, _ = self.discover(filters=over)
        self.assertIsNone(page)
        self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": "filters"})
        self.assertEqual(self.plans(), before)            # refused before the operation runs
        # plan_ref is judged first, beside filters over the bound too (D-193).
        envelope, _, _ = self.discover(plan_ref=new_id(), filters=over)
        self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": "plan_ref"})

    def test_D194_a_narrowing_offers_the_merged_filter_call_only_within_the_bound(self):
        from upms import discover as discover_module
        from upms.ids import new_id
        w = word()
        for k in range(8):
            self.dated(self.put(f"{w} month {k}"), f"2018-{k + 1:02d}-15T12:00:00+00:00")
        self.build()
        small = {"languages": ["de"]}
        large = {"languages": ["de"] + [new_id() for _ in range(6)]}
        _, root, _ = self.discover(filters=self.at_filter_bound(room=small))
        self.assertIsNotNone(root)
        # Merged with the root's: the small narrowing within the bound, both calls; the large one
        # over it, the root's call only.
        self.assertTrue(discover_module.filters_fit(self.sizer, discover_module.merge(root["filters"], small)))
        self.assertFalse(discover_module.filters_fit(self.sizer, discover_module.merge(root["filters"], large)))
        for filters, expected in ((small, 2), (large, 1)):
            with self.subTest(filters=filters):
                _, narrowed, _ = self.search(query_text=w, filters=filters, refines_plan=root["plan_ref"])
                left = narrowed["coverage"]["execution"]["unexplored"]
                self.assertGreater(left["cells_total"], len(left["cells"]))
                calls = left["next_calls"]
                self.assertEqual(len(calls), expected, calls)
                self.assertEqual(calls[0]["args"]["filters"], root["filters"])
                for call in calls[1:]:              # the narrowing's filters inside the root's
                    self.assertEqual(call["args"]["filters"], {**root["filters"], **filters})
                for call in calls:
                    self.assertTrue(discover_module.filters_fit(self.sizer, call["args"]["filters"]))

    def test_D193_within_the_re_issue_margin_the_allowance_is_the_owners_escalation(self):
        from upms.ids import new_id
        self.months(1)
        envelope, _, _ = self.discover(task_ref=new_id(), max_content=1)
        call, = envelope["next_calls"]
        need = call["estimated_content_ref"]
        margin = search.reissue_margin(need)
        # Midway between the one-cell page and that plus the margin, so the page's variation between
        # builds (a few tokens, R-36) reaches neither edge: the escalation; well above: the re-issue.
        for allowance, kind in ((need + margin // 2, "escalate"), (need + margin + 64, "upms_discover")):
            with self.subTest(allowance=allowance):
                with patch.object(self.inst.delivery, "initial_allowance", allowance):
                    envelope, result, _ = self.discover(task_ref=new_id(), max_content=1)
                self.assertIsNone(result)
                call, = envelope["next_calls"]
                self.assertEqual(call.get("call") or call.get("tool"), kind, call)


class RepairsAstraThree(SearchCase):
    """The repairs of Astra's independent round three (D4 0.59, evidence 1.61, 11b at 304c527):
    F-I11BR3-01 (the allowance is judged before the class's limit clips the call), F-I11BR3-02
    (a stored plan's filters are judged again, and no offered call carries filters over the bound)
    and F-I11BR3-03 (a re-issue counts afresh, under current eligibility, charged to its own task)."""

    discover = Discover.discover
    months = RepairsFour.months
    dated = RepairsTwo.dated
    task_key = RepairsFour.task_key

    def test_I11BR3_01_the_allowance_is_judged_before_the_class_limit_clips(self):
        from upms import discover as discover_module
        recovery = discover_module._recovery
        # Astra's two cases: a page near the class's limit and one over it, each with an allowance
        # that cannot hold the page plus the margin, are the owner's escalation.
        for need, remaining in ((1490, 1500), (1600, 1550)):
            with self.subTest(need=need, remaining=remaining):
                call, = recovery(need, 1500, 1, remaining, "p", {})
                self.assertEqual(call["call"], "escalate")
        # With room in the allowance: over the class's limit, no call; near it, the re-issue asks
        # for no more than the limit; below it, the page plus the margin.
        self.assertEqual(recovery(1600, 1500, 1, 10 ** 6, "p", {}), [])
        call, = recovery(1490, 1500, 1, 10 ** 6, "p", {})
        self.assertEqual(call["args"]["max_content"], 1500)
        call, = recovery(100, 1500, 1, 10 ** 6, "p", {})
        self.assertEqual(call["args"]["max_content"], 100 + search.reissue_margin(100))

    def oversized(self, plan_id):
        """Store filters over the bound in a recorded plan, as a plan recorded before D-194 holds them."""
        big = {"channels": ["direct_entry", " x" * 300]}
        self.sql("UPDATE canonical.plan SET fields = jsonb_set(fields, '{filters}', %s::jsonb) WHERE plan_id = %s",
                 (json.dumps(big), plan_id))

    def test_I11BR3_02_a_stored_plan_over_the_bound_is_refused_and_never_offered(self):
        w = word()
        for k in range(30):
            self.dated(self.put(f"{w} month {k}"), f"20{20 + k // 12}-{k % 12 + 1:02d}-15T12:00:00+00:00")
        self.build()
        _, first, _ = self.discover()
        token = first["continuation_token"]
        self.assertTrue(token)
        self.oversized(first["plan_ref"])
        for args in ({"plan_ref": first["plan_ref"]}, {"continuation_token": token}):
            with self.subTest(args=list(args)):
                envelope, page, _ = self.discover(**args)
                self.assertIsNone(page)
                self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": "filters"})
        # A narrowing of it still counts what it leaves out, but offers no call over the bound.
        _, narrowed, _ = self.search(query_text=w, filters={"languages": ["de"]}, refines_plan=first["plan_ref"])
        left = narrowed["coverage"]["execution"]["unexplored"]
        self.assertGreater(left["cells_total"], len(left["cells"]))
        self.assertEqual(left["next_calls"], [])

    def total(self, page):
        return sum(r["count"]["value"] for r in page["counts"])

    def test_I11BR3_03_a_reissue_counts_what_was_committed_since_and_drops_what_became_ineligible(self):
        w = word()
        kept = self.put(f"{w} kept")
        self.dated(kept, "2016-03-15T12:00:00+00:00")
        window = {"time": {"from": "2016-03-01T00:00:00+00:00", "to": "2016-03-31T23:59:59+00:00"}}
        _, page, _ = self.discover(filters=window)
        self.assertEqual(self.total(page), 1)
        later = self.put(f"{w} later")
        self.dated(later, "2016-03-20T12:00:00+00:00")
        _, again, _ = self.discover(plan_ref=page["plan_ref"])
        self.assertEqual(self.total(again), 2)                 # the current snapshot, not the plan's
        self.embargo(kept)
        _, third, _ = self.discover(plan_ref=page["plan_ref"])
        self.assertEqual(self.total(third), 1)                 # current eligibility

    def test_I11BR3_03_a_reissue_under_another_task_is_charged_to_that_task(self):
        from upms.ids import new_id
        self.months(1)
        first_task, second_task = new_id(), new_id()
        envelope, page, _ = self.discover(task_ref=first_task)
        baseline, _, _ = self.discover(task_ref=second_task)   # the second task's key, by the ordinary path
        followed, again, _ = self.discover(plan_ref=page["plan_ref"], task_ref=second_task)
        self.assertIsNotNone(again, followed)
        self.assertEqual(self.task_key(followed), self.task_key(baseline))
        self.assertNotIn(self.task_key(followed), (self.task_key(envelope), "default"))
        content, = self.sql("SELECT c_ref FROM canonical.release WHERE release_id = %s",
                            (followed["release_record_ref"],))[0]
        self.assertGreater(content, 0)                         # the re-issue's release draws content
        # ... from the second task's allowance: a later call of that task has that much less left
        # (an envelope states the allowance remaining before its own release).
        probe, _, _ = self.discover(task_ref=second_task)
        self.assertEqual(probe["bounds"]["task_remaining"], followed["bounds"]["task_remaining"] - content)
        # F-I11BR4-01: the first task's allowance is not drawn by the re-issue.
        first_probe, _, _ = self.discover(task_ref=first_task)
        first_content, = self.sql("SELECT c_ref FROM canonical.release WHERE release_id = %s",
                                  (envelope["release_record_ref"],))[0]
        self.assertEqual(first_probe["bounds"]["task_remaining"],
                         envelope["bounds"]["task_remaining"] - first_content)


class OwnerD196(SearchCase):
    """The owner's ruling D-196 on SC-11B-01 (D4 0.61 §10.7, R-39; evidence 1.63 X31(n)):
    ``discover`` carries no query text, so it lists no similarity proposal, though many spans are
    similar, and states similarity as not evaluated; it names ``get_overview``, labeled, as hub
    orientation, in its result and its rendering, not among its next calls."""

    discover = Discover.discover

    def test_X31_n_no_proposal_over_many_similar_spans_and_get_overview_named_as_hub(self):
        w = word()
        for k in range(8):
            self.put(f"{w} the database migration may run long, attempt {k}")
        self.build()
        self.build(tier="A")
        # The population has similar spans: a search with text to be similar to proposes them.
        _, searched, _ = self.search(query_text=word(), semantic_text="the database migration may run long")
        self.assertTrue(searched["groups"]["similarity_only"], searched["groups"])
        envelope, result, text = self.discover()
        self.assertIsNone(envelope["error"], envelope)
        self.assertEqual(result["proposals"], [])
        self.assertEqual(result["similarity"], {"status": "not_evaluated", "reason": "no_query_text", "k": 0})
        self.assertEqual(result["hub_orientation"], {"served_by": "upms_get_overview"})
        self.assertIn("similarity proposals: none (no query text); hub orientation: upms_get_overview;", text)
        offered = [c.get("tool") for c in envelope["next_calls"]] + [c.get("tool") for c in result["next_calls"]]
        self.assertNotIn("upms_get_overview", offered)
