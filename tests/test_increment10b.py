"""Increment 10b offline development evidence. Model fixtures are never downloaded."""
from __future__ import annotations

from dataclasses import replace
import os
from pathlib import Path
import random
import unittest
from unittest.mock import patch

import numpy as np

from upms import chunks, config, coordination, embedding, index, lexical, similarity
from upms.errors import UpmsError

MODEL_DIR = os.environ.get("UPMS_E5_DIR")
NO_MODEL = "UPMS_E5_DIR is unset; the pinned local E5 files are required"
CHANNEL = "direct_entry"


def bind(segment, parts):
    return replace(segment, summary_ref=index.digest(parts[1]), stats_ref=index.digest(parts[2]))


class Contracts(unittest.TestCase):
    def test_CH1_every_constituent_names_a_different_embedding_version(self):
        incumbent = embedding.SERVED
        self.assertEqual(incumbent.number, 1)
        for field, value in {
            "model_revision": "another", "model_hash": "another", "tokenizer_hash": "another",
            "numeric": "float16", "query_prefix": "select: ", "passage_prefix": "passage: ",
            "header": "other", "header_maximum": 50, "chunker": "other", "target": 199,
            "maximum": 255, "overlap": 31, "renderings": True, "pooling": "unnormalized",
        }.items():
            with self.subTest(field=field):
                self.assertNotEqual(replace(incumbent, **{field: value}).identity, incumbent.identity)
        self.assertNotEqual(incumbent.identity, embedding.VERSIONS[2].identity)

    def test_CH1_body_rule_rekeys_only_version_two(self):
        current = embedding.VERSIONS[2]
        self.assertEqual(embedding.VERSIONS[1].identity,
                         "e5-1-56bf93e543f860f4841fd861a30d7d3b478619f8131077aaa72b7b2695699877")
        self.assertEqual(replace(current, text_basis="source").identity,
                         "e5-2-2cf3695b760df2b48d8093ccad5f3dfda3504579e8b5ce1035c4c4362cd373d2")
        self.assertNotEqual(current.identity, replace(current, text_basis="source").identity)
        self.assertEqual(current.body("\x85 \u00a0\x1ckept\x1f \u3000"), "\x1ckept\x1f")
        self.assertEqual(embedding.SERVED.body("\x85 text\n"), "\x85 text\n")

    def test_CH1_A03_uax29_ignored_characters_and_paragraph_boundaries(self):
        # SB3–SB8a witnesses. The last position is always the end of the text.
        for source, expected in [
            ("a\u0308.B", ["a\u0308.B"]),
            ("a.\u200eB", ["a.\u200eB"]),
            ("3.\u030814", ["3.\u030814"]),
            ("word.\u0308 NEXT", ["word.\u0308 ", "NEXT"]),
            ("word. \u0308next", ["word. \u0308next"]),
            ("Go.\r\n!Next", ["Go.\r\n", "!", "Next"]),
            ("a\n\u0308.B", ["a\n", "\u0308.", "B"]),
            ("第一句；下一句。", ["第一句；", "下一句。"]),
        ]:
            with self.subTest(source=source):
                cuts = chunks._sentences(source)
                self.assertEqual([source[a:b] for a, b in zip([0, *cuts], [*cuts, len(source)])], expected)

    def test_CH2_model_location_is_attributed_configuration(self):
        raw = config.render(tenant="tenant", data_dir="/data", socket="/run/upms.sock",
                            pg_socket_dir="/run/pg", pg_bin="/bin", owner_dir="/owner",
                            service_dir="/service", embedding_model_dir="/models/e5/onnx")
        cfg = config.parse(raw)
        self.assertEqual(cfg.embedding_model_dir, "/models/e5/onnx")
        self.assertEqual(cfg.settings()["embedding_model_dir"], cfg.embedding_model_dir)
        with self.assertRaises(config.ConfigError):
            config.parse(raw.replace(b"/models/e5/onnx", b"models/e5/onnx"))

    def test_V23_inclusive_threshold_and_three_exact_criteria(self):
        for left, right, expected in [
            ("Ｎｏｄｅ", "node", "normalized_equality"),
            ("dbabc", "dbaxy", "edit_distance"),
            ("filesystem interface", "filesystem endpoint", "shared_tokens"),
            ("dbabc", "dbxyz", None),
        ]:
            self.assertEqual(coordination.similarity_criterion(left, right), expected)
        for score, expected in [(0.84, None), (0.849999, None), (0.85, "label_embedding")]:
            self.assertEqual(coordination.similarity_criterion("db-choice", "database", label_score=lambda *_: score),
                             expected)

    def test_V30_X27_flat_groups_before_topk_and_uses_stable_ties(self):
        def candidate(revision, chunk, score, representation="original"):
            locator = similarity.Locator(revision, chunk, 0, 1, ((0, 0, 1),), 0, representation, 2)
            return locator, np.array([score], dtype=np.float32)

        data = [candidate("b", 1, .4), candidate("b", 1, .98, "rendering"),
                candidate("b", 1, .99, "rendering"), candidate("a", 1, .9),
                candidate("a", 0, .9), candidate("c", 0, .9)]
        hits = similarity.best(np.ones(1, dtype=np.float32), data, 3)
        self.assertEqual([(loc.revision, loc.chunk, loc.representation) for _, loc in hits],
                         [("b", 1, "rendering"), ("a", 0, "original"), ("a", 1, "original")])

    def test_CH2_vector_encryption_binds_version_and_expires_at_lease(self):
        seg = index.Segment("segment", "scope", 1, 2, 1, embedding.SERVED.identity, tier="A")
        loc = similarity.Locator("revision", 2, 3, 8, ((0, 3, 8),), 0, "original", 1)
        vector = np.arange(384, dtype="<f4")
        key = b"K" * 32
        builder = similarity.Builder("tenant", seg)
        builder.add(loc, vector, key)
        lease = lexical.Lease(key, 60)
        iter_clock = iter([0, 61]).__next__
        with self.assertRaises(lexical.LeaseEnded):
            builder.seal(lambda: lease.use(iter_clock))
        parts = builder.seal(lambda: lease.use(lambda: 0))
        tick = [0]
        digest = index.digest

        def finish(data):
            tick[0] = 60
            return digest(data)

        with patch.object(index, "digest", finish), patch.object(index, "_seal", wraps=index._seal) as seal:
            with self.assertRaises(lexical.LeaseEnded):
                builder.seal(lambda: lease.use(lambda: tick[0]))
            seal.assert_not_called()
        seg = bind(seg, parts)
        self.assertNotIn(vector.tobytes(), parts[0])
        self.assertNotIn(b"revision", parts[0])
        decoded = list(similarity.vectors("tenant", seg, parts, lease, lambda: 59.9))[0]
        self.assertEqual(decoded[0], loc)
        np.testing.assert_array_equal(decoded[1], vector)
        for changed, candidate_parts, clock in [
            (seg, (parts[0][:-1], *parts[1:]), 1),
            (replace(seg, version=embedding.VERSIONS[2].identity), parts, 1),
            (seg, parts, 60),
        ]:
            with self.assertRaises(UpmsError):
                list(similarity.vectors("tenant", changed, candidate_parts, lease, lambda: clock))


