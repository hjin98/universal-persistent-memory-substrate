"""What is cut or left out says so (D4 0.86 §§5.2, 6.2, 10.8, 10.10, 11.1, 11.2, 12.1, 12.6, core 6.35 §§5.4, 12.3, 12.7)."""
from __future__ import annotations

import contextlib
import functools
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import psycopg

from upms import checkpoint, coordination, daemon, deletion, overview, physical_restore
from upms.errors import UpmsError
from upms.ids import new_id

from . import test_archive_ops, test_backup, test_coordination, test_deletion
from .test_daemon import make_config
from .test_increment16c6a_db import CrossScope
from .test_p87 import EMPTY
from .test_session_capture import NONE, fields


class Reads(test_deletion.DeletionFixture):
    def setUp(self):
        super().setUp()
        self.owner = self.connection("cli")
        self.direct("a record that stays")

    def page(self, conn, op, **args):
        out = self.send(conn, op, **args)
        self.assertIsNone(self.envelope(out)["error"])
        self.assertIsNotNone(out["result"], self.envelope(out))
        return json.loads(out["result"]), out["content"], self.envelope(out)

    def rows(self, conn, op, title, **args):
        """revision -> (the line in the data, the line in the text), over every page."""
        found, token = {}, None
        while True:
            body, text, _ = self.page(conn, op, **args, **({"continuation_token": token} if token else {}))
            for row in body["lines"]:
                if row["title"] == title:
                    shown, = [line for line in text.splitlines() if f"{title} [{row['handle']}]" in line]
                    found[row["sources"][0]["revision_id"]] = row, shown
            if (token := body["continuation_token"]) is None:
                return found

    def hide(self, ref):
        self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=ref, tag="embargo")

    def gone(self, *refs):
        self.finish_purge(self.drop(list(refs), self.owner)["deletion_id"])

    def logical(self, revision):
        return self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))[0][0]


class EventCut(Reads):
    def test_p91_a_cut_event_says_so(self):
        """The excerpt of an event ends after 240 bytes, at a whole character; a shorter text is shown whole."""
        cases = {"x" * 239: False, "x" * 240: False, "x" * 241: True, "漢" * 80: False, "漢" * 81: True,
                 "é" * 120: False, "a" + "漢" * 80: True}
        saved = {self.note(text=text)["result"]["revision_id"]: (text, cut) for text, cut in cases.items()}
        for stored in (False, True, None):          # read from the record, from the stored line, and from an emptied store
            if stored:
                self.inst.projection.drain_ready(1024)
                self.assertGreaterEqual(self.sql("SELECT count(*) FROM serving.hub_line")[0][0], len(saved))
            elif stored is None:
                self.sql("DELETE FROM serving.hub_line")
            with patch.object(overview.hub_storage, "read_event", wraps=overview.hub_storage.read_event) as cached:
                for conn in (self.mcp, self.owner):
                    for op, args in (("get_overview", {"level": "L1", "detail": "excerpt"}),
                                     ("get_context", {"detail": "excerpt"})):
                        rows = self.rows(conn, op, "Recent event", **args)
                        for ref, (text, cut) in saved.items():
                            with self.subTest(stored=stored, conn=conn.transmitter_name, op=op, size=len(text.encode())):
                                row, shown = rows[ref]
                                expected = text.encode()[:240].decode("utf-8", errors="ignore")
                                self.assertEqual(row["excerpt"], expected)
                                self.assertIn(coordination.render(expected), shown)
                                self.assertEqual(row.get("value_truncated"), True if cut else None)
                                self.assertEqual('"value_truncated":true' in shown, cut)
                self.assertEqual(set(saved) & {call.args[2] for call in cached.call_args_list},
                                 set(saved) if stored else set())
        for row, shown in self.rows(self.mcp, "get_overview", "Recent event", level="L1", detail="index").values():
            self.assertNotIn("value_truncated", row)            # no text, so none is cut
            self.assertNotIn("value_truncated", shown)

    def test_p91_an_event_whose_text_is_not_shown_has_no_mark(self):
        ref = self.direct("a retrieved text, " * 30)
        row, _ = self.rows(self.mcp, "get_overview", "Recent event", level="L1", detail="excerpt")[ref]
        self.assertNotIn("excerpt", row)
        self.assertNotIn("value_truncated", row)


