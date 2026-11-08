"""Language tags (D4 §8.3; reading I-12; F-I2-11)."""
from __future__ import annotations

import unittest

from upms import lang

# A fixed evaluation set for the tagging rule: (text, expected [(language, script)] per span).
# Positive, other-language, ambiguous and mixed cases; the outcomes are what this rule must keep.
EVALUATION = [
    ("The recovery log is written before the canonical store, so a commit survives.", [("en", "Latn")]),
    ("We decided to keep deletion of other sessions' records behind direct entry.", [("en", "Latn")]),
    ("恢复日志先于规范存储写入，因此已确认的提交在崩溃后仍然保留。", [("zh", "Hans")]),
    ("我们决定让其他会话记录的删除必须由所有者直接输入。", [("zh", "Hans")]),
    ("恢復日誌先於規範存儲寫入，因此已確認的提交在崩潰後仍然保留。", [("zh", "Hant")]),
    ("Le journal de récupération est écrit avant le magasin canonique.", [("fr", "Latn")]),
    ("Das Wiederherstellungsprotokoll wird vor dem Speicher geschrieben.", [("de", "Latn")]),
    ("The recovery log is durable. Le journal de récupération est durable et fiable.",
     [("en", "Latn"), ("fr", "Latn")]),
    ("The recovery log is durable, le journal de récupération est durable et fiable",
     [("en", "Latn"), ("fr", "Latn")]),
    ("We should ship it today; der Speicher ist noch nicht bereit", [("en", "Latn"), ("de", "Latn")]),
    # Split at the switch; the Spanish clause scores about 0.51 over all languages, so it is und.
    ("I said that the release is late but la fecha de entrega es mañana por la tarde",
     [("en", "Latn"), ("und", "Latn")]),
    ("The commit survives a crash because the log is written first", [("en", "Latn")]),
    ("Hello friend, bonjour monsieur", [("en", "Latn"), ("fr", "Latn")]),
    ("Yes, the release is ready for the owner to review", [("en", "Latn")]),
    # Not split: one side is not confident on its own (recorded limit of the rule).
    ("Thanks, merci", [("en", "Latn")]),
    ("Привет друг, привіт друже як справи", [("und", "Cyrl")]),
    ("purge", [("und", "Latn")]),
    ("1234 !?", [("und", "Zyyy")]),
]


class Tags(unittest.TestCase):
    def test_spans_cover_text_disjointly(self):
        for text in ["", "abc", "恢复日志。Recovery log 先写。", "  42 ", "café 日本語 текст",
                     "One. Two! Three? 四。", "かな漢字カナ"] + [t for t, _ in EVALUATION]:
            spans = lang.tag(text)
            data = text.encode("utf-8")
            pos = 0
            for s in spans:
                self.assertEqual(s.byte_start, pos)
                self.assertGreater(s.byte_end, s.byte_start)
                data[s.byte_start:s.byte_end].decode("utf-8")      # on character boundaries
                pos = s.byte_end
            self.assertEqual(pos, len(data))

    def test_evaluation_set(self):
        for text, expected in EVALUATION:
            with self.subTest(text=text[:30]):
                got = [(s.language, s.script) for s in lang.tag(text)]
                self.assertEqual(got, expected)

    def test_tagged_pilot_languages_are_confident(self):
        for text, expected in EVALUATION:
            for s, (lang_, _) in zip(lang.tag(text), expected):
                if lang_ != "und":
                    self.assertGreaterEqual(s.confidence, lang.THRESHOLD)

    def test_language_run_boundary_inside_one_script(self):
        text = "The recovery log is durable. Le journal de récupération est durable et fiable."
        spans = lang.tag(text)
        self.assertEqual(len(spans), 2)
        self.assertEqual(text.encode()[spans[1].byte_start:].decode().split()[0], "Le")

    def test_kanji_in_japanese_text_is_not_chinese(self):
        spans = lang.tag("復元ログは正準ストアより先に書き込まれます。")
        self.assertEqual({s.language for s in spans}, {"ja"})
        self.assertIn("Hani", {s.script for s in spans})

    def test_language_run_inside_one_sentence(self):                    # F-I3-03
        text = "The recovery log is durable, le journal de récupération est durable et fiable"
        spans = lang.tag(text)
        self.assertEqual(text.encode()[spans[1].byte_start:].decode().split()[0], "le")

    def test_scripts_outside_the_table_stay_apart(self):                # F-I5-04
        spans = lang.tag("ক அ")
        self.assertEqual([s.script for s in spans], ["Beng", "Taml"])
        spans = lang.tag("ᚠᚢ ᚦ ጀ")                                          # Runic, then Ethiopic
        self.assertEqual(len(spans), 2)
        unlisted = lang.tag("𐌰𐌱 𓀀")                                           # Gothic, Egyptian: not in the table
        self.assertEqual(len(unlisted), 2)
        self.assertEqual({s.script for s in unlisted}, {"Zzzz"})

    def test_combining_marks_stay_with_their_base(self):
        spans = lang.tag("café")
        self.assertEqual(len(spans), 1)
        self.assertEqual(len(lang.tag("cafe\u0301 bien")), 1)

    def test_chinese_script(self):
        self.assertEqual(lang.chinese_script("我们"), "Hans")
        self.assertEqual(lang.chinese_script("我們"), "Hant")
        self.assertEqual(lang.chinese_script("中文"), "Hani")          # no distinguishing character
        self.assertEqual(lang.chinese_script("们們"), "Hani")          # both

    def test_mixed_text_split_at_script(self):
        spans = lang.tag("Codex 会话恢复以后，session_id 应该保持不变。")
        self.assertEqual([s.script for s in spans], ["Latn", "Hans", "Latn", "Hans"])

    def test_deterministic(self):
        text = "Mixed 中文 and English text, 第二句。 Encore une phrase."
        self.assertEqual(lang.tag(text), lang.tag(text))
