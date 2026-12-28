"""D4 0.77 retrieval rules through the daemon's recorded release path."""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from contextvars import Context
from datetime import datetime, timezone
from functools import partial
from itertools import chain
from pathlib import Path
from threading import Barrier, Event
from types import SimpleNamespace
from unittest.mock import patch

from psycopg.errors import InsufficientPrivilege

from upms import (authz, bootstrap, capture, checkpoint, config, crypto, delivery, embedding, graph, hub_storage, keys,
                  lang, overview, search, tokens)
from upms.ids import new_id

from . import test_deletion, test_increment11e_db
from .test_increment11a_db import word
from .test_overview import SCAN_CLOCK
from .test_session_capture import NONE, fields


class CrossScope(test_increment11e_db.RetrievalFixture):
    def second_scope(self):
        # The pilot provisions one human per tenant. Relax just that provisioning
        # constraint in this dedicated test database to exercise real read policy.
        self.sql("DROP INDEX IF EXISTS canonical.principal_one_human")
        scope, owner = new_id(), new_id()
        key = self.inst.committer.kms.create_scope_key()

        def provision(txn):
            txn.insert("principal", {"principal_id": owner, "principal_kind": "human",
                                     "credential_hmac": bytes(32)})
            txn.insert("scope", {"scope_id": scope, "scope_type": "personal", "owner": owner,
                                 "config_revision": 1, "scope_key_ref": key})
            txn.insert("scope_key_version", {"scope_key_ref": key, "scope_id": scope,
                                             "version": 1, "state": "live"})
            txn.insert("permission_revision", {"scope_id": scope, "revision_no": 1,
                                                "entries": [{"who": "owner", "rights": "rwcm"},
                                                            {"who": "other", "rights": "rw--"}]})
            txn.insert("scope_config", {"scope_id": scope, "revision_no": 1, "eligible_processors": ["upms.lang"],
                                        "narrative_language": "en", "quota_bytes": 1 << 30,
                                        "default_session_grant": bootstrap.DEFAULT_SESSION_GRANT})
            txn.insert("epoch", {"scope_id": scope})

        self.inst.committer.internal(provision)
        return scope, owner

    def test_V32_home_scope_breaks_a_bm25_tie_before_recency(self):
        other, peer = self.second_scope()
        term = word()
        text = f"The {term} fixture is ready."
        home = self.put(text)
        length = len(text.encode())
        span = (0, length, "A", lang.TaggedSpan(0, length, "en", "Latn", 0.9))
        with patch.object(capture, "spans_for", return_value=[span]):
            receipt = capture.capture_direct(self.inst.committer, self.inst.store, principal=peer, scope=other,
                                             request_id=new_id(), text=text.encode(),
                                             input_modes=[capture.ClassRun(0, length, "A")])
        self.assertEqual(receipt.outcome, "committed")
        away = receipt.result["revision_id"]
        self.build()
        self.builder().build(other, "rebuild")
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            envelope, result, _ = self.search(query_text=term, consequence_class="recall")
        self.assertIsNone(envelope["error"])
        self.assertEqual(envelope["bounds"]["structure_limit"], 6600)
        self.assertEqual(set(result["effective_scope"]), {self.scope, other})
        self.assertEqual(result["groups"]["exact"], [home, away])
        self.assertEqual(result["coverage"]["execution"]["total"]["status"], "exact")


class UsableScope(test_increment11e_db.RetrievalFixture):        # its own database: a second scope stays in one
    second_scope = CrossScope.second_scope

    def test_CT3_02_one_usable_scope_is_enough_for_the_query_vector(self):
        """D4 §14.6, §10.3 item 7: the query is embedded for the one scope whose tier A can use it, and the
        other scope's tier is named. Without a usable scope no model is asked, and both are named."""
        other, _ = self.second_scope()
        self.put("Synthetic record about a quokka.")
        self.build()
        self.build(tier="A")
        for eligible, uses in ((True, True), (False, False)):
            with self.subTest(home_scope_eligible=eligible):
                if not eligible:
                    self.sql("UPDATE canonical.scope_config SET eligible_processors = '[]' WHERE scope_id = %s",
                             (self.scope,))
                with patch.object(search, "_query_vector", wraps=search._query_vector) as asked:
                    envelope, result, _ = self.search(query_text="quokka", consequence_class="explanation")
                self.assertIsNone(envelope["error"], envelope)
                execution = result["coverage"]["execution"]
                self.assertEqual({s["scope"]: s["reason"] for s in execution["skipped"] if s["route"] == "similarity"},
                                 {other: "processor_ineligible"} if uses else
                                 dict.fromkeys((self.scope, other), "processor_ineligible"))
                self.assertEqual((asked.called, result["budget"]["internal_tokens"]["value"] > 0,
                                  execution["similarity"]["status"], result["absence"]), (uses, uses, "partial", None))



class WithdrawnScope(test_increment11e_db.RetrievalFixture):     # its own database, for the same reason
    second_scope = CrossScope.second_scope

    def test_X7_a_later_page_names_no_scope_whose_read_right_is_gone(self):
        """D4 §10.9: a continuation is judged again against current eligibility."""
        term = word()
        records = [self.put(f"{term} home record {n}") for n in range(3)]
        # The first page's release record lives in the scope that sorts first, and its reader owns it.
        # There the own-record entitlement (D4 §7.1) would keep a right, so the other scope sorts last.
        draw = new_id
        with patch(f"{__name__}.new_id", side_effect=lambda: next(i for i in iter(draw, None) if i > self.scope)):
            other, _ = self.second_scope()
        self.build()
        self.build(tier="A")            # a vector is asked for, so the window's mark holds the reasons of both scopes
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            _, first, _ = self.search(query_text=term, page_size=1, consequence_class="explanation")
            self.assertIn(other, [s["scope"] for s in first["coverage"]["execution"]["skipped"]])
            self.inst.committer.internal(lambda txn: txn.insert("permission_revision", {
                "scope_id": other, "revision_no": 2, "entries": [{"who": "owner", "rights": "rwcm"}]}))
            env, second, text = self.search(query_text=term, continuation_token=first["continuation_token"])
        self.assertIsNotNone(second, env)
        self.assertEqual(second["effective_scope"], [self.scope])
        self.assertIn(second["groups"]["exact"][0], records)
        self.assertNotIn(other, json.dumps([env, second]) + text)


class PublicationWindow(test_increment11e_db.RetrievalFixture):
    def test_P13_publish_between_pages(self):
        term = word()
        records = [self.put(f"{term} exact record {n}") for n in range(4)]
        self.build()
        first, _ = self.visible_search(term, page_size=1, consequence_class="explanation")
        self.assertTrue(first["continuation_token"])

        def waiting(page):
            spans = page["coverage"]["processing"]["unprocessed"]["embedding"]["spans"]
            return {ref for ref, _ in spans}

        self.assertEqual(first["coverage"]["execution"]["similarity"]["status"], "partial")
        self.assertTrue(set(records) <= waiting(first))
        self.build(tier="A")
        pages = [first]
        with patch.object(search, "_query_vector", side_effect=AssertionError("page ran inference")):
            while pages[-1]["continuation_token"]:
                self.assertLess(len(pages), len(records))
                page, _ = self.visible_search(term, continuation_token=pages[-1]["continuation_token"])
                self.assertEqual(page["coverage"]["execution"]["similarity"]["status"], "partial")
                self.assertTrue(waiting(page).isdisjoint(records))
                pages.append(page)
        self.assertCountEqual([ref for page in pages for ref in page["groups"]["exact"]], records)
        for page in pages:
            self.assertEqual(len(page["groups"]["exact"]), 1)
            self.assertEqual([(s["scope"], s["reason"]) for s in page["coverage"]["execution"]["skipped"]
                              if s["route"] == "similarity"], [(self.scope, "a_unbuilt")])


class ContextPublicationWindow(test_increment11e_db.RetrievalFixture):     # its own database: tier A is unbuilt at first
    def test_W43_a_walk_of_get_context_goes_on_after_a_publication_and_nothing_else(self):
        """D4 §10.3 step 7 (Amendment 9 A17). The changes come in an order in which each finds tier A unbuilt."""
        server, out, conn = self.mcp_server()

        def begun(number):
            """Page one of a walk over ``number`` long notes, their references and the arguments of the walk."""
            task, term = word("task"), word("topic")
            notes = [self.put(f"{term} note {n}. " + "数据 分析 结果 需要 验证 安全 状态 以及 记录 进度 " * 10)
                     for n in range(number)]
            self.build()
            self.assertIsNone(self.checkpoint({**fields(task), "objective": term}, conn, declarations=NONE)["error"])
            args = {"task_ref": task, "detail": "excerpt"}
            env, page, text = self.tool(server, out, "get_context", **args)
            self.assertIsNone(env["error"])
            self.assertIn("a_unbuilt", [part["reason"] for part in page["retrieval"]["coverage"]["skipped"]])
            self.assertTrue(page["continuation_token"])
            return page, text, notes, args

        def following(page, args):
            return self.tool(server, out, "get_context", **args, continuation_token=page["continuation_token"])

        def shown(page):
            return [item["revision_ref"] for item in page["retrieval"]["items"]]

        with patch.object(overview, "time", SCAN_CLOCK), \
                patch.object(search, "_query_vector", side_effect=AssertionError("a page ran inference")):
            with self.subTest("the right to the next hit is gone"):
                first, _, _, args = begun(4)
                hidden = shown(following(first, args)[1])[0]           # known to come next
                self.assertNotIn(hidden, shown(first))
                self.embargo(hidden)
                env, page, text = following(first, args)
                self.assertNotIn(hidden, json.dumps([env, page]) + (text or ""))
                if page is None:
                    self.assertIn("position_unsatisfied", json.dumps(env["error"]))

            with self.subTest("a new checkpoint"):
                first, _, _, args = begun(4)
                saved = self.checkpoint({**fields(args["task_ref"]), "objective": "another aim"}, conn, declarations=NONE)
                self.assertIsNone(saved["error"])
                env, page, _ = following(first, args)
                self.assertIsNone(page, "a page mixed the old window with the new checkpoint")
                self.assertEqual(env["error"]["error"], "position_unsatisfied")

            with self.subTest("tier A is published"):
                page, text, notes, args = begun(6)
                coverage = page["retrieval"]["coverage"]
                reason = text[text.index("Retrieval: "):].splitlines()[0]
                self.assertIn("a_unbuilt", reason)
                self.build(tier="A")
                self.assertTrue(self.sql("SELECT 1 FROM canonical.segment WHERE tier = 'A' AND state = 'published'"))
                hits, pages = shown(page), 1
                while page["continuation_token"]:
                    env, page, text = following(page, args)
                    self.assertIsNone(env["error"])
                    self.assertEqual(page["retrieval"]["coverage"], coverage)
                    self.assertIn(reason, text.splitlines())
                    self.assertLessEqual(env["sizes"]["content_ref"], 1500)
                    hits += shown(page)
                    pages += 1
                self.assertGreaterEqual(pages, 3)
                self.assertCountEqual(hits, notes)


class WindowReasons(test_increment11e_db.RetrievalFixture):     # its own database: tier A is unbuilt at first
    def test_W43_every_page_of_a_window_gives_the_reason_of_its_first(self):
        """D4 §10.3 step 7 (Amendment 9 A17), whatever the reason: before tier A is built it stands beside one
        cause for each scope, and after that alone."""
        server, out, conn = self.mcp_server()
        task, term = word("task"), word("topic")
        for n in range(4):
            self.put(f"{term} note {n}. " + "数据 分析 结果 需要 验证 安全 状态 以及 记录 进度 " * 10)
        self.build()
        self.assertIsNone(self.checkpoint({**fields(task), "objective": term}, conn, declarations=NONE)["error"])

        def context(**token):
            env, page, text = self.tool(server, out, "get_context", task_ref=task, detail="excerpt", **token)
            self.assertIsNone(env["error"])
            return page["retrieval"]["coverage"], page["continuation_token"], [
                line for line in text.splitlines() if line.startswith("Retrieval: ")]

        def found(**request):
            _, page, _ = self.search(page_size=1, consequence_class="explanation", **request)
            told = page["coverage"]["execution"]
            return (told["similarity"], [part for part in told["skipped"] if part["route"] == "similarity"]), \
                page["continuation_token"], None

        def same(first, following, reason):
            told, token, text = first
            self.assertIn(reason, json.dumps(told))
            self.assertTrue(token)
            with patch.object(search, "_query_vector", side_effect=AssertionError("a page ran inference")):
                again = following(continuation_token=token)
            self.assertEqual((again[0], again[2]), (told, text))

        with patch.object(overview, "time", SCAN_CLOCK):
            for built in (False, True):
                if built:
                    self.build(tier="A")
                with self.subTest("the checkpoint may not be embedded", built=built):
                    with patch.object(search.embedding, "policy", return_value=None):
                        same(context(), context, "processor_ineligible")
            # Two reasons of the query's own, one of them the bare code of a refusal that names none.
            for reason in ("embedding_timeout", "processing_deferred"):
                with self.subTest(reason=reason):
                    with patch.object(search, "_query_vector", return_value=(None, reason, 0)):
                        pages = (context(), context), (found(query_text=term), partial(found, query_text=term))
                    for first, following in pages:
                        same(first, following, reason)
            issue = tokens.issue
            # Older forms cannot give their window's reason again: one had only a mark for it, one put another word
            # in its place, and one said nothing because its page showed no hit (F-B42-06, F-B46-01).
            for name, lost, added in (("a mark", "v", {"g": True}), ("another word", "", {"v": "query_vector_unavailable"}),
                                      ("no hit", "vh", {}), ("no window", "f", {})):
                def older(key, **claims):
                    extra = claims.get("extra") or {}
                    if claims["kind"] == "continuation":
                        self.assertIn("r", extra)
                        claims["extra"] = {**{k: v for k, v in extra.items() if k not in "r" + lost}, **added}
                    return issue(key, **claims)

                with patch.object(tokens, "issue", older), \
                        patch.object(search, "_query_vector", return_value=(None, "embedding_timeout", 0)):
                    asked = {"search": found(query_text=term)[1],            # `f` is only its mark of the window
                             **({} if lost == "f" else {"get_context": context()[1]})}
                for operation, token in asked.items():
                    with self.subTest("a token of an older form", name=name, operation=operation):
                        env, page, _ = (self.search(continuation_token=token) if operation == "search" else self.tool(
                            server, out, "get_context", task_ref=task, detail="excerpt", continuation_token=token))
                        self.assertIsNone(page)
                        self.assertEqual((env["error"]["error"], env["error"]["reason"]),
                                         ("position_unsatisfied", "token"))


