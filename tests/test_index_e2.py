"""Increment 10a evidence branches over synthetic sources (evidence 1.53)."""
from __future__ import annotations

import io
import json
import time
import unittest
from contextlib import contextmanager, nullcontext, redirect_stdout
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock, patch

import psycopg

from upms import analyzer, authz, cli, crypto, e2, eq, index, index_reference, lexical, mcp, reads, rendering, search
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, REBUILD
from upms.lexical import And, Not, Or, Phrase, Structural, Term

from .test_index import LocalIndexer, ServingCase
from .test_skeleton import FakeClient, SessionCase
from .test_session_capture import CaptureCase
from . import review_mutants
from .base import offline_for_upgrade


# Since 11a (R8-2), E2 leaves out records whose tags no reader can satisfy. These tests check how
# tags propagate into E2 for tags some reader does satisfy, so they register the two they use.
SATISFIABLE = patch.dict(authz.TAG_SEMANTICS, {"embargo": lambda caller: True, "local-only": lambda caller: True})


class Offline(unittest.TestCase):
    def test_mutant_preflight_lists_every_invalid_anchor(self):
        definitions = [("missing", "-", "upms/eq.py", [("absent sentinel", "")], []),
                       ("duplicate", "-", "upms/eq.py", [("import", "")], [])]
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertFalse(review_mutants.check_anchors("src", definitions))
        messages = out.getvalue().splitlines()
        self.assertEqual(messages[0], "Anchor check: 2 mutant definitions, 2 invalid anchors.")
        self.assertEqual(len(messages), 3)
        self.assertTrue(messages[1].startswith("missing "))
        self.assertTrue(messages[2].startswith("duplicate "))

    def test_S1_status_cli_reads_readiness(self):
        client = Mock()
        client.call.return_value = {"e2": {"fixture": "published"}}
        out = io.StringIO()
        with patch.object(cli, "disable_dumps"), patch.object(cli.config, "load"), \
                patch.object(cli, "_client", return_value=nullcontext(client)), redirect_stdout(out):
            self.assertEqual(cli.main(["--config", "fixture", "status"]), 0)
        client.call.assert_called_once_with("status")
        self.assertEqual(json.loads(out.getvalue()), client.call.return_value)

    def test_S1_E2_rebuild_cli_preserves_tier_and_request_id(self):
        client = Mock()
        client.call.side_effect = [{"state": "pending"}, {"state": "published"}]
        out = io.StringIO()
        with patch.object(cli, "disable_dumps"), patch.object(cli.config, "load"), \
                patch.object(cli, "_client", return_value=nullcontext(client)), \
                patch.object(cli.time, "sleep"), redirect_stdout(out):
            self.assertEqual(cli.main(["--config", "fixture", "rebuild", "--tier", "E2"]), 0)
        first, second = client.call.call_args_list
        self.assertEqual(first.args, ("rebuild",))
        self.assertEqual(first.kwargs["tier"], "E2")
        self.assertEqual(second.kwargs, {**first.kwargs, "status": True})
        self.assertEqual(out.getvalue(), "E2 rebuild published\n")

    def test_T142_version_one_extractor_and_independent_oracle(self):
        raw = ("界 src/core.py, /tmp/input, C:\\work\\data.txt; https://example.test/a?q=2, "
               "PR #123 and ABC-42; 2024-02-29 2024-W09-4 2024-060; 12.5 km, 2 m/s, "
               "`math.run`. Invalid date 2023-02-29, #123abc, `not code`.").encode()
        expected = {
            "path": {"src/core.py", "/tmp/input", "C:\\work\\data.txt", "m/s"},
            "url": {"https://example.test/a?q=2"},
            "issue": {"#123", "ABC-42"},
            "date": {"2024-02-29", "2024-W09-4", "2024-060"},
            "quantity": {"12.5 km", "2 m/s"},
            "code": {"math.run"},
        }
        hits = eq.extract(raw, ("example", 2), 17)
        for kind, values in expected.items():
            with self.subTest(kind=kind):
                self.assertEqual({x.value for x in hits if x.kind == kind}, values)
        self.assertEqual({x.kind for x in hits}, expected.keys())
        for hit in hits:
            lo, hi = hit.byte_range
            self.assertEqual(raw[lo - 17:hi - 17].decode(), hit.value)
            self.assertEqual((hit.version, hit.span), ("3", ("example", 2)))
        with patch.object(eq, "extract", side_effect=AssertionError("shared extractor")):
            oracle = set(index_reference._identifiers(raw))
        self.assertEqual(oracle, {(h.kind, h.value, (h.byte_range[0] - 17, h.byte_range[1] - 17)) for h in hits})

    def test_T142_version_one_recorded_spelling_limits(self):
        cases = {
            "PR#123": set(), "2026-11": set(), "100 km/h": {("path", "km/h")},
            "5551234": {("date", "5551234")}, "km/h": {("path", "km/h")},
            "and/or": {("path", "and/or")}, "TCP/IP": {("path", "TCP/IP")},
            "1/2": {("path", "1/2")}, "2026-1123": {("date", "2026-1123")}, r"a.C:\x": set(),
        }
        for spelling, expected in cases.items():
            with self.subTest(spelling=spelling):
                self.assertEqual({(h.kind, h.value) for h in eq.extract(spelling.encode(), ("r", 0))}, expected)
                self.assertEqual({(kind, value) for kind, value, _ in index_reference._identifiers(spelling.encode())},
                                 expected)

    def test_T142_extractor_caps_candidates_and_finishes_punctuated_runs(self):
        for body in (b"a." * 16384, b"a-" * 16384):
            start = time.perf_counter()
            self.assertEqual(eq.extract(body, ("r", 0)), ())
            self.assertLess(time.perf_counter() - start, 2.0)
        maximum = b"#" + b"1" * 4095
        hit, = eq.extract(maximum, ("r", 0))
        self.assertEqual(hit.byte_range, (0, 4096))
        self.assertEqual(eq.extract(maximum + b"1", ("r", 0)), ())

    def test_T163_utf8_insertion_preserves_original_bytes(self):
        ref = new_id()
        original = "éclair ".encode()
        edits = [{"insert_at": 2, "text": "正", "link_ref": ref, "basis": "source"},
                 {"insert_at": 2, "text": "!", "link_ref": ref, "basis": "source"}]
        parsed = rendering.parse(ref, 0, edits, [])
        self.assertEqual(rendering.apply(original, parsed.edits), "é正!clair ".encode())
        self.assertEqual(tuple(rendering.insertion_ranges(parsed.edits)), ((2, 5), (5, 6)))
        with self.assertRaises(UpmsError) as error:
            rendering.apply(original, [{**edits[0], "insert_at": 1}])
        self.assertEqual(error.exception.fields["reason"], "rendering_offset")

    def test_T142_offline_segment_and_reference_agree(self):
        tenant, scope, key = "tenant", "scope", b"K" * 32
        raw = {"original": b"He did not merge PR #123. fixed it PR#456."}
        edit = [{"insert_at": at, "text": text, "link_ref": "original", "basis": "source"} for at, text in (
            (2, " [Bob Lee #777]"), (7, " "), (raw["original"].index(b"fixed") + 2, " "),
            (raw["original"].index(b"#456"), " "))]
        raw["rendered"] = rendering.apply(raw["original"], edit)
        spans = (
            lexical.Span("original", 0, 1, "original:digest:run", 0, len(raw["original"]), "en", "Latn"),
            lexical.Span("rendered", 0, 2, "rendered:digest:run", 0, len(raw["rendered"]), "en", "Latn",
                         original_revision="original", original_span=0),
        )
        segment = index.Segment("s1", scope, 1, 2, 1, analyzer.VERSION)
        structural_segment = replace(segment, identity="s2", tier="E2", version=eq.VERSION)
        first, second = index.Builder(segment), e2.Builder(structural_segment)
        for span in spans:
            first.add(span, lexical.analyze_span(span, raw[span.revision]), key)
            insertions = [[a, b - a] for a, b in rendering.insertion_ranges(edit)] if span.original_revision else []
            for kind, value, ref, locator in e2.sources(
                    [span], raw[span.revision], {"insertions": insertions, "declarations": [], "tags": []}):
                second.add(kind, value, ref, locator, key)
            second.span_count += 1
        p1, d1, n1 = first.seal(tenant, key)
        p2, d2, n2 = second.seal(tenant, key)
        segment = replace(segment, summary_ref=index.digest(d1), stats_ref=index.digest(n1))
        structural_segment = replace(structural_segment, summary_ref=index.digest(d2), stats_ref=index.digest(n2))
        e2_catalog = ([structural_segment], (1, index.key_check(key, tenant, scope, 1, "E2")))

        class Result:
            def __init__(self, value):
                self.value = value

            def fetchone(self):
                return self.value

        class Connection:
            def execute(self, sql, _params):
                if sql.startswith("SELECT summary, statistics"):
                    return Result((d1, n1))
                if sql.startswith("SELECT postings"):
                    return Result((p1,))
                if sql.startswith("SELECT b.postings"):
                    return Result((p2, d2, n2))
                raise AssertionError(sql)

        class Store:
            def get(self, revision, digest):
                return crypto.seal(key, tenant, revision, "payload", raw[revision])

        class Jobs:
            store = Store()

            def clock(self):
                return 0

            def unit_key(self, *_):
                return lexical.Lease(key, 60)

            index_key = unit_key

            def read(self, conn, span):
                return raw[span.revision]

            def render_input(self, conn, span):
                return tuple(rendering.insertion_ranges(edit)), raw["original"].decode(), spans[0], raw[span.revision].decode()

            def evaluate(self, snapshot, plan, stop=None):
                return snapshot.evaluate(plan, index_key=self.index_key, read=self.read, clock=self.clock,
                                         render_input=self.render_input, stop=stop)

        snapshot = index.Snapshot.__new__(index.Snapshot)
        snapshot.conn, snapshot.tenant, snapshot.scope, snapshot.position = Connection(), tenant, scope, 2
        snapshot.contained, snapshot.spans, snapshot.segments, snapshot.caller = False, spans, [segment], None
        snapshot.ready = (1, index.key_check(key, tenant, scope, 1))
        jobs = Jobs()
        bob, lee, unknown = Term("Bob"), Term("Lee"), Term("unseen")
        copied_issue, inserted_issue = Structural("issue", "#123"), Structural("issue", "#777")
        without_word = Not(Term("fixed"))
        mixed_fallbacks = (And((copied_issue, Not(Phrase("fixed it")))), And((without_word, copied_issue)))

        def check_attribution(ref, fact):
            if ref == spans[1].ref:
                via, representation = "rendering_insertion", "rendering"
                self.assertEqual((fact["modality"], fact["act_state"]), ("interpretation", "unconfirmed"))
            else:
                via, representation = ("extraction" if "kind" in fact else "original"), "original"
            self.assertEqual((fact["via"], fact["representation"], fact["revision"], fact["span"]),
                             (via, representation, ref[0], spans[0].ref))

        examples = (
            (And((Phrase("not merge"), copied_issue)), {spans[0].ref}),
            (Or((Phrase("Bob Lee"), copied_issue)), {s.ref for s in spans}),
            (And((Term("merge"), Structural("issue", "#777"))), {spans[1].ref}),
            (And((bob, copied_issue)), {spans[1].ref}),
            (And((bob, Not(copied_issue))), set()),
            (Not(copied_issue), set()),
            (Structural("issue", "#unseen"), set()),
            (Structural("issue", "#456"), {spans[1].ref}),
            (inserted_issue, {spans[1].ref}),
            (Not(Not(inserted_issue)), {spans[1].ref}),
            (And((bob, inserted_issue)), {spans[1].ref}),
            (Not(Or((Not(bob), Not(inserted_issue)))), {spans[1].ref}),
            (Or((unknown, inserted_issue)), {spans[1].ref}),
            (Not(And((Not(unknown), Not(inserted_issue)))), {spans[1].ref}),
            *((predicate, {spans[1].ref}) for predicate in mixed_fallbacks),
        )
        with patch.object(lexical, "statement_deadline", return_value=nullcontext()), \
                patch.object(e2, "_catalog", return_value=e2_catalog):
            for predicate, expected in examples:
                with self.subTest(predicate=predicate):
                    outcome = e2.evaluate(snapshot, snapshot.compile(predicate, "en"), jobs)
                    oracle = index_reference.exact(predicate, "en", spans, lambda s: raw[s.revision],
                                                   edits=lambda s: edit)
                    self.assertEqual(set(outcome.matches), expected)
                    self.assertEqual(outcome.absence, not expected)
                    self.assertEqual(set(outcome.matches), set(oracle))
                    for ref, facts in outcome.matches.items():
                        observed = set()
                        for fact in facts:
                            check_attribution(ref, fact)
                            if "kind" in fact:
                                observed.add((fact["kind"], fact["value"], fact["match_range"]))
                            else:
                                observed.update(("lexical", None, bounds) for bounds in fact["match_ranges"])
                        self.assertEqual(observed, oracle[ref])
                    if predicate in mixed_fallbacks:
                        fact, = outcome.matches[spans[1].ref]
                        self.assertEqual(fact["match_ranges"], ())
            for plain, equivalent in (
                    (bob, Not(Not(bob))),
                    (Or((bob, unknown)), Not(And((Not(bob), Not(unknown))))),
                    (And((bob, lee)), Not(Or((Not(bob), Not(lee)))))):
                base = jobs.evaluate(snapshot, snapshot.compile(plain, "en"))
                other = jobs.evaluate(snapshot, snapshot.compile(equivalent, "en"))
                self.assertEqual(base.route_matches, other.route_matches)
                self.assertEqual(set(other.matches), {spans[1].ref})
                self.assertEqual(other.route_matches[spans[1].ref][0]["span"], spans[0].ref)
                self.assertFalse(other.absence)
                self.assertEqual(other.matches, index_reference.match(
                    equivalent, "en", spans, lambda s: raw[s.revision], edits=lambda s: edit))
            for query in (Term("fi"), without_word):
                out = jobs.evaluate(snapshot, snapshot.compile(query, "en"))
                self.assertEqual(set(out.matches), {spans[1].ref})
                self.assertFalse(out.absence)
                self.assertEqual(out.matches, index_reference.match(
                    query, "en", spans, lambda s: raw[s.revision], edits=lambda s: edit))
                fact, = out.route_matches[spans[1].ref]
                check_attribution(spans[1].ref, fact)
                if query == without_word:
                    self.assertEqual(fact["match_ranges"], ())
            copied = jobs.evaluate(snapshot, snapshot.compile(Phrase("did not merge"), "en"))
            self.assertEqual(set(copied.matches), {spans[0].ref})
            self.assertFalse(copied.absence)
            fact, = copied.route_matches[spans[0].ref]
            check_attribution(spans[0].ref, fact)
            self.assertEqual(copied.matches, index_reference.match(
                Phrase("did not merge"), "en", spans, lambda s: raw[s.revision], edits=lambda s: edit))
            snapshot.spans = (spans[1],)
            out = e2.evaluate(snapshot, snapshot.compile(copied_issue, "en"), jobs)
            self.assertEqual(set(out.matches), {spans[1].ref})
            self.assertFalse(out.absence)
            fact, = out.matches[spans[1].ref]
            check_attribution(spans[1].ref, fact)
            self.assertEqual(fact["match_ranges"], ())