class Basis(Reads):
    decision, record_decision = (test_coordination.DecisionIntegrity.__dict__[name]
                                 for name in ("decision", "record_decision"))

    def decided(self, basis):
        return self.record_decision(self.decision(basis))["result"]["revision_id"]

    def shown(self, conn, revision, detail="full"):
        """The decision's fields as ``expand`` and ``get_history`` give them, each with its text."""
        body, text, env = self.page(conn, "expand", revision=revision, detail=detail)
        yield body["lines"][0]["decision"], text, env
        if detail == "full":
            body, text, env = self.page(conn, "get_history", logical_id=self.logical(revision), detail="full")
            yield body["revisions"][0]["decision"], text, env

    def test_p91_a_whole_decision_names_its_basis_records(self):
        basis = [self.direct(f"measurement {n}") for n in range(3)]
        revision = self.decided(basis)
        for conn in (self.mcp, self.owner):
            for detail in ("full", "excerpt"):
                for fields_, text, env in self.shown(conn, revision, detail):
                    with self.subTest(conn=conn.transmitter_name, detail=detail):
                        self.assertEqual(fields_.get("basis_records"), basis)   # in the order of the decision
                        self.assertNotIn("basis_records_omitted", fields_)
                        for ref in basis:
                            self.assertIn(ref, text)
                        released, = self.sql("SELECT released_revisions FROM canonical.release WHERE release_id = %s",
                                             (env["release_record_ref"],))[0]
                        self.assertLessEqual(set(basis), set(released))         # their deletion stops an unsent page
        body, text, _ = self.page(self.mcp, "expand", revision=revision, detail="index")
        self.assertEqual(set(body["lines"][0]["decision"]), {"status", "labels", "authority_basis_ref"})

    def test_p91_a_basis_record_that_is_hidden_or_deleted(self):
        """§11.2: the answer equals the one of a decision that never cited the hidden record. §12.6: "input deleted"."""
        kept, hidden, deleted = (self.direct(text) for text in ("kept", "gets a tag", "gets deleted"))
        mixed, only = self.decided([hidden, kept, deleted]), self.decided([hidden])
        plain = self.decided([])
        self.hide(hidden)
        self.gone(deleted)
        for conn in (self.mcp, self.owner):
            with self.subTest(conn.transmitter_name):
                for fields_, text, _ in self.shown(conn, mixed):
                    self.assertEqual(fields_.get("basis_records"), [kept, "input deleted"])
                    self.assertNotIn("basis_records_omitted", fields_)
                    self.assertNotIn(hidden, json.dumps(fields_) + text)
                    self.assertNotIn(deleted, json.dumps(fields_) + text)
                for (one, *_), (none, *_) in zip(self.shown(conn, only), self.shown(conn, plain), strict=True):
                    varying = ("authority_basis_ref", "display")
                    self.assertEqual({k: v for k, v in one.items() if k not in varying},
                                     {k: v for k, v in none.items() if k not in varying})

    def test_p91_many_basis_records_are_bounded_for_an_agent_and_counted(self):
        basis = [self.direct(f"measurement {n}") for n in range(20)]
        revision = self.decided(basis)
        left = 20 - coordination.LINE_RELATION_LIMIT
        said = (f"; {left} more", f'"basis_records_omitted":{left}')            # history gives its data as its text
        for (fields_, text, env), words in zip(self.shown(self.mcp, revision), said, strict=True):
            self.assertEqual(fields_["basis_records"], basis[:coordination.LINE_RELATION_LIMIT])
            self.assertEqual(fields_.get("basis_records_omitted"), left)
            self.assertIn(words, text)
            self.assertLessEqual(env["sizes"]["content_ref"], 4000)
        for fields_, _, _ in self.shown(self.owner, revision):
            self.assertEqual(fields_["basis_records"], basis)                   # a person reads the whole record
            self.assertNotIn("basis_records_omitted", fields_)
        reached, args = set(), {"revision": revision, "detail": "full"}
        while args:                                                             # and an agent can walk to the rest
            body, _, env = self.page(self.mcp, "expand", **args)
            reached |= {source["revision_id"] for source in body.get("lines", [body])[0]["sources"]}
            args = env["next_calls"][0]["args"] if env["next_calls"] else None
        self.assertLessEqual(set(basis), reached)

    def test_p91_get_evidence_says_that_it_does_not_list_them(self):
        """The same words for every decision, so they tell nothing about its basis."""
        hidden, other = self.direct("gets a tag"), self.create(value="no decision")["revision_id"]
        said = []
        for revision in (self.decided([]), self.decided([hidden])):
            self.hide(hidden) if said else None
            body, text, env = self.page(self.mcp, "get_evidence", item=revision)
            self.assertIn("basis_records", body)
            self.assertIn("Basis records: " + body["basis_records"], text)
            self.assertIn("upms_expand", body["basis_records"])
            self.assertNotIn(hidden, json.dumps(body) + text + json.dumps(env))
            said.append(body["basis_records"])
        self.assertEqual(said[0], said[1])
        body, text, _ = self.page(self.mcp, "get_evidence", item=other)
        self.assertNotIn("basis_records", body)
        self.assertNotIn("Basis records", text)