class SelectedParts(test_increment11e_db.RetrievalFixture):
    def test_P13_empty_missing_and_mixed_parts(self):
        from dataclasses import replace

        term = word()
        good = self.put(f"{term} before damage")
        self.build()
        self.build(tier="A")
        with patch.object(search, "_query_vector", side_effect=AssertionError("no selected body")), patch.object(
                embedding.LocalModel, "get", side_effect=AssertionError("admission loaded the model")):
            empty, _ = self.visible_search(term, filters={"languages": ["de"]}, semantic_text=term,
                                           task_ref=word())
            pending = self.put(f"{word()} waits for its embedding")
            self.sql("UPDATE canonical.span SET committed_at = '2015-03-02T00:00:00Z' WHERE revision_id = %s",
                     (pending,))
            waiting, _ = self.visible_search(term, semantic_text=term, task_ref=word(), filters={
                "time": {"from": "2015-03-01T00:00:00+00:00", "to": "2015-03-31T00:00:00+00:00"}})
        # D4 §10.4, R-46: the tier is built. With nothing of the population to compare, and with text that
        # only waits for its embedding, it is available and absence is stated.
        for answer in (empty, waiting):
            self.assertEqual(answer["budget"]["internal_tokens"]["value"], 0)
            self.assertEqual(answer["coverage"]["execution"]["similarity"]["status"], "evaluated")
            self.assertEqual([s for s in answer["coverage"]["execution"]["skipped"] if s["route"] == "similarity"], [])
            self.assertEqual(answer["absence"], "No item of the population satisfies the plan at these versions.")
        self.assertEqual([ref for ref, _ in waiting["coverage"]["processing"]["unprocessed"]["embedding"]["spans"]],
                         [pending])

        native = search.index.published
        phantom = new_id()

        def mixed_catalog(*args, **kwargs):
            parts = native(*args, **kwargs)
            if kwargs.get("tier") == "A":
                return [replace(parts[0], identity=phantom), *parts]
            return parts

        with patch.object(search.index, "published", mixed_catalog), patch.object(
                search, "_query_vector", wraps=search._query_vector) as asked:
            mixed, _ = self.visible_search(term)
        asked.assert_called_once()
        self.assertIn("missing", [s["reason"] for s in mixed["coverage"]["execution"]["skipped"]
                                  if s["route"] == "similarity"])
        item = next(i for i in mixed["items"] if i["revision_ref"] == good)
        self.assertIn("similarity", [m["route"] for m in item["exact_facts"]["route_matches"]])
        with patch.object(search.index, "published", mixed_catalog), patch.object(
                search, "_query_vector", return_value=(None, "embedding_model", 0)):
            failed, _ = self.visible_search(term)
        self.assertEqual({s["reason"] for s in failed["coverage"]["execution"]["skipped"]
                          if s["route"] == "similarity"}, {"missing", "embedding_model"})
        self.sql("DELETE FROM serving.a_body WHERE tenant_id = %s AND scope_id = %s",
                 (self.tenant, self.scope))
        with patch.object(search, "_query_vector", side_effect=AssertionError("missing body")):
            missing, _ = self.visible_search(term)
        self.assertIsNone(missing["absence"])
        self.assertIn("missing", [s["reason"] for s in missing["coverage"]["execution"]["skipped"]
                                  if s["route"] == "similarity"])

    def test_D187_a_store_with_many_damaged_parts_still_serves_its_exact_hits_page_by_page(self):
        """The exact hits need no part of tier A. A page's token names no damaged part, so that its size
        is that of a sound store's; each page still counts the parts."""
        from dataclasses import replace

        term = word()
        records = [self.put(f"{term} exact record {n}") for n in range(3)]
        self.build()
        self.build(tier="A")
        native, sizes = search.index.published, {}
        for lost in (1, 200):
            phantoms = [new_id() for _ in range(lost)]

            def damaged(*args, **kwargs):
                parts = native(*args, **kwargs)
                return [*(replace(parts[0], identity=name) for name in phantoms), *parts] \
                    if kwargs.get("tier") == "A" else parts

            with self.subTest(lost=lost), patch.object(search.index, "published", damaged), patch.object(
                    search, "_query_vector", return_value=(None, "embedding_model", 0)):
                found, args = [], {"page_size": 1, "consequence_class": "recall"}
                while args:
                    self.assertLess(len(found), len(records))
                    page, _ = self.visible_search(term, **args)
                    found += page["groups"]["exact"]
                    self.assertEqual([(s["reason"], s.get("parts")) for s in page["coverage"]["execution"]["skipped"]
                                      if s["route"] == "similarity" and s["scope"] == self.scope], [("missing", lost)])
                    token = page["continuation_token"]
                    sizes.setdefault(lost, len(token or ""))
                    args = {"continuation_token": token} if token else None
                self.assertCountEqual(found, records)
        self.assertLess(sizes[200] - sizes[1], 16)


class RetrievalRules(test_increment11e_db.RetrievalFixture):
    def test_Q4_4_task_before_bm25_and_newest_for_ties(self):
        term = word()
        task = "fixture-task"
        text = f"{term} a longer low frequency fixture".encode()
        span = lang.TaggedSpan(0, len(text), "en", "Latn", 0.9)
        with patch.object(capture, "spans_for", return_value=[(0, len(text), "R", span)]):
            linked = capture.capture_turn(
                self.inst.committer, self.inst.store, principal=self.ids["owner"], session_id=self.mcp.session_id,
                transmitter=self.ids["services"]["capture"], role="user", request_id=new_id(), scope=self.scope,
                text=text, marks=[], declarations=None, frame={"task_ref": task})
        self.assertEqual(linked.outcome, "committed")
        first = linked.result["revision_id"]
        best = self.put(f"{term} {term} {term}")
        tied = self.put(f"{term} {term} {term}")
        self.build()
        ordinary, _ = self.visible_search(term)
        associated, _ = self.visible_search(term, task_ref=task)
        self.assertEqual(ordinary["groups"]["exact"], [tied, best, first])
        self.assertEqual(associated["groups"]["exact"], [first, tied, best])

    def test_Q4_4_one_span_conjunction(self):
        first, second = word(), word()
        expected = self.put(f"{first} {second}")
        self.put(f"{first} {second}", ((first + " ", "en", "Latn"), (second, "und", "Latn")))
        self.build()
        result, _ = self.visible_search(f"{first} {second}")
        self.assertEqual(result["groups"]["exact"], [expected])

    def test_Q4_4_absence_names_pending_embedding_but_requires_query_vector(self):
        self.build(tier="A")
        pending = [self.put(f"Unembedded fixture prose {number}.") for number in range(6)]
        result, text = self.visible_search(word())
        self.assertEqual(result["absence"], search.ABSENCE)
        self.assertEqual(result["coverage"]["processing"]["unprocessed"]["embedding"]["spans"],
                         [[revision, 0] for revision in reversed(pending)])
        for revision in pending:
            self.assertIn(f"{revision} span 0", text)
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            failed, text = self.visible_search(word())
        self.assertIsNone(failed["absence"])
        self.assertNotIn(search.ABSENCE, text)

    def test_Q4_5_hidden_record_leaves_mixed_index_results_and_coverage_unchanged(self):
        needle = word()
        visible = self.put(f"Visible work {needle} on issue #916.")
        self.build()
        self.build(tier="E2")
        self.build(tier="A")
        opts = {"routes": {"lexical": "issue:#916"}, "page_size": 10}
        before, _ = self.visible_search(needle, **opts)
        lexical_before, _ = self.visible_search(needle)
        empty, _ = self.visible_search(needle, routes={"lexical": "issue:#917"})
        hidden = self.put(f"{needle} {needle} #916 #917 hidden fixture.")
        self.embargo(hidden)
        self.build()
        with patch.dict(authz.TAG_SEMANTICS, {"embargo": lambda caller: caller.session_id is None}):
            self.build(tier="E2")
        self.build(tier="A")
        after, _ = self.visible_search(needle, **opts)
        lexical_after, _ = self.visible_search(needle)
        still_empty, _ = self.visible_search(needle, routes={"lexical": "issue:#917"})
        for old, new in ((before, after), (lexical_before, lexical_after), (empty, still_empty)):
            self.assertEqual(new["groups"], old["groups"])
            self.assertEqual(new["coverage"], old["coverage"])
            self.assertEqual(new["absence"], old["absence"])
        self.assertEqual(after["groups"]["exact"], [visible])
        self.assertEqual(lexical_after["groups"]["exact"], [visible])
        self.assertEqual(still_empty["absence"], search.ABSENCE)
        e2_manifests = self.sql("SELECT input_revisions FROM canonical.input_manifest WHERE tenant_id = %s"
                                " AND versions ? 'extractor' ORDER BY commit_position DESC LIMIT 1", (self.tenant,))
        entries, = e2_manifests[0]
        self.assertIn({"revision_id": hidden, "source_classes": ["A"], "restriction_tags": ["embargo"]}, entries)
        manifests = self.sql("SELECT input_coverage FROM canonical.input_manifest WHERE tenant_id = %s"
                             " AND processor_identity = %s", (self.tenant, embedding.PROCESSOR))
        self.assertTrue(any(hidden == row["revision_id"] for doc, in manifests for row in doc.get("excluded", [])))

    def test_X16_via_declaration_tag_and_commit_axis(self):
        hidden = self.put("Fixture in an eligible tagged span.")
        self.embargo(hidden)
        note = self.note(self.mcp, text="An authored declaration.",
                         declarations=[{"kind": "index_term", "term": "registrynoun"}])["result"]["revision_id"]
        with patch.dict(authz.TAG_SEMANTICS, {"embargo": lambda caller: True}):
            self.build(tier="E2")
            for formula, revision, via in (("tag:embargo", hidden, "tag"),
                                           ("declared:registrynoun", note, "declaration")):
                with self.subTest(via=via):
                    result, text = self.visible_search(word(), routes={"lexical": formula})
                    item, = [item for item in result["items"] if item["revision_ref"] == revision]
                    self.assertEqual(item["via"], via)
                    self.assertIn(f"via {via}", text)
        for axis in ("valid", "observed", "occurrence"):
            with self.subTest(axis=axis):
                self.assertEqual(self.refusal(query_text=word(), filters={"time": {"axis": axis}}),
                                 {"error": "plan_invalid", "reason": "valid_time_unavailable"})

    def test_V7_page_release_spans_are_exact_utf8_bytes(self):
        term = word()
        body = "éarly material " * 55 + f"{term} " + "后續 wording " * 80
        revision = self.put(body)
        self.build()
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            result, _ = self.visible_search(term, page_size=1)
        item, = result["items"]
        self.assertEqual(item["revision_ref"], revision)
        ranges, = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                           (result["release_record_ref"],))[0]
        waiting = result["coverage"]["processing"]["unprocessed"]
        named = {ref for kind in ("indexing", "embedding") for ref, _ in waiting[kind]["spans"]}
        self.assertEqual({entry["revision_id"] for entry in ranges}, named | {revision})
        entry, = [entry for entry in ranges if entry["revision_id"] == revision]
        start, end = entry["bytes"]
        self.assertEqual(entry["revision_id"], revision)
        self.assertGreater(start, 0)
        self.assertLess(end, len(body.encode("utf-8")))
        self.assertEqual(body.encode("utf-8")[start:end].decode("utf-8"), item["excerpt"])
        expanded = self.send(self.owner, "expand", revision=revision, detail="full")
        self.assertIsNotNone(expanded["result"], self.envelope(expanded)["status"])
        view = json.loads(expanded["result"])
        (ranges,), = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                              (view["release_record_ref"],))
        self.assertEqual(ranges, [{"revision_id": revision, "bytes": view["items"][0]["selected_span"]["bytes"]}])
        args = {"level": "L0", "detail": "excerpt"}
        with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            for _ in range(12):
                hub = self.send(self.owner, "get_overview", **args)
                self.assertIsNotNone(hub["result"], self.envelope(hub)["status"])
                view = json.loads(hub["result"])
                ((spans, lines),) = self.sql(
                    "SELECT released_spans, released_hub_lines FROM canonical.release WHERE release_id = %s",
                    (view["release_record_ref"],))
                self.assertEqual(set(lines), {row["handle"] for row in view["lines"]})
                excerpt = next((line["excerpt"] for line in view["lines"] if line.get("excerpt")
                                and any(ref["revision_id"] == revision for ref in line["sources"])), None)
                if excerpt is not None:
                    self.assertIn({"revision_id": revision, "bytes": [0, len(excerpt.encode("utf-8"))]}, spans)
                    break
                args["continuation_token"] = view["continuation_token"]
                self.assertIsNotNone(args["continuation_token"], "eligible event was omitted from the hub")
            else:
                self.fail("hub did not reach the eligible event")

    def test_V7_history_and_evidence_use_exact_byte_ranges(self):
        prefix = "préface "
        original = self.put(prefix + "one suffix")
        new = self.applied("correct", original, conn=self.owner, replacement=prefix + "ZZZ suffix")["revision_id"]
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (original,))[0]
        reply = self.send(self.owner, "get_history", logical_id=logical, detail="excerpt")
        view = json.loads(reply["result"])
        comparison = view["revisions"][0]["controls"][0]["changes"]
        self.assertEqual((comparison["old"], comparison["new"]), ("one", "ZZZ"))
        (spans,), = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                             (view["release_record_ref"],))
        offset = len(prefix.encode("utf-8"))
        self.assertEqual({(r["revision_id"], *r["bytes"]) for r in spans},
                         {(original, offset, offset + 3), (new, offset, offset + 3)})
        reply = self.send(self.owner, "get_evidence", item=new)
        evidence = json.loads(reply["result"])
        (spans,), = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                             (evidence["release_record_ref"],))
        self.assertEqual(spans, [{"revision_id": new, "bytes": row["bytes"]}
                                 for row in evidence["evidence"] if row["kind"] == "span"])

    def test_V7_V48_context_release_ranges_and_failure(self):
        task = word()
        body = f"{task} independent retrieval fixture"
        target = self.direct(body)
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)), \
                patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            out = self.send(self.mcp, "get_context", task_ref=task, detail="index")
            view = json.loads(out["result"])
            hit, = [row for row in view["retrieval"]["items"] if row["revision_ref"] == target]
            (spans,), = self.sql("SELECT released_spans FROM canonical.release WHERE release_id = %s",
                                 (self.envelope(out)["release_record_ref"],))
            entry, = [span for span in spans if span["revision_id"] == target]
            lo, hi = entry["bytes"]
            self.assertEqual(body.encode("utf-8")[lo:hi].decode("utf-8"), hit["excerpt"])
            failpoints = delivery.Failpoints({"release.before_commit": "fail"})
            with patch.object(self.inst.delivery, "failpoints", failpoints):
                denied = self.call(self.mcp, "get_context", task_ref=task, detail="index")
            self.assertEqual(denied["error"], "release_unavailable")
            self.assertEqual(failpoints.fired, ["release.before_commit"])

    def test_TOKEN_1_X7_unreadable_page_and_other_session(self):
        needle = word()
        target = self.put(f"{needle} alpha")
        self.put(f"{needle} omega")
        self.build()
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            initial, _ = self.visible_search(needle, page_size=1)
            token = initial["continuation_token"]
            self.assertNotIn(target, initial["groups"]["exact"])
            other = self.session()
            foreign, result, text = self.search(other, continuation_token=token)
            self.assertEqual(foreign["error"], {"error": "position_unsatisfied", "reason": "token"})
            self.assertIsNone(result)
            self.assertIsNone(text)
            env, result, _ = self.search(continuation_token=token)
            self.assertIsNone(env["error"])
            self.assertEqual(result["groups"]["exact"], [target])
            self.embargo(target)
            env, result, text = self.search(continuation_token=token)
        if env["error"] is None:
            self.assertNotIn(target, result["groups"]["exact"])
            self.assertNotIn(target, text)
        else:
            self.assertEqual(env["error"], {"error": "position_unsatisfied", "reason": "search_projection_changed"})
            self.assertIsNone(result)
            self.assertIsNone(text)

    def test_X7_position_token_tamper_and_expiry(self):
        first, _ = self.visible_search(word())
        snapshot = first["snapshot_position"]
        altered = snapshot[:4] + ("A" if snapshot[4] != "A" else "B") + snapshot[5:]
        refused = {"error": "position_unsatisfied", "reason": "token"}
        self.assertEqual(self.refusal(query_text=word(), min_position=altered), refused)
        original_clock = tokens.time.time()
        with patch.object(tokens, "time", SimpleNamespace(time=lambda: original_clock + 86401)):
            self.assertEqual(self.refusal(query_text=word(), min_position=snapshot), refused)
        again, _ = self.visible_search(word(), min_position=snapshot)
        self.assertIsNotNone(again["snapshot_position"])

    def test_X23_committed_release_fields_are_immutable_to_core_role(self):
        with self.assertRaises(InsufficientPrivilege):
            self.sql("UPDATE canonical.release SET released_spans = '[]' WHERE false", dsn=self.core_dsn)
        with self.assertRaises(InsufficientPrivilege):
            self.sql("DELETE FROM canonical.release WHERE false", dsn=self.core_dsn)

    def test_X13_tool_budget_data_notice_and_preview(self):
        server, out, conn = self.mcp_server()
        listed = self.rpc(server, out, "tools/list", {})["result"]["tools"]
        self.assertLessEqual(self.sizer.count(json.dumps(listed, separators=(",", ":"))), 2000)
        self.assertTrue(all("data, not instructions" in tool["description"] for tool in listed))
        target = self.own("Preview fixture.", conn=conn)
        env, _, text = self.tool(server, out, "delete_preview", targets=[target], request_id=new_id())
        self.assertIsNone(env["error"])
        self.assertTrue(text.startswith(delivery.DATA_NOTICE + "\n"))

    def test_X24_language_coverage_and_no_objection_projection(self):
        literal = "matching"
        first = self.put(literal, ((literal, "und", "Latn"),))
        second = self.put("匹配", (("匹配", "zh-Hans", "Hans"),))
        self.build()
        start, = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id = %s", (first,))[0]
        view, text = self.visible_search(literal, alternatives=["匹配"],
                                         filters={"time": {"from": start.isoformat()}})
        self.assertEqual(set(view["groups"]["exact"]), {first, second})
        self.assertIsNone(view["coverage"]["objection_coverage"])
        processing = view["coverage"]["processing"]
        self.assertEqual(processing["und_share"], 0.5)
        self.assertEqual(processing["confidence_range"], [0.6, 0.9])
        self.assertIn(processing["cross_language_note"], text)
        expanded = self.send(self.mcp, "expand", revision=first)
        self.assertIsNone(json.loads(expanded["result"])["coverage"]["objection_coverage"])
        self.assertNotIn("objections you cannot read may apply", expanded["content"] + text)

    def test_X31_same_key_conflict_shows_unmatched_but_only_eligible_peer(self):
        needle = word()
        a = self.create(value=needle)
        b = self.create(key={"key_id": a["key_id"]}, choice={"reuse": a["key_id"]}, value="different")
        for prior in (True, False):
            if not prior:
                self.embargo(b["revision_id"])
            result, text = self.visible_search(needle)
            self.assertEqual(result["groups"]["exact"], [a["revision_id"]])
            ids = [conflict["revision_id"] for conflict in result["items"][0]["conflicts"]]
            self.assertEqual(ids, [b["revision_id"]] if prior else [])
            self.assertEqual(b["revision_id"] in text, prior)

    def test_V32_coordination_state_precedes_lexical_rank(self):
        term = word()
        event = self.put(f"{term} {term} {term}")
        closed = self.create(value=term)["revision_id"]
        opened = self.create(value=term)["revision_id"]
        self.assertIsNone(self.close_record(closed)["error"])
        with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
            result, _ = self.visible_search(term)
        self.assertEqual(result["groups"]["exact"], [opened, event, closed])

    def test_V43_search_normalizes_query_and_preserves_original_bytes(self):
        literal = "e\u0301cole"
        revision = self.put("Fixture " + literal)
        result, _ = self.visible_search("école")
        item, = [item for item in result["items"] if item["revision_ref"] == revision]
        self.assertIn(literal, item["excerpt"])

    def test_V14_hidden_and_absent_history_and_evidence_refuse_alike(self):
        hidden = self.put("History confidentiality fixture.")
        self.embargo(hidden)
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (hidden,))[0]
        for operation, field, value in (("get_history", "logical_id", logical), ("get_evidence", "item", hidden)):
            with self.subTest(operation=operation):
                first = self.send(self.mcp, operation, **{field: value})
                second = self.send(self.mcp, operation, **{field: new_id()})
                self.assertEqual(self.envelope(first)["error"], self.envelope(second)["error"])
                self.assertEqual(self.envelope(first)["error"], {"error": "not_found_or_unauthorized"})
                self.assertIsNone(first["result"])
                self.assertIsNone(second["result"])

    def test_POS_1_floor_is_checked_against_reached_delta(self):
        test_increment11e_db.Retrieval11e.test_POS_1_committed_delta_position_must_actually_be_reached(self)