class Integration(SessionCase, ServingCase):
    def add_render(self, source, **overrides):
        args = {"request_id": new_id(), "of_revision": source, "of_span": 0,
                "edits": [{"insert_at": 2, "text": " [Bob Lee, #654]", "link_ref": source, "basis": "The author confirms"}],
                "declarations": [{"kind": "none"}], **overrides}
        return self.envelope(self.ok(self.mcp, "add_rendering", **args))

    def structural(self, atom, snap=None):
        snap = snap or self.snap()
        return self.jobs.evaluate(snap, snap.compile(atom, "und"))

class RenderingValidation(Integration):
    def test_T163_X23_insertion_only_link_basis_and_declarations(self):
        source = self.put("He fixed it yesterday.")
        base = {"insert_at": 2, "text": " [Bob Lee]", "link_ref": source, "basis": "He is Bob"}
        bad_edits = [dict(base, delete_bytes=2), dict(base, replace_end=2),
                     {k: v for k, v in base.items() if k != "link_ref"},
                     {k: v for k, v in base.items() if k != "basis"}]
        for edit in bad_edits:
            with self.subTest(edit=edit):
                out = self.add_render(source, edits=[edit])
                self.assertEqual(out["error"], {"error": "capture_rejected", "reason": "rendering_edit"})
        out = self.add_render(source, declarations=None)
        self.assertEqual(out["error"], {"error": "declarations_required"})
        other = self.put("Private text")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (other,))
        out = self.add_render(source, declarations=[{"kind": "referent", "referent_ref": other, "mention": "name"}])
        self.assertEqual(out["error"], {"error": "declaration_referent_unreadable"})
        self.assertEqual(self.add_render(other)["error"], {"error": "not_found_or_unauthorized"})
        self.assertEqual(self.add_render(source, edits=[dict(base, link_ref=other)])["error"],
                         {"error": "not_found_or_unauthorized"})