class ExpandedCheckpoint(Reads):
    def test_p91_an_expanded_checkpoint_marks_a_deleted_record(self):
        """D4 12.6, core 12.3: the links of an authored descendant show "input deleted"."""
        kept, deleted = self.direct("stays"), self.direct("goes")
        values = {**fields(), **EMPTY, "decision_refs": [deleted], "obligation_refs": [kept],
                  "artifact_refs": ["src/pump.py", "input deleted", deleted],
                  "confirmed_work": [{"text": "checked", "evidence_refs": [deleted, kept]}]}
        revision = self.checkpoint(values, declarations=NONE)["result"]["revision_id"]

        def document(conn):
            _, text, _ = self.page(conn, "expand", revision=revision, detail="full")
            line, = [line for line in text.splitlines() if line.startswith('{"') and '"objective"' in line]
            return json.loads(line), text
        before, _ = document(self.mcp)
        self.assertEqual((before["decision_refs"], before["confirmed_work"][0]["evidence_refs"]),
                         ([deleted], [deleted, kept]))
        self.gone(deleted)
        for conn in (self.mcp, self.owner):
            with self.subTest(conn.transmitter_name):
                shown, text = document(conn)
                self.assertEqual(shown["decision_refs"], ["input deleted"])
                self.assertEqual(shown["obligation_refs"], [kept])
                self.assertEqual(shown["artifact_refs"], ["src/pump.py", '"input deleted"', "input deleted"])
                self.assertEqual(shown["confirmed_work"][0]["evidence_refs"], ["input deleted", kept])
                self.assertNotIn(deleted, text)
                self.assertEqual(shown["objective"], values["objective"])

    def cited(self, **more):
        """A checkpoint with a readable, a hidden and a deleted record in each list: (its revision, the three)."""
        kept, hidden, deleted = (self.direct(text) for text in ("stays", "gets a tag", "gets deleted"))
        refs = [kept, hidden, deleted]
        values = {**fields(), **EMPTY, **{field: refs for field in checkpoint.REF_LISTS},
                  "confirmed_work": [{"text": "checked", "evidence_refs": refs}, {"text": "measured", "evidence_refs": [kept]}],
                  **more}
        revision = self.checkpoint(values, conn=self.owner, declarations=NONE)["result"]["revision_id"]
        self.hide(hidden)
        self.gone(deleted)
        return revision, kept, hidden, deleted

    def released(self, env):
        (released,), = self.sql("SELECT released_revisions FROM canonical.release WHERE release_id = %s",
                                (env["release_record_ref"],))
        return set(released)

    def test_p91_an_expanded_checkpoint_shows_and_releases_what_the_reader_may_read(self):
        """D4 7.2, 11.2, 12.6 and 13.1 (F-CJ-01): no identity that the reader may not read, on no layer."""
        revision, kept, hidden, deleted = self.cited()
        for conn in (self.mcp, self.owner):
            for detail in ("index", "excerpt", "full"):
                with self.subTest(conn=conn.transmitter_name, detail=detail):
                    body, text, env = self.page(conn, "expand", revision=revision, detail=detail)
                    shown = body["items"][0]["checkpoint"]
                    for field in checkpoint.REF_LISTS:
                        self.assertEqual(shown[field], [kept, "input deleted"], field)
                    self.assertEqual([work["evidence_refs"] for work in shown["confirmed_work"]],
                                     [[kept, "input deleted"], [kept]])
                    self.assertEqual(["claimed_by" in work for work in shown["confirmed_work"]], [True, False])
                    for ref in (hidden, deleted):
                        self.assertNotIn(ref, json.dumps(body) + text + json.dumps(env))
                    self.assertEqual(self.released(env), {revision, kept})
                    self.assertIn(coordination.render(shown), text)             # the text says what the data say

    def test_p100_checkpoint_projection_without_hidden_or_absent_inputs(self):
        kept, hidden, absent = self.direct("evidence kept"), self.direct("evidence hidden"), new_id()
        template = {**fields(), **EMPTY, "objective": "Review the fixture checklist"}
        variants = []
        for extras in ([], [hidden], [absent]):
            values = {**template, "task_ref": new_id(), "decision_refs": [kept, *extras],
                      "confirmed_work": [{"text": "checked", "evidence_refs": [kept, *extras]}]}
            revision = self.checkpoint(values, conn=self.owner, declarations=NONE)["result"]["revision_id"]
            variants.append((values["task_ref"], revision))
        visible, _, _ = self.page(self.mcp, "expand", revision=variants[1][1], detail="full")
        self.assertEqual(visible["items"][0]["checkpoint"]["decision_refs"], [kept, hidden])
        self.hide(hidden)
        self.inst.projection.drain_ready(1024)
        for conn in (self.mcp, self.owner):
            prior = None
            for task, revision in variants:
                with self.subTest(conn=conn.transmitter_name, revision=revision):
                    body, text, _ = self.page(conn, "expand", revision=revision, detail="full")
                    item, = body["items"]
                    self.assertEqual(item["checkpoint"]["confirmed_work"],
                                     [{"text": "checked", "evidence_refs": [kept]}])
                    self.assertIn(coordination.render(item["checkpoint"]), text)
                    history, history_text, _ = self.page(conn, "get_history", logical_id=self.logical(revision), detail="full")
                    authored = json.loads(history["revisions"][0]["text"])
                    author = authored["author"]
                    self.assertEqual(authored["confirmed_work"], [
                        {"text": "checked", "claimed_by": author, "status": f"claimed by {author}"}])
                    self.assertIn(coordination.render(history["revisions"][0]), history_text)
                    evidence, evidence_text, _ = self.page(conn, "get_evidence", item=revision)
                    self.assertIn("This citation covers the whole checkpoint.", evidence["span_coverage"])
                    self.assertIn(evidence["span_coverage"], evidence_text)
                    self.assertIn({"kind": "checkpoint", "revision_ref": revision}, evidence["evidence"])
                    self.assertFalse([row for row in evidence["evidence"] if "bytes" in row or "span" in row])
                    evidence_rows = [{k: v for k, v in row.items() if k != "revision_ref"} for row in evidence["evidence"]]
                    if prior is not None:
                        self.assertEqual((item["checkpoint_page"], evidence_rows), prior)
                    prior = item["checkpoint_page"], evidence_rows
                    for operation, args in (("get_context", {"task_ref": task}), ("get_overview", {"level": "L0"}),
                                            ("get_overview", {"level": "L1"})):
                        projected, shown = self.rows(conn, operation, "Task checkpoint", **args)[revision]
                        self.assertEqual(projected["checkpoint"], {"author": item["attribution"]["author"],
                                                                   **item["checkpoint"]})
                        checkpoint_source = next(s for s in projected["sources"] if s["revision_id"] == revision)
                        self.assertFalse(checkpoint_source.get("spans"), checkpoint_source)
                        self.assertNotIn("claimed by", shown)
                        for ref in (hidden, absent):
                            self.assertNotIn(ref, json.dumps(projected) + shown)

    def test_p100_a_readable_deleted_input_keeps_its_mark_in_the_hub(self):
        revision, kept, hidden, deleted = self.cited()
        for caller in (self.mcp, self.owner):
            line, text = self.rows(caller, "get_overview", "Task checkpoint", level="L1")[revision]
            self.assertEqual(line["checkpoint"]["decision_refs"], [kept, "input deleted"])
            self.assertIn("input deleted", text)
            self.assertEqual({s["revision_id"] for s in line["sources"]}, {kept, revision})
            for ref in (hidden, deleted):
                self.assertNotIn(ref, json.dumps(line) + text)

    def test_p100_discover_counts_only_checkpoint_retrieval_spans(self):
        kept, hidden = self.direct("readable evidence"), self.direct("hidden evidence")
        revision = self.checkpoint({**fields(), **EMPTY, "decision_refs": [kept, hidden]},
                                   conn=self.owner, declarations=NONE)["result"]["revision_id"]
        self.hide(hidden)
        (at,), = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id = %s", (revision,))
        instant = {"axis": "commit", "from": at.isoformat(), "to": at.isoformat()}

        def discovery(conn, **extra):
            body, text, _ = self.page(conn, "discover", filters={"channels": ["task_checkpoint"], "time": instant, **extra})
            self.assertNotIn(hidden, json.dumps(body) + text)
            records, = [row["count"] for row in body["counts"] if row["kind"] == "event"]
            return records, body["unknown_structure"]

        self.build(tier="E1")
        self.sql("UPDATE canonical.span SET language='en', script='Latn' WHERE revision_id=%s AND checkpoint_part=%s",
                 (revision, checkpoint.RETAINED))
        for conn in (self.mcp, self.owner):
            for language in ("en", "und"):
                self.sql("UPDATE canonical.span SET language = %s WHERE revision_id = %s AND checkpoint_part = %s",
                         (language, revision, checkpoint.REFERENCE_LIST))
                count, structure = discovery(conn)
                self.assertEqual(count, {"unit": "record", "value": 1, "status": "exact"})
                self.assertEqual((structure["value"], structure["status"]), (0, "exact"))
                narrowed, same_structure = discovery(conn, languages=["en"])
                self.assertEqual(narrowed, count)
                self.assertEqual(same_structure, structure)

    def test_p91_the_pages_of_a_cut_checkpoint_do_too(self):
        revision, kept, hidden, deleted = self.cited(objective="word " * 1500)
        for detail in ("index", "excerpt", "full"):
            with self.subTest(detail):
                read, args = "", {"revision": revision, "detail": detail}
                while args:
                    body, text, env = self.page(self.mcp, "expand", **args, max_content=1900)
                    self.assertNotIn(hidden, json.dumps(body) + text + json.dumps(env))
                    self.assertEqual(self.released(env), {revision, kept})      # every page rests on the whole judgement
                    read += json.loads(text.split("\n", 2)[2].rsplit("\n", 1)[0])
                    token = body["continuation_token"]
                    args = {"continuation": token} if token else None
                try:
                    shown = json.loads(read)
                except ValueError:
                    self.fail("checkpoint pages do not reconstruct a JSON document")
                direct, _, _ = self.page(self.owner, "expand", revision=revision, detail=detail)
                self.assertEqual(shown, direct["items"][0]["checkpoint"])
                self.assertNotIn(deleted, read)

    def raw(self, reads_):
        """The reads that show a hidden or a deleted identity of the cited checkpoint."""
        word = "quagga" + new_id()
        revision, _, hidden, deleted = self.cited(objective=word)
        self.inst.projection.drain_ready(1024)
        found = set()
        for conn in (self.mcp, self.owner):
            for op, args in reads_(revision, word):
                out = self.send(conn, op, **args)
                self.assertIsNone(self.envelope(out)["error"], op)
                if hidden in (whole := (out["result"] or "") + (out["content"] or "")) or deleted in whole:
                    found.add((conn.transmitter_name, op))
        return found

    def test_p91_the_other_reads_show_no_such_identity(self):
        self.assertEqual(self.raw(lambda revision, word: [
            ("discover", {}), ("get_overview", {"level": "L0"}), ("get_overview", {"level": "L1", "detail": "excerpt"}),
            ("get_context", {"detail": "excerpt"}), ("get_evidence", {"item": revision}),
            ("get_history", {"logical_id": self.logical(revision), "detail": "full"})]), set())

    def test_p91_open_a_search_hit_shows_no_such_identity(self):
        """A search hit gives an orientation excerpt from the reader's checkpoint projection."""
        self.assertEqual(self.raw(lambda revision, word: [
            ("search", {"query_text": revision, "consequence_class": "recall"})]), set())