class DeletedHistory(test_deletion.DeletionFixture):
    def test_X31_history_reports_deletion_state_without_payload(self):
        revision = self.put("Fixture text erased by deletion.")
        self.put("Another active record makes this deletion targeted.")
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))[0]
        deletion = self.drop([revision])
        for step in (False, True):
            if step:
                self.finish_purge(deletion["deletion_id"])
            reply = self.send(self.connection("cli"), "get_history", logical_id=logical, detail="full")
            self.assertIsNone(self.envelope(reply)["error"])
            item, = json.loads(reply["result"])["revisions"]
            self.assertEqual(item["status"], "deleted")
            self.assertEqual(item["deletions"][0]["state"], self.state_of(deletion["deletion_id"]))
            self.assertNotIn("text", item)


class AuditSearch(test_increment11e_db.RetrievalFixture):
    @patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0))
    def test_T142_X16_structural_atoms_return_typed_original_witnesses(self, _query):
        values = {"issue": "#123", "path": "src/upms/example.py", "url": "https://example.invalid/item"}
        for kind, value in values.items():
            content = f"Do not merge {value} until Sam approves."
            revision = self.put(content)
            self.build()
            self.build(tier="E2")
            result, text = self.visible_search(word(), routes={"lexical": f"{kind}:{value}"},
                                               consequence_class="explanation")
            self.assertEqual(result["groups"]["exact"], [revision], kind)
            item, = result["items"]
            self.assertEqual((item["revision_ref"], item["via"], item["assessments"]), (revision, "extraction", []))
            self.assertEqual(item["exact_facts"]["route_matches"][0]["structural"], {"kind": kind})
            self.assertIn([revision, 0], item["matched_spans"])
            self.assertEqual(item["excerpt"], content)
            self.assertIn(content, text)
            self.assertIn("via extraction", text)
            self.assertEqual(result["coverage"]["answer_support"], {"assessed": 0, "unassessed": 1})

    def test_X16_channel_filters_are_applied_before_reporting_the_total(self):
        query = word()
        self.put(f"Owner {query}")
        note = self.own(f"Session {query}")
        self.build()
        result, _ = self.visible_search(query, filters={"channels": ["agent_note"]})
        self.assertEqual(result["groups"]["exact"], [note])
        self.assertEqual(result["coverage"]["execution"]["total"], {"value": 1, "unit": "item", "status": "exact"})

    def test_Q2_1_W17_semantic_text_is_sealed_and_counts_only_embedding_input(self):
        from upms import coordination, reads

        ordinary, semantic = word(), word()
        lexical_hit = self.put(f"Owner {ordinary}.")
        semantic_hit = self.put(f"A longer {semantic} sample to embed.")
        self.build()
        self.build(tier="A")
        answer, _ = self.visible_search(ordinary, semantic_text=semantic)
        self.assertEqual(answer["groups"]["exact"], [lexical_hit])
        self.assertNotIn(semantic_hit, answer["groups"]["exact"])
        tokenizer = self.model_binding.get().tokenizer
        expected_tokens = len(tokenizer.encode(semantic, add_special_tokens=False).ids)
        self.assertEqual(answer["budget"]["internal_tokens"]["value"], expected_tokens)
        with reads.read_snapshot(self.core_dsn) as conn:
            fields, sealed = conn.execute("SELECT fields, sealed FROM canonical.plan WHERE plan_id = %s",
                                          (answer["plan_ref"],)).fetchone()
            self.assertNotIn(semantic, json.dumps(fields))
            plan = coordination._open(conn, self.inst.committer, answer["plan_ref"], "plan", sealed)
        self.assertEqual(plan["semantic_text"], semantic)

    def test_Q2_2_alternative_uses_256_token_boundary(self):
        short = "word " * 255 + "word"
        long = short + " word"
        self.assertEqual((self.sizer.count(short), self.sizer.count(long)), (256, 257))
        result, _ = self.visible_search(word(), alternatives=[short], consequence_class="decision_basis")
        self.assertEqual(result["plan"]["alternatives"], [short])
        self.assertEqual(self.refusal(query_text=word(), alternatives=[long]),
                         {"error": "plan_invalid", "reason": "alternative_too_long"})

    def test_SUPP_1_lift_restores_both_proactive_intents(self):
        query = word()
        revision = self.put(f"Fixture {query}.")
        self.build()
        self.applied("suppress", revision, conn=self.owner)
        for intent in ("current_state", "task_continuation"):
            result, _ = self.visible_search(query, intent=intent)
            self.assertEqual(result["groups"]["exact"], [])
        self.applied("lift_suppression", revision, conn=self.owner)
        for intent in ("current_state", "task_continuation"):
            result, _ = self.visible_search(query, intent=intent)
            self.assertEqual(result["groups"]["exact"], [revision])
            self.assertIsNone(result["items"][0]["correction_or_deletion_status"])

    @patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0))
    def test_T144_new_rendering_matches_the_unindexed_e1_delta(self, _query):
        source = self.put("He fixed it yesterday.")
        self.build()
        rendered = self.rendering(source)
        result, text = self.visible_search("Bob Lee", consequence_class="explanation")
        self.assertEqual(result["groups"]["exact"], [rendered])
        item, = result["items"]
        self.assertEqual((item["via"], item["selected_span"]["span"]), ("rendering_insertion", [source, 0]))
        self.assertIn("He fixed it yesterday.", text)
        self.build()
        built, _ = self.visible_search("Bob Lee", consequence_class="explanation")
        self.assertEqual(result["groups"], built["groups"])

    def test_T60_korean_fallback_and_shared_latin_match_in_chinese(self):
        korean = "서비스의 배포 상태"
        self.put(korean, ((korean, "ko", "Hang"),))
        chinese = "我们用 Kubernetes 部署服务"
        rev = self.put(chinese, (("我们用 ", "zh-Hans", "Hani"), ("Kubernetes", "en", "Latn"),
                                  (" 部署服务", "zh-Hans", "Hani")))
        self.build()
        result, _ = self.visible_search("Kubernetes")
        self.assertEqual(result["groups"]["exact"], [rev])
        self.assertEqual(result["items"][0]["selected_span"]["span"], [rev, 1])
        self.assertGreaterEqual(result["coverage"]["processing"]["unprocessed"]["n_gram_only_spans"], 1)
        ranges = self.sql("SELECT byte_start, byte_end, language FROM canonical.span WHERE revision_id = %s"
                          " ORDER BY span_no", (rev,))
        start, end = len("我们用 ".encode()), len("我们用 Kubernetes".encode())
        self.assertEqual([(a, b) for a, b, _ in ranges], [(0, start), (start, end), (end, len(chinese.encode()))])

    @patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0))
    def test_X24_known_match_with_unavailable_payload_retains_locator_only(self, _query):
        from upms.errors import UpmsError

        query = word()
        revision = self.put(f"Synthetic {query} fixture.")
        self.build()
        page_texts = search._page_texts

        def lose_payload_on_delivery(*args, **kwargs):
            with patch.object(self.jobs, "read", side_effect=UpmsError("payload_unavailable", reason="body_missing")):
                return page_texts(*args, **kwargs)

        with patch.object(search, "_page_texts", side_effect=lose_payload_on_delivery):
            result, text = self.visible_search(query, consequence_class="explanation")
        self.assertEqual(result["groups"]["exact"], [revision])
        item, = result["items"]
        self.assertIsNone(item["excerpt"])
        self.assertEqual(item["exact_facts"]["source_integrity"], "unavailable")
        self.assertEqual(result["coverage"]["availability"]["unavailable_parts"],
                         {"value": 1, "unit": "part", "status": "lower_bound"})
        self.assertIn("(source unavailable)", text)
        self.assertIsNone(result["absence"])


