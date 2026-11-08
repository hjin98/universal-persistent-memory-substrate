"""BCP 47 well-formedness (F-I1-08; RFC 5646 Appendix A examples)."""
from __future__ import annotations

import unittest

import psycopg

from upms.bcp47 import is_well_formed

from .base import DbCase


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



class DatabaseAgrees(DbCase):
    """The database enforces the same rules at every canonical span write (F-I2-01)."""

    def test_sql_function_agrees_with_python(self):
        tags = Tags.GOOD + Tags.BAD + ["de-DE-1901-1901", "en-a-bbb-x-a-ccc", "x-a-b", "zh-Hant-TW",
                                        "en-US-POSIX", "abcdefghi", "en-123", "en-1234", "i-unknown"]
        for t in tags:
            with self.subTest(tag=t):
                self.assertEqual(self.sql("SELECT canonical.bcp47_well_formed(%s)", (t,))[0][0],
                                 is_well_formed(t))

    def test_invalid_tag_cannot_be_written(self):
        self.sql("INSERT INTO upms_meta.tenant (tenant_id) VALUES ('t') ON CONFLICT DO NOTHING")
        with psycopg.connect(self.super_dsn, autocommit=True) as c:
            c.execute("SET session_replication_role = replica")   # skip foreign keys for this check
            row = ("r-bcp47", "t", 1, "2026-11-08T00:00:00Z", "A")
            for tag, ok in (("de-419-DE", False), ("sl-rozaj-rozaj", False), ("x-whatever", True)):
                with self.subTest(tag=tag):
                    insert = ("INSERT INTO canonical.span (revision_id, span_no, tenant_id, commit_position,"
                              " committed_at, byte_start, byte_end, source_class, language)"
                              " VALUES (%s, %s, %s, %s, %s, 0, 1, %s, %s)")
                    args = (row[0] + tag, 0, *row[1:], tag)
                    if ok:
                        c.execute(insert, args)
                    else:
                        with self.assertRaises(psycopg.errors.CheckViolation):
                            c.execute(insert, args)