class OtherScope(Basis):
    """The release names every record that an answer shows (D4 §13.1), also one of another scope that the reader may
    read. A second scope stays for the whole class, so these tests stand alone."""
    released = ExpandedCheckpoint.released

    def test_p91_a_basis_record_of_another_scope(self):
        scope, _ = CrossScope.second_scope(self)
        there = self.direct("a record elsewhere")
        self.sql("UPDATE canonical.record SET home_scope = %s WHERE revision_id = %s", (scope, there))
        revision = self.decided([there])
        for conn in (self.mcp, self.owner):
            for fields_, *_ in self.shown(conn, revision):
                self.assertEqual(fields_["basis_records"], [there])

    def test_p91_a_cited_record_of_another_scope_is_released_too(self):
        scope, _ = CrossScope.second_scope(self)
        there = self.direct("a record elsewhere")
        self.sql("UPDATE canonical.record SET home_scope = %s WHERE revision_id = %s", (scope, there))
        values = {**fields(), **EMPTY, "decision_refs": [there]}
        revision = self.checkpoint(values, conn=self.owner, declarations=NONE)["result"]["revision_id"]
        body, _, env = self.page(self.owner, "expand", revision=revision, detail="full")
        self.assertEqual(body["items"][0]["checkpoint"]["decision_refs"], [there])
        self.assertEqual(self.released(env), {revision, there})
        view, text, env = self.page(self.owner, "get_overview", level="L1", detail="excerpt")
        line, = [row for row in view["lines"] if row.get("revision_id") == revision and row["title"] == "Task checkpoint"]
        self.assertEqual(line["checkpoint"]["decision_refs"], [there])
        self.assertIn(there, text)
        self.assertIn(there, self.released(env))