class RenderingCapture(Integration):
    def test_T163_MCP_accounted_capture_classes_lineage_and_encryption(self):
        source = self.put("He fixed it yesterday.")
        out = io.BytesIO()
        client = FakeClient(self, self.mcp)
        server = mcp.Server(client, out)
        # Bind the already-open session to this in-memory transmitter.
        server.session_id = self.mcp.session_id
        self.expand(revision=source)
        arguments = {"of_revision": source, "of_span": 0,
                     "edits": [{"insert_at": 2, "text": " [Bob Lee]", "link_ref": source, "basis": "Attribution"}],
                     "marks": [[3, 4, "R"], [4, 5, "X"]],
                     "declarations": [{"kind": "index_term", "term": "project fox"}]}
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": "upms_add_rendering", "arguments": arguments}})
        response = json.loads(out.getvalue())["result"]
        self.assertFalse(response["isError"])
        self.assertEqual(len(response["content"]), 1)
        env = json.loads(response["content"][0]["text"])
        self.assertEqual(env["result"]["source_classes"], ["A", "M", "R", "X"])
        self.assertNotIn("Bob Lee", out.getvalue().decode())
        self.assertNotIn("project fox", out.getvalue().decode())
        self.assertEqual(self.release_row(env["release_record_ref"])[:3],
                         ("size_only", 0, env["sizes"]["envelope_ref"]))
        rev = env["result"]["revision_id"]
        self.assertEqual(self.sql("SELECT kind FROM canonical.record WHERE revision_id = %s", (rev,)), [("rendering",)])
        self.assertEqual(set(self.sql("SELECT edge_kind FROM canonical.ancestry_edge WHERE child_revision = %s",
                                      (rev,))), {("renders",), ("exposed_to_session_releases",)})
        protected, reference = self.sql(
            "SELECT r.sealed, e.payload_ref FROM canonical.rendering r JOIN canonical.event e USING (revision_id)"
            " WHERE r.revision_id = %s", (rev,))[0]
        self.assertNotIn(b"Bob Lee", bytes(protected))
        unit, digest, _ = reference.split(":")
        self.assertNotIn(b"Bob Lee", self.inst.store.get(unit, digest))

