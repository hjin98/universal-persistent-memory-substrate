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
        self.assertEqual(len(r["checks"]), 10)
        s = r["inventory"]
        self.assertEqual(s["units"], 11)
        self.assertGreater(s["places_searched"]["postgresql_files"], 0)
        self.assertEqual(s["places_searched"]["archives"], 1)
        # Not vacuous: every unit has its current form, its PostgreSQL files and the archive found.
        for u in s["sample"]:
            self.assertGreaterEqual(u["found"], 3)
        self.assertEqual(r["destruction"]["first_attempt"]["deferred"], ["archive_copies"])
        self.assertEqual(r["cleanup"], {"cluster_stopped": True, "committer_closed": True, "work": "removed"})
        self.assertFalse(os.path.lexists(self.work))

    def test_a_copy_outside_the_inventory_fails_the_probe(self):
        real = p8.search

        def planted(env, work, revs, forms):
            # A wrapped form left in a stray file of the instance: a copy the inventory does not list.
            current = p8.unit_keys(env, [revs[0]])[revs[0]][2]
            with open(os.path.join(env["instance_dir"], "stray.bin"), "wb") as f:
                f.write(current)
            return real(env, work, revs, forms)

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

    def test_a_listed_copy_not_found_fails_the_probe(self):
        real = p8.archive_places

        def nothing(env, work):
            real(env, work)
            return {}

        with patched(p8, "archive_places", nothing):
            r, code = self.go()
        self.assertEqual(code, 1)
        self.assertIn("none_missing_from_the_search", r["reasons"])

    def test_compare_classifies_each_place(self):
        listed = [{"kind": "wrapped", "identity": "a", "since": 1, "until": 5, "current": False},
                  {"kind": "wrapped", "identity": "b", "since": 5, "until": None, "current": True},
                  {"kind": "archive", "name": "x", "wrapper": "a"},
                  {"kind": "cache", "identity": "upmsd"}]
        forms = {"a": b"A", "b": b"B"}
        ok = [{"place": "database", "where": "canonical.key_inventory", "hits": ["form:b", "key_id"]},
              {"place": "database_files", "where": "pg", "hits": ["form:a", "form:b"]},
              {"place": "archive", "where": "x", "hits": ["form:a"]},
              {"place": "cache", "where": "upmsd", "hits": ["unwrapped"]}]
        self.assertEqual(p8.compare(ok, listed, forms, "b"), {"unlisted": [], "missing": []})
        # The old form in the live table, a stray table, an archive under the wrong wrapper, an
        # unlisted archive and an instance file are each unlisted.
        for bad in ({"place": "database", "where": "canonical.key_inventory", "hits": ["form:a"]},
                    {"place": "database", "where": "canonical.result_record", "hits": ["key_id"]},
                    {"place": "archive", "where": "x", "hits": ["form:b"]},
                    {"place": "archive", "where": "y", "hits": ["form:a"]},
                    {"place": "instance_file", "where": "objects", "hits": ["header:a"]}):
            self.assertTrue(p8.compare(ok + [bad], listed, forms, "b")["unlisted"], bad)
        # A listed archive, the cache or the current form not found is missing.
        for drop in range(len(ok)):
            if ok[drop]["place"] == "database_files":
                continue
            self.assertTrue(p8.compare(ok[:drop] + ok[drop + 1:], listed, forms, "b")["missing"], drop)
        # A form the probe recorded but the inventory does not list is missing.
        self.assertTrue(p8.compare(ok, listed, {**forms, "c": b"C"}, "b")["missing"])


if __name__ == "__main__":
    unittest.main()