class KeyInContext(Reads):
    """Core §10.4.2 item 1: an item says why it matched. §12.1: the key is what a coordination record is about."""

    def context(self, word, *, objective=None, **args):
        values = {**fields(), **EMPTY, "objective": objective or word}
        saved = self.checkpoint(values, declarations=NONE)
        self.assertIsNone(saved["error"], saved)
        base = {"task_ref": values["task_ref"], **args}
        pages, call = [], base
        while call:
            body, text, env = self.page(self.mcp, "get_context", **call)
            pages.append((body, text, env))
            token = body["continuation_token"]
            call = {**base, "continuation_token": token} if token else None
        return pages

    def test_p91_a_context_hit_shows_its_key(self):
        word = "quagga" + new_id()
        record = self.create(key=f"{word} gate", value="closed until May")
        note = self.direct(f"the {word} was seen")
        public = {"key_id": record["key_id"], "labels": {"en": f"{word} gate"}}
        for detail in ("index", "excerpt"):
            with self.subTest(detail):
                pages = self.context(word, objective=f"{word} {note}", detail=detail)
                hits = {hit["revision_ref"]: (hit, text, env) for body, text, env in pages
                        for hit in body["retrieval"]["items"]}
                hit, text, env = hits[record["revision_id"]]
                self.assertEqual(hit.get("key"), public)
                self.assertIn("Key: " + coordination.render({"labels": public["labels"]}), text)
                self.assertNotIn("key", hits[note][0])
                released, = self.sql("SELECT released_revisions FROM canonical.release WHERE release_id = %s",
                                     (env["release_record_ref"],))[0]
                self.assertIn(record["key_id"], released)           # its revision: a barrier on the key stops the page

    def test_p91_long_keys_keep_the_page_limit_and_every_hit_comes(self):
        """§10.10: a page of get_context has 1,500 reference tokens. A hit that no page holds with its key names the
        key by its identity, as the compact form of a line does."""
        for whole in (True, False):             # a label alone, and a label with an equally long outside identifier
            with self.subTest(whole=whole):
                word = "quagga" + new_id()
                records = {}
                for n in range(3):
                    name = f"{word} {n} ".ljust(256, "漢")
                    made = self.create(key=name if whole else {"system": "tracker", "identifier": name}, value="closed")
                    records[made["revision_id"]] = made["key_id"]
                shown = {}
                for body, text, env in self.context(word):
                    self.assertLessEqual(env["sizes"]["content_ref"], 1500)
                    for hit in body["retrieval"]["items"]:
                        shown[hit["revision_ref"]] = hit
                        self.assertIn(hit["key"]["labels"]["en"] if whole else "Key id: " + hit["key_id"], text)
                        self.assertNotIn("key_id" if whole else "key", hit)
                self.assertEqual({ref: hit["key"]["key_id"] if whole else hit["key_id"] for ref, hit in shown.items()
                                  if ref in records}, records)

    def test_p91_a_hit_whose_key_the_reader_may_not_read_is_not_there(self):
        word = "quagga" + new_id()
        record = self.create(key=f"{word} gate", value=f"{word} closed")
        note = self.direct(f"The {word} reference is visible.")
        objective = f"{word} {note}"
        before = {hit["revision_ref"] for body, _, _ in self.context(word, objective=objective)
                  for hit in body["retrieval"]["items"]}
        self.assertTrue({record["revision_id"], note} <= before)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s",
                 (record["key_id"],))
        found = set()
        for body, text, _ in self.context(word, objective=objective):
            found.update(hit["revision_ref"] for hit in body["retrieval"]["items"])
            self.assertNotIn(f"{word} gate", json.dumps(body) + text)
        self.assertIn(note, found)
        self.assertNotIn(record["revision_id"], found)


