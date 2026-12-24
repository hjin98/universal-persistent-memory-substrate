"""F-11E-R3-01 at the registered PostgreSQL/MCP release boundary."""
import base64
from collections import Counter
import os
import random
from unittest.mock import patch

from upms import overview, search, tokens
from upms.delivery import DATA_NOTICE
from upms.errors import UpmsError

from .test_increment11e_repair2_db import ProjectionMatrix
from .test_increment11e_repair_db import ReviewFixture
from .test_increment11a_db import word
from .test_overview import SCAN_CLOCK
from .test_session_capture import NONE, fields


class ContextPaging(ReviewFixture):
    pages = ProjectionMatrix.pages

    def test_R3_01_default_context_checkpoint_and_bilingual_hits_to_last_page(self):
        needle, task = word("topic"), word("task")
        texts = {}
        for vocabulary in (
            "workers track delays in remote services and record each retry in a shared migration notebook",
            "工作 人员 记录 迁移 进度 服务 延迟 重新 尝试 查阅 笔记 后续 处理 状态",
        ):
            words = vocabulary.split()
            for length in (100, 300):
                for copy in range(2):
                    content = [words[(i + copy) % len(words)] for i in range(length - 1)]
                    content.insert(length // 2, needle)
                    text = " ".join(content)
                    texts[self.put(text)] = text
        hub = {self.create(key=word("hub"), value="Weekly hub entry.")["revision_id"] for _ in range(10)}
        server, out, conn = self.mcp_server()
        checkpoint = self.save_task(task, needle, conn)

        with patch.object(overview, "time", SCAN_CLOCK), patch.object(
                search, "_query_vector", return_value=(None, "embedding_model", 0)):
            for detail in ("index", "excerpt"):
                with self.subTest(detail=detail):
                    hits, lines, handles = Counter(), Counter(), Counter()
                    args = {"task_ref": task, "detail": detail}
                    pages = self.pages(server, out, "get_context", args)
                    for page, (env, body, rendered) in enumerate(pages, 1):
                        self.assertEqual(env["bounds"]["class_limit"], 1500)
                        self.assertEqual(env["detail"], detail)
                        self.assertLessEqual(env["sizes"]["content_ref"], 1500)
                        items = body["retrieval"]["items"]
                        if page == 1:
                            self.assertTrue(body["lines"] and body["lines"][0]["sources"][0]["revision_id"] == checkpoint,
                                            "checkpoint must lead the first page")
                            self.assertTrue(items, "first page must include a hit")
                            self.measure(detail, body, rendered)
                        self.assertTrue(body["lines"] or items, "empty content page")
                        for line in body["lines"]:
                            handles[line["handle"]] += 1
                            refs = {source["revision_id"] for source in line["sources"]}
                            lines.update(refs & (hub | {checkpoint}))
                        for item in items:
                            ref = item["revision_ref"]
                            self.assertTrue(ref in texts, "unexpected retrieval hit")
                            original = texts[ref]
                            hits[ref] += 1
                            snippet = item["excerpt"]
                            self.assertTrue(snippet in original and needle in snippet, "excerpt must contain the match")
                            if detail == "index":
                                self.assertLessEqual(self.sizer.count(snippet), 40)
                            self.assertEqual(item["selected_span"]["span"], [ref, 0])
                    self.assertEqual(lines, Counter(hub | {checkpoint}), "hub or checkpoint lost or repeated")
                    self.assertEqual(hits, Counter(texts.keys()), "hit lost or repeated")
                    self.assertTrue(all(count == 1 for count in handles.values()), "hub handle repeated")
                    first = max(hits, key=lambda ref: self.sizer.count(texts[ref]))
                    env, expanded, expansion_text = self.tool(
                        server, out, "expand", revision=first, span=0, detail="full")
                    self.assertIsNone(env["error"])
                    self.assertIsNotNone(expanded)
                    self.assertTrue(texts[first] in expansion_text, "expansion must carry the complete original")

    def save_task(self, task, needle, conn):
        followup = " ".join("confirm the weekly import checks and record progress before the next review".split() * 12)
        doc = {**fields(task), "objective": needle, "confirmed_work": [{"text": followup}], "decision_refs": [],
               "open_questions": [], "artifact_refs": [], "obligation_refs": [], "blockers": [], "next_steps": []}
        written = self.checkpoint(doc, conn, declarations=NONE)
        self.assertIsNone(written["error"])
        return written["result"]["revision_id"]

    def test_R3_01_long_hit_is_shortened_on_the_checkpoint_page(self):
        needle, task = word("topic"), word("task")
        original = needle + " " + "数据 分析 结果 需要 验证 安全 状态 以及 记录 进度 " * 30
        revision = self.put(original)
        server, out, conn = self.mcp_server()
        checkpoint = self.save_task(task, needle, conn)
        with patch.object(overview, "time", SCAN_CLOCK), patch.object(
                search, "_query_vector", return_value=(None, "embedding_model", 0)):
            env, page, _ = self.tool(server, out, "get_context", task_ref=task)
        self.assertEqual(env["bounds"]["class_limit"], 1500)
        self.assertEqual(env["detail"], "excerpt")
        self.assertIsNotNone(page)
        self.assertTrue(page["lines"] and page["lines"][0]["sources"][0]["revision_id"] == checkpoint)
        self.assertEqual(len(page["retrieval"]["items"]), 1, "a long hit must coexist with the checkpoint")
        hit, = page["retrieval"]["items"]
        self.assertTrue(hit["selected_span"]["span"] == [revision, 0])
        self.assertTrue(original.startswith(hit["excerpt"]))
        self.assertGreaterEqual(self.sizer.count(hit["excerpt"]), 35)
        self.assertLess(self.sizer.count(hit["excerpt"]), 240)

    def test_R3_01_compact_continuation_preserves_bindings_and_legacy_verification(self):
        key = self.inst.server_key
        extra = {"f": "ab" * 32, "n": 1}
        options = {"kind": "continuation", "tenant": self.tenant, "principal": self.ids["owner"],
                   "bind": "session", "plan": "selection"}
        for compact in (False, True):
            token = tokens.issue(key, **options, scopes=[self.scope], position=42, extra=extra,
                                 now=1000, compact=compact)
            opened = tokens.verify(key, token, **options, now=1001)
            self.assertEqual((opened.scopes, opened.position, opened.extra["f"]), ((self.scope,), 42, extra["f"]))
            changes = [{"bind": "second"}, {"principal": "second"}, {"tenant": "second"}, {"now": 4601}]
            if compact:
                changes.append({"plan": "second"})
            for changed in changes:
                with self.assertRaises(UpmsError):
                    tokens.verify(key, token, **{"now": 1001, **options, **changed})

    def structure_size(self, fixed, text_tokens):
        """The mean size over 16 seeded sets of opaque tokens. Their random text alone moves one page by 20 tokens."""
        rng, sizes = random.Random("F-11E-R3-01"), []
        for _ in range(16):
            stand_in = dict(fixed)
            for name in ("checkpoint_watermark", "consistency_token", "continuation_token"):
                prefix, raw = fixed[name].split(".")
                stand_in[name] = prefix + "." + base64.urlsafe_b64encode(rng.randbytes(len(raw) * 3 // 4)).decode().rstrip("=")
                self.assertEqual(len(stand_in[name]), len(fixed[name]))
            sizes.append(self.sizer.count(overview._render(stand_in, None)))
        return sum(sizes) / len(sizes) + text_tokens

    def check_structure(self, fixed, text_tokens):
        self.assertLessEqual(self.structure_size(fixed, text_tokens), 500,
                             "fixed structure is over a third of the default content bound")

    def test_R3_01_the_structure_check_counts_the_whole_page(self):
        opaque = {"checkpoint_watermark": "v2." + "A" * 86, "consistency_token": "v2." + "A" * 86,
                  "continuation_token": "v2." + "A" * 155}
        self.check_structure({**opaque, "text": "word " * 200}, 20)
        for words, text_tokens in ((300, 20), (200, 120)):
            with self.subTest(words=words), self.assertRaises(self.failureException):
                self.check_structure({**opaque, "text": "word " * words}, text_tokens)

    def measure(self, detail, body, rendered):
        fixed = {**body, "lines": [], "retrieval": {**body["retrieval"], "items": []}}
        encode = lambda value: overview._render(value, None)
        whole = self.sizer.count(encode(fixed))
        categories = ((DATA_NOTICE, "notice"), (overview.COVERAGE, "coverage"),
                      ("Retrieval:", "retrieval.summary"), ("Overview stale", "stale"),
                      ("Restore", "restore_coverage"))
        fixed_lines = [(line, name) for line in rendered.splitlines() for prefix, name in categories
                       if line.startswith(prefix)]
        text_tokens = self.sizer.count("\n".join(line for line, _ in fixed_lines))
        if os.environ.get("UPMS_R3_MEASURE"):
            print(f"R3 fixed {detail} JSON {whole}", flush=True)
            for key in fixed:
                if key == "retrieval":
                    continue
                minus = {name: value for name, value in fixed.items() if key != name}
                print(f"R3 field JSON {detail} {key} {whole - self.sizer.count(encode(minus))}", flush=True)
            for key in fixed["retrieval"]:
                minus = {**fixed, "retrieval": {name: value for name, value in fixed["retrieval"].items() if key != name}}
                print(f"R3 field JSON {detail} retrieval.{key} {whole - self.sizer.count(encode(minus))}", flush=True)
            for line, name in fixed_lines:
                print(f"R3 field text {detail} {name} {self.sizer.count(line)}", flush=True)
            print(f"R3 fixed {detail} text {text_tokens}", flush=True)
        self.check_structure(fixed, text_tokens)