class RenderingIndex(Integration):
    def test_T163_rendering_representation_citation_and_reference(self):
        source = self.put("He fixed it yesterday.")
        rev = self.add_render(source)["result"]["revision_id"]
        segment = self.build()
        self.build(tier="E2")
        snap = self.snap()
        key = self.jobs.index_key(snap.conn, self.scope, segment.key_version).use(self.jobs.clock)
        rows = index.body(snap.conn, self.tenant, segment)
        dictionary = index.decode(self.tenant, segment, index.SUMMARY, key, rows[1])
        self.assertIn(analyzer.keyed_term(key, "bob", representation="rendering").hex(), dictionary)
        self.assertNotIn(analyzer.keyed_term(key, "bob").hex(), dictionary)
        result = self.jobs.evaluate(snap, snap.compile(Phrase("Bob Lee"), "und"))
        self.assertEqual(set(result.matches), {(rev, 0)})
        route, = result.route_matches[rev, 0]
        self.assertEqual((route["representation"], route["via"], route["span"], route["text"]),
                         ("rendering", "rendering_insertion", (source, 0), "He fixed it yesterday."))
        self.assertEqual((route["modality"], route["act_state"], route["assessments"]),
                         ("interpretation", "unconfirmed", []))
        copied = self.jobs.evaluate(snap, snap.compile(Phrase("fixed it"), "und"))
        self.assertEqual(set(copied.matches), {(source, 0)})
        self.assertEqual(self.jobs.verify_against_reference(snap, Phrase("Bob Lee"), "und").outcome, "agreement")
        declared = self.structural(Structural("issue", "#654"), snap)
        self.assertEqual(declared.matches[rev, 0][0]["span"], (source, 0))

class RenderingSourceClasses(Integration):
    def test_T163_inherits_copied_R_without_prior_release(self):
        source = self.direct("He fixed it yesterday.")
        rendering_env = self.add_render(source)
        self.assertEqual(rendering_env["result"]["source_classes"], ["M", "R"])
        revision = rendering_env["result"]["revision_id"]
        snap = self.snap()
        span, = [s for s in snap.spans if s.revision == revision]
        self.assertEqual(span.source_classes, ("M", "R"))
        self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s",
                                  (revision,)), [(["M", "R"],)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE entry_kind <> 'size_only'"), [(0,)])

    def test_T163_inherits_released_classes_beyond_the_copied_span(self):
        # D4 §8.1: a rendering written in a session carries the classes of everything released
        # to that session, not only those of the span it copies. The released record's class (A)
        # is absent from the copied span (R), so only the release union can supply it.
        other = self.put("An unrelated note.")
        self.expand(revision=other)
        source = self.direct("He fixed it yesterday.")
        env = self.add_render(source)
        self.assertEqual(env["result"]["source_classes"], ["A", "M", "R"])
        self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s",
                                  (env["result"]["revision_id"],)), [(["A", "M", "R"],)])

class RenderingExpansion(Integration):
    def test_T163_expand_withholds_readable_rendering_and_keeps_the_unreadable_refusal(self):
        source = self.put("He fixed it yesterday.")
        revision = self.add_render(source)["result"]["revision_id"]
        unreadable = self.put("Private text.")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s",
                 (unreadable,))
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertTrue(authz.readable(conn, caller, revision))
            self.assertFalse(authz.readable(conn, caller, unreadable))

        envelopes = []
        for ref, error in ((revision, "unsupported_in_slice"), (unreadable, "not_found_or_unauthorized"),
                           (new_id(), "not_found_or_unauthorized")):
            response = self.ok(self.mcp, "expand", revision=ref, detail="full")
            self.assertIsNone(response["result"])
            self.assertIsNone(response["content"])
            self.assertIsNone(response["right_id"])
            envelope = self.envelope(response)
            self.assertEqual(envelope["error"], {"error": error})
            # Accounting gives each refusal its own release identity and envelope size.
            envelope.pop("release_record_ref")
            envelope.pop("sizes")
            envelopes.append(envelope)
        self.assertEqual(envelopes[1], envelopes[2])

