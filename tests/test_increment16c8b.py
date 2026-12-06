"""Increment 16c-8b fixtures and deterministic chunk checks."""
from __future__ import annotations

from itertools import islice
import unittest

from upms import analyzer, lang

from . import fstruct, test_reference_chunker as reference_checks
from .fretrieval import F_ENV_BYTES, F_ENV_COUNT, F_ENV_SEED, F_MIX, f_env


class Fixtures(unittest.TestCase):
    def test_round_two_archive_cases_skip_without_unix_sockets(self):
        from importlib.util import find_spec, module_from_spec, spec_from_file_location
        from unittest.mock import patch

        from . import test_restore_assembly

        source = find_spec("tests.test_increment16c8b_db").origin
        spec = spec_from_file_location("tests._s8b_no_unix", source)
        module = module_from_spec(spec)
        with patch.object(test_restore_assembly, "UNIX", False):
            spec.loader.exec_module(module)
        self.assertTrue(getattr(module.ArchiveCases, "__unittest_skip__", False))

    def test_F_ENV_is_seeded_and_has_the_bound_shape(self):
        first = list(f_env(limit=5))
        self.assertEqual(first, list(islice(f_env(), 5)))
        self.assertNotEqual(first, list(f_env(limit=5, seed=F_ENV_SEED + 1)))
        count = size = 0
        for position, payload in f_env():
            self.assertEqual(position, count)
            count += 1
            size += len(payload)
        self.assertEqual((count, size), (F_ENV_COUNT, F_ENV_BYTES))

    def test_F_MIX_declares_span_language_and_embedded_latin_tokens(self):
        self.assertEqual({item.kind for item in F_MIX}, {"note", "coordination", "checkpoint"})
        for fixture in F_MIX:
            encoded = fixture.text.encode()
            observed = tuple((span.byte_start, span.byte_end, span.language, span.script)
                             for span in lang.tag(fixture.text))
            with self.subTest(kind=fixture.kind):
                self.assertEqual(observed, fixture.spans)
            for part, (start, end, language, script) in zip(fixture.parts, fixture.spans, strict=True):
                self.assertTrue(encoded[start:end] == part.text.encode(), "span bytes changed")
                analyses = analyzer.query_analyses(part.text, language, script)
                terms = {token.text for analysis in analyses for token in analysis}
                self.assertTrue(set(part.terms) <= terms, "expected analyzer token missing")


class ChunkFixtures(unittest.TestCase):
    def test_CH_1_seeded_environment_chunks_are_repeatable_and_bounded(self):
        content = [(fixture.text, fixture.spans) for fixture in fstruct.FIXTURES]
        content.extend((raw.decode(), ((0, len(raw)),)) for _, raw in f_env(limit=1000))
        for ordinal, (text, spans) in enumerate(content):
            for version in (1, 2):
                with self.subTest(ordinal=ordinal, version=version):
                    actual = reference_checks.production(text, version, spans)
                    self.assertEqual(actual, reference_checks.production(text, version, spans))
                    if ordinal >= len(fstruct.FIXTURES):
                        self.assertEqual(reference_checks.violations(text, spans, version, actual), [])

    @unittest.expectedFailure  # D4 §9.7 reference agreement awaits OQ29.
    def test_CH_1_seeded_environment_agrees_with_the_reference(self):
        mismatches = len(reference_checks.fstruct_disagreements())
        for _, raw in f_env(limit=1000):
            text, spans = raw.decode(), ((0, len(raw)),)
            for version in (1, 2):
                actual = reference_checks.production(text, version, spans)
                expected = reference_checks.reference.reference_chunks(text, version, reference_checks.TOKENS, spans)
                mismatches += reference_checks.plain(actual) != reference_checks.plain(expected)
        self.assertEqual(mismatches, 0)
