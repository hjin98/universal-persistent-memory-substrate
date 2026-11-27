"""Increment 11b: ``expand``'s section rule and chunks (D4 §10.8, EXP-1, CM-6), through the daemon."""
from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from upms import chunks, embedding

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
        expansion = expanded["items"][0]["expansion"]
        self.assertEqual(expansion["chunk"], number)
        a, b = expansion["byte_range"]
        self.assertTrue(a <= pieces[number].start and pieces[number].end <= b, (a, b, pieces[number]))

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
        # X31(n): at most 5 proposals, labeled; with no query text there are none, and it says so.
        self.assertEqual(result["proposals"], [])
        self.assertEqual(result["similarity"], {"status": "not_evaluated", "reason": "no_query_text", "k": 0})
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
        left = {(u["scope"], u["kind"]): u["size"] for u in execution["unexplored"]}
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