class PresentStatement(test_archive_ops.ArchiveDeletion):
    """Core §12.7: the protection statement is shown before every restore, also before one from a base backup."""
    remote = test_archive_ops.ArchiveObservation.remote

    def present(self):
        """The statement that the restore reads from the stopped instance, and what it did with the database."""
        did = []
        opened = functools.partial(daemon.Instance, core_conninfo=self.core_dsn, kms=self.kms, sizer=self.sizer)
        with patch.object(daemon, "Instance", opened), \
                patch.object(daemon, "pg_start", lambda cfg, **options: did.append(("start", options))), \
                patch.object(daemon, "pg_stop", lambda cfg: did.append(("stop", {}))):
            try:
                return physical_restore._present_protection(self.cfg), did
            except Exception as error:
                return error, did

    def test_p91_the_statement_names_the_archive_that_the_instance_has(self):
        target, _ = self.remote()
        self.configure([target])
        direct = self.connection("cli")
        for reached in (False, True):
            with self.subTest(archive=reached):
                if reached:
                    with test_backup.off_machine_stand_in():
                        [published] = self.ok(direct, "backup_run")["outcomes"]
                    self.assertEqual(published["state"], "current")
                    for kind in ("list", "read"):
                        self.inst.archives._observe(target, kind)
                running = self.ok(direct, "backup_status")
                log, at = Path(self.cfg.local_log).read_bytes(), self.sql("SELECT last_position FROM upms_meta.tenant")
                statement, did = self.present()
                self.assertEqual(running["would_lose"]["row"] == "verified_off_machine", reached)
                for part in ("mode", "warnings", "would_lose", "targets"):
                    self.assertEqual(statement[part], json.loads(json.dumps(running[part])), part)
                # Nothing waiting is sent off or settled for the reading, and the database stops again.
                self.assertEqual(did, [("start", {"extra_options": "-c archive_command=''"}), ("stop", {})])
                self.assertEqual((Path(self.cfg.local_log).read_bytes(),
                                  self.sql("SELECT last_position FROM upms_meta.tenant")), (log, at))

    def test_p91_an_instance_that_cannot_be_read_only_costs_the_statement(self):
        for broken in (psycopg.OperationalError("no start"), subprocess.CalledProcessError(1, "pg_ctl"), KeyError("fixture")):
            with self.subTest(type(broken).__name__), \
                    patch.object(daemon.Instance, "hold_serving", side_effect=broken):
                answer, did = self.present()
                self.assertIsInstance(answer, UpmsError)
                self.assertEqual([name for name, _ in did], ["start", "stop"])
        with tempfile.TemporaryDirectory() as root:             # a missing log stays missing
            missing = os.path.join(root, "local.log")
            with patch.object(type(self.cfg), "local_log", missing):
                answer, _ = self.present()
            self.assertEqual(os.listdir(root), [])
            self.assertIsInstance(answer, UpmsError)