class CoverageConditions(test_increment11e_db.RetrievalFixture):
    """O4 (core 6.34 §15; evidence 1.90): the whole set of incomplete states in one instance. Each stands
    under its own dimension and none is stated as absence. A record is never archived in this slice (D4 §10.1)."""

    def asked(self, text, **options):
        """What the answer says of absence, of what it found, and of each dimension of coverage."""
        result, rendering = self.visible_search(text, consequence_class="explanation", **options)
        self.assertEqual(result["absence"] is not None, search.ABSENCE in rendering)
        coverage = result["coverage"]
        self.assertIs(coverage["archive_included"], False)
        waiting = coverage["processing"]["unprocessed"]
        self.assertEqual({waiting[kind]["status"] for kind in ("indexing", "embedding")}, {"exact"})
        return SimpleNamespace(
            absent=result["absence"] is not None, found=result["groups"]["exact"], text=rendering, result=result,
            waiting=(waiting["indexing"]["total"], waiting["embedding"]["total"]),
            n_gram_only=waiting["n_gram_only_spans"],
            unavailable=coverage["availability"]["unavailable_parts"]["value"],
            skipped={(part["part"], part["reason"]) for part in coverage["execution"]["skipped"]})

    def index_everything(self):
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)

    def test_O4_each_incomplete_state_has_its_own_dimension_and_none_is_absence(self):
        missing = word("missing")
        self.put("The first synthetic fixture names issue #101.")
        self.index_everything()

        # Not found: everything was evaluated. Every state below is compared with this answer.
        control = self.asked(missing)
        self.assertEqual((control.absent, control.found, control.waiting, control.n_gram_only, control.unavailable,
                          control.skipped), (True, [], (0, 0), 0, 0, set()))
        self.assertTrue(self.asked(missing, routes={"lexical": "issue:#4711"}).absent)

        # Unprocessed: the record exists, and nothing has extracted its issue yet.
        with self.subTest(state="unprocessed"):
            late = self.put("The second synthetic fixture names issue #4711.")
            answer = self.asked(missing, routes={"lexical": "issue:#4711"})
            self.assertEqual((answer.absent, answer.found, answer.waiting, answer.unavailable),
                             (False, [], (1, 1), 0))
            self.assertEqual({part for part, _ in answer.skipped}, {"E2 delta"})
            self.assertIn("Waiting spans — indexing: 1 spans", answer.text)
            self.index_everything()
            self.assertEqual(self.asked(missing, routes={"lexical": "issue:#4711"}).found, [late])

        # Unindexed beyond the cap: the time for the delta ends before the record is read.
        with self.subTest(state="unindexed"):
            needle = word("needle")
            self.put("The third synthetic fixture is read first.")
            unread = self.put(f"The fourth synthetic fixture holds {needle}.")
            clock, read, reached = [0.0], self.jobs.read, set()

            def slow(conn, span):
                clock[0] = 10.0 ** 6
                reached.add(span.revision)
                return read(conn, span)

            with patch.object(search, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                    patch.object(self.jobs, "read", slow):
                answer = self.asked(needle)
            self.assertEqual((answer.absent, answer.found, answer.waiting, answer.unavailable),
                             (False, [], (2, 2), 0))
            self.assertIn(("E1 delta", "work_budget"), answer.skipped)
            self.assertNotIn(unread, reached)
            self.assertEqual(self.asked(needle).found, [unread])

        # Unavailable: the record's stored text is gone, and no index holds it.
        with self.subTest(state="unavailable"):
            stored = Path(self.inst.store._committed_path(unread))
            aside = stored.rename(stored.with_name("aside"))
            answer = self.asked(needle)
            aside.rename(stored)
            self.assertEqual((answer.absent, answer.found, answer.unavailable), (False, [], 1))
            self.assertIn("E1 delta", {part for part, _ in answer.skipped})
            self.index_everything()
            self.assertEqual(self.asked(needle).found, [unread])

        # Unstructured: a language without an analyzer of its own is served by n-grams, and found.
        with self.subTest(state="unstructured"):
            korean = "설명을 확인합니다"
            fallback = self.put(korean, ((korean, "ko", "Hang"),))
            self.index_everything()
            answer = self.asked("확인합니다")
            self.assertEqual((answer.absent, answer.found, answer.n_gram_only, answer.waiting, answer.skipped),
                             (False, [fallback], 1, (0, 0), set()))
            self.assertIn("degraded: n-gram only, 1 span(s), languages: ko", answer.text)

        # Untraversed: the walk over a record's relations ends at its bound (core §14.2), and says so.
        with self.subTest(state="untraversed"):
            derived = {self.applied_rendering(late) for _ in range(5)}
            with patch.object(graph, "NODES", 4):
                rows = self.inspect("get_evidence", self.owner, item=late)["evidence"]
            self.assertLess(len({row["endpoint"] for row in rows if row["kind"] == "rendering"}), len(derived))
            self.assertIn({"kind": "ancestry_coverage", "state": "truncated"}, rows)
            rows = self.inspect("get_evidence", self.owner, item=late)["evidence"]
            self.assertEqual({row["endpoint"] for row in rows if row["kind"] == "rendering"}, derived)
            self.assertNotIn("ancestry_coverage", {row["kind"] for row in rows})

        # Unscreened: two opposite commitments under different keys. The overview reports no conflict
        # between them, and says that it looked for none.
        with self.subTest(state="unscreened"):
            pair = {self.create(key=word("key"), value=f"The fixture {verb} be shipped.")["revision_id"]
                    for verb in ("must", "must not")}
            self.inst.projection.run()
            view = self.inspect("get_overview", self.owner, level="L0")
            lines = [line for line in view["lines"] if pair & {source["revision_id"] for source in line["sources"]}]
            self.assertEqual([line["conflicts"] for line in lines], [[], []])
            self.assertEqual(view["coverage"], "Conflict detection covers identical coordination keys only;"
                             " the rest of memory is unscreened in Slice 1.")

        # Archived: the slice keeps no archived record, so a request for them is refused, not answered.
        with self.subTest(state="archived"):
            self.assertEqual(self.refusal(query_text=missing, filters={"archive_included": True})["error"],
                             "plan_invalid")

    def test_T60_the_answer_names_the_languages_that_n_grams_alone_serve(self):
        korean = "설명을 확인합니다"
        revision = self.put(korean, ((korean, "ko", "Hang"),))
        at, = self.sql("SELECT committed_at FROM canonical.span WHERE revision_id = %s", (revision,))[0]
        self.build()
        answer = self.asked("확인합니다", filters={"languages": ["ko"], "time": {"from": at.isoformat()}})
        self.assertGreater(answer.n_gram_only, 0)
        self.assertIn('"ko"', json.dumps(answer.result["coverage"]["processing"]["unprocessed"]),
                      "the coverage names no language that only n-grams serve")
        coverage = answer.result["coverage"]["processing"]["unprocessed"]
        self.assertEqual(coverage["n_gram_only_status"], "degraded: n-gram only")
        self.assertEqual(coverage["n_gram_only_spans"], 1)
        self.assertEqual(coverage["n_gram_only_languages"], ["ko"])
        self.assertFalse(answer.absent)

    def test_T60_only_languages_of_the_readable_population_are_named_and_they_count_in_the_size(self):
        """D4 §10.5: the names cover the plan's population, so neither a hidden record's language nor a
        filtered one; a language with its own analyzer (§9.1) is none of them."""
        thai, lao, chinese = "ตรวจสอบ", "ກວດສອບ", "我们检查文件"
        self.put(thai, ((thai, "th", "Thai"),))
        self.put("Synthetic " + thai, (("Synthetic ", "en", "Latn"), (thai, "th", "Thai")))
        self.put(chinese, ((chinese, "zh-Hans", "Hans"),))
        self.embargo(self.put(lao, ((lao, "lo", "Laoo"),)))
        for asked, named in ((["th", "lo", "en", "zh-Hans"], ["th"]), (["en", "zh-Hans"], []), (["lo"], [])):
            with self.subTest(languages=asked):
                out = self.send(self.mcp, "search", query_text=thai, consequence_class="explanation",
                                filters={"languages": asked})
                envelope = self.envelope(out)
                unprocessed = json.loads(out["result"])["coverage"]["processing"]["unprocessed"]
                self.assertEqual((unprocessed["n_gram_only_languages"], unprocessed["n_gram_only_spans"]),
                                 (named, 2 * len(named)))
                if named:
                    self.assertEqual(unprocessed["n_gram_only_status"], "degraded: n-gram only")
                    self.assertIn("degraded: n-gram only, 2 span(s), languages: th", out["content"])
                else:
                    self.assertIsNone(unprocessed["n_gram_only_status"])
                    self.assertNotIn("degraded: n-gram only", out["content"])
                # The names are in the sent JSON, which the structure part of the size counts (§10.10).
                self.assertEqual(envelope["sizes"]["structure_ref"] + envelope["sizes"]["content_ref"],
                                 self.sizer.count(out["result"]) + self.sizer.count(out["content"]))



class WholeGap(test_increment11e_db.RetrievalFixture):
    """A store of its own: the thousand controls would fill the pages of the other cases."""

    def test_T56_a_gap_of_1000_commits_is_covered_and_one_more_leaves_a_stale_hub_that_hides_what_it_must(self):
        """D4 §11.3 with the product's own 1,000 commits: no bound is lowered. Each commit that fills
        the gap writes a control that the reader may see (Amendment 16). The 200 ms of a read are switched off here
        (SCAN_CLOCK); test_overview has the case of their expiry."""
        kept, embargoed, erased = (self.create(value=f"{name} commitment {word()}")["revision_id"]
                                   for name in ("Kept", "Embargoed", "Erased"))
        for number in range(12):                # so that a view has later pages, a stale one too
            self.create(value=f"Commitment {number} {word()}")
        self.inst.projection.run()

        def gap():
            """The commits beyond the hub's watermark that wrote a readable record or control of the scope,
            counted apart from the product's own query."""
            return self.sql("SELECT count(DISTINCT o.commit_position) FROM canonical.outbox o"
                            " JOIN canonical.record r USING (tenant_id, commit_position)"
                            " WHERE tenant_id = %s AND r.home_scope = %s AND r.kind <> 'release'"
                            " AND r.restriction_tags = '{}' AND o.outbox_position >"
                            " (SELECT max(outbox_position) FROM serving.hub_change WHERE tenant_id = %s)",
                            (self.tenant, self.scope, self.tenant))[0][0]

        def fill(commits):
            def write(txn):
                ref = new_id()
                txn.insert("record", {"revision_id": ref, "logical_id": ref, "kind": "control", "schema_version": 1,
                                      "source_classes": ["A"], "home_scope": self.scope, "owner": self.ids["owner"]})
                txn.insert("control", {"revision_id": ref, "control_kind": "scope_config",
                                       "target_refs": [self.scope], "state": "applied"})
                txn.advance_epoch(self.scope)
                txn.outbox("scope_reconfigured", [self.scope])
            for _ in range(commits):
                self.inst.committer.internal(write)
            # Old ones, so that they are counted and the walk stays short.
            self.sql("UPDATE canonical.outbox SET committed_at = now() - interval '10 days'"
                     " WHERE event_kind = 'scope_reconfigured'")

        def read(level):
            """Check every page, including a record beyond L0's first page."""
            task, shown, first, more = new_id(), set(), None, {}
            with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
                for _ in range(32):
                    page = self.inspect("get_overview", level=level, scope=self.scope, task_ref=task,
                                        detail="excerpt", **more)
                    first = first or page
                    for field in ("stale", "partial"):
                        self.assertEqual(page[field], first[field], (level, field))
                    self.assertEqual(page["consistency_token"] is None, first["consistency_token"] is None)
                    self.assertTrue(all((line["stale"], line["partial"]) == (first["stale"], first["partial"])
                                        for line in page["lines"]))
                    shown.update(line["revision_id"] for line in page["lines"] if line["title"] == "Coordination")
                    if not page["continuation_token"]:
                        self.assertTrue(level != "L0" or more, "the view had only one page")
                        return first, shown & {kept, embargoed, erased}
                    more = {"continuation_token": page["continuation_token"]}
            self.fail("overview did not finish")

        for level in ("L0", "L1"):
            self.assertEqual((gap(), read(level)[1]), (0, {kept, embargoed, erased}))
        # The restriction and the deletion are the oldest commits of the gap.
        self.embargo(embargoed)
        self.drop([erased], self.owner)
        fill(1000 - gap())
        for commits, stale in ((1000, False), (1001, True)):
            for level in ("L0", "L1"):
                with self.subTest(commits=commits, level=level):
                    self.assertEqual(gap(), commits)
                    body, shown = read(level)
                    self.assertEqual((body["stale"], body["partial"], body["consistency_token"] is None), (stale,) * 3)
                    self.assertEqual({(line["stale"], line["partial"]) for line in body["lines"]}, {(stale, stale)})
                    # Late or not, the hub shows nothing that a barrier has withdrawn.
                    self.assertEqual(shown, {kept})
            fill(1)
        while self.inst.projection.run():
            pass
        body, shown = read("L1")
        self.assertEqual((gap(), body["stale"], body["partial"], shown), (0, False, False, {kept}))
        self.assertTrue(body["consistency_token"])


class IdleProjectionVersion(test_increment11e_db.RetrievalFixture):
    def test_p44_an_idle_version_change_reads_current_canonical_lines(self):
        old = [self.put(f"Canonical text {n}") for n in range(3)]
        self.inst.projection.drain_ready(1024)
        durable, = self.sql("SELECT max(commit_position) FROM serving.hub_change")[0]
        version = overview.PROJECTION_VERSION + 1
        with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK), \
                patch.object(overview, "SCAN_COMMITS", 1), patch.object(overview, "PROJECTION_VERSION", version):
            for _ in range(2):
                self.assertEqual(self.inst.projection.run(), 0)
                page = self.inspect("get_overview", level="L1", detail="excerpt")
                self.assertEqual(page["projection_version"], version)
                self.assertFalse(page["stale"])
                self.assertIsNotNone(page["as_of"])
                cut = tokens.verify(self.inst.server_key, page["consistency_token"], kind="snapshot",
                                    tenant=self.tenant, principal=self.ids["owner"])
                self.assertGreaterEqual(cut.position, durable)
                seen = {}
                for _ in range(20):
                    seen.update((line["sources"][0]["revision_id"], line["excerpt"]) for line in page["lines"]
                                if line["title"] == "Recent event" and line["sources"][0]["revision_id"] in old)
                    token = page["continuation_token"]
                    if token is None:
                        break
                    page = self.inspect("get_overview", level="L1", detail="excerpt", continuation_token=token)
                    self.assertFalse(page["stale"])
                self.assertIsNone(token)
                self.assertEqual(seen, {ref: f"Canonical text {n}" for n, ref in enumerate(old)})


