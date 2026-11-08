"""BCP 47 well-formedness (F-I1-08; RFC 5646 Appendix A examples)."""
from __future__ import annotations

import unittest

from upms.bcp47 import is_well_formed


class Tags(unittest.TestCase):
    GOOD = ["und", "en", "zh", "zh-Hans", "zh-Hant-HK", "de-419", "es-419", "sr-Latn-RS",
            "sl-rozaj-biske", "de-CH-1901", "hy-Latn-IT-arevela", "zh-yue-HK", "x-whatever",
            "qaa-Qaaa-QM-x-southern", "de-Qaaa", "en-US-u-islamcal", "zh-CN-a-myext-x-private",
            "en-a-myext-b-another", "i-klingon", "en-GB-oed", "zh-min-nan", "sgn-BE-FR"]
    BAD = ["", "de-419-DE", "a-DE", "ar-a-aaa-b-bbb-a-ccc", "sl-rozaj-rozaj", "en_US",
           "english-x", "123", "en-", "-en", "zh-Hans-Hant", "x", "en-x", "é"]

    def test_examples(self):
        for t in self.GOOD:
            with self.subTest(tag=t):
                self.assertTrue(is_well_formed(t))
        for t in self.BAD:
            with self.subTest(tag=t):
                self.assertFalse(is_well_formed(t))

    def test_sql_constraint_accepts_what_the_validator_accepts(self):
        import re
        from importlib import resources
        ddl = resources.files("upms.db").joinpath("migrations", "0001_canonical.sql").read_text()
        sql = re.compile(re.search(r"CHECK \(language ~ '([^']+)'\)", ddl).group(1))
        for t in self.GOOD:
            with self.subTest(tag=t):
                self.assertIsNotNone(sql.match(t))