class PhysicalOrder(unittest.TestCase):
    def restored(self, root, answer, *, replaces=True, stops=True):
        """A restore from a base backup, up to its first own step: (steps, the refusal, output, errors)."""
        cfg, steps, out, err = make_config(root, "fixture"), [], io.StringIO(), io.StringIO()
        if replaces:
            Path(cfg.data_dir).mkdir()

        def read(_):
            steps.append("statement")
            if isinstance(answer, Exception):
                raise answer
            return answer

        def running(_):
            return not stops and "statement" in steps

        def cut(*_):
            steps.append("restore" if out.getvalue() or err.getvalue() else "restore without a word")
            raise UpmsError("archive_failed")
        args = SimpleNamespace(fault_class="corruption", physical_id=new_id(), source=root, kms="fixture", mirror=None,
                               replica_log=None)
        with patch.object(physical_restore, "_present_protection", read), patch.object(daemon, "pg_running", running), \
                patch.object(physical_restore, "_physical_cut", cut), patch.object(physical_restore.crypto, "LocalKeyStore"), \
                patch.object(physical_restore.command, "restore_lease", return_value=contextlib.nullcontext()), \
                patch.object(physical_restore.command, "configured_inputs", return_value=()), \
                patch.object(physical_restore.command, "_scratch"), \
                patch.object(physical_restore.gateb_entry, "temporary_parent", return_value=root), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                self.assertRaises(UpmsError) as refused:
            physical_restore.run(cfg, args, root, lambda _: None)
        return steps, refused.exception, out.getvalue(), err.getvalue()

    def test_p91_a_restore_from_a_base_backup_shows_the_statement_first(self):
        statement = {"mode": "fixture", "would_lose": "fixture"}
        with tempfile.TemporaryDirectory() as root:
            steps, _, out, err = self.restored(root, statement)
            self.assertEqual((steps, err), (["statement", "restore"], ""))
            self.assertEqual(json.loads(out), {"protection": statement})
        with tempfile.TemporaryDirectory() as root:         # what cannot be read is said, and the restore goes on
            steps, _, out, err = self.restored(root, UpmsError("payload_unavailable"))
            self.assertEqual((steps, out), (["statement", "restore"], ""))
            self.assertIn("could not be read", err)
        with tempfile.TemporaryDirectory() as root:         # there is no instance, so there is no statement
            steps, *_ = self.restored(root, statement, replaces=False)
            self.assertEqual(steps, ["restore without a word"])

    def test_p91_a_database_that_did_not_stop_again_is_not_replaced(self):
        with tempfile.TemporaryDirectory() as root:
            steps, refused, *_ = self.restored(root, {"mode": "fixture"}, stops=False)
            self.assertEqual((steps, refused.fields.get("reason")), (["statement"], "physical_destination"))


for case, base in ((EventCut, test_deletion.DeletionFixture), (Basis, test_deletion.DeletionFixture),
                   (ExpandedCheckpoint, test_deletion.DeletionFixture), (KeyInContext, test_deletion.DeletionFixture),
                   (OtherScope, Basis), (OtherScope, test_deletion.DeletionFixture),
                   (PresentStatement, test_archive_ops.ArchiveDeletion)):
    for name in dir(base):
        if name.startswith("test") and name not in vars(case):
            setattr(case, name, None)               # the fixture's own tests run where they stand
del case, base, name                                # a module's names are searched for tests


if __name__ == "__main__":
    unittest.main()
