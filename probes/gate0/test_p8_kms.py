"""Tests of the P-8 probe on small corpora (no network, no credential).

Run from the repository root:
    .dev/env/bin/python -I probes/gate0/test_p8_kms.py
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location("p8kms", os.path.join(HERE, "p8_kms.py"))
p8 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p8)

SMALL = ["--events", "8", "--after", "3"]


@contextlib.contextmanager
def patched(obj, name, value):
    orig = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield orig
    finally:
        setattr(obj, name, orig)


class Probe(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="p8t")
        self.work = os.path.join(self.tmp, "work")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def go(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = p8.main(["--workdir", self.work, *SMALL, *argv])
        text = out.getvalue()
        self.assertNotIn(self.tmp, text)                  # no path of this machine in the result
        self.assertNotIn(self.tmp, err.getvalue())
        return json.loads(text), code

    def test_a_small_run_passes_every_check_and_cleans_up(self):
        r, code = self.go()
        self.assertEqual((code, r["outcome"], r["reasons"]), (0, "pass", []))
        self.assertTrue(all(r["checks"].values()))
        self.assertEqual(len(r["checks"]), 13)
        s = r["inventory"]
        self.assertEqual(s["units"], 11)
        self.assertEqual(s["places_searched"]["archive_files"], 2)          # A3 on each target
        self.assertGreater(s["places_searched"]["postgresql_files"]["wal"], 0)
        self.assertGreater(s["expected_archive_holders"], 0)
        # The limits travel with the result (F-I7S-02).
        self.assertEqual(set(r["limits"]), {"remote_target", "provider_held", "search_method", "snapshot",
                                            "file_classes", "concurrency", "staging", "destruction"})
        # Not vacuous: every unit's aborted form is found, under its listed candidate; an expired
        # cached copy is found and listed; provider-held copies are reported, not silently passed.
        self.assertEqual(s["aborted_forms_found"], 11)
        self.assertEqual(s["expired_cache_copies_found"], 1)
        self.assertGreater(s["listed_but_inaccessible"], 0)
        for u in s["sample"]:
            self.assertGreaterEqual(u["found"], 4)
        self.assertEqual(r["destruction_deferred"]["after_a2"]["holders"], [["remote", "provider_held"]])
        self.assertEqual(r["cleanup"], {"cluster_stopped": True, "committer_closed": True, "work": "removed"})
        self.assertFalse(os.path.lexists(self.work))

    def test_a_copy_outside_the_inventory_fails_the_probe(self):
        real = p8.search

        def planted(env, work, revs):
            # A wrapped form left in a stray file of the instance: a copy the inventory does not list.
            current = p8.unit_keys(env, [revs[0]])[revs[0]][2]
            with open(os.path.join(env["instance_dir"], "stray.bin"), "wb") as f:
                f.write(current)
            return real(env, work, revs)

        with patched(p8, "search", planted):
            r, code = self.go()
        self.assertEqual(code, 1)
        self.assertIn("every_copy_found_is_listed", r["reasons"])
        self.assertEqual(r["inventory"]["unlisted_copies"], 1)

    def test_an_unlisted_archive_copy_fails_the_probe(self):
        real = p8.keys.inventory_copies

        def without_archives(*a, **kw):
            return [x for x in real(*a, **kw) if x["kind"] != "archive"]

        with patched(p8.keys, "inventory_copies", without_archives):
            r, code = self.go()
        self.assertEqual(code, 1)
        self.assertIn("every_copy_found_is_listed", r["reasons"])

    def test_an_unlisted_candidate_fails_the_probe(self):
        real = p8.keys.inventory_copies

        def without_candidates(*a, **kw):
            return [x for x in real(*a, **kw) if x["kind"] != "candidate"]

        with patched(p8.keys, "inventory_copies", without_candidates):
            r, code = self.go()
        self.assertEqual(code, 1)
        self.assertIn("every_copy_found_is_listed", r["reasons"])

    def test_an_expired_cache_copy_left_out_of_the_inventory_fails_the_probe(self):
        def unexpired_only(cache, key_id, version):        # increment 7's first held(), F-I7P-03
            hit = cache._entries.get((key_id, version))
            if hit and cache.clock() - hit[1].unwrapped_at < p8.crypto.KEY_CACHE_SECONDS:
                return hit[1].unwrapped_at
            return None

        with patched(p8.crypto.KeyCache, "held", unexpired_only):
            r, code = self.go()
        self.assertEqual(code, 1)
        self.assertIn("every_copy_found_is_listed", r["reasons"])

    def test_an_omitted_provider_held_copy_fails_the_probe(self):
        real = p8.keys.inventory_copies

        def without_provider_held(*a, **kw):          # F-I7R-02's counterexample
            return [x for x in real(*a, **kw) if not (x["kind"] == "archive" and x["state"] == "provider_held")]

        with patched(p8.keys, "inventory_copies", without_provider_held):
            r, code = self.go()
        self.assertEqual(code, 1)
        self.assertIn("every_copy_found_is_listed", r["reasons"])

    def test_a_stray_file_inside_base_fails_the_probe(self):
        real = p8.search

        def planted(env, work, revs):                 # F-I7R-03's counterexample
            current = p8.unit_keys(env, [revs[0]])[revs[0]][2]
            with open(os.path.join(env["cluster"].data, "base", "stray.bin"), "wb") as f:
                f.write(current)
            return real(env, work, revs)

        with patched(p8, "search", planted):
            r, code = self.go()
        self.assertEqual(code, 1)
        self.assertIn("every_copy_found_is_listed", r["reasons"])
        self.assertEqual(r["inventory"]["unlisted_copies"], 1)

    def test_a_remote_holder_ignored_fails_the_probe(self):
        real = p8.keys._archive_copies_holding

        def local_only(conn, tenant, created, retired):
            ids = real(conn, tenant, created, retired)
            return [b for b in ids if conn.execute("SELECT state FROM canonical.backup_inventory WHERE backup_id = %s",
                                                   (b,)).fetchone()[0] != "provider_held"]

        with patched(p8.keys, "_archive_copies_holding", local_only):
            r, code = self.go()
        self.assertEqual(code, 1)
        self.assertIn("destruction_deferred_while_a_copy_may_exist", r["reasons"])

    def test_a_listed_copy_not_found_fails_the_probe(self):
        real = p8.archive_places

        def nothing(env, work):
            real(env, work)
            return {}

        with patched(p8, "archive_places", nothing):
            r, code = self.go()
        self.assertEqual(code, 1)
        self.assertIn("none_missing_from_the_search", r["reasons"])


class Compare(unittest.TestCase):
    """``compare`` on hand-made places (F-I7P-04's four counterexamples among them)."""

    def setUp(self):
        self.forms = {"a": {"wrapper": "A", "bytes": b"a", "committed": True},     # superseded, A retired
                      "b": {"wrapper": "B", "bytes": b"b", "committed": True},     # current, B live
                      "x": {"wrapper": "X", "bytes": b"x", "committed": False}}    # aborted under candidate X
        self.listed = [{"kind": "wrapped", "identity": "A", "current": False, "recoverable": True},
                       {"kind": "wrapped", "identity": "B", "current": True, "recoverable": True},
                       {"kind": "candidate", "identity": "X", "state": "abandoned", "recoverable": False},
                       {"kind": "archive", "target_id": "t", "name": "n1", "wrapper": "A", "state": "current"},
                       {"kind": "archive", "target_id": "r", "name": "n0", "wrapper": "A", "state": "provider_held"},
                       {"kind": "cache", "identity": "upmsd"}]
        self.found = [{"place": "database", "where": "canonical.key_inventory", "hits": ["form:b", "header:b", "key_id"]},
                      {"place": "database_files", "where": "heap", "hits": ["form:a", "form:b", "form:x", "key_id"]},
                      {"place": "database_files", "where": "wal", "hits": ["form:a", "header:x"]},
                      {"place": "archive", "target_id": "t", "where": "n1", "hits": ["form:a", "key_id"]},
                      {"place": "cache", "where": "upmsd", "hits": ["unwrapped"]}]

    def cmp(self, found=None, listed=None, forms=None, expected=None):
        return p8.compare(self.found if found is None else found, self.listed if listed is None else listed,
                          self.forms if forms is None else forms, "b",
                          {("t", "n1"), ("r", "n0")} if expected is None else expected)

    def test_the_fixture_passes_and_reports_the_provider_held_copy(self):
        v = self.cmp()
        self.assertEqual((v["unlisted"], v["missing"]), ([], []))
        self.assertEqual([x["name"] for x in v["inaccessible"]], ["n0"])

    def test_a_recoverable_historical_form_found_nowhere_is_missing(self):
        found = [f for f in self.found if f["place"] not in ("database_files", "archive")]
        listed = [x for x in self.listed if x["kind"] != "archive"]
        self.assertTrue(self.cmp(found, listed)["missing"])
        # Not required once its wrapper can no longer unwrap it.
        gone = [dict(x, recoverable=False) if x.get("identity") == "A" else x for x in listed]
        self.assertEqual(self.cmp(found, gone)["missing"], [])

    def test_an_invented_history_entry_is_missing(self):
        listed = self.listed + [{"kind": "wrapped", "identity": "C", "current": False, "recoverable": False}]
        self.assertTrue(self.cmp(listed=listed)["missing"])

    def test_a_recorded_form_not_listed_is_unlisted(self):
        listed = [x for x in self.listed if x.get("identity") != "A"]
        self.assertTrue(self.cmp(listed=listed)["unlisted"])

    def test_header_hits_are_assessed(self):
        for bad in ({"place": "database", "where": "canonical.result_record", "hits": ["header:a"]},
                    {"place": "database", "where": "canonical.key_inventory", "hits": ["form:b", "header:a"]},
                    {"place": "instance_file", "where": "objects", "hits": ["header:b"]},
                    {"place": "archive", "target_id": "t", "where": "n1", "hits": ["form:a", "header:b"]}):
            found = [f for f in self.found if not (f["place"] == bad["place"] and f["where"] == bad["where"])]
            self.assertTrue(self.cmp(found + [bad])["unlisted"], bad)

    def test_an_extra_form_inside_a_listed_archive_is_unlisted(self):
        found = [f for f in self.found if f["place"] != "archive"]
        found.append({"place": "archive", "target_id": "t", "where": "n1", "hits": ["form:a", "form:b"]})
        self.assertTrue(self.cmp(found)["unlisted"])

    def test_an_aborted_form_needs_its_listed_candidate_and_postgresql_files(self):
        listed = [x for x in self.listed if x["kind"] != "candidate"]
        self.assertTrue(self.cmp(listed=listed)["unlisted"])
        found = self.found + [{"place": "database", "where": "canonical.key_inventory", "hits": ["form:x"]}]
        self.assertTrue(self.cmp(found)["unlisted"])

    def test_postgresql_files_outside_relations_and_the_log_are_unlisted(self):
        found = self.found + [{"place": "database_files", "where": "pg_stat", "hits": ["form:b"]}]
        self.assertTrue(self.cmp(found)["unlisted"])

    def test_each_listed_copy_not_found_is_missing(self):
        for drop in ("database", "archive", "cache"):
            found = [f for f in self.found if f["place"] != drop]
            self.assertTrue(self.cmp(found)["missing"], drop)
        # A current listed archive not found is missing, not inaccessible.
        listed = [dict(x, state="current") if x.get("name") == "n0" else x for x in self.listed]
        self.assertTrue(self.cmp(listed=listed)["missing"])
        # An archive in staging at search time is missing.
        self.assertTrue(self.cmp(listed=self.listed + [{"kind": "staging", "archive_id": "s", "cut": None}])["missing"])

    def test_an_expected_holder_left_out_is_unlisted_even_if_provider_held(self):
        # F-I7R-02: the inaccessible copy is still part of the expected population.
        listed = [x for x in self.listed if x.get("state") != "provider_held"]
        v = self.cmp(listed=listed)
        self.assertTrue(v["unlisted"])
        self.assertEqual(v["inaccessible"], [])
        twice = self.listed + [x for x in self.listed if x.get("name") == "n0"]
        self.assertTrue(self.cmp(listed=twice)["unlisted"])

    def test_a_listed_archive_the_probe_did_not_write_is_missing(self):
        self.assertTrue(self.cmp(expected={("t", "n1")})["missing"])

    def test_postgresql_files_are_classed_by_their_names(self):
        for rel, cls in (("base/5/16384", "heap"), ("base/5/16384_fsm", "heap"), ("base/5/16384.1", "heap"),
                         ("base/5/16384_vm.2", "heap"), ("pg_wal/000000010000000000000001", "wal"),
                         ("base/stray.bin", "other:base/stray.bin"), ("base/5/stray", "other:base/5/stray"),
                         ("pg_wal/stray.bin", "other:pg_wal/stray.bin"),
                         ("pg_wal/archive_status/000000010000000000000001.done",
                          "other:pg_wal/archive_status/000000010000000000000001.done"),
                         ("global/1262", "other:global/1262")):
            self.assertEqual(p8.pg_class(rel.replace("/", os.sep)), cls, rel)
        found = self.found + [{"place": "database_files", "where": "other:base/stray.bin", "hits": ["form:b"]}]
        self.assertTrue(self.cmp(found)["unlisted"])

    def test_an_unlisted_archive_or_cache_is_unlisted(self):
        found = self.found + [{"place": "archive", "target_id": "t", "where": "n9", "hits": ["form:a"]}]
        self.assertTrue(self.cmp(found)["unlisted"])
        listed = [x for x in self.listed if x["kind"] != "cache"]
        self.assertTrue(self.cmp(listed=listed)["unlisted"])


if __name__ == "__main__":
    unittest.main()