class RenderingCoordinates(Integration):
    def test_T163_nonzero_source_span_and_route_coordinates(self):
        prefix, source_text = "Café. ", "He fixed PR #123."
        source = self.put(prefix + source_text, tags=((prefix, "en", "Latn"), (source_text, "en", "Latn")))
        edit = [{"insert_at": 2, "text": " [Bob Lee, #654]", "link_ref": source, "basis": "Author"},
                {"insert_at": 16, "text": " [4 November]", "link_ref": source, "basis": "Calendar"}]
        revision = self.add_render(source, of_span=1, edits=edit)["result"]["revision_id"]
        self.build()
        self.build(tier="E2")
        snap = self.snap()
        rendered = rendering.apply(source_text.encode(), edit)
        bounds = (len(prefix.encode()), len((prefix + source_text).encode()))
        bob = Term("Bob")
        copied = Structural("issue", "#123")
        inserted = Structural("issue", "#654")
        for predicate in (And((bob, copied)), Not(Or((Not(bob), Not(copied)))), Not(Not(inserted))):
            out = self.structural(predicate, snap)
            self.assertFalse(out.absence)
            route, = out.matches[revision, 0]
            self.assertEqual(set(out.matches), {(revision, 0)})
            self.assertEqual((route["span"], route["byte_range"], route["via"]),
                             ((source, 1), bounds, "rendering_insertion"))
            value = b"#654" if "match_range" in route else b"Bob"
            ranges = [route["match_range"]] if "match_range" in route else route["match_ranges"]
            self.assertTrue(all(rendered[a:b].lower() == value.lower() for a, b in ranges))
            self.assertEqual(self.jobs.verify_against_reference(snap, predicate, "und").outcome, "agreement")
        negative = self.structural(And((bob, Not(copied))), snap)
        self.assertEqual(negative.matches, {})
        self.assertTrue(negative.absence)

    def test_p37_neither_key_nor_text_waits_for_the_next_file(self):
        """D4 §9.6 (F-B19-02): E1, E2 and the word counts read one file after another. A hit keeps the text of its
        span, which is the answer. The rest of its note, or of the rendering, is not kept, and no key is."""
        from .test_large_capture_db import holders, known_keys

        def note(word):
            first, second = "The quokka protocol. ", f"He fixed PR #123 {word}."
            return self.put(first + second, tags=((first, "en", "Latn"), (second, "en", "Latn")))

        source = note("today")
        other = note("yesterday")
        rendered = self.add_render(source, of_span=1)["result"]["revision_id"]
        self.build()
        self.build(tier="E2")
        late = [note("tomorrow") for _ in range(2)]             # not in the index
        own = {(revision, no) for revision in (source, other, *late) for no in range(2)} | {(rendered, 0)}
        snap, get, seen = self.snap(own), self.jobs.store.get, []
        words = b"The quokka protocol"

        def look(*args):
            seen.append(holders(words, keys))
            return get(*args)

        def counted():
            everything = {(s.revision, s.number) for s in snap.spans}
            stats = snap.term_statistics({"quokka"}, analyzer.ORIGINAL, everything, index_key=self.jobs.index_key,
                                         read=self.jobs.read, clock=self.jobs.clock)
            return stats.df["quokka"]

        with known_keys(self.inst.committer.kms) as keys, patch.object(self.jobs.store, "get", look):
            for name, reads_, act, answer in (
                    ("E1", 4, lambda: len(self.jobs.evaluate(snap, snap.compile(Term("fixed"), "und")).matches), 4),
                    ("E2", 2, lambda: len(self.structural(Structural("issue", "#123"), snap).matches), 2),
                    ("counts", len(late), counted, 4)):
                with self.subTest(name):
                    seen.clear()
                    self.assertEqual(act(), answer)
                    self.assertGreaterEqual(len(seen), reads_)
                    self.assertEqual([found for found in seen if found], [])
            words = b"[Bob"                                     # of the rendering, while its source is read
            for name, predicate in (("E1 rendering", Term("Bob")), ("E2 rendering", Structural("issue", "#654"))):
                with self.subTest(name):
                    seen.clear()
                    self.assertEqual(set(self.structural(predicate, snap).matches), {(rendered, 0)})
                    self.assertGreaterEqual(len(seen), 3)
                    self.assertEqual([found for found in seen if found], [])
        self.assertTrue(keys)

    def test_p55d_work_whose_time_ends_in_a_wait_reports_only_what_it_had(self):
        """D4 §15 (Amendment 15, F-B64-03). At each wait in turn the work turns out to have taken a copy whose 60 s are
        over, while the scope's own key would still serve. Nothing read before that wait is used after it."""
        indexed = [self.put(f"The quokka fixed #{number} here.") for number in (4711, 4711)]
        self.build()
        self.build(tier="E2")
        late = [self.put("The quokka fixed #4711 later.") for _ in range(2)]
        own, wait, read = {(ref, 0) for ref in (*indexed, *late)}, lexical.statement_deadline, self.jobs.read
        snap = self.snap(own)

        def cut(at, act):
            """``act`` whose ``at``-th wait outlasts it: the number of waits, what it had by then, and its answer."""
            live, before, waits = {}, None, 0
            with self.inst.committer.key_cache.attempt(crypto.Attempt(self.jobs.clock)) as attempt:
                def over():
                    nonlocal waits, before
                    waits += 1
                    if waits == at:
                        before = set(live.get("found", ()))
                        attempt.started = self.jobs.clock() - crypto.KEY_CACHE_SECONDS

                @contextmanager
                def slow(*args):
                    with wait(*args):
                        yield
                    over()

                def slow_read(*args):
                    found = read(*args)
                    over()
                    return found

                def stop(found):
                    live.setdefault("found", found)

                with patch.object(lexical, "statement_deadline", slow), \
                        patch.object(self.jobs, "read", slow_read if act == "counts" else read):
                    if act == "E1":
                        out = snap.evaluate(snap.compile(Term("quokka"), "und"), index_key=self.jobs.index_key,
                                            read=self.jobs.read, clock=self.jobs.clock, stop=stop)
                        self.assertEqual(out.evaluated, set(out.matches))
                        found = set(out.matches)
                    elif act == "E2":
                        out = e2.lookup(snap, Structural("issue", "#4711"), self.jobs, stop=stop)
                        self.assertEqual((out.evaluated, out.routes.keys()), (out.satisfied, out.satisfied))
                        found = set(out.satisfied)
                    else:
                        out = snap.term_statistics({"quokka"}, analyzer.ORIGINAL, own, index_key=self.jobs.index_key,
                                                   read=self.jobs.read, clock=self.jobs.clock)
                        self.assertEqual((out.documents + out.uncounted, sum(out.df.values())), (4, out.documents))
                        found = set(out.tf)
            return waits, before, found

        for act, whole in (("E1", own), ("E2", {(ref, 0) for ref in indexed}), ("counts", own)):
            waits, _, found = cut(0, act)
            self.assertEqual(found, whole)
            self.assertGreaterEqual(waits, 3)
            for at in range(1, waits + 1):
                with self.subTest(act, wait=at, of=waits):
                    _, before, found = cut(at, act)
                    if act == "counts":                     # the part of the index first, then a file at each wait
                        self.assertEqual(len(found), (0, 2, 3)[at - 1])
                    else:
                        self.assertEqual(found, before)

    def rendered_note(self):
        """A note, a rendering of it that is longer than an excerpt, and the rendering's span."""
        source = self.put("He fixed PR #123 today, and " + "the log survives every crash, " * 30 + "says the quokka.")
        rendered = self.add_render(source)["result"]["revision_id"]
        snap = self.snap({(source, 0), (rendered, 0)})
        spans = {(span.revision, span.number): span for span in snap.spans}
        return source, rendered, snap, spans

    def test_p37r_a_rendering_is_opened_after_the_last_file_and_row(self):
        """D4 §9.6 (F-B23-01): what is sealed comes first, and then no key or text waits for the disk or the database."""
        source, rendered, snap, spans = self.rendered_note()
        span, seen, kms = spans[rendered, 0], [], self.inst.committer.kms

        def noting(name, act):
            return lambda *args, **options: (seen.append(name), act(*args, **options))[1]

        with patch.object(self.jobs.store, "get", noting("file", self.jobs.store.get)), \
                patch.object(snap.conn, "execute", noting("row", snap.conn.execute)), \
                patch.object(kms, "unwrap", noting("key", kms.unwrap)):
            for name, keys, act, answer in (
                    ("edits", 1, lambda: self.jobs.read_edits(snap.conn, span)[0]["text"], " [Bob Lee, #654]"),
                    ("rendering", 3, lambda: self.jobs.render_input(snap.conn, span)[3][:18], "He [Bob Lee, #654]")):
                with self.subTest(name):
                    seen.clear()
                    self.assertEqual(act(), answer)
                    self.assertIn("row", seen)
                    self.assertEqual(seen[-keys:], ["key"] * keys, "a key or a text waits for a file or a row")
                    self.assertEqual(seen.count("key"), keys)

    def test_p37r2_the_sealed_edits_are_read_under_the_limit_of_their_operation(self):
        """D4 §9.6, §14.4 (F-B26-05): E1 and E2 give the row what their own lease leaves, and nobody waits without a limit."""
        source, rendered, *_ = self.rendered_note()
        self.build()
        self.build(tier="E2")
        snap = self.snap({(source, 0), (rendered, 0)})
        span = next(s for s in snap.spans if s.revision == rendered)
        execute, index_key, clock, limits = snap.conn.execute, self.jobs.index_key, self.jobs.clock, []

        def noting(query, *args, **options):
            if "SELECT sealed FROM canonical.rendering" in str(query):
                limits.append(execute("SELECT setting::int FROM pg_settings WHERE name = 'statement_timeout'").fetchone()[0])
            return execute(query, *args, **options)

        def short(*args, **options):
            return lexical.Lease(index_key(*args, **options).key, clock() + 7)

        def around():
            with lexical.statement_deadline(snap.conn, clock() + 3, clock):
                self.jobs.read_edits(snap.conn, span)

        with patch.object(snap.conn, "execute", noting), patch.object(self.jobs, "index_key", short):
            for name, limit, act in (
                    ("alone", crypto.KEY_CACHE_SECONDS, lambda: self.jobs.read_edits(snap.conn, span)), ("around", 3, around),
                    ("E1", 7, lambda: self.assertIn((rendered, 0), self.structural(Term("Bob"), snap).matches)),
                    ("E2", 7, lambda: self.assertIn((rendered, 0), self.structural(Structural("issue", "#654"), snap).matches))):
                with self.subTest(name):
                    limits.clear()
                    act()
                    self.assertTrue(limits)
                    self.assertGreater(min(limits), 0, "the row is read without a limit")
                    self.assertLessEqual(max(limits), 1000 * limit)

    def test_p37r_a_page_keeps_only_the_excerpt_of_a_rendering(self):
        """D4 §9.6 (F-B23-01): the rest of the rendering is gone before its source is looked up and read."""
        from .test_large_capture_db import holders

        source, rendered, snap, spans = self.rendered_note()
        get, execute, seen = self.jobs.store.get, snap.conn.execute, []

        def looking(name, act):
            def look(*args, **options):
                seen.append((name, holders(b"says the quokka")))
                return act(*args, **options)
            return look

        hits = [SimpleNamespace(revision=ref, spans={(ref, 0): [{"member": 0}]}, members={}) for ref in (rendered, source)]
        outcome = SimpleNamespace(coordination={}, spans=spans)
        with patch.object(self.jobs.store, "get", looking("file", get)), \
                patch.object(snap.conn, "execute", looking("row", execute)):
            texts, shown = search._page_texts(snap.conn, self.jobs, outcome, hits, [], self.sizer)
        self.assertEqual([name for name, _ in seen].count("file"), 3)
        self.assertEqual([found for _, found in seen if found], [])
        self.assertTrue(texts[rendered].startswith("He [Bob Lee, #654] fixed PR #123 today"))
        original, whole = texts[rendered, "original"]
        self.assertTrue(texts[source].startswith(original))
        self.assertTrue(original.startswith("He fixed PR #123 today"))
        self.assertEqual(whole, [0, spans[source, 0].end])
        self.assertEqual(shown[rendered, "original"], (source, 0, len(original)))

