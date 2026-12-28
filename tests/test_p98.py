"""P98 witnesses for D4 §§9.1, 9.6, 10.2 and 10.3 and D2 §3.4."""
from contextlib import nullcontext
import hmac
import json
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from upms import analyzer, borders, canonical, capture, daemon, gateb_entry, index, lang, lexical, reads, referents, search
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD

from . import test_increment16c8a_db
from .test_overview import SCAN_CLOCK
from .test_p97 import PASSAGE
from .test_session_capture import NONE, fields


class StoredFixture(test_increment16c8a_db.FragmentCase):
    def note(self, *pieces):
        return self.put("".join(pieces), [(piece, "en", "Latn") for piece in pieces])

    def drain(self, mode):
        if mode == REBUILD:
            self.jobs.queue(self.scope, new_id(), "E1")
        for turn in range(12):
            work = [job["mode"] for job in self.jobs.schedule(tier="E1") if job["scope"] == self.scope]
            if not work:
                self.assertGreater(turn, 0)
                return
            self.assertEqual(work, [mode])
            self.build(mode, tier="E1")
        self.fail("E1 did not drain its due work")

    def entries(self):
        out = {}
        with self.inst.committer.reading({self.scope}), reads.read_snapshot(self.core_dsn) as conn:
            for segment in index.published(conn, self.tenant, self.scope):
                sealed = index.body(conn, self.tenant, segment)[2]
                lease = self.jobs.index_key(conn, self.scope, segment.key_version)
                stats = index.decode(self.tenant, segment, index.STATISTICS, lease.use(self.jobs.clock), sealed)
                entries = {}
                for revision, runs in stats.get("borders", {}).items():
                    self.assertEqual(stats["border_comparison"], borders.IDENTITY)
                    for first, (last, ciphertext) in runs.items():
                        purpose = index._border_purpose(revision, int(first), last)
                        entries[revision, int(first), last] = index.decode(
                            self.tenant, segment, purpose, lease.use(self.jobs.clock), bytes.fromhex(ciphertext))
                out[segment.identity] = entries
        return out

    def negatives(self, *refs):
        with self.only(*refs):
            env, result, _ = self.search(query_text="quokka", routes={"lexical": "quokka"})
        self.assertIsNone(env["error"], env)
        self.assertEqual(result["coverage"]["execution"]["total"], {"status": "exact", "unit": "item", "value": 0})
        self.assertNotIn("border_note", result["coverage"]["processing"])


class BatchCuts(StoredFixture):
    def test_p98_whole_runs_across_batch_cuts(self):
        self.jobs.batch_spans = 5
        first = self.note("First ", "report ", "filed.")
        hidden = self.note("Hidden ", "note.")
        self.embargo(hidden)
        second = self.note("Public ", "record ", "here.")
        larger = self.note(*("alpha ", "beta ", "gamma ", "delta ", "epsilon ", "zeta ", "eta."))
        small = self.note("Final ", "words.")
        expected = {(ref, 0, count - 1) for ref, count in
                    ((first, 3), (hidden, 2), (second, 3), (larger, 7), (small, 2))}

        def complete():
            entries = self.entries()
            self.assertEqual(set().union(*map(set, entries.values())), expected,
                             "D4 §9.2 requires a seal for every complete stored run")
            self.negatives(first, second, larger, small)
            return entries

        self.drain(APPEND)
        self.assertGreaterEqual(len(complete()), 3)
        self.jobs.batch_spans, self.jobs.batch_bytes = 10, 43
        self.drain(REBUILD)
        self.assertGreaterEqual(len(complete()), 3)
        self.jobs.batch_spans, self.jobs.batch_bytes = 20, 1 << 20
        before = len(self.entries())
        self.build(MERGE, tier="E1")
        self.assertEqual(len(complete()), before - 1)


class PurgeRuns(StoredFixture):
    def test_p98_purge_rebinds_only_surviving_runs(self):
        removed = self.note("Burn ", "purgeflank.")
        first = self.note("An owl ", "flies.")
        self.build(APPEND, tier="E1")
        second = self.note("A hawk ", "lands.")
        self.build(APPEND, tier="E1")
        self.assertEqual(len(self.entries()), 2)
        old = self.entries()
        former = next(part for part, entries in old.items() if (removed, 0, 1) in entries)
        untouched = next(part for part in old if part != former)
        self.finish_purge(self.drop([removed])["deletion_id"])
        new = self.entries()
        self.assertEqual(len(new), 2)
        self.assertNotIn(former, new)
        self.assertEqual(new[untouched], old[untouched])
        replacement = next(entries for part, entries in new.items() if part != untouched)
        self.assertEqual(replacement, {(first, 0, 1): [[" owl", True, "flie"]]},
                         "D2 §3.4 preserves the complete neighbor, with its own flanks only")
        self.assertFalse(self.sql("SELECT 1 FROM serving.e1_body WHERE segment_id=%s", (former,)))
        self.negatives(first, second)
        print("P98 purge entries before/after", sorted(map(len, old.values())), sorted(map(len, new.values())))


