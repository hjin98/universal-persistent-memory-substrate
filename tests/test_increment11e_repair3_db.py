"""F-11E-R3-01 at the registered PostgreSQL/MCP release boundary."""
import base64
from collections import Counter
import os
import random
import re
from unittest.mock import patch

from upms import coordination, overview, restore_coverage, search, tokens
from upms.delivery import DATA_NOTICE
from upms.errors import UpmsError
from upms.ids import new_id

from .test_increment11e_repair2_db import ProjectionMatrix
from .test_increment11e_repair_db import ReviewFixture
from .test_increment11a_db import word
from .test_overview import SCAN_CLOCK
from .test_session_capture import NONE, fields

BACKUP = "Backup: no verified off-machine archive; see upms backup status"        # D4 §14.5: no archive here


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
        self.build()
        hub = {self.create(key=word("hub"), value="Weekly hub entry.")["revision_id"] for _ in range(10)}
        server, out, conn = self.mcp_server()
        checkpoint = self.save_task(task, needle, conn)

        for built in (False, True):
            if built:
                self.build(tier="A")
            with patch.object(overview, "time", SCAN_CLOCK), patch.object(
                    search, "_query_vector", return_value=(None, "embedding_model", 0)):
                for detail in ("index", "excerpt"):
                    with self.subTest(detail=detail, built=built):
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
                                skipped = body["retrieval"]["coverage"]["skipped"]
                                self.assertIn("embedding_model" if built else "a_unbuilt",
                                              [row["reason"] for row in skipped])
                                fixed, text_tokens = self.measure(detail, body, rendered)
                                # Keep the existing cap for the same fixed fields, and charge the new W-65
                                # rendering and the second sentence of the notice (Amendment 16) to the
                                # whole page checked against the 1,500-token bound above.
                                status = " " + coordination.STATUS_NOTICE
                                later = self.sizer.count("\n".join(self.page_marks(body))) + self.sizer.count(status)
                                self.assertTrue(fixed["notice"].endswith(status))
                                self.check_structure({**fixed, "notice": fixed["notice"].removesuffix(status)},
                                                     text_tokens - later)
                                if detail == "excerpt":
                                    checkpoint_text = next(line for line in rendered.splitlines()
                                                           if f"[{body['lines'][0]['handle']}]" in line)
                                    checkpoint_cost = (self.sizer.count(overview._render(body["lines"][0], None))
                                                       + self.sizer.count(checkpoint_text))
                                    fixed_cost = self.sizer.count(overview._render(fixed, None)) + text_tokens
                                    self.assertGreater(checkpoint_cost, (1500 - fixed_cost) // 4)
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
        # An oversized checkpoint that leaves room for one hit. Random names and tokens change a page by some
        # twenty tokens, so the room must be larger than that.
        sentence = "confirm the weekly import checks and record progress before the next review"
        followup = " ".join([sentence] * 2)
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
        self.assertLessEqual(env["sizes"]["content_ref"], 1500)
        self.assertEqual(env["detail"], "excerpt")
        self.assertIsNotNone(page)
        self.assertTrue(page["lines"] and page["lines"][0]["sources"][0]["revision_id"] == checkpoint)
        self.assertEqual(len(page["retrieval"]["items"]), 1, "a long hit must coexist with the checkpoint")
        hit, = page["retrieval"]["items"]
        self.assertTrue(hit["selected_span"]["span"] == [revision, 0])
        self.assertTrue(original.startswith(hit["excerpt"]))
        self.assertGreaterEqual(self.sizer.count(hit["excerpt"]), 35)
        self.assertLess(self.sizer.count(hit["excerpt"]), 240)

    def test_p32r2_a_stale_page_with_a_restore_gap_still_serves_its_first_rows(self):
        """F-B28-07: the fixed parts of a stale answer after a restore are counted as they are sent, beside a checkpoint,
        and the walk reaches every hit. At `excerpt` the shorter checkpoint fits beside those parts whatever the random
        tokens and identities cost, the longer one never does. Then no hit goes ahead of it (§10.8, Amendment 2): the page
        has the notice, the name of the start and no row (§11.1, Amendment 16; W-63 (e)), and its recovery goes on."""
        needle = word("topic")
        texts = {self.put(f"{needle} note {n}. " + "数据 分析 结果 需要 验证 安全 状态 以及 记录 进度 " * 10) for n in range(4)}
        self.build()
        server, out, conn = self.mcp_server()
        checkpoints = {}
        empty = ("confirmed_work", "decision_refs", "obligation_refs", "artifact_refs", "open_questions", "blockers", "next_steps")
        for fits, changed in ((True, dict.fromkeys(empty, [])),
                              (False, {"next_steps": ["repeat the measurement with the second instrument"] * 12})):
            task = word("task")
            doc = {**fields(task), "objective": needle, **changed}
            checkpoints[fits] = task, self.checkpoint(doc, conn, declarations=NONE)["result"]["revision_id"]
        self.inst.projection.drain_ready(1024)
        self.create(key=word("late"))                           # beyond the projection's cut
        gap = [f"records committed between 2026-01-0{n}T00:00:00+00:00 and 2026-01-0{n}T01:00:00+00:00 may be missing"
               f" (restore {new_id()})" for n in (1, 2)]

        def page_of(detail, env, body, rendered, start=None):
            self.assertEqual((body["stale"], body["restore_coverage"], body["as_of"]), (True, gap, None))
            fixed, text_tokens = self.measure(detail, body, rendered, start)
            rows = sum(self.sizer.count(overview._render(row, None))
                       for row in [*body["lines"], *body["retrieval"]["items"]])
            text_rows = [line for line in rendered.splitlines() if line.startswith("[")]
            self.assertEqual(len(text_rows), len(body["lines"]) + len(body["retrieval"]["items"]))
            rows += sum(map(self.sizer.count, text_rows))
            size = self.sizer.count(overview._render(fixed, None)) + text_tokens
            # Nothing that is sent is left out of the count; only the joints between the parts differ.
            self.assertAlmostEqual(size + rows, env["sizes"]["content_ref"], delta=4 + 2 * len(text_rows))
            self.assertLessEqual(env["sizes"]["content_ref"], 1500)

        for detail, fits in (("index", True), ("index", False), ("excerpt", True), ("excerpt", False)):
            task, checkpoint = checkpoints[fits]
            with self.subTest(detail=detail, fits=fits), patch.object(overview, "time", SCAN_CLOCK), \
                    patch.object(overview, "SCAN_COMMITS", 0), \
                    patch.object(restore_coverage, "gap_lines", return_value=gap), \
                    patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
                args = {"task_ref": task, "detail": detail}
                if detail == "excerpt" and not fits:
                    env, body, rendered = self.tool(server, out, "get_context", **args)
                    page_of(detail, env, body, rendered, start=checkpoint)
                    self.assertEqual((env["status"], body["lines"], body["retrieval"]["items"], body["continuation_token"]),
                                     ("budget_limited", [], [], None))
                    self.assertEqual(body["starting_checkpoint"], {"revision_id": checkpoint})
                    call, = env["next_calls"]
                    self.assertEqual((call["tool"], call["args"]), ("upms_get_context", {"task_ref": task, "detail": "index"}))
                    args = call["args"]
                hits = Counter()
                for page, (env, body, rendered) in enumerate(self.pages(server, out, "get_context", args)):
                    page_of(args["detail"], env, body, rendered)
                    self.assertTrue(body["lines"] or body["retrieval"]["items"], "a page without a row")
                    if not page:
                        self.assertEqual(body["lines"][0]["sources"][0]["revision_id"], checkpoint)
                    hits.update(item["revision_ref"] for item in body["retrieval"]["items"])
                self.assertEqual(hits, Counter([*texts, checkpoints[not fits][1]]))     # it has the same objective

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
        """The mean size over 16 seeded sets of opaque tokens and clock times, at one fixed set of scope identities. The
        random text of the tokens alone moves one page by 20 tokens. An identity is the same on every page of a store:
        it is drawn once, not averaged. Over 60 of them the largest page measured 493 to 501."""
        rng, sizes = random.Random("F-11E-R3-01"), []
        skipped = (fixed.get("retrieval") or {}).get("coverage", {}).get("skipped", ())
        scopes = {scope: "".join(rng.choices("abcdefghijklmnopqrstuvwxyz234567", k=len(scope)))
                  for scope in sorted({row["scope"] for row in skipped if "scope" in row})}
        for _ in range(16):
            stand_in = dict(fixed)
            if fixed.get("as_of"):
                stand_in["as_of"] = re.sub(r"\.\d+", lambda part: "." + "".join(rng.choices("0123456789", k=len(part[0]) - 1)),
                                           fixed["as_of"])
            for name in ("consistency_token", "continuation_token", "watermark"):
                if fixed.get(name) is None:
                    continue
                prefix, raw = fixed[name].split(".")
                stand_in[name] = prefix + "." + base64.urlsafe_b64encode(rng.randbytes(len(raw) * 3 // 4)).decode().rstrip("=")
                self.assertEqual(len(stand_in[name]), len(fixed[name]))
            text = overview._render(stand_in, None)
            for scope, identity in scopes.items():
                text = text.replace(scope, identity)
            sizes.append(self.sizer.count(text))
        return sum(sizes) / len(sizes) + text_tokens

    def check_structure(self, fixed, text_tokens):
        size = self.structure_size(fixed, text_tokens)
        if os.environ.get("UPMS_R3_MEASURE"):
            print(f"R3 structure {size} {fixed.get('as_of')}", flush=True)
        self.assertLessEqual(size, 500,
                             "fixed structure is over a third of the default content bound")

    def test_R3_01_the_structure_check_counts_the_whole_page(self):
        opaque = {"consistency_token": "v2." + "A" * 86, "continuation_token": "v2." + "A" * 155}
        self.check_structure({**opaque, "text": "word " * 265}, 20)
        for words, text_tokens in ((365, 20), (265, 120)):
            with self.subTest(words=words), self.assertRaises(self.failureException):
                self.check_structure({**opaque, "text": "word " * words}, text_tokens)

    @staticmethod
    def page_marks(body):
        position = body["consistency_token"] or body.get("watermark") or "unavailable"
        return [f"As of: {body['as_of'] or 'null'}", f"Position: {position}"]

    def measure(self, detail, body, rendered, start=None):
        fixed = {**body, "lines": [], "retrieval": {**body["retrieval"], "items": []}}
        encode = lambda value: overview._render(value, None)
        whole = self.sizer.count(encode(fixed))
        # Every line of the text that is no row: a row begins with its citation in brackets.
        fixed_lines = [line for line in rendered.splitlines() if not line.startswith("[")]
        expected = [DATA_NOTICE, *self.page_marks(body), *body.get("restore_coverage", ()), overview.NOTICE, BACKUP, overview.COVERAGE,
                    *(["Overview stale and partial."] if body["stale"] else []),
                    f"Earlier changes: {'not counted' if body['earlier_changes'] is None else body['earlier_changes']}.",
                    *([f"Changes since checkpoint {start}."] if start else [])]
        self.assertEqual(fixed_lines[:len(expected)], expected)
        note = body["retrieval"]["coverage"].get("border_note")         # §10.3: after the status of the retrieval
        self.assertEqual(fixed_lines[len(expected) + 1:], [note] if note else [])
        self.assertTrue(fixed_lines[len(expected)].startswith("Retrieval: "))
        text_tokens = self.sizer.count("\n".join(fixed_lines))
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
            for line in fixed_lines:
                print(f"R3 field text {detail} {line.split()[0]} {self.sizer.count(line)}", flush=True)
            print(f"R3 fixed {detail} text {text_tokens}", flush=True)
        return fixed, text_tokens