class StructuralStorage(Integration):
    @SATISFIABLE
    def test_T142_exact_E2_provenance_values_and_reference(self):
        source = self.put("Do not merge PR #123 until Sam approves.")
        note = self.note(text="Deployment note.", declarations=[
            {"kind": "index_term", "term": "typed exact phrase"},
            {"kind": "referent", "referent_ref": source, "mention": "the PR"},
        ])["result"]["revision_id"]
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (source,))
        self.build()
        seg = self.build(tier="E2")
        snap = self.snap()
        outcomes = [
            (And((Structural("issue", "#123"), Phrase("do not merge"))), source, "extraction", "#123"),
            (Structural("declared", "typed exact phrase"), note, "declaration", "typed exact phrase"),
            (Structural("referent", source), note, "declaration", source),
            (Structural("tag", "embargo"), source, "tag", "embargo"),
        ]
        for predicate, revision, via, value in outcomes:
            with self.subTest(predicate=predicate):
                result = self.structural(predicate, snap)
                self.assertEqual(set(result.matches), {(revision, 0)})
                route, = [fact for fact in result.matches[revision, 0] if fact["via"] == via and "kind" in fact]
                self.assertEqual(route["representation"], "original")
                self.assertEqual(route["kind"], "issue" if via == "extraction" else predicate.kind)
                self.assertEqual((route["span"], route["value"], route["assessments"]), ((revision, 0), value, []))
                self.assertEqual(result.answer_support, {"assessed": 0, "unassessed": 1})
                self.assertEqual(self.jobs.verify_against_reference(snap, predicate, "und").outcome, "agreement")
                if via == "extraction":
                    self.assertEqual(route["text"], "Do not merge PR #123 until Sam approves.")
                    self.assertEqual(route["match_range"], (16, 20))
        missing = self.structural("declared:TYPED EXACT PHRASE", snap)
        self.assertTrue(missing.absence)
        self.assertEqual(missing.reading,
                         "E2 covers only values recorded by the named version; absence says nothing about missed identifiers.")
        bodies = self.sql("SELECT postings, summary, statistics FROM serving.e2_body WHERE segment_id = %s",
                          (seg.identity,))[0]
        lease = self.jobs.index_key(snap.conn, self.scope, seg.key_version)
        body = index.decode(self.tenant, seg, index.POSTINGS, lease.use(self.jobs.clock), bodies[0])
        self.assertEqual(set(body), {e2.term_hash(lease.use(self.jobs.clock), kind, value) for kind, value in
                                    [("issue", "#123"), ("declared", "typed exact phrase"),
                                     ("referent", source), ("tag", "embargo")]})
        self.assertTrue(all(len(k) == 64 and int(k, 16) for k in body))
        self.assertEqual(body[e2.term_hash(lease.use(self.jobs.clock), "issue", "#123")], [[source, 0, 16, 20]])
        for blob in bodies:
            for value in ("#123", "typed exact phrase", "the PR", "embargo", source):
                self.assertNotIn(value.encode(), bytes(blob))
        # A validly sealed posting for the wrong canonical bytes supplies no exact fact.
        bad_key = e2.term_hash(lease.use(self.jobs.clock), "issue", "#123")
        body[bad_key] = [[source, 0, 0, 4]]
        damaged = index.encode(self.tenant, seg, index.POSTINGS, lease.use(self.jobs.clock), body)
        self.sql("UPDATE serving.e2_body SET postings = %s WHERE segment_id = %s", (damaged, seg.identity))
        self.assertEqual(self.structural("issue:#123").matches, {})

class StructuralAvailability(Integration):
    def test_T142_missing_wrong_key_and_pending_extraction_are_unavailable(self):
        first = self.put("Review #701.")
        self.build(tier="E2")
        pending = self.put("Review #702.")
        out = self.structural(Not(Structural("issue", "#702")))
        self.assertIn((first, 0), out.matches)
        self.assertIn((pending, 0), out.unevaluated_spans)
        self.assertNotIn((pending, 0), out.matches)
        with patch.object(self.jobs, "index_key", return_value=lexical.Lease(b"!" * 32, self.jobs.clock() + 60)):
            wrong = self.structural(Structural("issue", "#701"))
        self.sql("DELETE FROM canonical.key_inventory WHERE key_kind = 'scope_index' AND subject_ref = %s",
                 (self.scope,))
        missing = self.structural(Structural("issue", "#701"))
        for failed in (wrong, missing):
            route, = failed.e2.values()
            self.assertEqual(route.unavailable, "index_key")
            self.assertEqual(failed.matches, {})
            self.assertFalse(failed.absence)