class LargeRuns(StoredFixture):
    def test_p98_oversize_file_gets_a_batch_of_its_own(self):
        before = self.note("An earlier note.")
        raw = b"cedar " * 190_000
        cuts = (0, 450_000, 900_000, len(raw))
        spans = [(a, b, "R", lang.TaggedSpan(a, b, "en", "Latn", .9)) for a, b in zip(cuts, cuts[1:])]
        with patch.object(capture, "spans_for", return_value=spans):
            result = capture.capture_direct(self.inst.committer, self.inst.store, principal=self.ids["owner"],
                                            scope=self.scope, request_id=new_id(), file_type="text", text=raw)
        self.assertEqual(result.outcome, "committed", result)
        revision = result.result["revision_id"]
        after = self.note("A later note.")
        self.drain(APPEND)
        self.assertIn((revision, 0, 2), set().union(*map(set, self.entries().values())),
                      "A complete 1.14 MB stored run needs its entry")
        with reads.read_snapshot(self.core_dsn) as conn:
            parts = index.published(conn, self.tenant, self.scope)
            self.assertEqual([set(part.span_ranges) for part in parts], [{before}, {revision}, {after}])
        self.negatives(before, revision, after)


class RetryCuts(StoredFixture):
    def test_p98_batch_cut_keeps_earlier_fresh_span_due(self):
        self.jobs.batch_spans = 3
        note = self.note("First ", "mixed ", "retry.")
        neighbor = self.note("Another fresh note.")
        self.sql("INSERT INTO serving.index_retry (tenant_id, scope_id, tier, program, revision_id, span_no,"
                 " attempts, retry_at, reason, isolated) SELECT %s, %s, 'E1', %s, %s, span_no, 1,"
                 " statement_timestamp(), 'payload_integrity', false FROM generate_series(1, 2) span_no",
                 (self.tenant, self.scope, analyzer.VERSION, note))
        self.drain(APPEND)
        self.assertIn((note, 0, 2), set().union(*map(set, self.entries().values())),
                      "Cutting a due retry must not advance the seek point past its earlier fresh span")
        self.negatives(note, neighbor)


class LateNote(StoredFixture):
    def test_rp98_a_note_that_was_late_as_a_whole_goes_on_in_normal_batches(self):
        """F-RP98-01, D4 §9.6: one key lease must carry a batch. A note of 10 MiB may have over 20,000 spans."""
        self.jobs.batch_spans, sizes, batch = 5, [], self.jobs._e1_batch

        def counted(*args):
            sizes.append(len(batch(*args)))
            return batch(*args)

        note = self.note(*("alpha ", "beta ", "gamma ", "delta ", "epsilon ", "zeta ", "eta."))
        self.sql("INSERT INTO serving.index_retry (tenant_id, scope_id, tier, program, revision_id, span_no,"
                 " attempts, retry_at, reason, isolated) SELECT %s, %s, 'E1', %s, %s, span_no, 1,"
                 " statement_timestamp(), 'key_deadline', false FROM generate_series(0, 6) span_no",
                 (self.tenant, self.scope, analyzer.VERSION, note))
        with patch.object(self.jobs, "_e1_batch", counted):
            self.drain(APPEND)
        self.assertEqual([size for size in sizes if size], [5, 2])


class BorderLeases(StoredFixture):
    def test_p98_one_border_key_lookup_per_segment(self):
        revisions = {self.note("Report ", "filed.") for _ in range(3)}
        self.build(APPEND, tier="E1")
        revisions.add(self.note("Another ", "report."))
        self.build(APPEND, tier="E1")
        snapshot = self.snap()
        spans = [span for span in snapshot.spans if span.revision in revisions]
        with self.inst.committer.reading({self.scope}), patch.object(self.jobs, "index_key", wraps=self.jobs.index_key) as key:
            got = snapshot.border_candidates(spans, {"quokka"}, index_key=key, clock=self.jobs.clock, stop=None)
        self.assertEqual(got, {})
        self.assertEqual(key.call_count, 2, "§9.6 permits one still-live lease per segment")