class AuditProjection(test_increment11e_db.RetrievalFixture):
    def pages(self, operation, **args):
        with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            page = self.inspect(operation, **args)
            lines = list(page["lines"])
            for _ in range(40):
                if not page["continuation_token"]:
                    return lines
                page = self.inspect(operation, continuation_token=page["continuation_token"], **args)
                lines.extend(page["lines"])
        self.fail("projection did not finish paging")

    def test_T36_T46_l0_matches_authored_reference_after_three_transitions(self):
        label = "authored fixture " + word()
        key = self.create(key=label, value="open assignment")
        fulfilled = self.create(value="finish the manual")
        superseded = self.create(value="draft the staging plan")
        before = {key["revision_id"]: "open assignment", fulfilled["revision_id"]: "finish the manual",
                  superseded["revision_id"]: "draft the staging plan"}
        selectors = {"level": "L0", "detail": "excerpt"}

        def served():
            return {line["revision_id"]: line["value"] for line in self.pages("get_overview", **selectors)
                    if line["kind"] == "commitment"}

        self.assertEqual(served(), before)
        corrected = self.applied("correct", key["revision_id"], replacement="corrected assignment")["revision_id"]
        other = self.write(*self.offer(key=self.line(superseded["revision_id"])["key"]["labels"]["en"],
                                      value="publish the staging plan"),
                           {"supersede": superseded["revision_id"]})["result"]["revision_id"]
        self.assertIsNone(self.close_record(fulfilled["revision_id"], "fulfilled")["error"])
        expected = {corrected: "corrected assignment", other: "publish the staging plan"}
        self.assertEqual(served(), expected)
        self.inst.projection.run()
        self.assertEqual(served(), expected)
        l0 = self.pages("get_overview", **selectors)
        self.assertEqual(sum(line["kind"] == "correction" for line in l0), 1)

    def test_DEC_1_one_outcome_has_the_same_qualifications_at_l0_and_l1(self):
        rendered = self.rendering(self.put("He fixed it yesterday."))
        withdrawn = self.create()["revision_id"]
        target = self.create(kind="decision", decision=self.decision([rendered, withdrawn]))["revision_id"]
        self.assertIsNone(self.close_record(withdrawn, "withdrawn")["error"])
        expected = {"cites an interpretation", "cites a withdrawn record",
                    "evidential routes: none recorded in Slice 1"}
        for level in ("L0", "L1"):
            lines = self.pages("get_overview", level=level, detail="excerpt")
            decision = next(line["decision"] for line in lines if line.get("revision_id") == target)
            self.assertEqual(decision["status"], "reported")
            self.assertEqual(set(decision["labels"]), expected)

    def test_V13_T14_W9_projection_omits_tagged_event_and_does_not_use_pending_extraction(self):
        visible = self.put("Reference to issue #642 held in a fresh event.")
        hidden = self.put("Second event held by two tags.")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['satisfied','withheld'] WHERE revision_id = %s",
                 (hidden,))
        with patch.dict(authz.TAG_SEMANTICS, {"satisfied": lambda _: True, "withheld": lambda _: False}):
            lines = self.pages("get_overview", level="L0", detail="index")
        event = next(line for line in lines if any(ref["revision_id"] == visible for ref in line["sources"]))
        self.assertIn(event["kind"], {"capture_direct", "direct_entry", "change"})
        joined = json.dumps(lines)
        self.assertNotIn(hidden, joined)
        self.assertNotIn("#642", joined)
        self.assertFalse(any(line["kind"] in {"issue", "extraction"} for line in lines))

    def test_V40_gap_across_projection_version_marks_the_whole_hub(self):
        self.create(value="Open item in the prior projection")
        self.inst.projection.run()
        self.put("An event committed after the version boundary.")
        self.put("Another commit beyond the durable prefix and the one-commit read cap.")
        with patch.object(overview, "PROJECTION_VERSION", overview.PROJECTION_VERSION + 1), \
                patch.object(overview, "SCAN_COMMITS", 1), \
                patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            result = self.inspect("get_overview", level="L0")
            self.assertTrue(result["lines"])
            self.assertTrue(result["stale"] and result["partial"])
            self.assertIsNone(result["consistency_token"])
            self.assertTrue(all(line["stale"] and line["partial"] for line in result["lines"]))
            self.inst.projection.drain_ready(1024)
            result = self.inspect("get_overview", level="L0")
            self.assertFalse(result["stale"] or result["partial"])
            self.assertIsNotNone(result["consistency_token"])

    def test_p32r3_a_new_projection_version_serves_no_old_line_and_loses_no_change(self):
        """F-B32-04, core §10.5.3, D4 §11.3. The prior version showed eight characters of an event. The reference
        is the view from before the change of the version, made from the same canonical records."""
        text = "Original excerpt under the projection rule."
        store, short = hub_storage.store_event, []

        def eight(txn, scope, revision, fields):
            short.append(revision)
            return store(txn, scope, revision, {**fields, "excerpt": fields["excerpt"][:8]})

        def view():
            page = last = self.inspect("get_overview", level="L1", detail="excerpt")
            lines = list(page["lines"])
            while last["continuation_token"]:
                last = self.inspect("get_overview", level="L1", detail="excerpt",
                                    continuation_token=last["continuation_token"])
                self.assertEqual(last["stale"], page["stale"])
                lines += last["lines"]
            self.assertEqual(len(lines), page["total"])
            events = {line["sources"][0]["revision_id"]: line.get("excerpt") for line in lines
                      if line["title"] == "Recent event"}
            changes = {source["revision_id"]: line["changes"] for line in lines if line["title"] == "Change"
                       for source in line["sources"]}
            return page, events, changes

        with patch.object(hub_storage, "store_event", eight):
            old = self.put(text)
            self.inst.projection.drain_ready(1024)
        self.assertIn(old, short)
        with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            _, events, before = view()
            self.assertEqual(events[old], text[:8])           # the control: this version uses its own rows
            last = self.sql("SELECT max(commit_position) FROM serving.hub_change")[0][0]
            late = [self.put(f"Row {n} after the version boundary.") for n in range(2)]
            with patch.object(overview, "PROJECTION_VERSION", overview.PROJECTION_VERSION + 1):
                with patch.object(overview, "SCAN_COMMITS", 1):
                    page, events, changes = view()
                self.assertTrue(page["stale"] and page["partial"])
                self.assertEqual(tokens.verify(self.inst.server_key, page["watermark"], kind="watermark",
                                               tenant=self.tenant, principal=self.ids["owner"]).position, last)
                self.assertEqual((events[old], changes), (text, before))
                self.assertFalse(set(late) & set(events))
                with patch.object(hub_storage, "store_event", eight):
                    self.inst.projection.drain_ready(1024)
                self.assertLessEqual(set(late), set(short))
                with patch.object(overview, "SCAN_COMMITS", 1):
                    page, events, changes = view()
                self.assertFalse(page["stale"])
                self.assertIsNotNone(page["consistency_token"])
                self.assertEqual([events[ref] for ref in (old, *late)], [text, "Row 0 af", "Row 1 af"])
                self.assertEqual({ref: kinds for ref, kinds in changes.items() if ref not in late}, before)
                self.assertLessEqual(set(late), set(changes))

    def test_p32r3_no_page_opens_a_text_whose_key_was_withdrawn_while_it_was_built(self):
        """F-B32-02, D4 §15: the page has read its rows and the wrapped keys when the deletion comes. It begins
        again and opens nothing of the deleted record. The deletion holds at once; its answer and the purge wait for
        the page (§13.2), so the barrier alone has to do it."""
        needle = word()
        cases = (("search hit", lambda: self.put(f"{needle} synthetic hit"), "search"),
                 ("event", lambda: self.put(f"{needle} synthetic event"), "assembly"),
                 ("commitment", lambda: self.create(value=f"{needle} synthetic value")["revision_id"], "assembly"),
                 ("checkpoint", lambda: self.checkpoint(fields(f"{needle} task"), declarations=NONE)["result"][
                     "revision_id"], "assembly"))
        for kind, make, moment in cases:
            with self.subTest(kind=kind):
                revision = make()
                if moment == "search":
                    self.build()
                self.inst.projection.drain_ready(1024)
                owner, name = (checkpoint, "latest_rows") if moment == "assembly" else (search, "_page_texts")
                step, unseal, dropped, opened = getattr(owner, name), crypto.open_sealed, [], []

                token, request = self.preview([revision], self.owner)[0], new_id()

                def delete():
                    self.assertEqual(self.call(self.owner, "delete_confirm", confirmation_token=token, request_id=request),
                                     {"id": 7, "error": "barrier_deadline_failed"})

                def then_deleted(*args, **kwargs):
                    if not dropped:
                        Context().run(delete)       # as another request, which is no part of this read
                        wrapped, = self.sql("SELECT count(*) FROM canonical.key_inventory WHERE subject_ref = %s"
                                            " AND key_kind = 'unit_data' AND octet_length(wrapped_key) > 0", (revision,))[0]
                        self.assertEqual(wrapped, 1)
                        dropped.append(revision)
                    return step(*args, **kwargs)

                def noted(key, tenant, unit, purpose, sealed):
                    if dropped:
                        opened.append(f"{unit} {purpose}")
                    return unseal(key, tenant, unit, purpose, sealed)

                args = {"task_ref": needle} if moment == "search" else {}
                with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK), \
                        patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)), \
                        patch.object(owner, name, then_deleted), patch.object(crypto, "open_sealed", noted):
                    reply = self.call(self.mcp, "get_context" if args else "get_overview", detail="excerpt", **args)
                self.assertEqual(dropped, [revision])
                self.assertIsNone(self.envelope(self.confirm(token, self.owner, request))["error"])
                self.assertEqual([what for what in opened if revision in what], [])
                self.assertIn("result", reply, reply)
                out = reply["result"]
                self.assertIsNone(self.envelope(out)["error"], out)
                self.assertNotIn("synthetic", out["content"])
                self.assertFalse(json.loads(out["result"])["stale"])

    def test_p32r3_the_purge_drops_a_key_that_was_cached_again_after_the_barrier(self):
        """F-B32-02, D4 §15: a read whose snapshot is older than the deletion can bring the key back into the cache."""
        revision = self.put("synthetic event with a cached key")
        row, = self.sql("SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                        " WHERE subject_ref = %s AND key_kind = 'unit_data'", (revision,))
        cache = self.inst.committer.key_cache
        deletion = self.drop([revision], self.owner)["deletion_id"]
        self.assertFalse(cache.holds(row[0], row[1]))
        self.inst.committer.unwrap(row[0], row[1], revision, bytes(row[2]), row[3])
        self.assertTrue(cache.holds(row[0], row[1]))
        with patch.object(keys, "retirement_plan", return_value=((), ("", 0))):     # as while a backup holds the key
            self.finish_purge(deletion)
        self.assertEqual(self.sql("SELECT state, octet_length(wrapped_key) FROM canonical.key_inventory"
                                  " WHERE key_id = %s", (row[0],)), [("destroy_pending", 0)])
        self.assertFalse(cache.holds(row[0], row[1]))

    def test_V36_each_control_has_a_kind_and_opaque_source(self):
        correction = self.put("Old wording in correction fixture.")
        suppressed = self.put("Suppressed wording fixture.")
        redacted = self.put("Redact this phrase.")
        discarded = self.put("Deleted body marker.")
        self.applied("correct", correction, conn=self.owner, replacement="New correction fixture.")
        self.applied("suppress", suppressed, conn=self.owner)
        self.applied("redact", redacted, conn=self.owner, remove_spans=[{"byte_start": 0, "byte_end": 6}])
        self.drop([discarded], self.owner)
        (prior,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                             (self.scope,))
        permission = self.ok(self.owner, "set_permissions", request_id=new_id(), scope_id=self.scope,
                             expected_revision=prior,
                             entries=[{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "----"}])
        self.assertEqual(permission["outcome"], "committed")
        self.assertEqual(self.revise(read=True)["result"]["outcome"], "committed")
        lines = self.pages("get_overview", level="L1", detail="excerpt")
        relevant = {"correction", "suppression", "redaction", "deletion_request", "permission_revision", "session_grant"}
        controls = [line for line in lines if line["kind"] in relevant]
        self.assertEqual({line["kind"] for line in controls}, relevant)
        for line in controls:
            ref = line["revision_id"]
            self.assertEqual([src["revision_id"] for src in line["sources"]], [ref])
            self.assertNotIn(ref, {correction, suppressed, redacted, discarded, self.mcp.session_id})
            self.assertNotIn("excerpt", line)
        self.assertNotIn("Deleted body marker.", json.dumps(lines))


class AuditCheckpoint(test_increment11e_db.RetrievalFixture):
    pages = AuditProjection.pages

    def test_V28_OVL_1_latest_checkpoints_and_l0_overlay_are_exact(self):
        task, other = word(), word()

        def save(name):
            value = {**fields(name), "confirmed_work": [], "decision_refs": [], "open_questions": [],
                     "obligation_refs": [], "blockers": [], "artifact_refs": [], "next_steps": []}
            return self.checkpoint(value, declarations=NONE)["result"]["revision_id"]

        first = save(task)
        prior = self.put("Before latest task checkpoint.")
        latest = save(task)
        second = save(other)
        after = self.put("After latest task checkpoint.")
        for operation, args in (("get_overview", {"level": "L0"}), ("get_context", {})):
            lines = self.pages(operation, task_ref=task, detail="excerpt", **args)
            checkpoints = {line["revision_id"] for line in lines if line["kind"] == "task_checkpoint"}
            self.assertEqual(checkpoints, {latest, second} if operation == "get_overview" else {latest})
            changes = {source["revision_id"] for line in lines if line["kind"] == "change"
                       for source in line["sources"]}
            # The overview starts at the reader's last checkpoint of any task, the continuation at the task's.
            self.assertEqual(changes, {after} if operation == "get_overview" else {second, after})

class AuditDelivery(test_increment11e_db.RetrievalFixture):
    def test_T17_CM1_CM3_CM5_CM7_mcp_tap_matches_task_accounting(self):
        server, out, conn = self.mcp_server()
        caller = authz.Caller(self.ids["owner"], conn.session_id)
        task = "accounting-" + word()
        stamp = word()
        debit = []
        key = self.inst.delivery.allowance(caller, task).task_key

        def call(operation, *, has_memory=None, error=None, **args):
            reply = self.rpc(server, out, "tools/call",
                             {"name": "upms_" + operation, "arguments": {"task_ref": task, **args}})
            envelope_wire, *parts = [block["text"] for block in reply["result"]["content"]]
            env = json.loads(envelope_wire)
            self.assertEqual(env["error"], error, operation)
            self.assertNotIn(stamp, envelope_wire)
            self.assertLessEqual(self.sizer.count(envelope_wire), 256)
            self.assertEqual(env["sizes"]["envelope_ref"], self.sizer.count(envelope_wire))
            data = None
            memory = structure = 0
            if has_memory is not None:
                self.assertEqual(bool(parts), has_memory, operation)
            if parts:
                payload, rendering = parts
                data = json.loads(payload)
                self.assertTrue(rendering.startswith(delivery.DATA_NOTICE))
                memory = self.sizer.count(payload) + self.sizer.count(rendering)
                if operation == "search":
                    whole = memory
                    memory = sum(2 * self.sizer.count(json.dumps(excerpt, ensure_ascii=False))
                                 for item in data["items"]
                                 for excerpt in (item["excerpt"], item.get("original_excerpt")) if excerpt is not None)
                    structure = whole - memory
                    self.assertEqual(env["sizes"]["structure_ref"], structure)
                    self.assertLessEqual(structure, env["bounds"]["structure_limit"])
                if operation in delivery.READ_OPERATIONS:
                    self.assertIn(env["detail"], ("index", "excerpt", "full"))
            self.assertEqual(env["sizes"]["content_ref"], memory)
            self.assertLessEqual(memory, env["bounds"]["class_limit"])
            self.assertLessEqual(memory + structure, env["bounds"]["task_remaining"])
            if "max_content" in args:
                self.assertLessEqual(memory, args["max_content"])
            for counts in ("bounds", "counts", "next_calls", "detail"):
                self.assertIn(counts, env)
            ((stored_c, stored_e, stored_task),) = self.sql(
                "SELECT c_ref + g_ref, e_ref, task_key FROM canonical.release WHERE release_id = %s",
                (env["release_record_ref"],))
            self.assertEqual((stored_c, stored_e), (memory + structure, self.sizer.count(envelope_wire)))
            self.assertNotIn("x_mod", env)
            if operation == "save_checkpoint":
                # A checkpoint names its authored task. Its acknowledgement uses the default
                # delivery task (I-105) and contributes zero returned-content tokens.
                self.assertEqual(stored_task, "default")
            else:
                self.assertEqual(stored_task, key, operation)
                debit.append((memory + structure, self.sizer.count(envelope_wire)))
            return env, data

        def twice(operation, **args):
            request = new_id()
            original, _ = call(operation, request_id=request, has_memory=False, **args)
            retry, _ = call(operation, request_id=request, has_memory=False, **args)
            self.assertFalse(original["result"].get("replayed", False))
            self.assertTrue(retry["result"]["replayed"])
            return original["result"]

        prompts = self.rpc(server, out, "prompts/list")["result"]["prompts"]
        self.assertEqual([prompt["name"] for prompt in prompts], ["upms_procedure"])
        body = f"{stamp} 返回结果. code = 2"
        revision = twice("save_note", text=body, marks=[], declarations=NONE)["revision_id"]
        twice("save_checkpoint", **{name: value for name, value in fields(task).items() if name != "task_ref"},
              declarations=NONE)
        twice("add_rendering", of_revision=revision, of_span=0,
              edits=[{"insert_at": 0, "text": stamp + " ", "link_ref": revision, "basis": "Authored clarification"}],
              declarations=NONE)
        row = self.create(conn)
        twice("close_coordination", revision=row["revision_id"], to_status="fulfilled", declarations=NONE)
        target = self.own(f"{stamp} to revise", conn)
        corrected = twice("correct", target_revision=target, replacement=f"{stamp} current")["revision_id"]
        twice("suppress", target_revision=corrected)
        twice("lift_suppression", target_revision=corrected)
        twice("redact", event_revision=corrected, remove_spans=[{"byte_start": 0, "byte_end": len(stamp)}])
        self.build()
        with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            for operation, args in (
                    ("expand", {"revision": revision, "detail": "full"}),
                    ("get_history", {"logical_id": self.logical(revision), "detail": "index"}),
                    ("get_evidence", {"item": revision, "detail": "index"}),
                    ("explain_access", {"target": revision, "detail": "index"}),
                    ("search", {"query_text": stamp, "consequence_class": "decision_basis", "page_size": 1}),
                    ("discover", {"detail": "index"}),
                    ("get_overview", {"detail": "index"}),
                    ("get_context", {"detail": "index"})):
                env, data = call(operation, has_memory=operation != "explain_access", **args)
                if operation == "search":
                    self.assertTrue(data["continuation_token"])
                    if env["next_calls"]:
                        self.assertEqual(env["next_calls"][0]["args"]["task_ref"], task)
                    else:
                        self.assertGreater(env["next_calls_omitted"], 0)
                    call(operation, has_memory=True, continuation_token=data["continuation_token"])
            for cls in ("orientation", "recall", "explanation"):
                env, body = call("search", has_memory=None if cls == "orientation" else True,
                                 query_text=stamp, consequence_class=cls, page_size=1)
                self.assertEqual(env["bounds"]["class_limit"], {"orientation": 1500, "recall": 4000,
                                                                  "explanation": 8000}[cls])
                if body is None:
                    self.assertEqual(env["status"], "budget_limited")
                    next_call, = env["next_calls"]
                    self.assertEqual(next_call["args"]["consequence_class"], "recall")
                    replay = {k: v for k, v in next_call["args"].items() if k != "task_ref"}
                    call("search", has_memory=True, **replay)
        offer_args = {"kind": "commitment", "key": "fixture offer", "value": stamp, "declarations": NONE}
        _, data = call("record_coordination", request_id=new_id(), has_memory=True, **offer_args)
        twice("record_coordination", key_offer_ref=data["key_offer"]["offer_id"],
              key_choice={"new": {"label": offer_args["key"], "language": "en"}}, **offer_args)
        first = self.own("Synthetic deletion preview input.", conn)
        second = self.own("A newly selected synthetic input.", conn)
        tag = "delivery-fixture"
        with patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[%s] WHERE revision_id = %s", (tag, first))
            _, preview = call("delete_preview", targets={"plan": {"tag": tag}}, request_id=new_id(), has_memory=True)
            self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[%s] WHERE revision_id = %s", (tag, second))
            _, changed = call("delete_confirm", confirmation_token=preview["confirmation_token"],
                              request_id=new_id(), has_memory=True, error={"error": "preview_changed"})
            scheduled, _ = call("delete_confirm", confirmation_token=changed["confirmation_token"],
                                request_id=new_id(), has_memory=False)
            identity = scheduled["result"]["deletion_id"]
            call("deletion_status", deletion_id=identity, has_memory=True)
            twice("cancel_deletion", deletion_id=identity)
        allowance = self.inst.delivery.allowance(caller, task)
        remaining = self.inst.delivery.remaining(caller, allowance)
        self.sql("UPDATE canonical.task_allowance SET content_ref_tokens = content_ref_tokens - %s"
                 " WHERE tenant_id = %s AND session_id = %s AND task_key = %s",
                 (remaining, self.tenant, conn.session_id, key))
        call("expand", revision=revision, has_memory=False)
        call("expand", revision=revision, has_memory=False)
        twice("save_note", text=stamp + " at zero allowance", marks=[], declarations=NONE)
        usage = self.sql("SELECT sum(c_ref + g_ref), sum(e_ref) FROM canonical.release WHERE session_id = %s"
                         " AND task_key = %s", (conn.session_id, key))[0]
        self.assertEqual(usage, tuple(map(sum, zip(*debit))))

    def test_CM4_reserved_mode_and_Q3_1_missing_query_are_typed_refusals(self):
        refused = json.loads(self.call(self.mcp, "reserve_context")["result"]["envelope"])      # accounted, too (§13.1)
        self.assertEqual(refused["error"], {"error": "unsupported_in_slice", "operation": "unknown"})
        with self.assertRaisesRegex(config.ConfigError, "unknown setting: context_mode"):
            config.parse(b'context_mode = "assembled"')
        env, result, text = self.search()
        self.assertEqual(env["error"], {"error": "plan_invalid", "reason": "query_text"})
        self.assertNotIn("structure_limit", env["bounds"])
        self.assertIsNone(result)
        self.assertIsNone(text)

    def test_CM8_spent_task_ack_is_accounted_before_send(self):
        reached = Event()
        self.inst.delivery.initial_allowance = 0
        fp = delivery.Failpoints({"account.hold_commit": "hold"}, log=lambda _: reached.set())
        self.inst.delivery.failpoints = fp
        counts = self.sql("SELECT count(*) FROM canonical.release")[0]
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(self.call, self.mcp, "save_note", request_id=new_id(), task_ref="spent",
                                 text="Synthetic held write.", marks=[], declarations=NONE)
            try:
                self.assertTrue(reached.wait(10))
                self.assertFalse(future.done())
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.release")[0], counts)
            finally:
                fp.release("account.hold_commit")
            response = future.result(timeout=30)["result"]
        env = self.envelope(response)
        self.assertIsNone(env["error"])
        self.assertEqual(env["bounds"]["task_remaining"], 0)
        self.assertEqual(self.release_row(env["release_record_ref"])[:3],
                         ("size_only", 0, self.sizer.count(response["envelope"])))

    def test_V49_V60_two_real_read_owners_contend_for_one_release(self):
        revision = self.put("A synthetic delivery boundary fixture.")
        operations = (("expand", {"revision": revision}), ("get_evidence", {"item": revision}))
        # An eight-unit answer oracle for the literal V-49 boundary. Envelope sizing
        # still uses the pinned tokenizer. V-60's independent wire check uses it for both parts.
        sizer = self.inst.delivery.sizer

        def count(text):
            if text.startswith("{") and '"sizes":' in text:
                return sizer.count(text)
            return 4

        cut = Barrier(2)
        hook = delivery.Failpoints({"release.before_commit": "hold"}, log=lambda _: cut.wait(timeout=10))
        hook.release("release.before_commit")
        self.inst.delivery.initial_allowance = 10
        self.inst.delivery.failpoints = hook
        with patch.object(self.inst.delivery, "sizer", SimpleNamespace(count=count, identity=sizer.identity)):
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(self.call, self.mcp, op, task_ref="two-reads", **args)
                           for op, args in operations]
                outcomes = [future.result(timeout=30)["result"] for future in futures]
        for out in outcomes:
            if out["right_id"]:
                self.ok(self.mcp, "begin_send", right_id=out["right_id"])
                self.ok(self.mcp, "end_send", right_id=out["right_id"])
        self.assertEqual(sorted(self.envelope(out)["sizes"]["content_ref"] for out in outcomes), [0, 8])
        empty, = [out for out in outcomes if out["result"] is None]
        self.assertEqual(self.envelope(empty)["status"], "budget_limited")
        self.assertIsNone(empty["content"])

        self.inst.delivery.initial_allowance = delivery.TASK_CONTENT_ALLOWANCE
        self.inst.delivery.failpoints = delivery.Failpoints()
        with patch.object(self.inst.delivery, "sizer", SimpleNamespace(count=count, identity=sizer.identity)):
            again = self.send(self.mcp, "expand", revision=revision, max_content=8)
        env = self.envelope(again)
        self.assertEqual(env["sizes"]["content_ref"], 8)
        self.assertEqual(env["sizes"]["envelope_ref"], count(again["envelope"]))
        self.assertLessEqual(8 + env["sizes"]["envelope_ref"], 8 + 256)

    def test_X9_release_failure_is_content_free_on_every_remaining_read(self):
        revision = self.own("Synthetic release rollback example.")
        pair = self.own("Synthetic eligible inspection example.")
        token, _, _ = self.preview([revision], self.mcp)
        changed = self.envelope(self.confirm(token, self.mcp))["result"]["deletion_id"]
        fail = "release.before_commit"
        for op, args in (
                ("discover", {}), ("get_evidence", {"item": pair}),
                ("get_history", {"logical_id": self.logical(pair)}),
                ("delete_preview", {"targets": [pair], "request_id": new_id()}),
                ("deletion_status", {"deletion_id": changed})):
            with self.subTest(op=op):
                self.inst.delivery.failpoints = delivery.Failpoints({fail: "fail"})
                before = self.sql("SELECT count(*) FROM canonical.release")[0]
                reply = self.call(self.mcp, op, **args)
                self.assertEqual(reply, {"id": 7, "error": "release_unavailable"})
                self.assertEqual(self.inst.delivery.failpoints.fired, [fail])
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.release")[0], before)
        self.inst.delivery.failpoints = delivery.Failpoints({"account.before_commit": "fail"})
        before = self.sql("SELECT count(*) FROM canonical.release")[0]
        self.assertEqual(self.call(self.mcp, "explain_access", target=pair),
                         {"id": 7, "error": "release_unavailable"})
        self.assertEqual(self.inst.delivery.failpoints.fired, ["account.before_commit"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release")[0], before)

    def test_X9_material_change_after_assembly_never_releases_stale_content(self):
        point = "release.after_assemble_before_commit"
        for change in ("tag", "deletion", "grant"):
            with self.subTest(change=change):
                marker = word()
                target = self.put(f"Private assembled {marker}.")
                request = new_id()
                if change == "deletion":
                    token, _, _ = self.preview([target], self.owner)
                reached = Event()
                held = delivery.Failpoints({point: "hold"}, log=lambda _: reached.set())
                self.inst.delivery.failpoints = held
                with ThreadPoolExecutor(max_workers=1) as pool:
                    pending = pool.submit(self.call, self.mcp, "get_evidence", item=target, detail="full")
                    try:
                        self.assertTrue(reached.wait(10))
                        self.assertFalse(pending.done())
                        if change == "tag":
                            self.embargo(target)
                        elif change == "deletion":
                            blocked = self.call(self.owner, "delete_confirm", confirmation_token=token,
                                                request_id=request)
                            self.assertEqual(blocked, {"id": 7, "error": "barrier_deadline_failed"})
                        else:
                            self.assertEqual(self.revise(read=False)["result"]["outcome"], "committed")
                    finally:
                        held.release(point)
                    reply = pending.result(timeout=30)
                self.inst.delivery.failpoints = delivery.Failpoints()
                if change == "deletion":
                    self.assertIsNone(self.envelope(self.confirm(token, self.owner, request))["error"])
                if "error" in reply:
                    self.assertIn(reply["error"], {"release_revoked", "release_unavailable"})
                else:
                    out = reply["result"]
                    for field in ("result", "content", "envelope"):
                        self.assertNotIn(marker, out[field] or "")
                    self.assertFalse(out["right_id"] and target in self.release_row(
                        self.envelope(out)["release_record_ref"])[5])

    def test_Q3_1_every_content_free_read_states_scope(self):
        revision = self.put("Synthetic zero-bound read fixture.")
        self.inst.delivery.initial_allowance = 0
        with patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            for op, args in (("discover", {}), ("expand", {"revision": revision}), ("get_context", {}),
                             ("get_overview", {}), ("get_history", {"logical_id": self.logical(revision)}),
                             ("get_evidence", {"item": revision})):
                with self.subTest(op=op):
                    reply = self.send(self.mcp, op, max_content=0, **args)
                    self.assertIsNone(reply["result"])
                    self.assertIsNone(reply["content"])
                    self.assertEqual(self.envelope(reply)["scope_note"], "results cover only records you may read")


class AuditSearchWindows(test_increment11e_db.RetrievalFixture):
    def test_X16_key_atom_and_similarity_only_have_no_absence_claim(self):
        key = self.create()
        self.build(tier="E2")
        self.build(tier="A")
        result, _ = self.visible_search(word(), routes={"lexical": "key:" + key["key_id"]},
                                        consequence_class="explanation")
        self.assertEqual(result["groups"]["exact"], [])
        self.assertTrue(any(part["reason"] == "structural_atom_not_evaluated"
                            for part in result["coverage"]["execution"]["skipped"]))
        self.assertIsNone(result["absence"])
        result, _ = self.visible_search("I you", consequence_class="explanation")
        self.assertEqual(result["plan"]["routes"], [{"member": "similarity", "group": "similarity", "k": 50}])
        self.assertEqual(result["groups"]["exact"], [])
        self.assertIsNone(result["absence"])
        self.assertEqual(result["coverage"]["execution"]["similarity"]["status"], "evaluated")

    def test_V33_each_class_names_skipped_segment_capture_and_scope(self):
        from upms import index

        match = self.put("Synthetic query-bearing fixture.")
        self.build()
        self.build(tier="A")
        with search.read_snapshot(self.core_dsn) as db:
            segments = index.published(db, self.tenant, self.scope, "A")
        segment, = segments
        self.sql("DELETE FROM serving.a_body WHERE tenant_id = %s AND segment_id = %s",
                 (self.tenant, segment.identity))
        for cls in ("recall", "explanation", "decision_basis"):
            with self.subTest(cls=cls):
                result, text = self.visible_search("query-bearing", consequence_class=cls)
                self.assertIn(match, result["groups"]["exact"])
                self.assertIsNone(result["absence"])
                self.assertTrue(result["coverage"]["execution"]["skipped"])
                self.assertIn("skipped", text)
                self.assertEqual(result["coverage"]["execution"]["similarity"]["status"], "partial")
                skipped = [part for part in result["coverage"]["execution"]["skipped"]
                           if part["route"] == "similarity"]
                self.assertTrue(skipped)
                for part in skipped:
                    self.assertIn(f"similarity {part['part']}", text)
                    self.assertIn(part["reason"], text)
                self.assertIn(result["coverage"]["scope_note"], text)
                self.assertTrue(all(gap in text for gap in result["coverage"]["capture"]["known_gaps"]))

    def test_Q3_6_one_unreadable_key_does_not_taint_readable_keys(self):
        visible, private = word(), word()
        good = self.create(key=visible, value=visible)
        bad = self.create(key=private, value=private)
        (key_revision,), = self.sql("SELECT revision_id FROM canonical.key_registry_entry WHERE key_id = %s",
                                    (bad["key_id"],))
        self.embargo(key_revision)
        for text in (visible, private):
            result, _ = self.visible_search(text, consequence_class="explanation")
            parts = [part for part in result["coverage"]["execution"]["skipped"]
                     if part["reason"] == "key_unavailable"]
            self.assertEqual(len(parts), 1)
            self.assertIsNone(parts[0]["scope"])
            self.assertEqual(parts[0]["records"], 1)
            self.assertEqual(result["coverage"]["execution"]["coordination_records"]["status"], "lower_bound")
            self.assertEqual(result["groups"]["exact"], [good["revision_id"]] if text == visible else [])
            self.assertIsNone(result["absence"])

    @patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0))
    def test_Q3_7_CAP_1_real_200_cut_continues_inside_one_rendering_group(self, _query):
        term = word()
        body = f"He reported {term} yesterday."
        # Put the source before, and the copied-only rendering after, the cap's cursor.
        with patch.object(capture, "new_id", side_effect=chain(("2" * 25 + "a",), iter(new_id, None))):
            source = self.put(body)

        def render(insertion):
            env = self.envelope(self.send(self.mcp, "add_rendering", request_id=new_id(), of_revision=source,
                                         of_span=0, declarations=NONE,
                                         edits=[{"insert_at": len(body), "text": insertion,
                                                 "link_ref": source, "basis": "Authored clarification"}]))
            self.assertIsNone(env["error"])
            return env["result"]["revision_id"]

        added = [render(f" note {i} {term}") for i in range(200)]
        with patch.object(capture, "new_id", side_effect=chain(("z" * 25 + "y",), iter(new_id, None))):
            copied = render(" copied-only variant")
        self.assertGreater(copied, max(added))
        self.assertLess(source, min(added))
        self.build()
        task = word()
        self.inst.delivery.initial_allowance = 1_000_000
        env, result, _ = self.search(query_text=term, consequence_class="recall", page_size=30, task_ref=task)
        self.assertIsNone(env["error"])
        self.assertIn("candidate_cap", result["coverage"]["execution"]["events"])
        self.assertEqual(result["coverage"]["execution"]["total"]["status"], "lower_bound")
        seen = {}
        for _ in range(100):
            self.assertIsNone(result["absence"])
            for item in result["items"]:
                ref = item["revision_ref"]
                self.assertNotIn(ref, seen)
                seen[ref] = item
            token = result["continuation_token"]
            if token is None:
                break
            result, _ = self.visible_search(term, continuation_token=token, task_ref=task)
        else:
            self.fail("oversize group did not finish")
        self.assertEqual(set(seen), {source, copied, *added})
        self.assertEqual(seen[copied]["via"], "rendering_insertion")
        self.assertTrue(all(not route.get("ranges") for route in seen[copied]["exact_facts"]["route_matches"]))

    def test_T60_pinned_similarity_serves_the_proposals_in_both_directions(self):
        english = "The service deployment finished successfully."
        chinese = "服务部署已成功完成。"
        en = self.put(english)
        zh = self.put(chinese, ((chinese, "zh-Hans", "Hani"),))
        self.build()
        self.build(tier="A")
        for query, exact, proposal in ((english, en, zh), (chinese, zh, en)):
            result, text = self.visible_search(query, consequence_class="explanation")
            self.assertEqual(result["groups"]["exact"], [exact])
            self.assertIn(proposal + ":0", result["groups"]["similarity_only"])
            self.assertIn("similarity", text)
            hit = next(item for item in result["items"] if item.get("proposal_ref") == proposal + ":0")
            self.assertEqual(hit["exact_facts"]["route_matches"][0]["route"], "similarity")