class ExtractionManifest(Integration):
    @SATISFIABLE
    def test_F1_man_job_manifest_precedes_input_and_propagates_classes_tags(self):
        source = self.put("Review #811.")
        other = self.note(text="Review #812.")["result"]["revision_id"]
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (source,))
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['local-only'] WHERE revision_id = %s", (other,))
        worker = self.builder()
        first_input = worker._lease
        seen = []

        def check(unit=None):
            if unit is not None:
                row, = self.sql(
                    "SELECT p.outcome, m.input_revisions, m.versions, r.source_classes, r.restriction_tags"
                    " FROM canonical.processing p JOIN canonical.input_manifest m ON m.manifest_id = p.input_manifest_ref"
                    " JOIN canonical.record r ON r.revision_id = p.revision_id"
                    " WHERE p.revision_id = %s", (worker.client.connection.index_job.segment.identity,))
                self.assertEqual((row[0], row[2]["extractor"]), ("uncertain", "3"))
                inputs = {i["revision_id"]: (i["source_classes"], i["restriction_tags"]) for i in row[1]}
                self.assertEqual(inputs[source], (["A"], ["embargo"]))
                self.assertEqual(inputs[other], (["M"], ["local-only"]))
                self.assertEqual(row[3:], (["A", "M"], ["embargo", "local-only"]))
                seen.append(unit)
            return first_input(unit)

        with patch.object(worker, "_lease", side_effect=check):
            seg = worker.build(self.scope, REBUILD, tier="E2")
        self.assertIn(source, seen)
        self.assertIn(other, seen)
        self.assertEqual(self.sql(
            "SELECT r.source_classes, r.restriction_tags FROM canonical.processing p"
            " JOIN canonical.record r USING (revision_id) WHERE p.output_ref = %s AND p.outcome = 'completed'",
            (seg.identity,)), [(["A", "M"], ["embargo", "local-only"])])

class StructuralPublication(Integration):
    def test_T144_X27_E2_atomic_rebuild_and_pinned_snapshot(self):
        first = self.put("Review #901.")
        old = self.build(tier="E2")
        second = self.put("Review #902.")
        prior = self.snap()
        rid = new_id()
        cli = self.connection("cli")
        self.assertEqual(self.ok(cli, "rebuild", tier="E2", request_id=rid), {"state": "pending"})
        self.assertEqual(self.jobs.schedule(tier="E2"), [
            {"scope": self.scope, "mode": APPEND, "tier": "E2"},
            {"scope": self.scope, "mode": REBUILD, "tier": "E2"}])
        pred = Or((Structural("issue", "#901"), Structural("issue", "#902")))

        def staged(seg):
            self.assertNotEqual(seg.identity, old.identity)
            self.assertEqual([s.identity for s in index.published(prior.conn, self.tenant, self.scope, "E2")],
                             [old.identity])
            with reads.read_snapshot(self.core_dsn) as conn:
                snap = index.Snapshot(conn, self.tenant, self.scope)
                self.assertEqual([s.identity for s in index.published(conn, self.tenant, self.scope, "E2")],
                                 [old.identity])
                self.assertEqual(set(self.structural(pred, snap).matches), {(first, 0)})
            self.assertEqual(self.ok(cli, "rebuild", tier="E2", request_id=rid, status=True), {"state": "pending"})

        def interrupt(seg):
            staged(seg)
            raise OSError("test interruption")

        with self.assertRaises(OSError):
            self.build(tier="E2", before_publish=interrupt)
        self.assertEqual(set(self.structural(pred).matches), {(first, 0)})
        replacement = self.build(tier="E2", before_publish=staged)
        self.assertEqual(set(self.structural(pred).matches), {(first, 0), (second, 0)})
        self.assertEqual(set(self.structural(pred, prior).matches), {(first, 0)})
        self.assertEqual(self.ok(cli, "rebuild", tier="E2", request_id=rid, status=True), {"state": "published"})
        self.assertEqual(self.sql("SELECT segment_id FROM serving.e2_body"), [(replacement.identity,)])
        third = self.put("Review #903.")
        self.build(APPEND, tier="E2")
        self.assertEqual(set(self.structural(Structural("issue", "#903")).matches), {(third, 0)})

class StructuralReadiness(Integration):
    def test_S1_status_and_migration_withhold_legacy_rendering_extent(self):
        source = self.direct("He fixed PR #123.")
        revision = self.add_render(source)["result"]["revision_id"]
        cli_conn = self.connection("cli")
        self.assertEqual(self.ok(cli_conn, "status")["e2"], {self.scope: "unavailable"})
        self.build()
        self.build(tier="E2")
        self.assertEqual(self.ok(cli_conn, "status")["e2"], {self.scope: "published"})
        # Recreate incomplete legacy provenance and verify that migration refuses it atomically.
        self.sql("UPDATE canonical.record SET source_classes = ARRAY['M'] WHERE revision_id = %s", (revision,))
        self.sql("DELETE FROM upms_migration.record WHERE version = 10")
        # The server stops for the upgrade (M1, M6) and serves again only once the registry is current.
        with offline_for_upgrade(self.inst, getattr(self, "committer", None)):
            with self.assertRaisesRegex(psycopg.errors.CheckViolation, "Rebuild the database and re-add the renderings"):
                migrate.migrate(self.super_dsn)
            self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s", (revision,)),
                             [(["M"],)])
            self.assertEqual(self.sql("SELECT version FROM upms_migration.record WHERE version = 10"), [])
            self.assertEqual(self.sql("SELECT scope_id FROM serving.e2_ready"), [(self.scope,)])
            # Restore the valid fixture and exercise readiness invalidation independently of the guard.
            self.sql("UPDATE canonical.record SET source_classes = ARRAY['M','R'] WHERE revision_id = %s", (revision,))
            self.assertEqual(migrate.migrate(self.super_dsn).applied, [10])
        state = self.ok(cli_conn, "status")
        self.assertEqual((state["e1"], state["e2"]), ({self.scope: "published"}, {self.scope: "unavailable"}))
        self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s", (revision,)),
                         [(["M", "R"],)])
        predicate = And((Term("Bob"), Structural("issue", "#123")))
        old = self.structural(predicate)
        self.assertEqual(old.matches, {})
        self.assertFalse(old.absence)
        self.build(tier="E2")
        self.assertEqual(set(self.structural(predicate).matches), {(revision, 0)})

