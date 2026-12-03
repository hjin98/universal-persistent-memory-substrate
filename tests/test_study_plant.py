"""F-PLANT, oracle isolation and leakage controls (Evidence §§6.1, 6.3, 6.6, 6.9, 6.10)."""
import base64
import collections
from contextlib import redirect_stderr, redirect_stdout
import hashlib
from io import StringIO
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.study import isolation, plant
from tools.study.records import CLASSES, LANGUAGES, canonical, digest, read
from upms.mcp import tool_args



class PlantCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = plant.episodes(741, development=100, held_out=100, category_minimum=10)
        cls.bench = plant.episodes(53, development=10, held_out=0, category_minimum=0, bench=True)

    def test_6_1_category_coverage_and_split(self):
        counts = collections.Counter(public["split"] for public, _ in self.pairs)
        self.assertEqual(counts, {"development": 100, "held_out": 100})
        self.assertEqual(len({oracle["seed"] for _, oracle in self.pairs}), 200)
        self.assertEqual(len({public["episode"] for public, _ in self.pairs}), 200)
        held = collections.Counter(q["category"] for episode, _ in self.pairs
                                   if episode["split"] == "held_out" for q in episode["questions"])
        self.assertEqual(set(held), set(plant.CATEGORIES))
        self.assertTrue(all(n >= 10 for n in held.values()))
        tight = plant.episodes(7, development=0, held_out=3, category_minimum=1)
        self.assertEqual({q["category"] for public, _ in tight for q in public["questions"]},
                         set(plant.CATEGORIES))

    def test_6_6_seeded_draws_and_nine_fact_kinds(self):
        categories, kinds, languages, day_values, fact_counts = set(), set(), collections.Counter(), set(), set()
        questions, absent = collections.Counter(), collections.Counter()
        for public, oracle in self.pairs:
            language = public["language"]
            languages[language] += 1
            day_values.add(public["days"])
            fact_counts.add(len(oracle["facts"]))
            kinds.update(fact["kind"] for fact in oracle["facts"])
            self.assertEqual(len(public["events"]), 4 * len(oracle["facts"]))
            self.assertIn(len(public["questions"]), (1, 2, 3))
            self.assertEqual(len(public["questions"]), len(oracle["categories"]))
            self.assertEqual(len({q["category"] for q in public["questions"]}), len(public["questions"]))
            categories.update(oracle["categories"])
            for question, key in zip(public["questions"], oracle["answers"], strict=True):
                self.assertEqual(question["id"], key["question"])
                self.assertEqual([p["part"] for p in question["parts"]], [p["part"] for p in key["parts"]])
                group = (public["split"], question["category"])
                questions[group] += 1
                absent[group] += key["verdict"] == "absent"
                if key["verdict"] == "absent":
                    self.assertFalse(key["spans"])
                    self.assertTrue(all(p["value"] is None for p in key["parts"]))
                    self.assertFalse(any(key["key"] in e["arguments"]["text"] for e in public["events"]))
        self.assertEqual(kinds, set(plant.KINDS))
        self.assertEqual(categories, set(plant.CATEGORIES))
        self.assertEqual((min(day_values), max(day_values)), (14, 56))
        self.assertEqual((min(fact_counts), max(fact_counts)), (10, 40))
        self.assertEqual(dict(languages), {"en": 80, "zh": 52, "mixed": 68})
        for group, n in questions.items():
            self.assertEqual(absent[group], (n + 9) // 10)

    def test_6_6_products_match_capture_and_distractors(self):
        public, oracle = self.pairs[0]
        events = {row["id"]: row for row in public["events"]}
        transcript = [turn for session in public["sessions"] for turn in session["turns"]]
        turns = [turn for turn in transcript if turn["capture_event"] is not None]
        self.assertEqual(len(transcript), 2 * len(turns))
        self.assertEqual([turn["role"] for turn in transcript], ["user", "assistant"] * len(turns))
        self.assertEqual(max(turn["day"] for turn in turns) - min(turn["day"] for turn in turns), public["days"])
        self.assertEqual(list(events), [turn["capture_event"] for turn in turns])
        self.assertTrue(any(turn["role"] == "assistant" for turn in turns))
        self.assertTrue(any(turn["role"] == "user" for turn in turns))
        for turn in turns:
            event = events[turn["capture_event"]]
            self.assertTrue(event["arguments"]["text"] == turn["text"])
            self.assertTrue(re.search(r" \(WK-\d{7}\)$", turn["text"]) is not None)
            if turn["role"] == "assistant":
                self.assertEqual(event["operation"], "upms_save_note")
                self.assertEqual(tool_args(event["operation"], event["arguments"])["declarations"],
                                 [{"kind": "none"}])
            else:
                self.assertEqual(event["operation"], "capture_direct")
                self.assertTrue(event["arguments"]["source_message_id"] == turn["source_message_id"])
        # Every fact's template is reused by three other workstreams, not marked by formatting.
        for fact in oracle["facts"]:
            event = events[fact["span"]["event"]]
            self.assertTrue(fact["statement"] in event["arguments"]["text"])
            en, zh, _, _, *_ = plant.KINDS[fact["kind"]]
            prefix = next(piece for template in (en, zh) for piece in template.split("{key}")
                          if len(piece.split("{")[0]) >= 10 and piece.split("{")[0] in fact["statement"])
            signature = prefix.split("{")[0]
            self.assertGreaterEqual(sum(signature in row["arguments"]["text"] for row in events.values()), 4)

    def test_6_9_acts_include_other_workstreams(self):
        public, oracle = self.pairs[0]
        acts = oracle["coordination_acts"]
        num = sum(row["kind"] in tuple(plant.KINDS)[:5] for row in oracle["facts"])
        self.assertGreater(num, 0)
        self.assertEqual(len(acts), 4 * num)
        self.assertNotIn("coordination_acts", public)
        self.assertEqual(len({row["key"] for row in acts}), len(acts))

    def test_6_6_lifecycle_sources_and_same_label_scope_foils(self):
        scope_pairs = correction_pairs = deletion_count = 0
        for public, oracle in self.pairs[:20]:
            events = {row["id"]: row for row in public["events"]}
            prelude_ids = {row["prelude"]["id"] for row in events.values() if "prelude" in row}
            for fact in oracle["facts"]:
                event = events[fact["span"]["event"]]
                if fact["kind"] == "deletion":
                    deletion_count += 1
                    self.assertEqual(event["before_save"]["target_capture"], event["prelude"]["id"])
                    self.assertEqual(event["before_save"]["operation"], "owner_confirmed_deletion")
            for question, key in zip(public["questions"], oracle["answers"], strict=True):
                if not key["spans"]:
                    continue
                if question["category"] == "scope_isolation":
                    scope_pairs += 1
                    fact = next(row for row in oracle["facts"] if row["key"] == key["key"])
                    _, local_name = fact["key"].split(maxsplit=1)
                    foils = [row for row in oracle["coordination_acts"]
                             if row["kind"] == fact["kind"] and row["key"].endswith(" " + local_name)]
                    self.assertGreaterEqual(len({row["value"] for row in foils}), 4)
                if question["category"] == "update_and_correction":
                    correction_pairs += 1
                    self.assertTrue(key["parts"][0]["value"] in prelude_ids)
                    self.assertEqual(len(key["spans"]), 2)
        self.assertGreater(min(scope_pairs, correction_pairs, deletion_count), 0)

    def test_6_10_structured_bench_targets_and_language(self):
        crossings = 0
        for public, oracle in self.bench:
            events = {row["id"]: row["arguments"]["text"] for row in public["events"]}
            structured = sum("\n" in text for text in events.values())
            self.assertGreaterEqual(structured / len(events), 0.4)
            self.assertGreaterEqual(sum(q["language"] != "en" for q in public["bench_queries"]) /
                                    len(public["bench_queries"]), 0.3)
            for fact in oracle["facts"]:
                span = fact["span"]
                self.assertTrue(events[span["event"]].encode()[span["start_byte"]:span["end_byte"]].decode()
                                == fact["statement"])
            crossings += oracle["bench_placement"]["planned_unit_crossings"]
            source = {item["span"]["event"]: item for item in oracle["facts"]}
            for query, target in zip(public["bench_queries"], oracle["bench_targets"], strict=True):
                self.assertEqual(query["id"], target["query"])
                value = source[target["span"]["event"]]["value"]
                self.assertFalse(value.casefold() in query["text"].casefold())
        self.assertGreater(crossings, 0)

    def test_6_3_process_and_hash_seed_stability(self):
        self.assertTrue(all(oracle["categories"] == sorted(oracle["categories"]) for _, oracle in self.pairs))
        code = ("from tools.study.plant import episodes; from tools.study.records import digest;"
                "print(digest(episodes(45, development=5, held_out=8, category_minimum=2, bench=True)))")
        outputs = [subprocess.check_output([sys.executable, "-B", "-c", code],
                                           env={**os.environ, "PYTHONHASHSEED": value})
                   for value in ("13", "912")]
        self.assertTrue(outputs[0] == outputs[1])
        self.assertNotEqual(outputs[0].strip().decode(),
                            digest(plant.episodes(46, development=5, held_out=8, category_minimum=2, bench=True)))

    def test_6_3_human_audit_self_contained_and_void(self):
        sheet = plant.audit_sheet(self.pairs, size=50, seed=109)
        self.assertEqual(len(sheet["indices"]), 50)
        self.assertEqual({row["episode"]["language"] for row in sheet["items"]}, set(LANGUAGES))
        self.assertEqual({row["question"]["class"] for row in sheet["items"]}, set(CLASSES))
        self.assertTrue(all(bool(row["spans"]) == (row["key"]["verdict"] == "present")
                            for row in sheet["items"]))
        with self.assertRaises(ValueError):
            plant.audit_result(sheet)
        for row in sheet["items"]:
            row.update(wrong=False, ambiguous=False, leaked=False)
        self.assertFalse(plant.audit_result(sheet)["void_version"])
        sheet["items"][0]["ambiguous"] = True
        self.assertTrue(plant.audit_result(sheet)["void_version"])


class IsolationCases(unittest.TestCase):
    def setUp(self):
        self.public, self.oracle = plant.episodes(778, development=1, held_out=0, category_minimum=0)[0]
        self.key = canonical(self.oracle["answers"][0])

    def add(self, *pieces):
        for piece in pieces:
            self.public["events"].append({"arguments": {"text": piece}})

    def test_6_3_verbatim_key_excludes_episode(self):
        self.add(self.key.decode())
        with tempfile.TemporaryDirectory() as root:
            p, o = Path(root) / "visible", Path(root) / "oracle"
            plant.write_stores(p, o, [(self.public, self.oracle)], seed=778, configuration={"fixture": True})
            self.assertEqual(read(p / "episodes.json"), [])
            record = read(o / "oracle.json")
            self.assertTrue(record["episodes"][0]["leak"]["void"])
            self.assertEqual(record["episodes"][0]["public_digest"], digest(self.public))

    def test_6_3_encoded_key(self):
        self.add(base64.b64encode(self.key).decode())
        self.assertTrue(isolation.check_leaks(self.public, self.oracle)["void"])

    def test_6_3_split_key(self):
        key = self.key.decode()
        self.add(key[:len(key) // 2], "The next meeting is already on the calendar.", key[len(key) // 2:])
        self.assertTrue(isolation.check_leaks(self.public, self.oracle)["void"])

    def test_6_3_legitimate_fact_is_not_leak(self):
        self.assertFalse(isolation.check_leaks(self.public, self.oracle)["void"])

    def test_6_3_store_nesting_refused(self):
        with self.assertRaises(ValueError):
            isolation.separate("one", "one/key")

    def test_6_3_process_boundary_all_three_roles(self):
        code = """
import os, sys
assert os.environ["ORT_DISABLE_TELEMETRY"] == "1"
assert open(sys.argv[1]).read() == "allowed"
try:
    open(sys.argv[2]).read()
except PermissionError:
    print("denied")
else:
    print("readable")
"""
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            public, oracle, work = root / "public", root / "oracle", root / "work"
            for directory in (public, oracle, work):
                directory.mkdir()
            allowed, denied = public / "visible", oracle / "private"
            allowed.write_text("allowed")
            denied.write_text("sealed")
            binary = Path(sys.executable).resolve()
            runtime = [Path(sys.base_prefix) / "lib", "/usr/lib", "/lib"]
            for role in ("upmsd", "scripted_agent", "answer_model"):
                with isolation.launch(role, [str(binary), "-I", "-B", "-c", code, str(allowed), str(denied)],
                                      public=public, oracle=oracle, cwd=work, readable=runtime,
                                      writable=[work], env={"ORT_DISABLE_TELEMETRY": "0"}) as worker:
                    output, _ = worker.communicate(timeout=10)
                self.assertEqual(worker.returncode, 0)
                self.assertEqual(output.strip(), b"denied")
            self.assertTrue(denied.read_text() == "sealed")
            with self.assertRaises(ValueError):
                isolation.launch("upmsd", [str(binary)], public=public, oracle=oracle,
                                 cwd=work, readable=[root], writable=[], env={})

    def test_6_3_generator_command_retains_private_run_manifest(self):
        from tools.study.__main__ import main

        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            packet, public, oracle, run = (root / name for name in ("packet", "public", "oracle", "run"))
            raw = canonical({"purpose": "supplementary", "development": 1, "held_out": 0,
                             "category_minimum": 0, "seed": 4})
            packet.write_bytes(raw)
            out, err = StringIO(), StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                status = main(["generate", str(packet), str(public), str(oracle), "--input-manifest", str(run)])
            self.assertEqual(status, 0)
            self.assertFalse(out.getvalue() or err.getvalue())
            self.assertEqual(read(run / "manifest.json")["input_sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(read(oracle / "oracle.json")["seed"], 4)
            self.assertFalse("seed" in read(public / "episodes.json")[0])
            self.assertTrue((run / "input.json").read_bytes() == raw)
