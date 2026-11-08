"""Language tags (D4 §8.3; reading I-12)."""
from __future__ import annotations

import unittest

from upms import lang


class Tags(unittest.TestCase):
    def test_spans_cover_text_disjointly(self):
        for text in ["", "abc", "恢复日志。Recovery log 先写。", "  42 ", "café 日本語 текст"]:
            spans = lang.tag(text)
            data = text.encode("utf-8")
            pos = 0
            for s in spans:
                self.assertEqual(s.byte_start, pos)
                self.assertGreater(s.byte_end, s.byte_start)
                data[s.byte_start:s.byte_end].decode("utf-8")      # on character boundaries
                pos = s.byte_end
            self.assertEqual(pos, len(data))

    def test_pilot_languages(self):
        en = lang.tag("The recovery log is written before the canonical store, so a commit survives.")
        self.assertEqual([(s.language, s.script) for s in en], [("en", "Latn")])
        self.assertGreaterEqual(en[0].confidence, lang.THRESHOLD)
        zh = lang.tag("恢复日志先于规范存储写入，因此已确认的提交在崩溃后仍然保留。")
        self.assertEqual([(s.language, s.script) for s in zh], [("zh", "Hani")])

    def test_other_language_is_not_called_english(self):
        fr = lang.tag("Le journal de récupération est écrit avant le magasin canonique.")
        self.assertEqual(fr[0].language, "fr")

    def test_low_confidence_is_und(self):
        self.assertEqual(lang.tag("purge")[0].language, "und")
        self.assertEqual([(s.language, s.confidence) for s in lang.tag("1234 !?")], [("und", None)])

    def test_mixed_text_split_at_script(self):
        spans = lang.tag("Codex 会话恢复以后，session_id 应该保持不变。")
        self.assertEqual([s.script for s in spans], ["Latn", "Hani", "Latn", "Hani"])
        self.assertTrue(all(s.language in ("zh", "en", "und") for s in spans))
        self.assertEqual(spans[1].language, "zh")

    def test_deterministic(self):
        text = "Mixed 中文 and English text, 第二句。"
        self.assertEqual(lang.tag(text), lang.tag(text))