class Served(test_increment16c8a_db.FragmentCase):
    def test_p98_names_keep_signs_and_reindex_old_keys(self):
        names = ("C#", "C", "#general", "@ops")
        targets = {name: self.put(f"An unrelated target numbered {n}.") for n, name in enumerate(names)}
        result = self.ok(self.mcp, "save_note", request_id=new_id(), text="Declared names.",
                         declarations=[{"kind": "referent", "mention": name, "referent_ref": ref}
                                       for name, ref in targets.items()])
        declaration = self.envelope(result)["result"]["revision_id"]
        self.build(tier="E1")

        def resolved(query):
            env, answer, _ = self.search(query_text=query)
            self.assertIsNone(env["error"], env)
            return {row["resolved_to"] for row in answer["plan"]["resolved"] if row["basis"] == "declaration"}

        self.assertEqual(resolved("「C#」"), {targets["C#"]}, "D4 §10.2 resolves the declared spelling")
        self.assertEqual(resolved("C"), {targets["C"]})
        self.assertEqual(resolved("＃general？"), {targets["#general"]})
        self.assertEqual(resolved("「@ops」"), {targets["@ops"]})
        for query in ("general", "ops"):
            self.assertEqual(resolved(query), set())

        key = self.inst.committer.content_key()
        old = b"\x01" + hmac.digest(key, canonical.dumps(["referent-phrase-v2", ["c"]]), "sha256")
        self.sql("UPDATE canonical.declaration SET mention_key=%s WHERE revision_id=%s AND declaration_no=0",
                 (old, declaration))
        self.assertEqual(resolved("C"), {targets["C"]})
        with self.inst.committer.reading({self.scope}):
            self.assertEqual(referents.backfill(self.inst.committer), (declaration, 0))
            self.assertIsNone(referents.backfill(self.inst.committer))
        self.assertEqual(resolved("C#"), {targets["C#"]})
        self.assertEqual(resolved("C"), {targets["C"]})

    def test_rp98_context_has_no_passage_notice(self):
        """W-107: "No other answer has the sentence." Context joins its words with OR and finds this note."""
        revision = self.put("Dockerコンテナ", (("Docker", "en", "Latn"), ("コンテナ", "ja", "Kana")))
        single = self.put("A Docker inventory.")
        self.build(tier="E1")
        conn = self.session()
        for objective, population in (("Docker コンテナ", (revision, single)), ("Docker inventory", (single,))):
            with self.subTest(objective=objective):
                task = new_id()
                self.assertIsNone(self.checkpoint({**fields(task), "objective": objective}, conn,
                                                  declarations=NONE)["error"])
                with self.only(*population), patch("upms.overview.time", SCAN_CLOCK):
                    out = self.send(conn, "get_context", task_ref=task, detail="index")
                self.assertIsNone(self.envelope(out)["error"], out)
                retrieval = json.loads(out["result"])["retrieval"]
                self.assertNotIn("passage_notice", retrieval["coverage"])
                self.assertNotIn(PASSAGE, out["content"])
                self.assertIn(population[0], [item["revision_ref"] for item in retrieval["items"]])


class Backfill(unittest.TestCase):
    def test_p98_backfill_drains_pages_then_waits(self):
        now = [0.0]
        moments = iter([0, .25, .5, .75, 1, 60.5, None])
        calls = []

        def wait(_):
            moment = next(moments)
            if moment is None:
                return True
            now[0] = moment
            return False

        def backfill(_committer, cursor):
            calls.append((now[0], cursor))
            return ("old", 0) if len(calls) == 1 else None

        inst = SimpleNamespace(cfg=None, committer=SimpleNamespace(reading=nullcontext),
                               index_outbox=Mock(), projection=Mock())
        service = SimpleNamespace(instance=inst, _stop=SimpleNamespace(wait=wait))
        with (patch.object(gateb_entry, "admit", return_value=nullcontext()),
              patch.object(daemon.time, "monotonic", lambda: now[0]),
              patch.object(referents, "backfill", side_effect=backfill)):
            daemon.Daemon._project_hubs(service)
        self.assertEqual(calls, [(0, None), (.25, ("old", 0)), (60.5, None)],
                         "An exhausted legacy scan must quiesce while projection continues")
        self.assertEqual(inst.projection.run.call_count, 6)