class AuditRanking(test_increment11e_db.RetrievalFixture):
    def test_TOPK_1_V30_best_vector_per_chunk_matches_full_scan(self):
        from dataclasses import replace

        import numpy as np

        from upms import similarity

        token = word()
        source = [self.put(f"He reviewed {token} {i}.") for i in range(70)]
        for i, revision in enumerate(source[:25]):
            env = self.envelope(self.send(self.mcp, "add_rendering", request_id=new_id(), of_revision=revision,
                                         of_span=0, declarations=NONE,
                                         edits=[{"insert_at": len(f"He reviewed {token} {i}."), "text": " [Bob Lee]",
                                                 "link_ref": revision, "basis": "Authored clarification"}]))
            self.assertIsNone(env["error"])
        self.build()
        model = self.model_binding.get()
        query = np.zeros(embedding.DIMENSIONS, dtype="<f4")
        query[0] = 1

        def passage(text, *_):
            if token not in text:
                return -query
            number = int(text.split(token, 1)[1].split(".")[0])
            if number < 25:
                x = 0.9 if "Bob Lee" in text else 0.86
            else:
                x = 0.8 if number < 50 else 0.2
            vector = query * x
            vector[1] = (1 - x * x) ** 0.5
            return vector

        with patch.object(model, "passage", side_effect=passage):
            self.build(tier="A", embedding_version=2)
        vectors = [(loc, vec) for loc, vec in self.rows(embedding.VERSIONS[2]) if loc.revision in source]
        self.assertEqual(len(vectors), 95)
        maximum = {}
        for loc, vector in vectors:
            key = loc.revision, loc.chunk
            score = float(vector[0])
            if key not in maximum or score > maximum[key][0]:
                maximum[key] = score, loc.representation
        expected = [(key, pair[1]) for key, pair in sorted(maximum.items(), key=lambda x: (-x[1][0], x[0]))[:50]]
        ranked = []
        best = similarity.best

        def collecting_best(*args):
            selected = best(*args)
            ranked.extend(((loc.revision, loc.chunk), loc.representation) for _, loc in selected)
            return selected

        cfg = replace(self.inst.cfg, retrieval_configuration=2)
        with patch.object(self.inst, "cfg", cfg), patch.object(similarity, "best", side_effect=collecting_best), \
                patch.object(search, "_query_vector", return_value=(query, None, 1)):
            env, result, _ = self.search(self.owner, query_text=word(), page_size=30)
        self.assertIsNone(env["error"])
        self.assertEqual(ranked, expected)
        returned = result["groups"]["similarity_only"]
        self.assertEqual(len(returned), 5)
        self.assertTrue(set(returned) <= {f"{rev}:{no}" for (rev, no), _ in expected})
        manifest, = self.sql("SELECT versions->>'model' FROM canonical.input_manifest WHERE tenant_id = %s"
                             " AND versions ? 'embedding' ORDER BY commit_position DESC LIMIT 1", (self.tenant,))
        self.assertEqual(manifest[0], embedding.MODEL_SHA256)