@unittest.skipUnless(MODEL_DIR, NO_MODEL)
class PinnedModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binding = embedding.LocalModel(MODEL_DIR)
        cls.model = cls.binding.get()

    def chunks(self, text, version, spans=None):
        raw = text.encode()
        return list(chunks.split(self.model, raw, spans or [(0, 0, len(raw))], embedding.VERSIONS[version]))

    def test_CH1_A03_version_two_requires_pinned_sentence_properties(self):
        with patch.object(chunks.regex, "__version__", "different"):
            self.assertEqual(len(self.chunks("Still a span window.", 1)), 1)
            with self.assertRaises(UpmsError) as refused:
                self.chunks("This uses the structural chunker.", 2)
        self.assertEqual(refused.exception.to_dict(),
                         {"error": "processor_ineligible", "reason": "embedding_sentence_rules"})

    def test_CH1_regions_sections_citations_and_determinism(self):
        parts = ["先行文字\r\n", "# A\nIntroduction.\n",
                 "## B\nDetail.\n- outer\n  - nested\n\n| a | b |\n| - | - |\n| 中 | en |\n",
                 "```python\n# literal\n```\n", "尾巴  \n", "  # C\nDone.\n   "]
        raw = "".join(parts).encode()
        cut = len("先行文字\r\n# A\n".encode())
        extents = [(0, 0, cut), (1, cut, len(raw))]
        actual = self.chunks(raw.decode(), 2, extents)
        self.assertEqual(actual, self.chunks(raw.decode(), 2, extents))
        self.assertEqual([raw[c.start:c.end].decode() for c in actual], parts)
        self.assertEqual([c.region for c in actual], list(range(len(parts))))
        self.assertEqual([[h.text for h in c.headings] for c in actual],
                         [[], ["A"], ["A", "B"], ["A", "B"], ["A", "B"], ["C"]])
        self.assertEqual(actual[1].spans, ((0, len(parts[0].encode()), cut),
                                            (1, cut, len((parts[0] + parts[1]).encode()))))
        self.assertEqual({c.spans[0][0] for c in self.chunks(raw.decode(), 1, extents)}, {0, 1})

    def test_CH1_matches_independent_fixed_regions_on_1000_seeded_revisions(self):
        rng = random.Random(108)
        for sample in range(1000):
            # The generator supplies its own boundary oracle by construction:
            # all blocks fit; each block starts a heading, fence or document.
            suffix = str(rng.randrange(10**5))
            regions = ["前言 " + suffix + "\n", "# Plan\nExecution.\n",
                       "## 状态\n下一步；保持。\n", "~~~text\n## literal " + suffix + "\n~~~\n   \n",
                       "# End\nConclusion.\n"]
            raw = "".join(regions).encode()
            end = 0
            expected = []
            for region in regions:
                start, end = end, end + len(region.encode())
                expected.append((start, end))
            v2 = self.chunks(raw.decode(), 2)
            self.assertEqual([(c.start, c.end) for c in v2], expected, sample)
            v1 = self.chunks(raw.decode(), 1)
            self.assertEqual([(c.start, c.end) for c in v1], [(0, len(raw))], sample)
            self.assertEqual(v1, self.chunks(raw.decode(), 1), sample)
            self.assertEqual(v2, self.chunks(raw.decode(), 2), sample)

    def test_CH1_X27_exact_windows_and_utf8_overlong_lines(self):
        word = "the "
        text = word * 770 + " "
        for version in (1, 2):
            with self.subTest(version=version):
                found = self.chunks(text, version)
                self.assertEqual([(c.start, c.end) for c in found],
                                 [(0, 1023), (895, 1919), (1791, 2815), (2687, len(text))])
        raw = ("```\n" + "中🙂 " * 500 + "\n```\n   ").encode()
        actual = self.chunks(raw.decode(), 2)
        self.assertEqual(actual[-1].end, len(raw))
        self.assertEqual(actual[0].start, 0)
        for chunk in actual:
            self.assertLessEqual(self.model.count(raw[chunk.start:chunk.end].decode().strip()), 256)
        self.assertTrue(all(a.end >= b.start for a, b in zip(actual, actual[1:])))

    def test_CH1_token_overlap_landing_inside_utf8_scalar_preserves_bytes(self):
        text = "㌕" * 300
        raw = text.encode()
        offsets = self.model.offsets(text)
        self.assertEqual(offsets[223], offsets[224])
        for version in (1, 2):
            first, second, *_ = self.chunks(text, version)
            self.assertEqual((first.start, first.end, second.start), (0, 255, 222))
            self.assertEqual(len(raw[second.start:first.end].decode()), 11)
            self.assertLessEqual(self.model.count(raw[first.start:first.end].decode()), 256)

    def test_CH1_C05_large_table_uses_whole_rows_at_gap_and_end(self):
        header = "| Date | Notes |\n| - | - |\n"
        rows = [f"| {i} | " + "Done. Next. " * 20 + "|\n" for i in range(8)]
        for tail in ("", "\n", "\nAfter."):
            with self.subTest(tail=tail):
                text = header + "".join(rows) + tail
                allowed = {0, len(header), len(text), len(text.rstrip("\n"))}
                at = len(header)
                for row in rows:
                    at += len(row)
                    allowed.add(at)
                if tail.startswith("\n"):
                    allowed.add(at + 1)
                self.assertGreater(self.model.count(text), 256)
                actual = self.chunks(text, 2)
                self.assertGreater(len(actual), 1)
                self.assertTrue(all(c.start in allowed and c.end in allowed for c in actual),
                                [(c.start, c.end) for c in actual])
                self.assertEqual("".join(text[c.start:c.end] for c in actual), text)

    def test_CH1_packing_preserves_fitting_units_beyond_target(self):
        paragraph = "the " * 220 + "\n\n"
        second = "a " * 215 + "\n"
        full = paragraph + second
        self.assertEqual([(c.start, c.end) for c in self.chunks(full, 2)],
                         [(0, len(paragraph)), (len(paragraph), len(full))])
        self.assertEqual(len(self.chunks(paragraph, 2)), 1)
        fitting_region = ("The " + "plan " * 110 + ".\n\n") * 2
        self.assertGreater(self.model.count(fitting_region), 200)
        self.assertLessEqual(self.model.count(fitting_region), 256)
        self.assertEqual(len(self.chunks(fitting_region, 2)), 1)
        chinese = "研究" * 160 + "；" + "计划" * 160 + "。"
        raw = chinese.encode()
        parts = self.chunks(chinese, 2)
        boundary = len(("研究" * 160 + "；").encode())
        self.assertIn(boundary, [c.end for c in parts])
        self.assertIn(boundary, [c.start for c in parts])
        self.assertEqual(parts[-1].end, len(raw))

    def test_CH2_model_hash_and_tokenizer_hash_are_verified_before_use(self):
        self.assertEqual(os.environ.get("ORT_DISABLE_TELEMETRY"), "1")
        for field in ("MODEL_SHA256", "TOKENIZER_SHA256"):
            with self.subTest(field=field), patch.object(embedding, field, "0" * 64):
                with self.assertRaises(UpmsError) as refusal:
                    embedding.Model(MODEL_DIR)
                self.assertEqual(refusal.exception.fields["reason"], "embedding_digest")

    def test_CH2_independent_onnx_recomputation_prefix_header_and_renderings(self):
        from tokenizers import Tokenizer
        # Set at process launch and before this import in the model loader.
        import onnxruntime as ort

        tokenizer = Tokenizer.from_file(str(Path(MODEL_DIR, "tokenizer.json")))
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        session = ort.InferenceSession(str(Path(MODEL_DIR, "model.onnx")), options,
                                       providers=["CPUExecutionProvider"])

        def reference(text):
            e = tokenizer.encode(text)
            self.assertLessEqual(len(e.ids), 512)
            tokens = np.array([e.ids], dtype=np.int64)
            outputs = session.run(None, {"input_ids": tokens, "attention_mask": np.ones_like(tokens),
                                         "token_type_ids": np.zeros_like(tokens)})
            h = outputs[0][0].astype(np.float64)
            mean = h.mean(axis=0)
            return (mean / np.linalg.norm(mean)).astype(np.float32)

        raw = "\x85\n# Recovery\nHe fixed Recovery yesterday.\n\u00a0".encode()
        extents = [(0, 0, len(raw))]
        for version in embedding.VERSIONS.values():
            inputs = list(similarity.vector_inputs(self.model, raw, "rev", extents, CHANNEL, version))
            for locator, text, headings in inputs:
                expected = ("query: " + text if version.number == 1 else
                            "passage: direct_entry | Recovery\n# Recovery\nHe fixed Recovery yesterday.")
                self.assertEqual(self.model.passage_input(text, CHANNEL, headings, version), expected)
                actual = self.model.passage(text, CHANNEL, headings, version)
                self.assertEqual(actual.dtype, np.float32)
                np.testing.assert_array_equal(actual, reference(expected))
                self.assertNotIn("Recovery", repr(locator))
        version = embedding.VERSIONS[2]
        insertion = " [Bob Lee]"
        at = raw.index(b"He") + 2
        rows = list(similarity.vector_inputs(self.model, raw, "rev", extents, CHANNEL, version,
                                             rendering="render", rendering_span=0,
                                             edits=[(at, insertion, len(raw))]))
        locator, text, headings = rows[0]
        self.assertEqual((locator.revision, locator.rendering, locator.representation), ("rev", "render", "rendering"))
        rendered = raw[:at].decode() + insertion + raw[at:].decode()
        self.assertEqual(text, rendered)
        expected = "passage: direct_entry | Recovery\n# Recovery\nHe [Bob Lee] fixed Recovery yesterday."
        self.assertEqual(self.model.passage_input(text, CHANNEL, headings, version), expected)
        np.testing.assert_array_equal(self.model.passage(text, CHANNEL, headings, version), reference(expected))
        for version in embedding.VERSIONS.values():
            np.testing.assert_array_equal(self.model.query("Recovery", version), reference("query: Recovery"))

    def test_CH2_overlong_rendering_windows_fit_the_pinned_model(self):
        raw = "\x85 He fixed it yesterday.\n\x85".encode()
        version = embedding.VERSIONS[2]
        edits = [(2, " the" * 600, len(raw))]
        windows = list(similarity.vector_inputs(self.model, raw, "rev", [(0, 0, len(raw))], CHANNEL, version,
                                                rendering="render", rendering_span=0, edits=edits))
        self.assertEqual([locator.window for locator, _, _ in windows], [0, 1, 2])
        for locator, text, headers in windows:
            self.assertEqual((locator.start, locator.end), (0, len(raw)))
            body = text.strip()
            self.assertLessEqual(self.model.count(body), 256)
            expected = "passage: direct_entry\n" + body
            self.assertEqual(self.model.passage_input(text, CHANNEL, headers, version), expected)
            self.assertLessEqual(len(self.model.tokenizer.encode(expected).ids), 512)
            np.testing.assert_array_equal(self.model.passage(text, CHANNEL, headers, version),
                                          self.model.embed(expected))
        with self.assertRaises(UpmsError) as refusal:
            self.model.passage(similarity.render_chunk(raw, 0, len(raw), edits).decode(), CHANNEL, (), version)
        self.assertEqual(refusal.exception.fields["reason"], "embedding_input_too_long")

    def test_CH3_rendering_that_fits_by_its_body_is_not_windowed(self):
        raw = b"He fixed it yesterday."
        extents = [(0, 0, len(raw))]
        edits = [(0, "\x85" * 300, len(raw)), (len(raw), "\x85" * 300, len(raw))]
        version = embedding.VERSIONS[2]
        with patch.object(chunks, "byte_windows", wraps=chunks.byte_windows) as windows:
            (locator, text, headings), = similarity.vector_inputs(
                self.model, raw, "rev", extents, CHANNEL, version,
                rendering="render", rendering_span=0, edits=edits)
        windows.assert_not_called()
        self.assertGreater(self.model.count(text), version.maximum)
        self.assertEqual((locator.start, locator.end, len(text)), (0, len(raw), len(raw) + 600))
        expected = "passage: direct_entry\nHe fixed it yesterday."
        self.assertEqual(self.model.passage_input(text, CHANNEL, headings, version), expected)
        self.assertLessEqual(len(self.model.tokenizer.encode(expected).ids), 512)
        np.testing.assert_array_equal(self.model.passage(text, CHANNEL, headings, version), self.model.embed(expected))

    def test_CH2_header_prunes_from_the_root_and_preserves_deep_heading(self):
        text = "# " + "root " * 100 + "\n## Detail\n"
        path = self.chunks(text, 2)[-1].headings
        self.assertEqual(embedding.make_header(self.model, CHANNEL, path, 48), "direct_entry | Detail")
        header = embedding.make_header(self.model, CHANNEL, path[:1], 48)
        self.assertTrue(header.endswith("root"))
        self.assertLessEqual(self.model.count(header), 48)

    def test_T55_V23_pinned_label_pairs_and_cross_language_query_branch(self):
        scores = embedding.Labels(self.binding).score
        for left, right, expected in [
            ("db-choice", "database", "label_embedding"),
            ("database", "数据库", "label_embedding"),
            ("apple", "pear", None),
        ]:
            self.assertIsNone(coordination.similarity_criterion(left, right))
            self.assertEqual(coordination.similarity_criterion(left, right, label_score=scores), expected)
        self.assertGreater(float(self.model.query("rollback plan") @ self.model.query("回滚计划")), 0.85)