class RenderingBarriers(Integration):
    def test_CH3_rendering_dependency_rejection_after_each_barrier(self):
        source = self.put("He fixed it yesterday.")
        variants = [self.put("He fixed it yesterday.") for _ in range(4)]
        sources = [source, *variants]
        renders = [self.add_render(src)["result"]["revision_id"] for src in sources]
        replacement = self.put("Redacted source.")
        self.build()
        self.build(tier="E2")
        predicate = Or((Phrase("Bob Lee"), Structural("issue", "#654")))
        initial = self.snap()
        self.assertTrue({(r, 0) for r in renders} <= self.structural(predicate, initial).matches.keys())
        for kind, target, result in zip(("correction", "delete", "redaction", "delete", "redaction_of"),
                                        (renders[0], renders[1], *sources[2:]), renders, strict=True):
            with self.subTest(kind=kind, rendering_target=target in renders):
                def barrier(txn):
                    if kind == "delete":
                        txn.insert("tombstone", {"logical_or_revision_id": target, "unit_kind": "record",
                                                 "deleted_at": txn.committed_at, "request_id": new_id()})
                    elif kind == "redaction_of":
                        txn.insert("ancestry_edge", {"child_revision": replacement, "parent_ref": target,
                                                     "edge_kind": kind})
                    else:
                        control = new_id()
                        txn.insert("record", {"revision_id": control, "logical_id": control, "kind": "control",
                                              "home_scope": self.scope, "owner": self.ids["owner"],
                                              "schema_version": 1, "source_classes": ["A"]})
                        txn.insert("control", {"revision_id": control, "control_kind": kind, "target_refs": [target],
                                               "state": "applied"})
                    txn.advance_epoch(self.scope, barrier=True)

                self.inst.committer.internal(barrier)
                self.assertNotIn((result, 0), self.structural(predicate).matches)
                self.assertNotIn((result, 0), {span.ref for span in self.snap().spans})
        e1 = self.build()
        e2_seg = self.build(tier="E2")
        snap = self.snap()
        lease = self.jobs.index_key(snap.conn, self.scope, e1.key_version)
        posting = index.decode(self.tenant, e1, index.POSTINGS, lease.use(self.jobs.clock),
                               index.body(snap.conn, self.tenant, e1)[0])
        self.assertFalse({revision for rows in posting.values() for revision, *_ in rows} & set(renders))
        protected, = self.sql("SELECT postings FROM serving.e2_body WHERE segment_id = %s",
                              (e2_seg.identity,))[0]
        posting = index.decode(self.tenant, e2_seg, index.POSTINGS, lease.use(self.jobs.clock), protected)
        self.assertFalse({revision for rows in posting.values() for revision, *_ in rows} & set(renders))

class WorkerBoundary(Integration):
    @SATISFIABLE
    def test_S1_worker_fields_bound_to_E2_job_and_SQL_grants(self):
        rev = self.put("Review #987.")
        context = self.put("Private context.")
        authored = self.add_render(rev, context_drawn_on=[context], marks=[[3, 4, "X"]], declarations=[
            {"kind": "index_term", "term": "findable", "mention": "private mention"},
            {"kind": "referent", "referent_ref": rev, "mention": "another private mention"},
        ])["result"]["revision_id"]
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (authored,))
        before = LocalIndexer(self)
        with self.assertRaises(UpmsError) as refused:
            before.call("index_fields", unit=rev)
        self.assertEqual(refused.exception.code, "forbidden")
        before.call("index_begin", scope=self.scope, mode=REBUILD, tier="E2")
        with patch("upms.index_jobs.FIELD_PAGE_BYTES", 20):
            field_bytes = bytearray()
            offset = 0
            while offset is not None:
                page = before.call("index_fields", unit=authored, offset=offset)
                self.assertLessEqual(len(page["chunk"]), 40)
                field_bytes.extend(bytes.fromhex(page["chunk"]))
                offset = page["next_offset"]
        self.assertEqual(json.loads(field_bytes), {
            "tags": ["embargo"], "declarations": [[0, "declared", "findable"], [1, "referent", rev]],
            "insertions": [[2, len(" [Bob Lee, #654]".encode())]],
        })
        with self.assertRaises(UpmsError) as refused:
            before.call("index_fields", unit=new_id())
        self.assertEqual(refused.exception.code, "forbidden")
        with psycopg.connect(self.worker_dsn, autocommit=True) as conn:
            self.assertIsNotNone(conn.execute("SELECT of_revision, of_span FROM canonical.rendering LIMIT 0"))
            self.assertIsNotNone(conn.execute("SELECT revision_id FROM serving.rendering_retired LIMIT 0"))
            for sql in ("SELECT sealed FROM canonical.rendering LIMIT 0",
                        "SELECT restriction_tags FROM canonical.record LIMIT 0",
                        "SELECT sealed FROM canonical.declaration LIMIT 0",
                        "UPDATE serving.e2_ready SET key_version = 1",
                        "UPDATE canonical.segment SET state = 'retired' WHERE false"):
                with self.subTest(sql=sql), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    conn.execute(sql)
        self.assertEqual(self.call(self.connection("cli"), "index_fields", unit=rev)["error"], "forbidden")


class LifecycleIndex(CaptureCase, Integration):
    def change(self, operation, target, **args):
        field = "event_revision" if operation == "redact" else "target_revision"
        reply = self.ok(self.connection("cli"), operation, request_id=new_id(), **{field: target}, **args)
        answer = self.envelope(reply)
        self.assertIsNone(answer["error"], answer)
        return answer["result"]

    def test_CH3_V11_old_e1_e2_retired_by_real_controls_and_new_delta_visible(self):
        corrected = self.put("Ship old #41.")
        rendered = self.add_render(corrected)["result"]["revision_id"]
        other = self.put("Keep #45 from east.")
        other_rendered = self.add_render(other)["result"]["revision_id"]
        self.build()
        self.build(tier="E2")
        before = self.structural(Or((Structural("issue", "#41"), Structural("issue", "#654"))))
        self.assertTrue({(corrected, 0), (rendered, 0), (other_rendered, 0)} <= set(before.matches))
        new = self.change("correct", corrected, replacement="Ship new #42.")["revision_id"]
        updated_render = self.change("correct", other_rendered, replacement={"edits": [
            {"insert_at": 2, "text": " [Bob Lee, #655]", "link_ref": other, "basis": "Author correction"}
        ]})["revision_id"]
        new_issue = Structural("issue", "#655")
        pending = self.structural(new_issue)
        self.assertIn((updated_render, 0), pending.unevaluated_spans)
        self.build(APPEND, tier="E2")  # Publish the new extractions and keep the older segment.
        self.assertIn((updated_render, 0), self.structural(new_issue).matches)
        redacted = self.change("redact", other, remove_spans=[{"byte_start": 5, "byte_end": 9}])["revision_id"]
        snap = self.snap()  # No publication after redaction, and E1 still serves the original prefix.
        self.assertFalse({corrected, rendered, other, other_rendered, updated_render}
                         & {span.revision for span in snap.spans})
        self.assertFalse(self.structural(Or((Structural("issue", "#41"), Structural("issue", "#654"), new_issue)),
                                         snap).matches)
        self.assertIn((new, 0), self.structural(Structural("issue", "#42"), snap).matches)
        self.assertIn((new, 0), self.structural(Phrase("Ship new"), snap).matches)
        self.assertIn(redacted, {s.revision for s in snap.spans})