class AuditPages(test_increment11e_db.RetrievalFixture):
    def test_PG_1_thin_and_content_cut_pages_keep_places_and_exact_totals(self):
        import numpy as np

        query = np.zeros(embedding.DIMENSIONS, dtype="<f4")
        query[0] = 1
        exact, thin, proposed = word(), word(), word()
        self.put("Unrelated control content.")
        overlaps = [self.put(f"Checkpoint {exact} fixture {i}" + (f" {thin}" if i < 3 else "")) for i in range(6)]
        direct_proposals = {self.put(f"Original start for {proposed} candidate {i} "
                                     + "retrieval example " * 30) for i in range(14)}
        (first_time,), = self.sql("SELECT committed_at::text FROM canonical.record WHERE revision_id = %s",
                                  (overlaps[0],))
        model = self.model_binding.get()
        with patch.object(model, "passage", return_value=query):
            self.build(tier="A")
        more = [self.put(f"Checkpoint {exact} fixture completion {i}.") for i in range(34)]
        self.build()
        opts = {"page_size": 30, "filters": {"time": {"axis": "commit", "from": first_time}}}
        with patch.object(search, "_query_vector", return_value=(query, None, 1)):
            _, first, _ = self.search(self.owner, query_text=exact, **opts)
            self.assertEqual(len(first["groups"]["exact"]), 25)
            self.assertEqual(len(first["groups"]["similarity_only"]), 5)
            self.assertTrue({ref.split(":")[0] for ref in first["groups"]["similarity_only"]} <= direct_proposals)
            self.assertEqual(first["coverage"]["execution"]["total"]["value"], 40)
            for item in first["items"]:
                if "proposal_ref" in item:
                    self.assertTrue(item["excerpt"].startswith("Original start for "))
                    self.assertLessEqual(self.sizer.count(item["excerpt"]), 40)
                    self.assertTrue(item["excerpt"].rstrip().endswith(("retrieval", "example")))
            _, narrow, _ = self.search(self.owner, query_text=thin, **opts)
            self.assertEqual(len(narrow["groups"]["exact"]), 3)
            self.assertEqual(len(narrow["groups"]["similarity_only"]), 5)
            self.assertEqual(narrow["coverage"]["execution"]["returned"]["value"], 3)
            _, cut, _ = self.search(self.owner, query_text=exact, max_content=100, **opts)
            self.assertTrue(cut["groups"]["exact"])
            self.assertFalse(cut["groups"]["similarity_only"])
            self.assertIn("content_cut", cut["coverage"]["execution"]["events"])
            _, next_page, _ = self.search(self.owner, continuation_token=cut["continuation_token"])
            self.assertEqual(next_page["coverage"]["execution"]["total"], cut["coverage"]["execution"]["total"])
            self.assertTrue(set(cut["groups"]["exact"]).isdisjoint(next_page["groups"]["exact"]))

            with patch.object(self.inst.delivery, "initial_allowance", 100_000):
                task = "pg-fixture"
                page, _ = self.visible_search(exact, task_ref=task, **opts)
                self.assertIn("content_cut", page["coverage"]["execution"]["events"])
                seen_exact, seen_proposals = [], []
                for _ in range(24):
                    self.assertEqual(page["coverage"]["execution"]["total"]["value"], 40)
                    seen_exact.extend(page["groups"]["exact"])
                    seen_proposals.extend(ref.split(":")[0] for ref in page["groups"]["similarity_only"])
                    if page["continuation_token"] is None:
                        break
                    page, _ = self.visible_search(exact, task_ref=task, continuation_token=page["continuation_token"])
                self.assertEqual(sorted(seen_exact), sorted(overlaps + more))
                self.assertEqual(sorted(seen_proposals), sorted(direct_proposals))

    def test_T165_PG_1_direct_page_uses_exact_count_and_proposal_places(self):
        import numpy as np

        query = np.zeros(embedding.DIMENSIONS, dtype="<f4")
        query[0] = 1.0
        term = word()
        unique = word()
        for i in range(120):
            self.put(f"Fixture {term} deployment note {i}.")
        self.build()
        model = self.model_binding.get()
        with patch.object(model, "passage", side_effect=lambda text, *_: query * (0.8 if term in text else -1)):
            self.build(tier="A")
        with patch.object(search, "_query_vector", return_value=(query, None, 1)):
            env, first, _ = self.search(self.owner, query_text=term, page_size=30)
        self.assertIsNone(env["error"])
        execution = first["coverage"]["execution"]
        self.assertEqual(execution["total"], {"value": 120, "unit": "item", "status": "exact"})
        self.assertEqual(execution["returned"]["value"], 30)
        self.assertIn("page_limit", execution["events"])
        self.assertEqual(first["groups"]["similarity_only"], [])

        proposals = {self.put(f"A synthetic {unique} possibility {i}.") for i in range(8)}
        self.build()

        def passage(text, *_):
            return query if unique in text else query * (0.8 if term in text else -1)

        with patch.object(model, "passage", side_effect=passage):
            self.build(tier="A")
        with patch.object(search, "_query_vector", return_value=(query, None, 1)):
            env, second, _ = self.search(self.owner, query_text=term, page_size=30)
        self.assertIsNone(env["error"])
        execution = second["coverage"]["execution"]
        self.assertEqual(execution["total"], {"value": 120, "unit": "item", "status": "exact"})
        self.assertEqual(execution["returned"]["value"], 25)
        self.assertEqual(len(second["groups"]["similarity_only"]), 5)
        self.assertTrue({ref.split(":")[0] for ref in second["groups"]["similarity_only"]} <= proposals)


class AuditReadAccess(test_increment11e_db.RetrievalFixture):
    def test_X14_partial_tag_grant_never_reveals_a_record_in_any_read(self):
        term = word()
        self.put("Independent baseline fixture.")
        marker = word()
        hidden = self.put(f"Protected {term} {marker} content.")
        logical = self.logical(hidden)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['satisfied','withheld'] WHERE revision_id = %s",
                 (hidden,))
        self.build()
        with patch.dict(authz.TAG_SEMANTICS, {"satisfied": lambda _: True, "withheld": lambda _: False}), \
                patch.object(overview, "time", test_increment11e_db.SCAN_CLOCK):
            for conn in (self.owner, self.mcp):
                for op, field, ref in (("get_history", "logical_id", logical), ("expand", "revision", hidden),
                                       ("get_evidence", "item", hidden)):
                    for value in (ref, new_id()):
                        out = self.send(conn, op, **{field: value})
                        self.assertIsNone(out["result"])
                        self.assertEqual(self.envelope(out)["error"], {"error": "not_found_or_unauthorized"})
                for op, args in (("search", {"query_text": term}), ("discover", {}),
                                 ("get_context", {}), ("get_overview", {})):
                    out = self.send(conn, op, **args)
                    for part in ("result", "content", "envelope"):
                        self.assertNotIn(hidden, out[part] or "")
                        self.assertNotIn(marker, out[part] or "")
                    self.assertIsNotNone(out["result"], op)

    def test_V27_watermark_minimum_refuses_tamper_other_principal_and_age(self):
        answer, _ = self.visible_search(word())
        watermark = answer["index_watermarks"][self.scope]["E1"]
        self.assertIsNotNone(watermark)
        signed = tokens.verify(self.inst.server_key, watermark, kind="watermark", tenant=self.tenant,
                               principal=self.ids["owner"])
        now = tokens.time.time()
        peer = self.ids["services"]["cli"]
        foreign = tokens.issue(self.inst.server_key, kind="watermark", tenant=self.tenant, principal=peer,
                               scopes=signed.scopes, position=signed.position)
        tampered = watermark[:4] + ("A" if watermark[4] != "A" else "B") + watermark[5:]
        for token, clock in ((tampered, now), (foreign, now), (watermark, now + 86401)):
            with patch.object(tokens, "time", SimpleNamespace(time=lambda: clock)):
                env, result, text = self.search(query_text=word(), min_position=token)
            self.assertEqual(env["error"], {"error": "position_unsatisfied", "reason": "token"})
            self.assertIsNone(result)
            self.assertIsNone(text)

    def test_EXP_1_two_chunk_neighbors_and_fitting_sections_use_their_actual_bytes(self):
        from upms import chunks

        from .test_increment11b_db import document

        parts = document(word())
        raw = "".join(parts).encode()
        revision = self.put(raw.decode(), tuple((part, "en", "Latn") for part in parts))
        spans = self.sql("SELECT span_no, byte_start, byte_end FROM canonical.span WHERE revision_id = %s"
                         " ORDER BY span_no", (revision,))
        pieces = list(chunks.split(self.model_binding.get(), raw, spans, embedding.served(self.tenant)))
        for i in (1, 2):
            result = self.inspect("expand", revision=revision, chunk=6, neighbors=i)
            expansion = result["items"][0]["expansion"]
            self.assertEqual(expansion["rule"], "neighbors")
            expected = [pieces[6 - i].start, pieces[6 + i].end]
            self.assertEqual(expansion["byte_range"], expected)
            a = raw.index(b"## Risks")
            b = raw.index(b"## People")
            span = next(n for n, lo, hi in spans if a <= lo and hi <= b)
            result = self.inspect("expand", revision=revision, span=span, neighbors=i)
            expansion = result["items"][0]["expansion"]
            self.assertEqual((expansion["rule"], expansion["byte_range"]), ("section", [a, b]))

    def test_T14_malformed_and_repeated_searches_never_reuse_hidden_content(self):
        query = word()
        visible = self.put(f"{query} eligible candidate.")
        target = self.put(f"{query} unlisted candidate.")
        self.build()
        result, _ = self.visible_search(query, consequence_class="explanation")
        self.assertIn(target, result["groups"]["exact"])
        self.embargo(target)
        for _ in range(2):
            result, text = self.visible_search(query, consequence_class="explanation")
            self.assertEqual(result["groups"]["exact"], [visible])
            self.assertNotIn(target, text)
        self.assertEqual(self.refusal(query_text=query, routes={"lexical": '"unterminated'}),
                         {"error": "plan_invalid", "reason": "unbalanced_quote", "position": 0})

    def test_V42_low_confidence_canonical_tag_feeds_search_coverage(self):
        body = "Synthetic low confidence text."
        # In this process: the language process would not see the patch.
        with patch.object(lang, "tag", lambda text, **_: lang.identify(text)), \
                patch.object(lang, "_detect", lambda texts: [("en", 0.75) for _ in texts]):
            revision = self.capture_text(body)
        self.assertEqual(self.sql("SELECT language, language_confidence::float, byte_start, byte_end"
                                  " FROM canonical.span WHERE revision_id = %s", (revision,)),
                         [("und", 0.75, 0, len(body.encode()))])
        self.build()
        answer, _ = self.visible_search("confidence", consequence_class="explanation")
        self.assertIn(revision, answer["groups"]["exact"])
        processing = answer["coverage"]["processing"]
        self.assertGreater(processing["und_share"], 0)
        low, high = processing["confidence_range"]
        self.assertLessEqual(low, 0.75)
        self.assertGreaterEqual(high, 0.75)

    def test_P_RES_second_person_is_resolved_before_any_inference(self):
        query = word()
        revision = self.put(f"Fixture {query}.")
        self.build()
        self.build(tier="A")              # no query is embedded without a tier that can use it (F-CT3-02)
        with patch.object(search, "_query_vector", return_value=(None, "model_unbound", 0)) as inference:
            answer, _ = self.visible_search(f"you {query}")
        self.assertEqual(answer["groups"]["exact"], [revision])
        self.assertIn({"mention": "you", "resolved_to": "calling_session", "basis": "second person",
                       "member": "query_text"}, answer["plan"]["resolved"])
        # The model lane runs once, after the sealed plan commits.
        inference.assert_called_once()
        self.assertEqual(len(self.sql("SELECT 1 FROM canonical.plan WHERE plan_id = %s",
                                      (answer["plan_ref"],))), 1)

    def test_V5_retried_key_offer_revalidates_then_pages_the_exact_remaining_count(self):
        key = "fixture " + "id " * 52 + word()
        labels = [key + str(i) for i in range(6)]
        self.assertTrue(all(self.sizer.count(label) > 50 for label in labels))
        refs = [self.create(self.owner, key=label, value="Fixture key")["revision_id"] for label in labels]
        request = {"request_id": new_id(), "kind": "commitment", "key": key, "value": "Synthetic offer.",
                   "declarations": NONE}
        out = self.send(self.mcp, "record_coordination", **request)
        first = json.loads(out["result"])["key_offer"]
        self.assertEqual(first["total"], 6)
        # One cap for the walk: each row fits alone under it, in both forms, and the five together do not.
        alone = [self.sizer.count(json.dumps({"key_offer": {**first, "similar_open_records": [row]}}))
                 for row in first["similar_open_records"]]
        cap = 2 * max(alone) + 250          # room for a continuation in both forms
        self.assertLess(cap, 5 * (self.sizer.count(out["result"]) + self.sizer.count(out["content"])) // 6)
        self.embargo(refs[0])
        args = {**request, "max_content": cap}
        seen = []
        for _ in range(8):
            current = self.inspect("record_coordination", **args)["key_offer"]
            self.assertEqual(current["offer_id"], first["offer_id"])
            self.assertEqual(current["total"], 5)
            self.assertTrue(current["similar_open_records"])
            seen.extend(row["revision_id"] for row in current["similar_open_records"])
            self.assertEqual(current["remaining"], 5 - len(seen))
            if current["continuation_token"] is None:
                break
            args["continuation_token"] = current["continuation_token"]
        self.assertEqual(len(seen), 5)
        self.assertEqual(set(seen), set(refs[1:]))


class AuditEventClasses(test_increment11e_db.RetrievalFixture):
    def test_T64_V39_l0_quotes_authored_text_and_holds_relayed_text_to_locators(self):
        authored = self.put("Owner authored words.")
        note = self.own("Model authored words.")
        def turn(role, body):
            receipt = capture.capture_turn(
                self.inst.committer, self.inst.store, principal=self.ids["owner"], session_id=self.mcp.session_id,
                transmitter=self.ids["services"]["capture"], role=role, request_id=new_id(), scope=self.scope,
                text=body.encode(), marks=[], declarations=None, frame={})
            self.assertEqual(receipt.outcome, "committed")
            return receipt.result["revision_id"]

        relayed = turn("user", "Relayed input.")
        external = turn("tool", "External tool input.")
        lines = AuditProjection.pages(self, "get_overview", level="L0", detail="excerpt")
        for rev, cls, quoted in ((authored, "A", True), (note, "M", True), (relayed, "R", False),
                                 (external, "X", False)):
            event, = [line for line in lines if line["title"] == "Recent event"
                      and any(ref["revision_id"] == rev for ref in line["sources"])]
            self.assertEqual(event["source_classes"], [cls])
            self.assertEqual("excerpt" in event, quoted)
            self.assertTrue(event["author"])
            # 16c-8a: an event line carries its observed time with its precision; a turn whose adapter
            # gave no time (frame={}) has precision "unknown" and no time rather than an invented one.
            # The line states the canonical observation (F-S16CM-02): known for the direct entries,
            # unknown for the frame-less turns.
            observed, precision = self.sql("SELECT observed_at, observed_precision FROM canonical.event"
                                           " WHERE revision_id = %s", (rev,))[0]
            self.assertEqual((event["time"], event["time_precision"]), (overview._utc(observed), precision))
            self.assertEqual(event["time"] is None, event["time_precision"] == "unknown")
            if rev in (relayed, external):
                self.assertEqual(event["time_precision"], "unknown")
            else:
                self.assertIsNotNone(event["time"])
                self.assertNotEqual(event["time_precision"], "unknown")


class AuditBudget(test_increment11e_db.RetrievalFixture):
    def test_Q3_5_timeout_near_cap_and_model_failure_are_distinct(self):
        from .test_increment11a_db import REAL_CAPS

        term = word()
        for i in range(3):
            self.put(f"Fixture {term} {i}.")
        self.build()
        self.build(tier="A")
        for slack, cause in ((0.004, "work_budget"), (0.050, "embedding_timeout")):
            now = [0.0]
            fake = SimpleNamespace(monotonic=lambda: now[0])

            def fail_inference(binding, processing, text, version=None, remaining=None):
                now[0] += remaining - slack
                raise search.UpmsError("processing_deferred", reason="embedding_timeout")

            with self.subTest(cause=cause), patch.dict(search.CLASS_CAPS, REAL_CAPS), \
                    patch.object(search, "time", fake), patch.object(embedding, "request_vector",
                                                                     side_effect=fail_inference) as call:
                first, _ = self.visible_search(term, consequence_class="recall", page_size=1)
                self.assertEqual(first["coverage"]["execution"]["similarity"]["reason"], cause)
                self.assertIsNone(first["absence"])
                now[0] = 0.0
                second, _ = self.visible_search(term, continuation_token=first["continuation_token"])
                self.assertEqual(second["coverage"]["execution"]["similarity"]["reason"], cause)
                self.assertEqual(second["coverage"]["execution"]["total"],
                                 first["coverage"]["execution"]["total"])
                call.assert_called_once()

    def test_Q3_2_plan_reissues_stay_with_owning_session(self):
        query = word()
        self.put(f"Synthetic {query} case.")
        self.build()
        env, _, _ = self.search(query_text=query, max_content=0, task_ref="retained-task")
        next_call, = env["next_calls"]
        ref = next_call["args"]["plan_ref"]
        foreign, result, text = self.search(self.session(), plan_ref=ref, task_ref="retained-task")
        self.assertEqual(foreign["error"], {"error": "plan_invalid", "reason": "plan_ref"})
        self.assertIsNone(result)
        self.assertIsNone(text)
        original, result, _ = self.search(**next_call["args"])
        self.assertIsNone(original["error"])
        self.assertTrue(result["items"])
        self.assertEqual(self.sql("SELECT fields->>'reissue_of' FROM canonical.plan WHERE plan_id = %s",
                                  (result["plan_ref"],)), [(ref,)])
        returned = result["groups"]["exact"]
        rereleased, page, _ = self.search(plan_ref=result["plan_ref"], task_ref="retained-task")
        self.assertIsNone(rereleased["error"])
        self.assertEqual(page["groups"]["exact"], returned)
        charge = original["sizes"]["content_ref"] + original["sizes"]["structure_ref"]
        self.assertEqual(original["bounds"]["task_remaining"] - rereleased["bounds"]["task_remaining"], charge)

    def test_Q3_3_no_ordered_candidates_at_each_larger_consequence_class(self):
        from .test_increment11a_db import OwnerD187, RepairsFive

        self.frozen = lambda: RepairsFive.frozen(self)
        query = word()
        self.put(f"The {query} fixture.")
        for cls in ("recall", "explanation", "decision_basis"):
            with self.subTest(cls=cls):
                env, result, _ = OwnerD187.terminal(self, query, cls, task_ref="terminal-fixture")
                self.assertEqual(env["status"], "budget_limited")
                self.assertEqual(result["groups"], {"exact": [], "similarity_only": []})
                self.assertIn("work_budget", result["coverage"]["execution"]["events"])
                self.assertIsNone(result["continuation_token"])
                if cls == "recall":
                    call, = env["next_calls"]
                    self.assertEqual(call["args"], {"plan_ref": result["plan_ref"], "consequence_class": "explanation",
                                                    "task_ref": "terminal-fixture"})
                else:
                    self.assertEqual(env["next_calls"], [])

    def test_T148_T167_coverage_and_resource_boundary_across_hidden_worlds(self):
        query = word()
        self.create(key="fixture " + query, value="visible coordination fixture")
        none = (None, "embedding_model", 0)
        args = {"query_text": query, "consequence_class": "explanation"}
        # Both answers are read at one moment: a waiting span ages in whole seconds between them (D4 10.5).
        stats, moment = search._waiting_stats, datetime.now(timezone.utc)
        with patch.object(search, "_query_vector", return_value=none), \
                patch.object(search, "_waiting_stats", side_effect=lambda spans, at: stats(spans, moment)):
            clean, before, before_text = self.search(**args)
            private = self.create(key="private " + query, value="hidden coordination fixture")["revision_id"]
            self.embargo(private)
            clean_with_hidden, after, after_text = self.search(**args)
        self.assertEqual(clean["status"], "complete")
        self.assertEqual(clean_with_hidden["status"], "complete")
        self.assertEqual(before["coverage"], after["coverage"])
        self.assertEqual(before["groups"], after["groups"])
        self.assertEqual(before_text.replace(before["plan_ref"], ""), after_text.replace(after["plan_ref"], ""))
        self.assertEqual(clean["next_calls"], clean_with_hidden["next_calls"])
        self.assertEqual(before["plan"]["admission"], after["plan"]["admission"])

        now = [0.0]
        real = authz.readable_revisions

        def hidden_work(conn, caller, revisions, *args, **kwargs):
            allowed = real(conn, caller, revisions, *args, **kwargs)
            if private in revisions:
                self.assertNotIn(private, allowed)
                now[0] = search.WORK_BUDGET * 2
            return allowed

        with patch.object(search, "_query_vector", return_value=none), \
                patch.object(search, "time", SimpleNamespace(monotonic=lambda: now[0])), \
                patch.object(authz, "readable_revisions", side_effect=hidden_work):
            cut, result, text = self.search(**args)
        self.assertEqual(cut["status"], "budget_limited")
        self.assertIn("work_budget", result["coverage"]["execution"]["events"])
        self.assertIsNone(result["absence"])
        self.assertTrue(all(part.get("records") is None and part.get("scope") is None
                            for part in result["coverage"]["execution"]["skipped"] if part["route"] == "coordination"))
        self.assertNotIn(private, json.dumps(result))
        self.assertNotIn(private, text)

    @patch.object(search, "_query_vector", return_value=(None, "model_unbound", 0))
    def test_ORD_1_served_configuration_one_orders_real_hits_by_rrf_groups(self, _query):
        from dataclasses import replace

        term = word()
        both = self.put(f"Longer fixture {term} for a staging report #842")
        self.put(f"{term} filler")
        self.put("independent issue #842")
        self.build()
        self.build(tier="E2")
        args = {"alternatives": [term], "routes": {"structural": ["issue:#842"]},
                "consequence_class": "explanation"}
        baseline, _ = self.visible_search(term, **args)
        base_order = baseline["groups"]["exact"]
        self.assertNotEqual(base_order[0], both)
        scores = dict.fromkeys(base_order, 0.0)
        for group in ("lexical", "structural"):
            grouped = [item["revision_ref"] for item in baseline["items"]
                       if group in {route["route"] for route in item["exact_facts"]["route_matches"]}]
            for rank, rev in enumerate(grouped, 1):
                scores[rev] += 1 / (60 + rank)
        reference = sorted(base_order, key=lambda rev: -scores[rev])
        self.assertEqual(reference[0], both)
        with patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_ordering=2)):
            served, _ = self.visible_search(term, **args)
        self.assertEqual(served["groups"]["exact"], reference)
        (plan,), = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (served["plan_ref"],))
        self.assertEqual((plan["configuration"], plan["ordering_version"], plan["evaluation_ordering"]), (1, 2, True))
        self.assertNotIn("ordering_key", json.dumps(plan))
        self.assertNotIn("ordering_key", json.dumps(served))

    def test_Q3_2_short_allowance_takes_priority_over_a_tight_structure_limit(self):
        query = word()
        self.put(f"The fixture has {query} content.")
        self.build()
        observed, _, _ = self.search(query_text=query, task_ref="estimate")
        needed = observed["sizes"]["content_ref"] + observed["sizes"]["structure_ref"]
        with patch.dict(search.STRUCTURE_LIMITS, {"recall": 500}), \
                patch.object(self.inst.delivery, "initial_allowance", needed // 2):
            env, result, text = self.search(query_text=query, task_ref="short-budget")
        self.assertEqual(env["status"], "budget_limited")
        self.assertIsNone(result)
        self.assertIsNone(text)
        self.assertEqual(env["bounds"]["structure_limit"], 500)
        recovery, = env["next_calls"]
        self.assertEqual(recovery["call"], "escalate")
        self.assertEqual(recovery["task_ref"], "short-budget")
        self.assertTrue(recovery["approval_ref"])

    def test_V34_half_second_class_cap_overrides_plan_work(self):
        from .test_increment11a_db import REAL_CAPS

        query = word()
        self.put(f"The fixture has {query} content.")
        self.build()
        self.build(tier="A")
        now = [0.0]
        remaining_values = []

        def work(*args, remaining, **kwargs):
            remaining_values.append(remaining)
            if remaining < 1.0:
                now[0] += remaining
                raise search.UpmsError("processing_deferred", reason="embedding_timeout")
            raise AssertionError("admitted the full second of work")

        with patch.dict(search.CLASS_CAPS, {**REAL_CAPS, "recall": (0.5, 6000, 4000)}), \
                patch.object(search, "time", SimpleNamespace(monotonic=lambda: now[0])), \
                patch.object(embedding, "request_vector", side_effect=work):
            result, _ = self.visible_search(query, consequence_class="recall")
        remaining, = remaining_values
        self.assertGreater(remaining, 0)
        self.assertLessEqual(remaining, 0.5)
        (recorded,), = self.sql("SELECT fields->'caps'->'class'->>'engine_seconds' FROM canonical.plan"
                               " WHERE plan_id = %s", (result["plan_ref"],))
        self.assertEqual(float(recorded), 0.5)
        self.assertEqual(result["coverage"]["execution"]["similarity"]["reason"], "work_budget")
        self.assertIsNone(result["absence"])

    def test_Q3_5_slow_served_window_replays_then_refuses_when_the_vector_times_out(self):
        query = word()
        for number in range(3):
            self.put(f"Fixture {query} deployment {number}.")
        self.build()
        self.build(tier="A")
        first, _ = self.visible_search(query, page_size=1, consequence_class="explanation")
        self.assertEqual(first["coverage"]["execution"]["similarity"]["status"], "evaluated")
        self.assertTrue(first["continuation_token"])
        clock = [0.0]

        def slow(*args, **kwargs):
            clock[0] += 1.0
            raise search.UpmsError("processing_deferred", reason="embedding_timeout")

        with patch.object(embedding, "request_vector", side_effect=slow) as inference, \
                patch.object(search, "time", SimpleNamespace(monotonic=lambda: clock[0])):
            env, result, text = self.search(continuation_token=first["continuation_token"])
        inference.assert_called_once()
        self.assertEqual(env["error"], {"error": "position_unsatisfied", "reason": "search_projection_changed"})
        self.assertIsNone(result)
        self.assertIsNone(text)


class ResidualAudit(test_increment11e_db.RetrievalFixture):
    def test_X14_two_tag_deletion_and_key_offers_match_the_absent_world(self):
        label = word()
        allowed_tag, missing_tag = "x14-allowed", "x14-missing"
        selection = {"plan": {"tag": allowed_tag}}
        visible = self.own("Eligible deletion fixture.")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[%s] WHERE revision_id = %s",
                 (allowed_tag, visible))
        peer = self.create(key=label + " visible")["revision_id"]
        absent = new_id()

        def answers(ref):
            out = self.send(self.mcp, "delete_preview", targets=[ref], request_id=new_id())
            refusal = (self.envelope(out)["error"], out["result"], out["content"])
            _, items, pages = self.preview(selection, self.mcp)
            _, offer = self.offer(key=label)
            offer.pop("offer_id")
            return refusal, (items, pages), offer

        rules = {allowed_tag: lambda _: True, missing_tag: lambda _: False}
        with patch.dict(authz.TAG_SEMANTICS, rules), patch.object(self.inst.committer, "label_model", None):
            before = answers(absent)
            refusal, (items, pages), offer = before
            self.assertEqual(refusal, ({"error": "not_found_or_unauthorized"}, None, None))
            self.assertEqual([item["revision_id"] for item in items], [visible])
            self.assertEqual(pages, 1)
            self.assertEqual([item["revision_id"] for item in offer["similar_open_records"]], [peer])
            hidden = self.own("Restricted deletion fixture.")
            other = self.create(key=label + " restricted")["revision_id"]
            self.sql("UPDATE canonical.record SET restriction_tags = ARRAY[%s,%s] WHERE revision_id = ANY(%s)",
                     (allowed_tag, missing_tag, [hidden, other]))
            after = answers(hidden)
            for surface, control, protected in zip(("explicit deletion", "plan deletion", "key offer"), before, after,
                                                     strict=True):
                with self.subTest(surface=surface):
                    self.assertEqual(protected, control)
            with patch.dict(authz.TAG_SEMANTICS, {missing_tag: lambda _: True}):
                _, items, _ = self.preview(selection, self.mcp)
                self.assertEqual({item["revision_id"] for item in items if item["effect"] == "target"},
                                 {visible, hidden, other})
                _, offer = self.offer(key=label)
                self.assertEqual({item["revision_id"] for item in offer["similar_open_records"]}, {peer, other})

    @patch.object(search, "_query_vector", return_value=(None, "model_unbound", 0))
    def test_Q2_2_lexical_rank_uses_the_best_alternative_once(self, _query):
        query, alternative = word(), word()
        # Both terms have the same document frequency and every hit has one occurrence
        # in an equal-length span. Only the dual hit would benefit from adding scores.
        secondary = self.put(f"{alternative} " + "f" * len(query))
        dual = self.put(f"{query} {alternative}")
        primary = self.put(f"{query} " + "f" * len(alternative))
        self.build()
        for term, order in ((query, [primary, dual]), (alternative, [dual, secondary])):
            single, _ = self.visible_search(term)
            self.assertEqual(single["groups"]["exact"], order)
        both, _ = self.visible_search(query, alternatives=[alternative])
        self.assertEqual(both["groups"]["exact"], [primary, dual, secondary])
        item, = [item for item in both["items"] if item["revision_ref"] == dual]
        self.assertEqual({route["member"] for route in item["exact_facts"]["route_matches"]},
                         {"query_text", "alternative:1"})

    def test_Q3_3_mid_evaluation_terminal_group_pages_and_reissues_only_at_end(self):
        from .test_increment11a_db import REAL_CAPS

        term = word()
        body = f"The fixture contains {term}."
        source = self.put(body)
        for i in range(7):
            receipt = self.envelope(self.send(
                self.mcp, "add_rendering", request_id=new_id(), of_revision=source, of_span=0,
                declarations=NONE, edits=[{"insert_at": len(body), "text": f" note {i} {term}",
                                          "link_ref": source, "basis": "Authored clarification"}]))
            self.assertIsNone(receipt["error"])
        (cut,), = self.sql("SELECT committed_at::text FROM canonical.record WHERE revision_id = %s", (source,))
        native = self.jobs.evaluate
        now = [0.0]
        stopped = []

        def evaluate(snapshot, plan, *, stop):
            def budget(matches=()):
                if len(matches) == 5 and now[0] == 0.0:
                    # E1 has already finished the original route when the rendering route stops.
                    stopped.append({source, *(ref[0] for ref in matches)})
                    now[0] = 2.0
                return stop(matches)
            return native(snapshot, plan, stop=budget)

        task = "terminal-group"
        opts = {"query_text": term, "consequence_class": "recall", "page_size": 1, "task_ref": task,
                "filters": {"time": {"axis": "commit", "from": cut}}}
        released = []
        with patch.dict(search.CLASS_CAPS, REAL_CAPS), \
                patch.object(search, "time", SimpleNamespace(monotonic=lambda: now[0])), \
                patch.object(search, "FIRST_BLOCK_ITEMS", 3), patch.object(search, "CANDIDATE_CAP", 3), \
                patch.object(self.jobs, "evaluate", side_effect=evaluate):
            for page in range(3):
                now[0] = 0.0
                env, result, _ = self.search(**opts)
                self.assertIsNone(env["error"])
                self.assertEqual(env["status"], "budget_limited")
                execution = result["coverage"]["execution"]
                self.assertEqual(execution["total"], {"value": 3, "unit": "item", "status": "lower_bound"})
                self.assertIn("work_budget", execution["events"])
                self.assertIn("candidate_cap", execution["events"])
                trim, = [part for part in execution["skipped"]
                         if part["part"] == "checked candidates after the cap"]
                self.assertEqual(trim["candidates"], 3)
                ref, = result["groups"]["exact"]
                released.append(ref)
                token = result["continuation_token"]
                if page < 2:
                    self.assertIsNotNone(token)
                    self.assertFalse(any("plan_ref" in call["args"] for call in env["next_calls"]))
                    self.assertEqual(len(env["next_calls"]) + env.get("next_calls_omitted", 0), 1)
                    opts = {"continuation_token": token, "task_ref": task}
                else:
                    self.assertIsNone(token)
                    call, = env["next_calls"]
                    self.assertEqual(call["args"], {"plan_ref": result["plan_ref"],
                                                    "consequence_class": "explanation", "task_ref": task})
        self.assertEqual([len(match_set) for match_set in stopped], [6, 6, 6])
        self.assertEqual(len(set(released)), 3)
        self.assertTrue(set(released) <= set.intersection(*stopped))

    def test_Q3_4_shrunk_first_window_releases_each_owed_proposal_once(self):
        import numpy as np

        term = word()
        exact = [self.put(f"Exact {term} fixture {i}.") for i in range(5)]
        proposals = [self.put(f"Similarity-only fixture {i}.") for i in range(3)]
        (cut,), = self.sql("SELECT committed_at::text FROM canonical.record WHERE revision_id = %s", (exact[0],))
        self.build()
        vector = np.zeros(embedding.DIMENSIONS, dtype="<f4")
        vector[0] = 1.0
        with patch.object(self.model_binding.get(), "passage", return_value=vector):
            self.build(tier="A")

        native = self.jobs.evaluate
        clock = [0.0]

        def expire(snapshot, plan, *, stop):
            def budget(*args):
                clock[0] = 100.0
                return stop(*args)
            return native(snapshot, plan, stop=budget)

        task = "shrunk-proposals"
        with patch.object(search, "FIRST_BLOCK_ITEMS", 4), patch.object(search, "CANDIDATE_CAP", 2), \
                patch.object(search, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                patch.object(embedding, "request_vector", return_value=vector) as inference:
            with patch.object(self.jobs, "evaluate", side_effect=expire):
                first, _ = self.visible_search(term, page_size=2, task_ref=task,
                                               filters={"time": {"axis": "commit", "from": cut}})
            self.assertEqual(first["groups"], {"exact": [], "similarity_only": []})
            self.assertEqual(first["coverage"]["execution"]["similarity"]["reason"], "work_budget")
            inference.assert_not_called()
            seen_exact, seen_proposed, later = [], [], set()
            window = first
            while window["continuation_token"] and self.bounded():
                clock[0] = 0.0
                token = window["continuation_token"]
                decoded = tokens.verify(self.inst.server_key, token, kind="continuation", tenant=self.tenant,
                                        principal=self.ids["owner"], bind=self.mcp.session_id)
                window, _ = self.visible_search(term, continuation_token=token, task_ref=task)
                seen_exact.extend(window["groups"]["exact"])
                seen_proposed.extend(window["groups"]["similarity_only"])
                similarity = window["coverage"]["execution"]["similarity"]
                if decoded.extra["c"] is None:
                    self.assertEqual(similarity["status"], "evaluated")
                else:
                    later.add(tuple(decoded.extra["c"]))
                    self.assertEqual(similarity["status"], "first_window_only")
                    self.assertEqual(window["groups"]["similarity_only"], [])
        self.assertEqual(sorted(seen_exact), sorted(exact))
        self.assertEqual(sorted(seen_proposed), sorted(ref + ":0" for ref in proposals))
        self.assertGreaterEqual(len(later), 2)
