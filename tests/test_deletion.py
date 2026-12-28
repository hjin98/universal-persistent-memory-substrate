"""Increment 14a cases through the committer, send owner, and real serving stores."""
from __future__ import annotations

import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace
import unittest
from unittest import mock

import psycopg

from psycopg.types.json import Jsonb
from psycopg.types.range import Range

from upms import archive, authz, backup, backup_work, capture, cli, crypto, daemon, deletion, delivery, e2, index, keys, mcp, purge
from upms import mirror, objectstore, overview, process, reads, refsize, release, replica, restore, restore_command, similarity
from upms.committer import Txn, request_ref
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import IndexJobs
from upms.logged import LoggedOperations
from upms.objectstore import ObjectStore

from .key_cache_build import snapshot
from .test_index import ServingCase
from .test_language_worker import soon
from .test_lifecycle import LifecycleCase
from .test_session_capture import fields
from . import test_restore


class OneText(archive.Validated):
    """A validated archive in which one file stands for every part."""

    def part(self, name):
        return self.root


class PureDeletion(unittest.TestCase):
    def test_p62_cli_prints_each_question_before_prompting(self):
        questions = [{"deletion_id": new_id(), "claim": deletion.OUTSIDE_CLAIM,
                      "coverage": {"known_work_folders": ["archive-staging"], "other_work_folders": deletion.UNKNOWN_WORK}}
                     for _ in range(2)]
        client, out = mock.Mock(), io.StringIO()
        client.call.side_effect = [{"questions": questions, "confirmation_token": "offer"}, {"items": []}]

        def confirm(_):
            self.assertEqual(out.getvalue(), "".join(json.dumps(q, indent=2) + "\n" for q in questions))
            self.assertEqual(client.call.call_count, 1)
            return "yes"

        with mock.patch("sys.stdin.isatty", return_value=True), mock.patch("sys.stdout", out), \
                mock.patch.object(out, "isatty", return_value=True), mock.patch("sys.stderr", io.StringIO()), \
                mock.patch("builtins.input", side_effect=confirm):
            self.assertEqual(cli._attest_outside(client, SimpleNamespace(waiting=True, retry=None)), 0)
        client.call.assert_called_with("deletion_outside_answer", answer="yes", confirmation_token="offer")

    def test_P22_purge_checks_after_fetch_and_between_declarations(self):
        from upms import lexical

        segment = index.Segment("segment", "scope", 1, 1, 1, "1", tier="E2")
        conn = mock.Mock()
        conn.execute.return_value = [("revision", 0, "a"), ("revision", 1, "b")]
        lease = lexical.Lease(b"K" * 32, 60)
        ticks = iter([0, 61]).__next__
        with mock.patch.object(e2, "term_hash", return_value="term") as hashed, self.assertRaises(lexical.LeaseEnded):
            purge._remove_deleted_referents(conn, "tenant", segment, lambda: lease.use(ticks), {})
        self.assertEqual(hashed.call_count, 1)

    def test_P22_each_rewrite_body_checks_the_lease(self):
        from contextlib import nullcontext
        from upms import lexical

        txn, jobs = mock.Mock(), mock.Mock()
        seg = index.Segment("segment", "scope", 1, 1, 1, "1")
        jobs.index_key.return_value = lexical.Lease(b"K" * 32, 60)
        for stop in range(3):
            with self.subTest(stop=stop), mock.patch.object(lexical, "statement_deadline", return_value=nullcontext()), \
                    mock.patch.object(lexical, "spans", return_value=[]), \
                    mock.patch.object(purge, "_read_postings", return_value={}), \
                    mock.patch.object(index, "_seal", return_value=b"sealed") as sealed:
                jobs.clock.side_effect = [0] * stop + [61]
                with self.assertRaises(lexical.LeaseEnded):
                    purge._rewrite_exact(txn, jobs, seg, (b"",))
                self.assertEqual(sealed.call_count, stop)

    def test_BULK1_classification_boundaries(self):
        refs = {new_id() for _ in range(102)}
        hundred = set(sorted(refs)[:100])
        hundred_one = set(sorted(refs)[:101])
        five = set(sorted(refs)[:5])
        self.assertFalse(deletion.is_bulk({"revisions": []}, hundred, refs))
        self.assertTrue(deletion.is_bulk({"revisions": []}, hundred_one, refs))
        self.assertFalse(deletion.is_bulk({"revisions": []}, five, refs))
        self.assertTrue(deletion.is_bulk({"revisions": []}, five, five))
        self.assertTrue(deletion.is_bulk({"scope": new_id()}, five, refs))

    def test_T155_V6_filter_preserves_locators_and_drops_empty_terms(self):
        b1, b2, dropped = [new_id() for _ in range(3)]
        postings = {
            "one": [[dropped, 0, ["x"]]],
            "two": [[b1, 17, ["a"]], [b2, 18, ["b"]], [dropped, 19, ["x"]]],
        }
        result = purge.rewrite_postings(postings, {(b1, 17), (b2, 18)})
        self.assertEqual(result, {"two": postings["two"][:2]})
        self.assertEqual(len(postings["two"]), 3)

    def test_X30_cli_sends_preview_before_prompt_and_declines(self):
        client = mock.Mock()
        preview = {"envelope": '{"error":null}', "content": "preview",
                   "result": '{"confirmation_token":"proof"}', "right_id": "preview-right"}
        acknowledgement = {"envelope": '{"error":null}', "right_id": None}
        client.call.side_effect = [preview, {}, {}, acknowledgement]
        with mock.patch("builtins.input", return_value="no"), \
                mock.patch("sys.stdin.isatty", return_value=True), mock.patch("sys.stdout", io.StringIO()) as out:
            out.isatty = lambda: True
            self.assertEqual(cli._delete(client, [new_id()]), 0)
        self.assertEqual([call.args[0] for call in client.call.call_args_list],
                         ["delete_preview", "begin_send", "end_send"])
        for name in ("delete_preview", "delete_confirm", "cancel_deletion", "deletion_status"):
            self.assertEqual(mcp.TOOL_OPERATIONS["upms_" + name], name)


class DeletionFixture(LifecycleCase, ServingCase):
    """Protocol helpers shared by lifecycle tests with independent populations."""
    def preview(self, targets, conn=None, **context):
        conn = conn or self.connection("cli")
        args = {"targets": targets, "request_id": new_id(), **context}
        items, pages = [], 0
        while pages < 50:
            out = self.send(conn, "delete_preview", **args)
            self.assertIsNone(self.envelope(out)["error"], out)
            body = json.loads(out["result"])
            self.assertEqual(body["notice"], deletion.NOTICE)
            items.extend(body["items"])
            pages += 1
            if "confirmation_token" in body:
                self.assertEqual(len(items), body["total"])
                return body["confirmation_token"], items, pages
            self.assertIn("continuation_token", body)
            args["continuation_token"] = body["continuation_token"]
        self.fail("preview did not finish paging")

    def confirm(self, token, conn=None, request=None, **context):
        conn = conn or self.connection("cli")
        return self.send(conn, "delete_confirm", confirmation_token=token, request_id=request or new_id(),
                         **context)

    def refreshed_preview(self, token, conn=None):
        request, items, args = new_id(), [], {}
        for _ in range(32):
            reply = self.confirm(token, conn, request, **args)
            self.assertEqual(self.envelope(reply)["error"], {"error": "preview_changed"})
            page = json.loads(reply["result"])
            items.extend(page["items"])
            if "confirmation_token" in page:
                self.assertEqual(len(items), page["total"])
                return page["confirmation_token"], items
            args["continuation_token"] = page["continuation_token"]
        self.fail("fresh preview did not finish paging")

    def drop(self, targets, conn=None):
        token, _, _ = self.preview(targets, conn)
        reply = self.confirm(token, conn)
        out = self.envelope(reply)
        self.assertIsNone(out["error"], out)
        # With a restricted record in the scope, the owner's receipt is a page of its own.
        return out["result"] or json.loads(reply["result"])

    def state_of(self, identity):
        return self.sql("SELECT state FROM canonical.deletion WHERE deletion_id = %s", (identity,))[0][0]

    def finish_purge(self, identity, states=("purged_live", "managed_complete", "complete")):
        ahead, = self.sql("SELECT count(*) FROM canonical.deletion WHERE state = ANY(%s)", (list(purge.LIVE_STATES),))[0]
        for _ in range(32 * max(1, ahead)):             # they are taken in turn
            if self.state_of(identity) in states:
                return
            self.inst.purge.tick()
        self.fail(f"deletion did not reach one of {states}; saw {self.state_of(identity)}")

    def outside_question(self, identity=None, conn=None):
        fields = {"waiting": True} if identity is None else {"deletion_id": identity}
        return self.call(conn or self.connection("cli"), "deletion_outside_question", **fields)

    def outside_answer(self, offered, conn=None, *, answer="yes"):
        return self.call(conn or self.connection("cli"), "deletion_outside_answer",
                         confirmation_token=offered["result"]["confirmation_token"], answer=answer)

    def attest_outside(self, identity, conn=None):
        item, = self.outside_answer(self.outside_question(identity, conn), conn)["result"]["items"]
        self.assertEqual(item["status"], "attested", item)

    def status(self, identity, conn=None, **args):
        combined = {}
        names = {"surfaces", "backups", "archive_staging", "unresolved_copies", "releases", "attestations"}
        for _ in range(32):
            out = self.send(conn or self.connection("cli"), "deletion_status", deletion_id=identity, **args)
            self.assertIsNone(self.envelope(out)["error"], out)
            page = json.loads(out["result"])
            combined.update({k: v for k, v in page.items() if k not in names})
            for name in names:
                combined.setdefault(name, []).extend(page[name])
            if page["continuation_token"] is None:
                return combined
            args["continuation_token"] = page["continuation_token"]
        self.fail("status did not finish paging")

    def evidence_pages(self, revision):
        args, pages = {"item": revision}, []
        for _ in range(32):
            reply = self.send(self.mcp, "get_evidence", **args)
            envelope = self.envelope(reply)
            self.assertIsNone(envelope["error"])
            pages.append(json.loads(reply["result"]))
            if envelope["counts"]["remaining"] == 0:
                return pages
            args = envelope["next_calls"][0]["args"]
        self.fail("evidence did not finish paging")

    def hide_earlier_records(self):
        """Lock every live record of the class behind an unbound tag until the test ends. Each gets another owner: an
        own tagged record is one that the owner may delete, and it counts (D4 §12.6, Own tagged records)."""
        prior = self.sql("SELECT revision_id, restriction_tags, owner FROM canonical.record WHERE tenant_id = %s"
                         " AND kind = ANY(%s)", (self.tenant, list(deletion.KINDS)))
        self.addCleanup(self.restore_tags, prior)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture'], owner = %s"
                 " WHERE revision_id = ANY(%s)", (self.ids["services"]["recovery"], [ref for ref, *_ in prior]))

    def restore_tags(self, rows):
        with psycopg.connect(self.super_dsn) as conn:
            with conn.cursor() as cur:
                cur.executemany("UPDATE canonical.record SET restriction_tags = %s, owner = %s WHERE revision_id = %s",
                                [(tags, owner, ref) for ref, tags, owner in rows])


class OutsideQuestion(DeletionFixture):
    def victim(self, *, ready=True):
        unit = self.direct("W-91 fixture " + new_id())
        self.direct("W-91 surviving record " + new_id())
        identity = self.drop([unit])["deletion_id"]
        if ready:
            self.finish_purge(identity, states=("managed_complete",))
        return identity, unit

    def outside_entries(self, identity):
        return [e.body for e in self.inst.logged.log.entries()
                if e.body["kind"] == "attestation" and e.body["replayable_state"].get("kind") == deletion.OUTSIDE_KIND
                and e.body["replayable_state"]["deletion_id"] == identity]

    def listed_copy(self, unit, *, held=True):
        identity = new_id()
        at, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id=%s", (unit,))[0]

        def record(txn):
            txn.insert("backup_inventory", {
                "backup_id": identity, "kind": "archive", "covered_positions": Range(at, at + 1, "[)"),
                "location": identity, "archive_id": identity, "target": new_id(), "name": identity,
                "state": "current" if held else "replaced", "exit_basis": None if held else "replaced",
                "closure": {"closure": "closed"}, "may_exist": held, "claimed_names": [identity],
                "state_at": txn.committed_at, "cut_at": txn.committed_at, "current_at": txn.committed_at,
                "off_machine": False,
            })

        self.inst.committer.internal(record)
        self.addCleanup(self.sql, "DELETE FROM canonical.backup_inventory WHERE backup_id=%s", (identity,))
        return identity

    def clear_hold(self, copy):
        self.sql("DELETE FROM canonical.backup_inventory WHERE backup_id=%s", (copy,))

    def one_answer(self, offered, *, answer="yes"):
        row, = self.outside_answer(offered, answer=answer)["result"]["items"]
        return row

    def test_p62_W91a_no_backup_requires_a_shown_answer(self):
        identity, _ = self.victim()
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory"), [(0,)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.restore_record"), [(0,)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_config WHERE replica_enabled"
                                  " OR jsonb_array_length(targets) <> 0"), [(0,)])
        self.inst.purge.tick()
        status = self.status(identity)
        self.assertEqual((status["state"], status["outside_notice"], status["copy_accounting"]),
                         ("managed_complete", deletion.OUTSIDE, "listed copies"))
        self.assertEqual(self.outside_entries(identity), [])
        entries = ("SELECT entry_kind, c_ref, released_revisions FROM canonical.release"
                   " WHERE operation = 'deletion_outside_question' ORDER BY commit_position")
        before = self.sql(entries)
        with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            withheld = self.outside_question(identity)
        self.assertEqual(withheld, {"id": 7, "error": "release_unavailable"})
        self.assertEqual(self.sql(entries), before)
        self.assertEqual(self.state_of(identity), "managed_complete")
        shown = self.outside_question(identity)
        question, = shown["result"]["questions"]
        self.assertEqual(self.sql(entries), [*before, ("size_only", 0, [])])
        self.assertEqual(self.one_answer(shown)["status"], "attested")
        entry, = self.outside_entries(identity)
        head = self.inst.logged.log.head
        self.assertEqual(self.one_answer(shown, answer="retry")["status"], "attested")
        self.assertEqual((self.outside_entries(identity), self.inst.logged.log.head), ([entry], head))
        proof = entry["replayable_state"]["confirmation"]
        self.assertEqual((proof["state"], proof["question_digest"], proof["answer"]),
                         ("managed_complete", deletion._digest(question), "yes"))
        self.assertEqual((self.state_of(identity), self.status(identity)["outside_notice"]), ("complete", None))

    def test_rp62_an_accepted_answer_is_never_called_refused(self):
        """F-RP62-01, §14.2: an answer in the log is pending or committed, whatever else fails."""
        cli = self.connection("cli")

        def ask(shown, answer="yes"):
            row, = self.outside_answer(shown, cli, answer=answer)["result"]["items"]
            return row

        with self.subTest("the key service is away after the append"):
            identity, _ = self.victim()
            shown = self.outside_question(identity)
            with mock.patch.object(self.kms, "available", False):
                row = ask(shown)
            self.assertEqual((row["status"], row["pending"]), ("pending", True))
            self.assertEqual(len(self.outside_entries(identity)), 1)
            self.assertEqual((ask(shown, "retry")["status"], self.state_of(identity)), ("attested", "complete"))
        with self.subTest("the stored result cannot be opened after the commit"):
            identity, _ = self.victim()
            shown = self.outside_question(identity)
            ask(shown)
            closed = UpmsError("payload_unavailable", reason="kms")
            with mock.patch.object(self.inst.committer, "open_outcome", side_effect=closed):
                row = ask(shown, "retry")
            self.assertEqual((row["status"], row["outcome"]), ("attested", "committed"))
            self.assertEqual(self.state_of(identity), "complete")

    def test_rp62_a_busy_producer_hides_no_key_fragment(self):
        """F-RP62-02: a known work folder is looked at also while a backup holds the work lock."""
        identity, _ = self.victim()
        shown = self.outside_question(identity)
        folder = Path(self.cfg.data_dir) / "archive-staging"
        folder.mkdir(exist_ok=True)
        fragment = folder / ("fragment-" + new_id())
        fragment.write_bytes(b"wrapped key part")
        self.addCleanup(fragment.unlink, missing_ok=True)
        with backup_work.producer(self.cfg.data_dir):
            row = self.one_answer(shown)
        self.assertEqual((row["status"], self.state_of(identity)), ("refused", "managed_complete"))
        self.assertEqual(self.outside_entries(identity), [])

    def test_rp62_a_restore_to_a_cut_before_the_purge_keeps_the_answer(self):
        """F-RP62-05: the log's recorded completion stands; the owner is not asked again."""
        identity, _ = self.victim()
        self.attest_outside(identity)
        self.sql("UPDATE canonical.deletion SET state='purging', purged_position=NULL, attestations='[]'"
                 " WHERE deletion_id=%s", (identity,))
        self.sql("UPDATE canonical.deletion_unit SET pending=true WHERE deletion_id=%s", (identity,))
        restore.replay(self.inst.logged, new_id(), self.inst.logged.log.head)
        for _ in range(6):
            self.inst.purge.tick()
        self.assertEqual(self.state_of(identity), "complete")
        self.assertNotIn(identity, [q["deletion_id"] for q in self.outside_question()["result"]["questions"]])

    def test_p62_W91b_early_direct_and_transient_held_yes(self):
        identity, unit = self.victim(ready=False)
        copy = self.listed_copy(unit)
        self.finish_purge(identity, states=("purged_live",))
        self.assertEqual(self.outside_question(identity).get("reason"), "deletion_not_ready")
        early = self.envelope(self.send(self.connection("cli"), "deletion_attest", deletion_id=identity,
                                        request_id=new_id(), kind=deletion.OUTSIDE_KIND))
        self.assertEqual(early["error"]["reason"], "question_confirmation_required")
        self.assertEqual(self.outside_entries(identity), [])
        self.clear_hold(copy)
        self.finish_purge(identity, states=("managed_complete",))
        direct = self.envelope(self.send(self.connection("cli"), "deletion_attest", deletion_id=identity,
                                         request_id=new_id(), kind=deletion.OUTSIDE_KIND))
        self.assertEqual(direct["error"]["reason"], "question_confirmation_required")
        shown = self.outside_question(identity)
        copy = self.listed_copy(unit)
        run = self.inst.logged.run

        def release_after_receipt(**fields):
            self.clear_hold(copy)
            return run(**fields)

        with mock.patch.object(self.inst.logged, "run", side_effect=release_after_receipt):
            refused = self.one_answer(shown)
        self.assertEqual((refused["status"], refused.get("phase"), refused.get("reason")),
                         ("refused", "confirmation", "deletion_not_ready"))        # not that a question is missing
        self.assertEqual(self.outside_entries(identity), [])
        self.assertEqual(self.one_answer(shown, answer="retry")["status"], "refused")
        self.attest_outside(identity)

    def test_p62_W91c_adoption_preserves_completion_and_visible_holds(self):
        old, _ = self.victim()
        held, unit = self.victim()
        self.sql("UPDATE canonical.deletion SET state='complete' WHERE deletion_id=ANY(%s)", ([old, held],))
        copy = self.listed_copy(unit)
        self.restart()
        log = self.inst.logged.log
        replayed = restore.replay(self.inst.logged, new_id(), log.head)
        self.assertEqual(replayed["unresolved_entries"], [])
        self.assertEqual(self.outside_question()["result"]["questions"], [])
        for identity in (old, held):
            status = self.status(identity)
            self.assertEqual((status["state"], status["recorded_state"], status["outside_notice"]),
                             ("complete", "complete", None))
            self.assertEqual(self.outside_entries(identity), [])
        self.assertIn(copy, {item["copy"] for item in self.status(held)["backups"] if item["may_exist"]})

    def test_p62_committed_answer_replays_after_local_purge(self):
        identity, _ = self.victim()
        self.attest_outside(identity)
        self.sql("UPDATE canonical.deletion SET state='purged_live', attestations='[]' WHERE deletion_id=%s",
                 (identity,))
        log = self.inst.logged.log
        self.assertEqual(restore.replay(self.inst.logged, new_id(), log.head)["unresolved_entries"], [])
        self.assertEqual((self.state_of(identity), len(self.status(identity)["attestations"])), ("complete", 1))

    def test_p62_W91d_yes_covers_only_the_shown_deletions(self):
        first, _ = self.victim()
        second, _ = self.victim()
        shown = self.outside_question()
        self.assertEqual({q["deletion_id"] for q in shown["result"]["questions"]}, {first, second})
        third, _ = self.victim()
        items = self.outside_answer(shown)["result"]["items"]
        self.assertEqual({(i["deletion_id"], i["status"]) for i in items}, {(first, "attested"), (second, "attested")})
        self.assertEqual(len({i["request_id"] for i in items}), 2)
        entries = [self.outside_entries(identity) for identity in (first, second)]
        self.assertEqual([len(rows) for rows in entries], [1, 1])
        log = self.inst.logged.log
        self.assertEqual([log.resolved()[rows[0]["position"]].body["kind"] for rows in entries], ["commit", "commit"])
        self.assertEqual((self.state_of(third), self.outside_entries(third)), ("managed_complete", []))
        self.attest_outside(third)

    def test_p55e_U8_each_receipt_of_a_list_ends_with_its_own_time(self):
        """D4 §14.2, §15: the first receipt's time ends while the second is made. It then says what is proved of its own
        request, and the second is whole. The same confirmation gives both again."""
        first, second = sorted(self.victim()[0] for _ in range(2))
        shown, cache, run, shift = self.outside_question(), self.inst.committer.key_cache, self.inst.logged.run, [0.0]
        clock = cache.clock

        def slow(**request):
            shift[0] += 61 if request["args"]["deletion_id"] == second else 0
            return run(**request)

        with mock.patch.object(cache, "clock", lambda: clock() + shift[0]), \
                mock.patch.object(self.inst.logged, "run", slow):
            answer = self.outside_answer(shown)
        self.assertIn("result", answer, answer)
        late, whole = answer["result"]["items"]
        self.assertEqual(late, {"deletion_id": first, "request_id": late["request_id"], "status": "attested",
                                "error": "payload_unavailable", "reason": "key_deadline", "result_available": False,
                                "outcome": "committed"})
        self.assertNotIn("error", whole)
        shift[0] = 0.0
        ends, slow = self.late(self.inst.delivery, "acknowledge")
        with ends, slow:                        # and what it says of all of them ends with the earliest that it holds
            self.assertEqual(self.outside_answer(shown, answer="retry"),
                             {"id": 7, "error": "payload_unavailable", "reason": "key_deadline"})
        again = self.outside_answer(shown, answer="retry")["result"]["items"]
        self.assertEqual([(i["request_id"], i["status"], i.get("error")) for i in again],
                         [(i["request_id"], "attested", None) for i in (late, whole)])

    def test_p62_W91e_changed_item_is_skipped_and_other_item_commits(self):
        candidates = sorted(self.victim() for _ in range(2))
        (first, unit), (second, _) = candidates
        shown = self.outside_question()
        ops = self.inst.logged
        copies = []

        def add_hold(event):
            if event == "log.before_local_append" and not copies:
                copies.append(self.listed_copy(unit))

        with mock.patch.object(ops.log, "hook", side_effect=add_hold):
            items = self.outside_answer(shown)["result"]["items"]
        self.assertEqual([(i["deletion_id"], i["status"]) for i in items], [(first, "skipped"), (second, "attested")])
        self.assertEqual(self.outside_entries(first), [])
        self.clear_hold(copies[0])
        self.attest_outside(first)

    def test_p62_W91e_retry_after_both_restart_cuts(self):
        for cut, expected in (("log.after_local_append", "void"), ("commit.before_decision", "commit")):
            with self.subTest(cut=cut):
                (identity, unit), (other, _) = sorted(self.victim() for _ in range(2))
                shown = self.outside_question()
                ops = self.inst.logged
                token = deletion.tokens.verify(self.inst.server_key, shown["result"]["confirmation_token"],
                                               kind="outside_confirmation", tenant=self.tenant,
                                               principal=self.ids["owner"])
                request = token.extra["items"][0]["request_id"]

                def stop(event):
                    if event == cut:
                        raise RuntimeError("W-91 fixture interruption")

                with mock.patch.object(ops.log if cut.startswith("log.") else ops, "hook", side_effect=stop):
                    with self.assertRaisesRegex(RuntimeError, "W-91 fixture interruption"):
                        self.outside_answer(shown)
                entry, = self.outside_entries(identity)
                self.assertNotIn(entry["position"], ops.log.resolved())
                if expected == "void":
                    copy = self.listed_copy(unit)
                    self.assertIn(copy, {item["copy"] for item in self.status(identity)["backups"] if item["may_exist"]})
                self.restart()
                item, later = self.outside_answer(shown, answer="retry")["result"]["items"]
                self.assertEqual((later["deletion_id"], later["reason"]), (other, "no_admitted_answer"))
                self.assertEqual(self.outside_entries(identity), [entry])
                decision, = [e.body for e in self.inst.logged.log.entries() if e.body.get("decides") == entry["position"]]
                self.assertEqual(decision["kind"], expected)
                self.assertEqual(len(self.status(identity)["attestations"]), int(expected == "commit"))
                if expected == "void":
                    self.clear_hold(copy)
                    self.attest_outside(identity)
                self.attest_outside(other)
                self.assertEqual(item["request_id"], request)
                self.assertEqual(item["status"], "refused" if expected == "void" else "attested")

    def test_p62_W91e_new_coverage_after_append_voids(self):
        identity, unit = self.victim()
        shown = self.outside_question(identity)
        ops = self.inst.logged
        copies = []

        def new_coverage(event):
            if event == "log.after_local_append" and not copies:
                copies.append(self.listed_copy(unit, held=False))

        with mock.patch.object(ops.log, "hook", side_effect=new_coverage):
            refused = self.one_answer(shown)
        self.assertEqual((refused.get("phase"), refused.get("reason")), ("canonical_commit", "outside_coverage_changed"))
        entry, = self.outside_entries(identity)
        self.assertEqual(ops.log.resolved()[entry["position"]].body["kind"], "void")
        self.assertEqual(self.state_of(identity), "managed_complete")
        self.assertEqual(self.status(identity)["attestations"], [])
        self.attest_outside(identity)

    def test_p70_a_retry_beside_its_own_answer_is_pending_and_never_refused(self):
        """F-B62-06, D4 §14.2: an accepted entry that awaits its decision returns `pending` with its request ID."""
        identity, _ = self.victim()
        shown = self.outside_question(identity)
        beside = []

        def retry(event):
            if event == "log.after_local_append" and not beside:
                beside.append(None)
                beside[0], = self.outside_answer(shown, answer="retry")["result"]["items"]

        with mock.patch.object(self.inst.logged.log, "hook", side_effect=retry):
            done = self.one_answer(shown)
        self.assertEqual((beside[0]["status"], beside[0]["error"], beside[0]["request_id"]),
                         ("pending", "pending", done["request_id"]))
        self.assertEqual((done["status"], self.state_of(identity)), ("attested", "complete"))

    def test_p62_W91e_uncertain_append_has_no_pending_or_outcome(self):
        from upms.recovery_log import CopyUnavailable

        identity, _ = self.victim()
        shown = self.outside_question(identity)
        ops = self.inst.logged
        with (mock.patch.object(ops.log.local, "append", side_effect=CopyUnavailable(copy="local")),
              mock.patch.object(ops.log.local, "raw", side_effect=CopyUnavailable(copy="local"))):
            refused = self.one_answer(shown)
            self.assertIsNotNone(ops.log._uncertain)
        self.assertEqual(refused["error"], "recovery_log_unavailable")
        self.assertNotIn("pending", refused)
        self.assertNotIn("outcome", refused)
        self.assertEqual(self.outside_entries(identity), [])
        self.attest_outside(identity)

    def test_p62_W91f_wrapped_key_fragment_refused_at_each_boundary(self):
        for point, phase in (("log.before_local_append", "before_append"), ("log.after_local_append", "canonical_commit")):
            with self.subTest(phase=phase):
                identity, unit = self.victim(ready=False)
                wrapped, = self.sql("SELECT wrapped_key FROM canonical.key_inventory WHERE subject_ref=%s"
                                    " AND key_kind='unit_data'", (unit,))[0]
                self.finish_purge(identity, states=("managed_complete",))
                folder = Path(self.cfg.data_dir) / "archive-staging"
                folder.mkdir(exist_ok=True)
                fragment = folder / ("fragment-" + new_id())
                unobserved = folder.parent / fragment.name
                unobserved.write_bytes(bytes(wrapped)[:24])
                self.addCleanup(unobserved.unlink, missing_ok=True)
                self.addCleanup(fragment.unlink, missing_ok=True)
                shown = self.outside_question(identity)
                question, = shown["result"]["questions"]
                self.assertIn(str(folder), question["coverage"]["known_work_folders"])
                self.assertIn("unknown", question["coverage"]["other_work_folders"])
                self.assertIn("fragment that cannot unlock", question["claim"])
                ops = self.inst.logged

                def make_fragment(event):
                    if event == point and unobserved.exists():
                        unobserved.rename(fragment)

                try:
                    with mock.patch.object(ops.log, "hook", side_effect=make_fragment):
                        refused = self.one_answer(shown)
                finally:
                    fragment.unlink(missing_ok=True)
                self.assertEqual((refused.get("phase"), refused.get("reason")), (phase, "outside_copy_evidence"))
                self.assertEqual(self.state_of(identity), "managed_complete")
                self.assertEqual(self.status(identity)["attestations"], [])
                entries = self.outside_entries(identity)
                if phase == "before_append":
                    self.assertEqual(entries, [])
                else:
                    entry, = entries
                    self.assertEqual(ops.log.resolved()[entry["position"]].body["kind"], "void")
                fresh = self.outside_question(identity)
                self.assertEqual(fresh["result"]["questions"], [question])
                self.assertEqual(self.one_answer(fresh)["status"], "attested")

    def test_p62_W91f_earlier_answers_need_timeliness_coverage_and_commit(self):
        from contextlib import nullcontext

        for prior in ("legacy", "early", "claim", "coverage", "void"):
            with self.subTest(prior=prior):
                identity, unit = self.victim()
                shown = self.outside_question(identity)
                question, = shown["result"]["questions"]
                ops = self.inst.logged
                handler = ops.handlers["attestation"]
                if prior == "void":
                    check = handler.check_outside

                    def decide_void(conn, state, phase):
                        if phase == "canonical_commit":
                            raise UpmsError("revision_conflict", reason="fixture")
                        return check(conn, state, phase)

                    with mock.patch.object(handler, "check_outside", side_effect=decide_void):
                        self.assertEqual(self.one_answer(shown)["status"], "refused")
                else:
                    claim, coverage = question["claim"], question["coverage"]
                    if prior == "claim":
                        claim = "No copy outside the configured targets remains."
                    if prior == "coverage":
                        coverage = {**coverage, "known_work_folders": []}
                    prepare = handler.prepare

                    def old_prepare(conn, principal, state):
                        prepared = prepare(conn, principal, state)
                        prepared.replayable_state.pop("records_completion", None)
                        return prepared

                    early = prior in ("legacy", "early")
                    copy = self.listed_copy(unit) if early else None
                    if early:
                        self.sql("UPDATE canonical.deletion SET state='purged_live' WHERE deletion_id=%s", (identity,))
                    args = {"kind": deletion.OUTSIDE_KIND, "deletion_id": identity}
                    if prior != "legacy":
                        purged, = self.sql("SELECT purged_position FROM canonical.deletion WHERE deletion_id=%s",
                                           (identity,))[0]
                        args["confirmation"] = {
                            "answer": "yes", "state": "purged_live" if early else "managed_complete",
                            "purged_position": purged,
                            "question_digest": deletion._digest({**question, "claim": claim, "coverage": coverage}),
                        }
                    with mock.patch.object(handler, "prepare", side_effect=old_prepare), \
                            mock.patch.object(handler, "check_outside", return_value=nullcontext()):
                        result = ops.run(principal=self.ids["owner"], request_id=new_id(),
                                         operation="attestation", args=args)
                    self.assertEqual(result.outcome, "committed")
                    if copy is not None:
                        self.clear_hold(copy)
                entry, = self.outside_entries(identity)
                self.assertEqual(ops.log.resolved()[entry["position"]].body["kind"],
                                 "void" if prior == "void" else "commit")
                self.restart()
                self.finish_purge(identity, states=("managed_complete",))
                self.inst.purge.tick()
                self.assertEqual(self.state_of(identity), "managed_complete")
                self.assertEqual(self.outside_question(identity)["result"]["questions"], [question])
                self.attest_outside(identity)



class DeletionCase(DeletionFixture):
    def test_T153_changed_target_set_paginates_fresh_preview(self):
        previous = self.sql("SELECT count(*) FROM canonical.deletion WHERE tenant_id = %s", (self.tenant,))
        task = new_id()                             # a reading allowance of its own for the many pages
        tag = "fixture_deletion_tag"
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            refs = [self.own("previewed record") for _ in range(12)]
            for ref in refs:
                self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], ref))
            bound = 600                            # allow the D-245 citations and D-247 fixed warning
            token, items, pages = self.preview({"plan": {"tag": tag}}, self.mcp, max_content=bound, task_ref=task)
            self.assertGreater(pages, 1)
            self.assertEqual({i["revision_id"] for i in items}, set(refs))
            added = self.own("changed selection")
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], added))
            request, args, all_items = new_id(), {"max_content": bound, "task_ref": task}, []
            while True:
                out = self.confirm(token, self.mcp, request, **args)
                self.assertEqual(self.envelope(out)["error"], {"error": "preview_changed"})
                body = json.loads(out["result"])
                all_items.extend(body["items"])
                if "confirmation_token" in body:
                    break
                self.assertNotIn("confirmation_token", body)
                args["continuation_token"] = body["continuation_token"]
            self.assertEqual({i["revision_id"] for i in all_items}, {*refs, added})
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion WHERE tenant_id = %s",
                                      (self.tenant,)), previous)

    def test_p39_a_confirmed_deletion_whose_end_cannot_be_recorded_says_what_stands(self):
        """D4 §§13.2, 15 (F-P37R2-04): the deletion is requested; its repeat ends it."""
        removed, *_ = [self.direct(f"Synthetic note {n}.") for n in range(4)]     # one of a few: not a bulk deletion
        token, _, _ = self.preview([removed])
        request, conn = new_id(), self.connection("cli")
        with mock.patch.object(deletion.release, "wait_for_senders", side_effect=UpmsError("replica_unavailable")):
            stopped = self.envelope(self.confirm(token, conn, request))["error"]
        self.assertEqual(stopped, {"error": "replica_unavailable", "request_id": request,
                                   "outcome": "committed", "result_available": False})
        [(identity, state)] = self.sql("SELECT deletion_id, state FROM canonical.deletion"
                                         " WHERE tenant_id = %s AND target_revisions ? %s",
                                         (self.tenant, removed))
        self.assertEqual(state, "requested")
        done = self.envelope(self.confirm(token, conn, request))
        self.assertIsNone(done["error"])
        self.assertEqual((done["result"]["deletion_id"], done["result"]["status"]),
                         (identity, "serving_blocked"))

    def test_p39r2_a_deletion_that_missed_its_time_says_so_when_its_barrier_is_acknowledged(self):
        """D4 §§12.7, 15 (F-GP39R-02): the reply names the state that is stored."""
        removed, *_ = [self.direct(f"Synthetic note {n}.") for n in range(4)]
        token, _, _ = self.preview([removed])
        request, conn = new_id(), self.connection("cli")
        with mock.patch.object(deletion.release, "wait_for_senders", side_effect=UpmsError("replica_unavailable")):
            refused = self.envelope(self.confirm(token, conn, request))["error"]
        self.assertEqual(refused["result_available"], False)
        [(identity,)] = self.sql("SELECT deletion_id FROM canonical.deletion"
                                 " WHERE tenant_id = %s AND target_revisions ? %s", (self.tenant, removed))
        self.sql("UPDATE canonical.deletion SET missed_target = true WHERE deletion_id = %s", (identity,))
        done = self.envelope(self.confirm(token, conn, request))["result"]
        stored, = self.sql("SELECT state, barrier_ack_at IS NOT NULL FROM canonical.deletion WHERE deletion_id = %s",
                           (identity,))
        self.assertEqual((done["status"], *stored), ("purge_failed", "purge_failed", True))

    def test_T153_confirmation_requires_the_completed_send(self):
        target = self.own("candidate")
        self.own("remaining")
        staged = self.ok(self.mcp, "delete_preview", targets=[target], request_id=new_id())
        token = json.loads(staged["result"])["confirmation_token"]
        prior = self.envelope(self.confirm(token, self.mcp))
        self.assertEqual(prior["error"], {"error": "not_found_or_unauthorized"})
        self.ok(self.mcp, "begin_send", right_id=staged["right_id"])
        self.ok(self.mcp, "end_send", right_id=staged["right_id"])
        confirmed = self.envelope(self.confirm(token, self.mcp))["result"]
        self.assertEqual(confirmed["status"], "serving_blocked")
        self.finish_purge(confirmed["deletion_id"])

    def test_X11_narrowed_grant_refuses_confirmation(self):
        target = self.own("grant narrowing subject")
        self.direct("retained readable record")
        self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")
        token, visible, _ = self.preview([target], self.mcp)
        self.assertEqual(self.revise(current=1, write_others=False)["result"]["outcome"], "committed")
        _, items = self.refreshed_preview(token, self.mcp)
        self.assertEqual(items, visible)

    def test_X11_visible_authored_dependent_refuses_confirmation(self):
        target = self.direct("visible dependency subject")
        self.direct("retained readable record")
        token, _, _ = self.preview([target])
        dependent = self.own("visible dependent", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": target}])
        _, items = self.refreshed_preview(token)
        self.assertIn(dependent, {row["revision_id"] for row in items})

    def test_X11_hidden_authored_dependent_does_not_change_confirmation(self):
        target = self.own("hidden dependency subject")
        self.direct("retained readable record")
        token, visible, _ = self.preview([target], self.mcp)
        dependent = self.own("hidden dependent", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": target}])
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture'] WHERE revision_id = %s",
                 (dependent,))
        _, fresh_rows, _ = self.preview([target], self.mcp)
        self.assertEqual(fresh_rows, visible)
        reply = self.envelope(self.confirm(token, self.mcp))
        self.assertIsNone(reply["error"], reply)
        self.assertEqual(reply["result"]["status"], "serving_blocked")
        self.finish_purge(reply["result"]["deletion_id"])
        self.assertTrue(self.inst.store.exists(dependent))

    def test_X11_commit_rechecks_after_the_operation_is_logged(self):
        target = self.direct("commit-time dependency subject")
        self.direct("retained readable record")
        token, _, _ = self.preview([target])
        log = self.inst.logged.log
        flush = log.flush_pending
        dependents = []

        def after_prepare():
            if not dependents:
                self.assertEqual(log.entries()[-1].body["kind"], "deletion_barrier")
                # This save looked for a waiting barrier before the confirm arrived (§16), so it does not give way.
                with mock.patch.object(self.inst.committer, "barrier_pending", return_value=False):
                    dependents.append(self.own("authored while the confirm was pending", declarations=[
                        {"kind": "referent", "mention": "source", "referent_ref": target}]))
            return flush()

        with mock.patch.object(log, "flush_pending", side_effect=after_prepare):
            _, items = self.refreshed_preview(token)
        self.assertIn(dependents[0], {item["revision_id"] for item in items})
        self.assertEqual(self.sql("SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                  (target,)), [])

    def test_T84_checkpoint_references_are_previewed_and_rechecked(self):
        decision, obligation, artifact, evidence = targets = [
            self.direct(f"checkpoint {kind} subject") for kind in ("decision", "obligation", "artifact", "evidence")]
        self.direct("retained readable record")
        direct = self.connection("cli")
        before, preview_rows, _ = self.preview(targets, direct)
        self.assertEqual({row["revision_id"] for row in preview_rows}, set(targets))

        values = fields()
        values.update(confirmed_work=[{"text": "supported work", "evidence_refs": [evidence]}],
                      decision_refs=[decision], obligation_refs=[obligation], artifact_refs=[artifact])
        saved = self.checkpoint(values, conn=direct)
        self.assertIsNone(saved["error"], saved)
        checkpoint_id = saved["result"]["revision_id"]
        self.assertEqual({ref for ref, in self.sql("SELECT parent_ref FROM canonical.checkpoint_reference"
                                                  " WHERE child_revision = %s", (checkpoint_id,))}, set(targets))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.declaration WHERE revision_id = %s",
                                  (checkpoint_id,)), [(0,)])

        latest, current_rows, _ = self.preview(targets, direct)
        self.assertIn({"effect": "authored_descendant", "revision_id": checkpoint_id,
                       "kind_or_label": "input deleted"},
                      [{k: v for k, v in row.items() if k != "spans"} for row in current_rows])
        _, items = self.refreshed_preview(before, direct)
        self.assertEqual(items, current_rows)
        deletion_id = self.envelope(self.confirm(latest, direct))["result"]["deletion_id"]
        self.finish_purge(deletion_id)
        lines = self.hub("get_context", task_ref=values["task_ref"])
        projection = next(line["checkpoint"] for line in lines if line.get("revision_id") == checkpoint_id)
        for field in ("decision_refs", "obligation_refs", "artifact_refs"):
            self.assertEqual(projection[field], ["input deleted"])
        self.assertEqual(projection["confirmed_work"][0]["evidence_refs"], ["input deleted"])
        self.assertTrue(self.inst.store.exists(checkpoint_id))

    def test_CH3_link_only_rendering_is_preserved_and_marks_deleted_input(self):
        target, source = self.own("link destination"), self.own("a different rendered source")
        rendered = self.applied_rendering(source, link=target)
        token, visible, _ = self.preview([target], self.mcp)
        self.assertIn({"effect": "authored_descendant", "revision_id": rendered, "kind_or_label": "input deleted"},
                      [{k: v for k, v in row.items() if k != "spans"} for row in visible])
        receipt = self.envelope(self.confirm(token, self.mcp))["result"]
        self.finish_purge(receipt["deletion_id"])
        self.assertTrue(self.inst.store.exists(rendered))
        self.assertEqual(self.sql("SELECT 1 FROM serving.rendering_retired WHERE revision_id = %s", (rendered,)), [])
        evidence = [row for page in self.evidence_pages(rendered) for row in page["evidence"]]
        self.assertIn({"kind": "rendering_link", "endpoint": "input deleted"}, evidence)

    def test_CH3_hidden_copy_changes_confirmation_and_the_owner_gets_its_identity(self):
        target = self.direct("hidden copied source")
        self.direct("retained readable record")
        direct = self.connection("cli")
        token, visible, _ = self.preview([target], direct)
        rendered = self.applied_rendering(target)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture'] WHERE revision_id = %s",
                 (rendered,))
        fresh, items = self.refreshed_preview(token, direct)
        self.assertEqual(items, [*visible, {"revision_id": rendered, "kind": "rendering", "effect": "derived",
                                           "notice": "restricted: text not shown"}])
        receipt = json.loads(self.confirm(fresh, direct)["result"])
        self.finish_purge(receipt["deletion_id"])
        self.assertFalse(self.inst.store.exists(rendered))

    def test_BULK1_whole_scope_counts_readable_population(self):
        # Lock every earlier fixture record behind the same unbound tag for
        # this test, then restore their actual tags before the next test.
        target = self.own("only readable member fixture")
        prior = self.sql("SELECT revision_id, restriction_tags, owner FROM canonical.record WHERE tenant_id = %s"
                         " AND revision_id <> %s AND kind = ANY(%s)", (self.tenant, target, list(deletion.KINDS)))
        self.addCleanup(self.restore_tags, prior)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture']"
                 " WHERE revision_id = ANY(%s)", ([ref for ref, *_ in prior],))
        receipt = self.drop([target], self.mcp)
        self.assertEqual(receipt["status"], "scheduled")
        cancelled = self.envelope(self.send(self.mcp, "cancel_deletion", request_id=new_id(),
                                            deletion_id=receipt["deletion_id"]))
        self.assertEqual(cancelled["result"]["status"], "cancelled")

    def test_BULK1_a_deleted_record_is_no_remainder_of_the_scope(self):
        """D4 §12.6, R-12: a deletion of all that is left deletes a whole scope. A record deleted
        before is not left, one that the caller cannot read does not count, one more readable record does."""
        self.own("soon unreadable")
        self.hide_earlier_records()
        target, gone = self.own("last live record"), self.own("deleted before it")
        self.assertEqual(self.drop([gone], self.mcp)["status"], "serving_blocked")
        receipt = self.drop([target], self.mcp)
        self.assertEqual(receipt["status"], "scheduled")
        self.send(self.mcp, "cancel_deletion", request_id=new_id(), deletion_id=receipt["deletion_id"])
        self.own("one more readable record")
        self.assertEqual(self.drop([target], self.mcp)["status"], "serving_blocked")

    def test_T84_every_kind_of_dependent_is_previewed_and_no_other_record(self):
        """D4 §12.6: the preview lists the records citing a target or exposed to it, and the
        coordination records whose basis cites it. §13.3: exposure is by group and position."""
        direct = self.connection("cli")

        def effects(targets):
            _, items, _ = self.preview(targets, direct)
            return sorted((item["revision_id"], item["effect"]) for item in items)

        def expected(targets, authored, *basis):
            return sorted([*((ref, "target") for ref in targets), *((ref, "authored_descendant") for ref in authored),
                           *((ref, "decision_basis") for ref in basis)])

        claim = self.create()
        self.assertEqual(effects([claim["key_id"]]), expected([claim["key_id"]], [claim["revision_id"]]))

        subject, other, copy = (self.direct(f"{name} of the dependence cases") for name in ("subject", "other", "copy"))
        values = fields()
        values.update(confirmed_work=[], decision_refs=[subject], obligation_refs=[], artifact_refs=[])
        citing = self.own("cites the subject", declarations=[
            {"kind": "referent", "mention": "subject", "referent_ref": subject}])
        saved = self.checkpoint(values, conn=direct)["result"]["revision_id"]
        linked = self.applied_rendering(other, link=subject)
        basis = self.create(kind="decision", decision={
            "status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
            "authority_basis_ref": new_id(), "purpose": "report", "effective_interval": [None, None],
            "basis_records": [subject]})["revision_id"]
        # No operation of this slice writes a copy edge.
        self.sql("INSERT INTO canonical.ancestry_edge (child_revision, parent_ref, tenant_id, commit_position,"
                 " committed_at, edge_kind) SELECT revision_id, %s, tenant_id, commit_position, committed_at, 'copy_of'"
                 " FROM canonical.record WHERE revision_id = %s", (subject, copy))
        cited = [citing, saved, linked, copy]
        self.assertEqual(effects([subject]), expected([subject], cited, basis))
        self.assertEqual(effects([subject, citing]), expected([subject, citing], [saved, linked, copy], basis))

        separate = self.connection("mcp")
        with mock.patch.object(self.inst, "cfg", replace(self.inst.cfg, binding="per_session")):
            opened = self.ok(separate, "session_open", request_id=new_id(), integration={"name": "codex", "build": "t"})
        self.assertEqual(opened["outcome"], "committed")
        self.expand(revision=subject)
        exposed = [self.own("written after the first release")]
        self.expand(revision=subject)
        exposed.append(self.own("written after the second release"))
        self.own("written in a session that received nothing", conn=separate)
        self.direct("written by direct entry")
        self.assertEqual(effects([subject]), expected([subject], [*cited, *exposed], basis))

        replacement = self.applied("correct", subject, conn=direct, replacement="corrected subject")["revision_id"]
        self.assertEqual(effects([subject]), expected([subject], [*cited, *exposed, replacement], basis))
        # A plan by logical identity names both revisions, and no other record.
        items = effects({"plan": {"logical_id": self.logical(subject)}})
        self.assertEqual({ref for ref, effect in items if effect == "target"}, {subject, replacement})

    def test_T168_a_small_deletion_does_not_read_the_other_records(self):
        """D-128 asks for 1,000 deletions in an hour and names no store size (F-FS7-01): the records that a
        deletion of one reads do not grow with the store."""
        target, size = self.direct("one small deletion"), 3000
        self.sql("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at, logical_id,"
                 " kind, home_scope, owner, schema_version, source_classes)"
                 " SELECT 'store-' || g, tenant_id, commit_position, committed_at, 'store-' || g, kind, home_scope,"
                 " owner, schema_version, source_classes FROM canonical.record, generate_series(1, %s) g"
                 " WHERE revision_id = %s", (size, target))
        self.addCleanup(self.sql, "DELETE FROM canonical.record WHERE revision_id LIKE 'store-%%'")
        with reads.read_snapshot(self.core_dsn) as conn:
            document = deletion.snapshot(conn, self.inst.committer, authz.Caller(self.ids["owner"]), self.scope,
                                         {"revisions": [target]})
            read, = conn.execute("SELECT seq_tup_read + idx_tup_fetch FROM pg_stat_xact_user_tables"
                                 " WHERE schemaname = 'canonical' AND relname = 'record'").fetchone()
        self.assertEqual((document["targets"], document["bulk"]), ([target], False))
        self.assertLess(read, size / 4)

    def test_BULK1_no_readable_survivor_after_the_exact_purge(self):
        """D4 §12.6: a deletion waits when it "deletes a whole scope". A rendering of the target "is purged with it"."""
        for survivor in (True, False):
            with self.subTest(survivor=survivor):
                self.hide_earlier_records()
                source = self.own("sole source")
                copy = self.applied_rendering(source)
                if survivor:
                    self.own("independent survivor")
                token, items, _ = self.preview([source], self.mcp)
                self.assertEqual({row["revision_id"] for row in items}, {source, copy})
                receipt = self.envelope(self.confirm(token, self.mcp))["result"]
                self.assertEqual(receipt["status"], "serving_blocked" if survivor else "scheduled")
                if receipt["status"] == "scheduled":
                    self.send(self.mcp, "cancel_deletion", request_id=new_id(), deletion_id=receipt["deletion_id"])

    def test_T84_hidden_copies_change_nothing_that_the_preview_shows(self):
        """D4 §12.6 lists what the caller may read, §16 wants a cut reported, and D1 F-46.2 wants nothing said of
        hidden records. So 1,000 hidden copies move no entry and no flag, nor cost a check of rights each."""
        targets = first, second = sorted(self.own(f"{name} source of hidden copies") for name in ("one", "other"))
        notes = [self.own("readable citation", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": target}]) for target in targets]
        copy, secret = self.applied_rendering(second), self.own("hidden link target")
        self.own("remains")
        count, readable = deletion.graph.NODES, authz.readable
        with psycopg.connect(self.super_dsn) as conn:
            conn.execute("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture']"
                         " WHERE revision_id = %s", (secret,))

            def previews():
                seen = []
                # Room for all five entries, for one more, for all but one, and for the targets alone.
                for places in (count, 6, 4, 2):
                    with mock.patch.object(deletion.graph, "NODES", places), \
                            mock.patch.object(authz, "readable", side_effect=readable) as checks:
                        doc = deletion.snapshot(conn, self.inst.committer, authz.Caller(self.ids["owner"], self.mcp.session_id),
                                                self.scope, {"revisions": targets})
                    seen.append((doc["visible"], doc["ancestry_truncated"], doc["bulk"], checks.call_count))
                return seen, len(doc["units"])

            before, units = previews()
            self.assertEqual(units, 3)
            entries = [[*targets, copy, *sorted(notes)][:places] for places in (count, 6, 4, 2)]
            self.assertEqual([[row[1] for row in seen[0]] for seen in before], entries)
            self.assertEqual([seen[1] for seen in before], [False, False, True, True])
            # In the order of the purge set, half of the copies stand before every target and half after.
            conn.execute("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at,"
                         " logical_id, kind, home_scope, owner, schema_version, source_classes, restriction_tags)"
                         " SELECT CASE WHEN g > %(n)s THEN 'zzz' ELSE '000' END || 'copy-' || g, tenant_id,"
                         " commit_position, committed_at, 'copy-' || g, 'rendering', home_scope, owner, schema_version,"
                         " source_classes, CASE WHEN g %% 2 = 0 THEN ARRAY['hidden_fixture'] ELSE '{}' END"
                         " FROM canonical.record, generate_series(1, 2 * %(n)s) g WHERE revision_id = %(first)s",
                         {"n": count, "first": first})
            # The odd ones carry no tag: a link to a record that the caller cannot read hides them.
            conn.execute("INSERT INTO canonical.rendering (revision_id, tenant_id, commit_position, committed_at,"
                         " of_revision, of_span, edit_link_refs, sealed) SELECT revision_id, tenant_id, commit_position,"
                         " committed_at, %s, 0, CASE WHEN restriction_tags = '{}' THEN %s ELSE '[]'::jsonb END, ''"
                         " FROM canonical.record WHERE logical_id LIKE 'copy-%%'", (first, Jsonb([secret])))
            after, units = previews()
            conn.rollback()
        self.assertEqual(units, 2 * count + 3)
        self.assertEqual(after, before)

    def test_T84_the_batched_check_agrees_with_the_right_to_each_record(self):
        """The set query in front of ``authz.readable`` may drop only what that check refuses."""
        source, gone, hidden = self.own("a source"), self.own("a deleted link"), self.own("a hidden record")
        corrected, redacted = self.own("to be corrected"), self.own("to be redacted")
        for original, link in ((source, None), (source, gone), (source, hidden), (corrected, None), (hidden, None),
                               (gone, None)):
            self.applied_rendering(original, link=link)
        self.applied("correct", corrected, replacement="corrected")
        self.applied("redact", redacted, remove_spans=[{"byte_start": 0, "byte_end": 2}])
        self.drop([gone])
        prior = self.sql("SELECT revision_id, restriction_tags, owner FROM canonical.record WHERE revision_id = %s", (hidden,))
        self.addCleanup(self.restore_tags, prior)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture'] WHERE revision_id = %s",
                 (hidden,))
        session, = self.sql("SELECT session_id FROM canonical.event WHERE revision_id = %s", (source,))[0]
        rows = self.sql("SELECT revision_id FROM canonical.record WHERE tenant_id = %s ORDER BY 1", (self.tenant,))
        with reads.read_snapshot(self.core_dsn) as conn:
            for known in (None, session, new_id()):
                caller = authz.Caller(self.ids["owner"], known, "inspection")
                expected = [row for row in rows if authz.readable(conn, caller, row[0])]
                self.assertEqual(list(deletion._readable(conn, self.tenant, caller, rows)), expected)
                shown = {ref for ref, in expected}
                self.assertEqual([ref in shown for ref in (source, redacted, corrected)], [known in (None, session)] * 3)
                self.assertFalse({gone, hidden} & shown)

    def test_T168_hidden_population_and_survivor_after_two_fetches(self):
        target, source = self.own("one visible target"), self.direct("a source that will be hidden")
        # The database leaves out what a tag withholds. A rendering without a tag, of a hidden source, is fetched
        # and dropped. The order is pinned independently of the planner, so the last one comes after two fetches.
        live = deletion._LIVE.replace("canonical.record r%s", "(SELECT * FROM canonical.record ORDER BY revision_id) r%s")
        self.assertNotEqual(live, deletion._LIVE)
        with psycopg.connect(self.super_dsn) as conn, mock.patch.object(deletion, "_LIVE", live):
            conn.execute("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture']"
                         " WHERE tenant_id = %s AND revision_id <> %s", (self.tenant, target))
            conn.execute("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at,"
                         " logical_id, kind, home_scope, owner, schema_version, source_classes)"
                         " SELECT 'late-' || (1000 + g), tenant_id, commit_position, committed_at, 'late-' || g,"
                         " 'rendering', home_scope, owner, schema_version, source_classes"
                         " FROM canonical.record, generate_series(1, 350) g WHERE revision_id = %s", (target,))
            conn.execute("INSERT INTO canonical.rendering (revision_id, tenant_id, commit_position, committed_at,"
                         " of_revision, of_span, edit_link_refs, sealed) SELECT revision_id, tenant_id, commit_position,"
                         " committed_at, %s, 0, '[]', '' FROM canonical.record WHERE revision_id LIKE 'late-%%'",
                         (source,))
            caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
            # First exhaust the actual population, then make only the last fixture readable.
            for readable in (False, True):
                if readable:
                    conn.execute("DELETE FROM canonical.rendering WHERE revision_id = 'late-1350'")
                    conn.execute("UPDATE canonical.record SET kind = 'event' WHERE revision_id = 'late-1350'")
                doc = deletion.snapshot(conn, self.inst.committer, caller, self.scope, {"revisions": [target]})
                self.assertEqual(doc["bulk"], not readable)
            conn.rollback()

    def test_p31_W40_the_original_of_a_redaction_is_not_left(self):
        """R-12 counts live records. Its history still shows a redacted original, but it is deleted."""
        self.hide_earlier_records()
        original = self.own("words that go, words that stay")
        kept = self.applied("redact", original, remove_spans=[{"byte_start": 0, "byte_end": 14}])["revision_id"]
        receipt = self.drop([kept], self.mcp)
        self.assertEqual(receipt["status"], "scheduled")
        self.send(self.mcp, "cancel_deletion", request_id=new_id(), deletion_id=receipt["deletion_id"])

    def test_p31_W40_hidden_records_cost_no_further_statement(self):
        """Amendment 10, W-40 (c): the class of a deletion takes no more statements when 350 further hidden records
        stand in the scope, so their number does not show in the messages between the programs."""
        self.hide_earlier_records()
        target = self.own("all that can be read")

        def statements(conn):
            with tempfile.TemporaryFile("w+") as log:
                conn.pgconn.trace(log.fileno())
                try:
                    document = deletion.snapshot(conn, self.inst.committer, authz.Caller(self.ids["owner"], self.mcp.session_id),
                                                 self.scope, {"revisions": [target]})
                finally:
                    conn.pgconn.untrace()
                log.seek(0)
                # A message starts a line; the further lines of a long statement have no such fields.
                sent = [line.split("\t")[3].strip() for line in log if "\tF\t" in line]
            return document["bulk"], sum(kind in ("Query", "Execute") for kind in sent)

        with psycopg.connect(self.super_dsn, prepare_threshold=None) as conn:
            conn.execute("SELECT 1")            # both counts begin inside the transaction
            before = statements(conn)
            conn.execute("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at,"
                         " logical_id, kind, home_scope, owner, schema_version, source_classes, restriction_tags)"
                         " SELECT 'p31-' || g, tenant_id, commit_position, committed_at, 'p31-' || g, kind,"
                         " home_scope, owner, schema_version, source_classes, ARRAY['hidden_fixture']"
                         " FROM canonical.record, generate_series(1, 350) g WHERE revision_id = %s", (target,))
            after = statements(conn)
            conn.rollback()
        self.assertGreater(before[1], 5)
        self.assertEqual(before[0], True)
        self.assertEqual(after, before)

    def test_T168_segment_lookup_reads_only_candidate_records(self):
        target = self.own("segment source")
        source = self.own("unrelated source")
        copy = self.applied_rendering(target)
        link = self.applied_rendering(source, link=target)
        citation = self.own("declared citation", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": target}])
        with psycopg.connect(self.super_dsn) as conn:
            conn.execute("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at,"
                         " logical_id, kind, home_scope, owner, schema_version, source_classes)"
                         " SELECT 'plain-' || g, tenant_id, commit_position, committed_at, 'plain-' || g, kind,"
                         " home_scope, owner, schema_version, source_classes FROM canonical.record,"
                         " generate_series(1, 3000) g WHERE revision_id = %s", (target,))
            expected, vectors = [], []
            for tier in ("E1", "A", "E2"):
                for ref in (target, copy, link, citation, source):
                    segment = new_id()
                    conn.execute(
                        "INSERT INTO canonical.segment (segment_id, tenant_id, commit_position, committed_at, tier,"
                        " analyzer_version, embedding_version, extractor_version, covered_watermark, state, scope_id,"
                        " first_position, index_key_version, span_ranges, continuation)"
                        " SELECT %s, tenant_id, commit_position, committed_at, %s, %s, %s, %s, commit_position,"
                        " %s, home_scope, 1, 1, %s, %s FROM canonical.record WHERE revision_id = %s",
                        (segment, tier, "lex" if tier == "E1" else None, "embed" if tier == "A" else None,
                         "extract" if tier == "E2" else None, "building" if ref == link else "published",
                         json.dumps({} if ref == copy else {ref: [[0, 1]]}),
                         json.dumps([copy, 0]) if ref == copy else None, ref))
                    if ref == target or (tier == "A" and ref in (copy, link)) or (tier == "E2" and ref == citation):
                        expected.append((segment, self.scope))
                        if tier == "A":
                            vectors.append((segment, self.scope))

            def reads():
                return conn.execute("SELECT seq_tup_read + idx_tup_fetch FROM pg_stat_xact_user_tables"
                                    " WHERE schemaname = 'canonical' AND relname = 'record'").fetchone()[0]

            initial = reads()
            actual = [(part, home) for home, _, part, _, listed in deletion._affected(conn, self.tenant, [target]) if listed]
            self.assertEqual(actual, sorted(expected))
            self.assertLess(reads() - initial, 750)
            # A correction queues the vector segments among them by the same lookup (F-P40-01).
            initial = reads()
            similarity.queue_rewrite(SimpleNamespace(conn=conn, tenant_id=self.tenant), self.scope, target)
            self.assertLess(reads() - initial, 750)
            queued = conn.execute("SELECT segment_id, scope_id FROM serving.a_rewrite ORDER BY 1").fetchall()
            self.assertEqual(queued, sorted(vectors))
            self.assertTrue(vectors)
            # The committer keeps its connection. A statement prepared there gets one plan for every number of
            # targets, which compares each target with each link: 18 s instead of 1.3 s for 10,000 of them.
            for _ in range(conn.prepare_threshold + 1):
                deletion._affected(conn, self.tenant, [target])
                deletion._descendants(conn, self.tenant, [target])
                deletion.units(conn, self.inst.committer, [target])
            prepared = [text for text, in conn.execute("SELECT statement FROM pg_prepared_statements")]
            self.assertFalse([text for text in prepared if any(part in text for part in (
                "hits AS", "child AS", "ren.of_revision = ANY"))], "planned without the targets")
            conn.rollback()

    def test_BULK1_one_deletion_per_preview_result(self):
        target = self.direct("one preview generates one schedule")
        plan = {"plan": {"logical_id": self.logical(target)}}
        direct = self.connection("cli")
        token, _, _ = self.preview(plan, direct)
        first = self.envelope(self.confirm(token, direct))["result"]
        again = self.envelope(self.confirm(token, direct))["result"]
        self.assertEqual(first["status"], "scheduled")
        self.assertEqual(again["deletion_id"], first["deletion_id"])
        self.assertEqual(again["execute_at"], first["execute_at"])
        self.send(direct, "cancel_deletion", request_id=new_id(), deletion_id=first["deletion_id"])
        third = self.envelope(self.confirm(token, direct))["result"]
        self.assertEqual((third["deletion_id"], third["status"]), (first["deletion_id"], "cancelled"))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion WHERE target_revisions ? %s",
                                  (target,)), [(1,)])

    def test_BULK1_committer_rejects_early_controller_request(self):
        target = self.direct("future schedule")
        scheduled = self.drop({"plan": {"logical_id": self.logical(target)}})
        identity = scheduled["deletion_id"]
        outcome = self.inst.logged.run(principal=self.ids["owner"], request_id=new_id(),
                                       operation="deletion_barrier",
                                       args={"deletion_id": identity, "actor_session": None})
        self.assertEqual(outcome.result, {"error": "revision_conflict"})
        self.assertEqual(self.state_of(identity), "scheduled")
        self.assertTrue(self.inst.store.exists(target))
        self.send(self.connection("cli"), "cancel_deletion", deletion_id=identity, request_id=new_id())

    def test_T168_due_failure_is_recorded_and_other_schedule_executes(self):
        first, second = self.direct("first due item"), self.direct("second due item")
        first_id, second_id = [self.drop({"plan": {"logical_id": self.logical(ref)}})["deletion_id"]
                               for ref in (first, second)]
        self.due(first_id)
        self.due(second_id)
        execute = self.inst.purge._execute

        def blocked(identity):
            if identity == first_id:
                raise UpmsError("restore_unresolved")
            execute(identity)

        with mock.patch.object(self.inst.purge, "_execute", side_effect=blocked):
            self.inst.purge.tick()
        self.assertEqual(self.state_of(first_id), "scheduled")
        self.assertEqual(self.status(first_id)["reason"], "restore_unresolved")
        self.assertEqual(self.state_of(second_id), "requested")
        self.finish_purge(first_id)
        self.finish_purge(second_id)

    def test_BULK1_scheduled_restart_cancellation_changed_and_due(self):
        a, b, c = [self.direct(s) for s in ("stay one", "stay two", "stay three")]
        tag = "bounded_delete"
        cli_conn = self.connection("cli")
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], a))
            plan = {"plan": {"tag": tag}}
            token, _, _ = self.preview(plan, cli_conn)
            request = new_id()
            scheduled = self.envelope(self.confirm(token, cli_conn, request))["result"]
            self.assertEqual(scheduled["status"], "scheduled")
            identity = scheduled["deletion_id"]
            self.assertTrue(scheduled["execute_at"].endswith("+00:00"))
            self.restart()
            cli_conn = self.connection("cli")
            self.inst.purge.tick()
            self.assertEqual(self.state_of(identity), "scheduled")
            replay = self.envelope(self.confirm(token, cli_conn, request))["result"]
            self.assertEqual(replay["execute_at"], scheduled["execute_at"])
            self.assertNotEqual(self.expand(conn=self.session(), revision=a)["result"], None)
            cancelled = self.envelope(self.send(cli_conn, "cancel_deletion", deletion_id=identity,
                                                request_id=new_id()))
            self.assertEqual(cancelled["result"]["status"], "cancelled")
            changed = self.drop(plan, cli_conn)["deletion_id"]
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], b))
            self.due(changed)
            self.inst.purge.tick()
            self.assertEqual(self.state_of(changed), "cancelled")
            fresh = self.send(cli_conn, "deletion_status", deletion_id=changed, fresh_preview=True)
            self.assertEqual({item["revision_id"] for item in json.loads(fresh["result"])["items"]}, {a, b})
            due = self.drop(plan, cli_conn)["deletion_id"]
            self.due(due)
            late = self.envelope(self.send(cli_conn, "cancel_deletion", deletion_id=due, request_id=new_id()))
            self.assertEqual(late["error"], {"error": "deletion_too_late"})
            self.inst.purge.tick()
            self.finish_purge(due)
            self.assertTrue(self.inst.store.exists(c))

    def test_BULK1_V57_requester_session_cancels_and_peer_cannot(self):
        tag = "requester_session_only"
        target = self.own("scheduled by the session")
        self.own("remaining record")
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], target))
            identity = self.drop({"plan": {"tag": tag}}, self.mcp)["deletion_id"]
            refusal = self.envelope(self.send(self.session(), "cancel_deletion", deletion_id=identity,
                                              request_id=new_id()))
            self.assertEqual(refusal["error"], {"error": "not_found_or_unauthorized"})
            cancelled = self.envelope(self.send(self.mcp, "cancel_deletion", deletion_id=identity,
                                                request_id=new_id()))
            self.assertEqual(cancelled["result"]["status"], "cancelled")
            self.assertIsNotNone(self.expand(revision=target)["result"])

    def due(self, deletion_id):
        self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() - interval '1 second'"
                 " WHERE deletion_id = %s", (deletion_id,))

    def test_p17_every_barrier_is_announced_while_it_waits(self):
        """§§13.2, 16: a large capture gives way to deletion, correction and redaction, and to a withdrawal
        of rights. It learns of them by ``barrier_pending``, a scheduled deletion included (F-RP15-03)."""
        pending, seen = self.inst.committer.barrier_pending, {}
        target = self.own("scheduled deletion")
        with mock.patch.object(daemon.Connection, "_dispatch", lambda conn, frame, rid, op, args: seen.update({op: pending()}) or {}):
            for op in ("correct", "redact", "delete_confirm", "add_restriction_tag", "suppress", "set_permissions",
                       "set_scope_config", "set_session_grant", "restore_resolve", "search", "capture_direct"):
                self.call(self.connection("cli"), op)
        self.assertEqual({op for op, waits in seen.items() if not waits}, {"search", "capture_direct"})
        self.assertEqual(len(seen), 11)
        identity = self.drop({"plan": {"logical_id": self.logical(target)}})["deletion_id"]
        self.due(identity)
        run, during = self.inst.purge.ops.run, []
        with mock.patch.object(self.inst.purge.ops, "run", lambda **given: during.append(pending()) or run(**given)):
            self.inst.purge.tick()
        self.assertEqual(during, [True])
        self.assertFalse(pending())
        self.assertIsNone(self.expand(revision=target)["result"])

    def test_p76_every_kind_of_barrier_reports_its_times(self):
        """§13.2 (Amendment 10): from the request to the acknowledgement, and in it, apart, the waiting for its turn,
        the writing up to the commit, and the time from the commit to the cleared fence."""
        owner, texts = self.connection("cli"), [self.direct(f"text {n} is long enough") for n in range(5)]
        token, _, _ = self.preview([texts[2]], owner)
        (permission,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                                  (self.scope,))
        (config, processors, quota, grant), = self.sql(
            "SELECT revision_no, eligible_processors, quota_bytes, default_session_grant FROM canonical.scope_config"
            " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (self.scope,))
        kinds = [("correct", {"target_revision": texts[0], "replacement": "another text"}),
                 ("correct", {"target_revision": texts[4], "language_tag": {"span": 0, "tag": "zh-Hans"}}),
                 ("redact", {"event_revision": texts[1], "remove_spans": [{"byte_start": 0, "byte_end": 6}]}),
                 ("delete_confirm", {"confirmation_token": token}),
                 ("suppress", {"target_revision": texts[3]}),
                 ("add_restriction_tag", {"target": texts[3], "tag": "embargo"}),
                 ("set_permissions", {"scope_id": self.scope, "expected_revision": permission, "entries": [
                     {"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "----"}]}),
                 ("set_scope_config", {"scope_id": self.scope, "expected_revision": config, "quota_bytes": quota,
                                       "eligible_processors": processors, "default_session_grant": grant}),
                 ("set_session_grant", {"session_id": self.mcp.session_id, "expected_revision": 0, "grant": grant})]
        for kind, args in kinds:
            with self.subTest(kind=kind, args=sorted(args)):
                began = time.monotonic()
                with self.barrier_lines() as lines:
                    reply = self.call(owner, kind, request_id=new_id(), **args)
                asked = time.monotonic() - began
                self.assertIn("result", reply)
                self.assertIsNone(self.envelope(reply["result"])["error"] if "envelope" in reply["result"] else None, reply)
                self.assertEqual(len(lines), 1, lines)
                (named, outcome, total, waiting, writing, fence), = lines
                self.assertEqual((named, outcome), (kind, "acknowledged"))
                self.assertNotIn(None, (waiting, writing, fence))
                self.assertGreater(writing, 0)
                self.assertLessEqual(waiting + writing + fence, total + .002)       # each is rounded
                self.assertLessEqual(total, asked + .001)
        with self.barrier_lines() as lines:
            self.call(owner, "search", query="text", request_id=new_id())
            self.drop({"plan": {"logical_id": self.logical(self.direct("scheduled, so no barrier yet"))}}, owner)
        self.assertEqual(lines, [])

    def test_p76_the_waiting_is_apart_and_a_phase_not_reached_is_null(self):
        """§13.2 (Amendment 10): failed barriers report too, and a phase that was not reached is ``null``."""
        owner, target = self.connection("cli"), self.direct("remove and keep the rest")
        held = self.ok(self.mcp, "expand", revision=target)["right_id"]
        self.ok(self.mcp, "begin_send", right_id=held)
        args = {"event_revision": target, "request_id": new_id(), "remove_spans": [{"byte_start": 0, "byte_end": 6}]}
        entered, leave = threading.Event(), threading.Event()

        def hold():
            with self.inst.committer._commit_lock:
                entered.set()
                leave.wait(30)

        holder = threading.Thread(target=hold)
        holder.start()
        timer = threading.Timer(1, leave.set)
        try:
            self.assertTrue(entered.wait(5))
            timer.start()
            with self.barrier_lines() as lines:
                self.assertEqual(self.call(owner, "redact", **args)["error"], "barrier_deadline_failed")
        finally:
            leave.set()
            holder.join()
            self.ok(self.mcp, "end_send", right_id=held)
        self.assertEqual(len(lines), 1, lines)
        (kind, outcome, total, waiting, writing, fence), = lines
        self.assertEqual((kind, outcome, fence), ("redact", "barrier_deadline_failed", None))
        self.assertGreater(waiting, .5)                             # the lock was held for up to 1 s of it
        self.assertGreater(writing, 0)
        # The deadline runs from the commit, so the total holds it beside the waiting and the writing.
        self.assertGreaterEqual(total + .002, waiting + writing + release.BARRIER_DEADLINE_SECONDS)
        # The repeat commits nothing. Its fence is clear, and there is no commit of its own to count from.
        with self.barrier_lines() as lines:
            self.assertIsNone(self.envelope(self.call(owner, "redact", **args)["result"])["error"])
        self.assertEqual(len(lines), 1, lines)
        (kind, outcome, _, _, writing, fence), = lines
        self.assertEqual((kind, outcome, writing, fence), ("redact", "acknowledged", None, None))
        for given, code in (({"event_revision": new_id()}, "not_found_or_unauthorized"), ({"unknown": 1}, "capture_rejected")):
            with self.barrier_lines() as lines:
                reply = self.call(owner, "redact", **{**args, "request_id": new_id(), **given})
            self.assertEqual(self.envelope(reply["result"])["error"]["error"], code)
            self.assertEqual(len(lines), 1, lines)
            (kind, outcome, _, _, writing, fence), = lines
            self.assertEqual((kind, outcome, writing, fence), ("redact", code, None, None))
        with mock.patch.object(daemon, "_log", side_effect=BrokenPipeError):
            try:
                reply = self.call(owner, "redact", **args)
            except BrokenPipeError:
                self.fail("a lost log took the answer")
            self.assertIsNone(self.envelope(reply["result"])["error"])
        with mock.patch.object(daemon.Connection, "_dispatch", side_effect=RuntimeError), self.barrier_lines() as lines, \
                self.assertRaises(RuntimeError):
            self.call(owner, "redact", **args)
        self.assertEqual([line[:2] for line in lines], [("redact", "internal_error")])

    def test_p76_an_entry_settled_first_is_waiting(self):
        """§§13.2, 14.2: an earlier entry that a crash left is settled first. That is this one's wait for its turn."""
        owner, earlier, target = self.connection("cli"), self.direct("an earlier text"), self.direct("remove and keep")
        committer, commit = self.inst.committer, self.inst.committer.commit_bound
        with mock.patch.object(committer, "commit_bound", side_effect=RuntimeError), self.barrier_lines() as lines, \
                self.assertRaises(RuntimeError):
            self.call(owner, "correct", request_id=new_id(), target_revision=earlier, replacement="settled later")
        self.assertEqual([line[:2] for line in lines], [("correct", "internal_error")])
        commits = []

        def slow(*args, **options):
            commits.append(None)
            if len(commits) == 1:
                time.sleep(.5)
            return commit(*args, **options)

        with mock.patch.object(committer, "commit_bound", slow), self.barrier_lines() as lines:
            reply = self.call(owner, "redact", request_id=new_id(), event_revision=target,
                              remove_spans=[{"byte_start": 0, "byte_end": 6}])
        self.assertIsNone(self.envelope(reply["result"])["error"], reply)
        self.assertEqual(len(commits), 2)
        self.assertEqual(len(lines), 1, lines)
        (kind, outcome, _, waiting, writing, fence), = lines
        self.assertEqual((kind, outcome), ("redact", "acknowledged"))
        self.assertGreaterEqual(waiting, .5)
        self.assertNotIn(None, (writing, fence))

    def test_rb71_a_due_deletion_looks_as_a_registered_reader(self):
        """The due-deletion metadata snapshot is taken while registered, before its later write."""
        identity = self.drop({"plan": {"logical_id": self.logical(self.own("due soon"))}})["deletion_id"]
        self.due(identity)
        seen, fresh = [], deletion._fresh

        def look(*args):
            seen.append(bool(self.inst.committer.readers))
            return fresh(*args)

        with mock.patch.object(deletion, "_fresh", look):
            self.inst.purge.tick()
        self.assertTrue(seen[0])
        self.finish_purge(identity)

    def test_p76_a_scheduled_deletion_reports_its_times_from_when_it_was_due(self):
        """§§13.2, 14.1: its barrier is asked for at the time it is due; its acknowledgement can be a later step's."""
        while self.inst.purge._times:           # an earlier case's
            self.inst.purge.tick()
        target = self.own("scheduled deletion")
        held = self.ok(self.mcp, "expand", revision=target)["right_id"]
        self.ok(self.mcp, "begin_send", right_id=held)
        identity = self.drop({"plan": {"logical_id": self.logical(target)}})["deletion_id"]
        self.due(identity)
        with self.barrier_lines() as lines:
            with mock.patch.object(self.inst.purge, "_execute", side_effect=UpmsError("restore_unresolved")):
                self.inst.purge.tick()
            self.inst.purge._retry_after.clear()
            time.sleep(.5)
            self.inst.purge.tick()
            self.assertEqual(self.state_of(identity), "requested")
            time.sleep(release.BARRIER_DEADLINE_SECONDS)
            for _ in range(2):
                self.inst.purge._retry_after.clear()
                self.inst.purge.tick()
            self.ok(self.mcp, "end_send", right_id=held)
            self.finish_purge(identity)
        self.assertEqual([line[:2] for line in lines], [("scheduled_deletion", code) for code in (
            "restore_unresolved", "barrier_deadline_failed", "acknowledged")])
        refused, late, done = (line[2:] for line in lines)
        self.assertIsNotNone(refused[1])
        self.assertGreaterEqual(refused[1], 1)                      # ``due`` sets the time one second back
        self.assertEqual(refused[2:], (None, None))
        self.assertGreaterEqual(late[1], 1.5)                       # the time until the next attempt is waiting too
        self.assertGreater(late[2], 0)
        self.assertIsNone(late[3])
        self.assertGreaterEqual(done[3], release.BARRIER_DEADLINE_SECONDS)
        self.assertEqual(done[2], late[2])
        self.assertEqual(self.inst.purge._times, {})
        # A changed selection cancels it: there is no barrier.
        cancelled = self.drop({"plan": {"logical_id": self.logical(self.own("scheduled, then changed"))}})["deletion_id"]
        self.due(cancelled)
        with mock.patch.object(deletion, "_fresh", return_value=None), self.barrier_lines() as lines:
            self.inst.purge.tick()
        self.assertEqual((self.state_of(cancelled), lines, self.inst.purge._times), ("cancelled", [], {}))

    def test_W62_a_confirmation_makes_its_changed_preview_while_a_second_removal_waits(self):
        """§16: a save gives way to a waiting removal, a preview inside a confirmation does not. It is made before the
        operation is logged, or at its commit. The fresh preview is confirmed in the second copy only."""
        committer, log = self.inst.committer, self.inst.logged.log
        flush, prepared = log.flush_pending, deletion.Operation.prepare

        def waits():                    # as the real one, but not for ever
            with committer._barriers_waiting:
                if not committer._barriers_waiting.wait_for(lambda: not committer._waiting_barriers, 1):
                    raise AssertionError("the preview of a confirmation waited for a removal")

        self.enterContext(mock.patch.object(committer, "wait_for_barriers", waits))
        for cut, confirms in (("before the log", False), ("at the commit", False), ("before the log", True)):
            with self.subTest(cut=cut, confirms=confirms):
                target, other = self.own("its preview changes"), self.own("the second removal")
                self.own("this one stays")
                (token, _, _), (second, _, _) = self.preview([target]), self.preview([other])
                conn, request, waiting, dependents = self.connection("cli"), new_id(), [], []
                save_request = new_id()

                def change():
                    # This save looked for a waiting barrier before the confirmation arrived, so it does not give way.
                    with mock.patch.object(committer, "barrier_pending", return_value=False):
                        dependents.append(self.own("cites it", request_id=save_request, declarations=[
                            {"kind": "referent", "mention": "it", "referent_ref": target}]))
                    waiting.append(pool.submit(self.confirm, second, conn))
                    soon(self, lambda: committer._waiting_barriers == 2, "the second removal does not wait")

                def prepare(handler, *args):
                    if cut == "before the log" and not waiting:
                        change()
                    return prepared(handler, *args)

                def flushed():
                    if cut == "at the commit" and not waiting:
                        change()
                    return flush()

                with ThreadPoolExecutor(1) as pool, mock.patch.object(deletion.Operation, "prepare", prepare), \
                        mock.patch.object(log, "flush_pending", flushed):
                    # The second removal may fence this reply before it is out (§13.2). What it ended with is stored.
                    self.call(self.connection("cli"), "delete_confirm", confirmation_token=token, request_id=request)
                    removed = self.envelope(waiting[0].result(30))
                reply = self.confirm(token, request=request)
                self.assertEqual(self.envelope(reply)["error"], {"error": "preview_changed"})
                fresh = json.loads(reply["result"])
                self.assertIn(dependents[0], {item["revision_id"] for item in fresh["items"]})
                save_ref = request_ref(committer.request_key, self.tenant, self.ids["owner"], save_request)
                self.assertEqual(self.sql(
                    "SELECT i.outcome, r.revision_id FROM canonical.idempotency i JOIN canonical.event r"
                    " USING (tenant_id, commit_position) WHERE i.tenant_id = %s AND i.request_ref = %s",
                    (self.tenant, save_ref)), [("committed", dependents[0])])
                self.assertEqual(self.sql(
                    "SELECT count(*) FROM canonical.outbox WHERE tenant_id = %s AND event_kind = 'event_committed'"
                    " AND refs ? %s", (self.tenant, dependents[0])), [(1,)], "the save's effect was announced twice")
                self.assertEqual((removed["error"], removed["result"]["status"]), (None, "serving_blocked"))
                (ended, code), = self.sql(
                    "SELECT i.commit_position, r.error_code FROM canonical.idempotency i JOIN canonical.result_record r"
                    " ON r.result_id = i.result_ref WHERE i.request_ref = %s",
                    (request_ref(committer.request_key, self.tenant, self.ids["owner"], request),))
                (barrier,), = self.sql("SELECT barrier_position FROM canonical.deletion WHERE deletion_id = %s",
                                       (removed["result"]["deletion_id"],))
                self.assertEqual(code, "preview_changed")
                self.assertLess(ended, barrier, "the confirmation ended only after the second removal")
                self.assertEqual(self.sql("SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                          (target,)), [])
                if confirms:
                    again = self.send(self.connection("cli"), "delete_preview", preview_ref=fresh["result_id"])
                    receipt = self.envelope(self.confirm(json.loads(again["result"])["confirmation_token"]))
                    self.assertIsNone(receipt["error"], receipt)
                    self.assertEqual(receipt["result"]["status"], "serving_blocked")

    def test_W62_a_retry_after_a_lost_reply_gives_a_token_that_confirms(self):
        """§12.6: a fresh preview carries its own confirmation token. The first reply was fenced before it was sent."""
        target, request = self.own("its reply is lost"), new_id()
        self.own("this one stays")
        token, _, _ = self.preview([target])
        self.own("cites it", declarations=[{"kind": "referent", "mention": "it", "referent_ref": target}])
        lost = self.ok(self.connection("cli"), "delete_confirm", confirmation_token=token, request_id=request)
        release.cancel(self.inst.committer, lost["right_id"])
        reply = self.confirm(token, request=request)
        self.assertEqual(self.envelope(reply)["error"], {"error": "preview_changed"})
        fresh = json.loads(reply["result"])["confirmation_token"]
        again = self.confirm(token, request=request)        # this reply went out, so its token stays
        self.assertEqual(json.loads(again["result"])["confirmation_token"], fresh)
        receipt = self.envelope(self.confirm(fresh))
        self.assertIsNone(receipt["error"], receipt)
        self.assertEqual(receipt["result"]["status"], "serving_blocked")

    def test_GRANT1_V65_own_other_and_direct_entry(self):
        owned, direct = self.own("own"), self.direct("direct")
        peer = self.session()
        others = self.own("another's", conn=peer)
        for ref in (direct, others):
            out = self.envelope(self.send(self.mcp, "delete_preview", targets=[ref], request_id=new_id()))
            self.assertEqual(out["error"], {"error": "forbidden"})
        own_id = self.drop([owned], self.mcp)["deletion_id"]
        self.assertEqual(self.status(own_id, self.mcp)["state"], "serving_blocked")
        refused = self.envelope(self.send(peer, "deletion_status", deletion_id=own_id))
        self.assertEqual(refused["error"], {"error": "not_found_or_unauthorized"})
        revised = self.revise(write_others=True)
        self.assertEqual(revised["result"]["outcome"], "committed")
        other_id = self.drop([direct, others], self.mcp)
        self.assertEqual(other_id["status"], "serving_blocked")
        self.finish_purge(own_id)
        self.finish_purge(other_id["deletion_id"])

    def test_T02_delete_fences_committed_and_waits_for_sending(self):
        would_send, in_send = self.own("obsolete"), self.own("prior bytes")
        self.own("preserved")
        cli_conn = self.connection("cli")
        token, _, _ = self.preview([would_send, in_send], cli_conn)
        prior = self.send(self.mcp, "expand", revision=would_send)
        status_reply = self.envelope(prior)["release_record_ref"]
        # Seed an item-bearing status reply as from the refreshed-preview route.
        self.sql("UPDATE canonical.release SET operation = 'deletion_status' WHERE release_id = %s", (status_reply,))
        held_reply = self.ok(self.mcp, "expand", revision=would_send)
        sending = self.ok(self.mcp, "expand", revision=in_send)
        self.ok(self.mcp, "begin_send", right_id=sending["right_id"])
        request = new_id()
        timed_out = self.call(cli_conn, "delete_confirm", confirmation_token=token, request_id=request)
        self.assertEqual(timed_out, {"id": 7, "error": "barrier_deadline_failed"})
        # Nor does the purge acknowledge the barrier while the earlier send is open.
        self.inst.purge.tick()
        self.assertEqual(self.sql("SELECT state, barrier_ack_at FROM canonical.deletion WHERE deletion_id = (SELECT request_id"
                                  " FROM canonical.tombstone WHERE logical_or_revision_id = %s)", (in_send,)),
                         [("requested", None)])
        self.assertEqual(self.state(held_reply["right_id"]), "fenced")
        self.assertEqual(self.call(self.mcp, "begin_send", right_id=held_reply["right_id"])["error"],
                         "release_revoked")
        self.ok(self.mcp, "end_send", right_id=sending["right_id"])
        result = self.envelope(self.confirm(token, cli_conn, request))["result"]
        self.assertTrue(result["replayed"])
        self.assertEqual(result["status"], "serving_blocked")
        exposures = self.status(result["deletion_id"])["releases"]
        states = {r["release_id"]: r["state"] for r in exposures}
        self.assertEqual(states.get(self.envelope(sending)["release_record_ref"]), "sent")
        self.assertEqual(states.get(self.envelope(held_reply)["release_record_ref"]), "fenced")
        self.assertNotIn(status_reply, states)
        self.finish_purge(result["deletion_id"])

    def test_T154_distinct_unit_keys_and_objects(self):
        first, other = self.direct("same bytes"), self.direct("same bytes")
        key_rows = self.sql("SELECT subject_ref, key_id FROM canonical.key_inventory"
                            " WHERE subject_ref = ANY(%s)", ([first, other],))
        self.assertEqual(len({key for _, key in key_rows}), 2)
        self.assertTrue(self.inst.store.exists(first) and self.inst.store.exists(other))
        self.assertNotEqual(self.inst.store._committed_path(first), self.inst.store._committed_path(other))
        extra = self.inst.store.stage(new_id(), first, b"additional sealed staging copy")
        identity = self.drop([first])["deletion_id"]
        self.finish_purge(identity, states=("managed_complete",))
        self.assertIsNone(self.inst.store.find_staged(extra.run_id, first, extra.digest))
        self.assertFalse(self.inst.store.exists(first))
        self.assertTrue(self.inst.store.exists(other))
        self.assertIn("same bytes", self.expand(revision=other, detail="full")["content"])

    def test_T03_T150_authored_descendant_remains_and_marks_deleted_input(self):
        source = self.direct("source only")
        self.expand(revision=source)
        note = self.own("a surviving authored inference", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": source}])
        token, items, _ = self.preview([source])
        self.assertIn(("authored_descendant", note), {(i["effect"], i["revision_id"]) for i in items})
        identity = self.envelope(self.confirm(token))["result"]["deletion_id"]
        self.finish_purge(identity)
        self.assertIn("a surviving authored inference", self.expand(revision=note, detail="full")["content"])
        evidence = self.evidence_pages(note)
        self.assertIn("input deleted", json.dumps(evidence))
        self.assertNotIn(source, json.dumps(evidence))
        declarations = [row for page in evidence for row in page["evidence"] if row["kind"] == "declaration"]
        self.assertEqual(declarations, [{"kind": "declaration", "declaration_kind": "referent",
                                        "referent": "input deleted"}])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.declaration WHERE revision_id = %s", (note,)),
                         [(1,)])

    def test_OV2_T55_registry_erasure_keeps_authored_coordination(self):
        saved = self.create(value="authored coordination stays")
        target, key_id = saved["revision_id"], saved["key_id"]
        self.assertEqual(self.line(target)["value"], "authored coordination stays")
        gone = self.drop([key_id])["deletion_id"]
        self.assertEqual(self.line(target)["key"], "input deleted")
        self.finish_purge(gone)
        self.assertEqual(self.sql("SELECT identifier_hmac, sealed FROM canonical.key_registry_entry"
                                  " WHERE key_id = %s", (key_id,)), [(None, None)])
        self.assertEqual(self.line(target)["value"], "authored coordination stays")
        self.direct("unrelated surviving unit")
        deletion_id = self.drop([target])["deletion_id"]
        # T55 checks erasure, including on later pages. Use a fixture scan
        # budget so contention on the test host does not turn it into a cap test.
        with mock.patch.object(overview, "SCAN_SECONDS", 5):
            self.assertFalse(any(line.get("revision_id") == target for line in self.hub(level="L1")))
        self.finish_purge(deletion_id)

    def test_T04_I131_redaction_purge_never_recaptures_removed_bytes(self):
        cli_conn = self.connection("cli")
        arguments = {"text": "private keep", "source_message_id": new_id()}
        original = self.ok(cli_conn, "capture_direct", request_id=new_id(), **arguments)["result"]["revision_id"]
        applied = self.applied("redact", original, conn=cli_conn, remove_spans=[{"byte_start": 0, "byte_end": 8}])
        identity, replacement = applied["control_id"], applied["revision_id"]
        self.finish_purge(identity)
        self.assertFalse(self.inst.store.exists(original))
        self.assertEqual(self.sql("SELECT 1 FROM canonical.event WHERE revision_id = %s", (original,)), [])
        retry = self.ok(cli_conn, "capture_direct", request_id=new_id(), **arguments)["result"]
        self.assertEqual(retry, {"error": "capture_rejected", "reason": "ingestion_identity_conflict"})
        self.assertIn("keep", self.expand(revision=replacement, detail="full")["content"])

    def test_T155_V6_CH3_debt_and_physical_E1_E2_rewrites(self):
        first = self.put("uniquedeletion marker #842")
        survivor = self.put("survives incoming #941")
        rendering = self.applied_rendering(first)
        self.own("surviving declared #370", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": first}])
        old = [self.build(), self.build(tier="E2")]
        self.assertTrue(all(old))
        self.expand(revision=first, detail="full")
        scope = self.ids["scope"]
        key_rows = self.sql("SELECT key_id, key_version, key_kind, subject_ref, wrapped_key, scope_key_ref"
                            " FROM canonical.key_inventory WHERE tenant_id = %s AND subject_ref = ANY(%s)"
                            " AND key_kind IN ('unit_data', 'scope_index') AND state = 'live'",
                            (self.tenant, [first, scope]), dsn=self.core_dsn)
        self.assertEqual({row[2] for row in key_rows}, {"unit_data", "scope_index"})
        # Observe the target keys even if other units have also been cached.
        for key_id, version, kind, subject, wrapped, wrapper in key_rows:
            if kind == "scope_index":
                self.inst.committer.unwrap(key_id, version, subject, bytes(wrapped), wrapper)
        kinds = {(row[0], row[1]): row[2] for row in key_rows}
        cache = self.inst.committer.key_cache
        def held():
            return {(item["key_id"], item["version"]) for item in snapshot(cache, kinds)}

        self.assertTrue(kinds.keys() <= held())
        result = self.drop([first])
        self.assertTrue(kinds.keys().isdisjoint(held()))
        self.assertEqual(result["status"], "serving_blocked")
        self.assertEqual(self.envelope(self.expand(revision=rendering))["error"]["error"],
                         "not_found_or_unauthorized")
        cli_conn = self.connection("cli")
        debt = self.ok(cli_conn, "status")["purge_debt"]
        self.assertEqual(debt["segments"], 2)
        self.assertGreater(debt["bytes"], 0)
        started = perf_counter()
        self.finish_purge(result["deletion_id"])
        elapsed = perf_counter() - started
        self.assertLess(elapsed, deletion.LIVE_TARGET.total_seconds())
        self.assertEqual(self.ok(cli_conn, "status")["purge_debt"], {"bytes": 0, "segments": 0, "mirror_objects": 0})
        with reads.read_snapshot(self.core_dsn) as conn:
            for former in old:
                part = former.tier.lower() + "_body"
                self.assertIsNone(conn.execute(f"SELECT 1 FROM serving.{part} WHERE segment_id = %s",
                                               (former.identity,)).fetchone())
                (seg,) = index.published(conn, self.tenant, self.ids["scope"], former.tier)
                self.assertNotEqual(seg.identity, former.identity)
                lease = self.jobs.index_key(conn, seg.scope, seg.key_version)
                packed, = conn.execute(f"SELECT postings FROM serving.{part} WHERE segment_id = %s",
                                        (seg.identity,)).fetchone()
                postings = index.decode(self.tenant, seg, index.POSTINGS, lease.use(self.jobs.clock), packed)
                members = {entry[0] for values in postings.values() for entry in values}
                self.assertIn(survivor, members)
                self.assertFalse(members & {first, rendering})
                if former.tier == "E2":
                    digest = e2.term_hash(lease.use(self.jobs.clock), "referent", first, seg.version)
                    self.assertNotIn(digest, postings)

    def test_T168_overdue_target_is_failed_and_admission_throttles(self):
        target = self.direct("managed target")
        self.direct("kept")
        identity = self.drop([target])["deletion_id"]
        self.sql("UPDATE canonical.deletion SET barrier_at = clock_timestamp() - interval '23 hours 30 minutes'"
                 " WHERE deletion_id = %s", (identity,))
        reply = self.call(self.connection("cli"), "capture_direct", request_id=new_id(), text="deferred")
        self.assertEqual(reply["result"]["result"], {"error": "capture_rejected", "reason": "purge_backpressure"})
        self.sql("UPDATE canonical.deletion SET state = 'purge_failed' WHERE deletion_id = %s", (identity,))
        self.assertIsNotNone(self.direct("failed purge within the deadline"))
        self.sql("UPDATE canonical.deletion SET state = 'serving_blocked' WHERE deletion_id = %s", (identity,))
        self.sql("UPDATE canonical.deletion SET barrier_at = clock_timestamp() - interval '25 hours'"
                 " WHERE deletion_id = %s", (identity,))
        self.assertIsNotNone(self.direct("past deadline capture"))
        self.inst.purge.tick()
        self.assertEqual(self.state_of(identity), "purge_failed")
        self.assertIsNotNone(self.direct("capture with failed purge"))
        self.assertTrue(self.status(identity)["missed_target"])
        self.assertEqual(self.envelope(self.expand(revision=target))["error"]["error"],
                         "not_found_or_unauthorized")
        self.finish_purge(identity, states=("managed_complete",))
        self.assertTrue(self.status(identity)["missed_target"])

    def test_KMS1_outage_does_not_prevent_the_barrier(self):
        delete, live = self.direct("delete while unavailable"), self.direct("untouched")
        cli_conn = self.connection("cli")
        token, _, _ = self.preview([delete], cli_conn)
        request = new_id()
        with mock.patch.object(self.kms, "available", False):
            self.inst.committer.key_cache.drop_subject(live)
            error = self.envelope(self.expand(revision=live, detail="full"))["error"]
            self.assertEqual(error, {"error": "payload_unavailable", "reason": "kms"})
            refused = self.envelope(self.confirm(token, cli_conn, request))
            (identity,), = self.sql("SELECT deletion_id FROM canonical.deletion WHERE target_revisions ? %s", (delete,))
            # The answer says what is done, and what is missing (F-B26-02).
            self.assertEqual(refused["error"], {"error": "payload_unavailable", "reason": "kms", "deletion_id": identity,
                                                "status": "requested", "request_id": request,
                                                "outcome": "committed", "result_available": False})
            self.assertEqual(self.state_of(identity), "serving_blocked")
            self.inst.purge.tick()
            self.inst.purge.tick()
            self.assertEqual(self.status(identity, cli_conn)["state"], "purge_failed")
        acknowledged = self.envelope(self.confirm(token, cli_conn, request))["result"]
        self.assertEqual(acknowledged["deletion_id"], identity)
        self.assertTrue(acknowledged["replayed"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.result_record WHERE deletion_receipt IS NOT NULL"), [(0,)])
        self.finish_purge(identity, states=("managed_complete",))
        self.assertIn("untouched", self.expand(revision=live, detail="full")["content"])

    def test_BK1_pin_defers_payload_purge_and_key_destruction(self):
        target = self.direct("pinned content")
        self.direct("kept content")
        cut = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s", (self.tenant,))[0][0]
        archive_id = archive.new_archive_id()
        lock = archive.pin_lock_key(archive_id)
        with psycopg.connect(self.core_dsn, autocommit=True) as pin:
            pin.execute("SELECT pg_advisory_lock(%s)", (lock,))
            pin.execute("INSERT INTO upms_meta.archive_pin (archive_id, tenant_id, cut, lock_key, expires_at)"
                        " VALUES (%s,%s,%s,%s,clock_timestamp() + interval '2 hours')",
                        (archive_id, self.tenant, cut, lock))
            identity = self.drop([target])["deletion_id"]
            self.inst.purge.tick()
            self.inst.purge.tick()
            self.assertEqual(self.state_of(identity), "purging")
            self.assertTrue(self.inst.store.exists(target))
            self.assertEqual(self.sql("SELECT state FROM canonical.key_inventory WHERE subject_ref = %s",
                                      (target,)), [("live",)])
        self.finish_purge(identity, states=("managed_complete",))

    def test_BK8_startup_completes_interrupted_scope_destruction(self):
        old = self.sql("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s",
                       (self.ids["scope"],))[0][0]
        keys.rotate_scope_key(self.inst.committer, self.ids["scope"])
        with mock.patch.object(self.kms, "destroy_scope_key", side_effect=crypto.KmsUnavailable):
            self.assertFalse(keys.destroy_scope_key(self.inst.committer, old)["kms_removed"])
        self.assertTrue(self.kms.has_scope_key(old))
        self.restart()
        self.assertFalse(self.kms.has_scope_key(old))


    def test_BK2_archive_copy_delays_keys_until_recorded_exit(self):
        target = self.direct("live item covered by an archive")
        self.direct("retained")
        position = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id = %s",
                            (target,))[0][0]
        copy_id, old_copy = new_id(), new_id()

        def seed(txn):
            for backup_id, at in ((copy_id, position), (old_copy, position - 1)):
                txn.insert("backup_inventory", {
                    "backup_id": backup_id, "kind": "archive", "covered_positions": Range(at, at + 1, "[)"),
                    "location": backup_id, "archive_id": backup_id, "target": new_id(), "name": backup_id,
                    "state": "current", "closure": {"closure": "closed"}, "may_exist": True,
                    "claimed_names": [backup_id], "state_at": txn.committed_at,
                    "cut_at": txn.committed_at, "current_at": txn.committed_at, "off_machine": False,
                })

        self.inst.committer.internal(seed)
        identity = self.drop([target])["deletion_id"]
        self.finish_purge(identity)
        state = self.status(identity)
        self.assertEqual(state["state"], "purged_live")
        self.assertNotIn(old_copy, {copy["copy"] for copy in state["backups"]})
        self.assertIn(copy_id, {copy["copy"] for copy in state["backups"] if copy["may_exist"]})
        self.assertEqual(self.sql("SELECT state FROM canonical.key_inventory WHERE subject_ref = %s",
                                  (target,)), [("destroy_pending",)])
        self.sql("UPDATE canonical.backup_inventory SET state = 'replaced', exit_basis = 'replaced', may_exist = false"
                 " WHERE backup_id = ANY(%s)", ([copy_id, old_copy],))
        self.finish_purge(identity, states=("managed_complete",))
        self.assertEqual(self.status(identity)["outside_notice"], deletion.OUTSIDE)
        self.assertEqual(self.sql("SELECT state, length(wrapped_key) FROM canonical.key_inventory"
                                  " WHERE subject_ref = %s", (target,)), [("destroyed", 0)])
        self.attest_outside(identity)
        self.assertEqual(self.state_of(identity), "complete")
        self.assertIsNone(self.status(identity)["outside_notice"])

    def test_BK7_deletion_log_never_holds_source_identifiers_or_bytes(self):
        marker, message_id = "private deletion fixture marker", "fixture source identity"
        direct = self.connection("cli")
        result = self.ok(direct, "capture_direct", text=marker, source_message_id=message_id, request_id=new_id())
        self.direct("safe remaining unit")
        identity = self.drop([result["result"]["revision_id"]], direct)["deletion_id"]
        self.finish_purge(identity)
        serialized = json.dumps([entry.body for entry in self.inst.logged.log.entries()])
        self.assertNotIn(marker, serialized)
        self.assertNotIn(message_id, serialized)

    def test_unused_derived_key_cleanup_clears_wraps_and_leaves_live_sentinel(self):
        scope = self.ids["scope"]
        variants = [("scope_index", scope, 42), ("scope_hub", scope, 1), ("segment", new_id(), 1)]
        allocated = {kind: new_id() for kind, _, _ in variants}
        sentinel = new_id()

        def seed(txn):
            wrapper = self.inst.committer.scope_key_ref(txn.conn, scope)
            for kind, subject, version in variants:
                txn.insert("key_inventory", {"key_id": allocated[kind], "key_version": version,
                                             "key_kind": kind, "subject_ref": subject, "wrapped_key": b"wrapped",
                                             "scope_key_ref": wrapper, "state": "retired"})
            txn.insert("key_inventory", {"key_id": sentinel, "key_version": 1, "key_kind": "segment",
                                         "subject_ref": new_id(), "wrapped_key": b"wrapped",
                                         "scope_key_ref": wrapper, "state": "live"})

        self.inst.committer.internal(seed)
        self.inst.purge.tick()
        self.assertEqual(self.sql("SELECT state, length(wrapped_key) FROM canonical.key_inventory"
                                  " WHERE key_id = ANY(%s)", (list(allocated.values()),)), [("destroyed", 0)] * 3)
        self.assertEqual(self.sql("SELECT state FROM canonical.key_inventory WHERE key_id = %s", (sentinel,)),
                         [("live",)])


    def test_ENC1k_published_segment_and_ready_marker_hold_index_key(self):
        self.put("index-key guard words")
        segment = self.build()
        self.assertIsNotNone(segment)
        match = (self.tenant, segment.scope, segment.key_version)
        key_filter = (" WHERE tenant_id = %s AND key_kind = 'scope_index'"
                      " AND subject_ref = %s AND key_version = %s")
        wrapped, = self.sql("SELECT wrapped_key FROM canonical.key_inventory" + key_filter, match)[0]
        self.addCleanup(self.sql, "UPDATE canonical.key_inventory SET state = 'live', wrapped_key = %s,"
                        " destroyed_position = NULL" + key_filter, (wrapped, *match))
        self.sql("UPDATE canonical.key_inventory SET state = 'retired'" + key_filter, match)
        key_check, = self.sql("DELETE FROM serving.e1_ready WHERE tenant_id = %s AND scope_id = %s"
                             " AND key_version = %s RETURNING key_check", match)[0]
        restore_marker = ("INSERT INTO serving.e1_ready (tenant_id, scope_id, key_version, key_check)"
                          " VALUES (%s, %s, %s, %s) ON CONFLICT (tenant_id, scope_id) DO NOTHING")
        self.addCleanup(self.sql, restore_marker, (*match, key_check))

        def assert_key_held():
            def probe(txn):
                keys.destroy_retired(txn)
                self.assertEqual(txn.conn.execute(
                    "SELECT state, length(wrapped_key) > 0 FROM canonical.key_inventory" + key_filter,
                    match).fetchone(), ("retired", True))
            self.inst.committer.internal(probe)

        assert_key_held()  # The published segment is sufficient by itself.
        self.addCleanup(self.sql, "UPDATE canonical.segment SET state = 'published' WHERE segment_id = %s",
                        (segment.identity,))
        self.sql("UPDATE canonical.segment SET state = 'retired' WHERE segment_id = %s", (segment.identity,))
        self.sql(restore_marker, (*match, key_check))
        assert_key_held()  # The real ready marker is sufficient by itself.

    def test_I131_ingestion_tombstone_distinguishes_source_revisions(self):
        self.direct("retained next to versioned source")
        source = {"principal": self.ids["owner"], "scope": self.ids["scope"],
                  "source_message_id": new_id(), "text": b"versioned source fixture"}

        def deliver(version):
            return capture.capture_direct(self.inst.committer, self.inst.store, request_id=new_id(),
                                          source_revision=version, **source)

        first = deliver("a").result["revision_id"]
        self.assertEqual(deliver("a").result["revision_id"], first)
        deletion_id = self.drop([first])["deletion_id"]
        self.finish_purge(deletion_id)
        self.assertEqual(deliver("a").result, {"error": "capture_rejected", "reason": "ingestion_identity_conflict"})
        other = deliver("b")
        self.assertEqual(other.outcome, "committed")
        self.assertNotEqual(other.result["revision_id"], first)


@unittest.skipUnless(test_restore.PG_BIN, "requires the PostgreSQL archive fixture")
class PublicationDuringPurge(DeletionFixture):
    def ways(self, store, second):
        """Every way that gives a committed text a name in a store: the files it starts with, and the call."""
        committer, ops = self.inst.committer, self.inst.logged

        def repair(revision, ref):
            unit, digest, _ = capture.parse_payload_ref(ref)
            archived = Path(self.inst.cfg.data_dir) / ("archived-" + unit)
            archived.write_bytes(self.sealed)
            self.addCleanup(archived.unlink)
            self.inst.repairs.scan(lambda: {**self.inst.payload_repairs, revision: ref})
            source = OneText("archive", {
                "tenant_id": self.tenant, "parts": {f"payloads/{unit}": digest}}, str(archived))
            with mock.patch.multiple(restore_command, _archive_source=lambda *a: source, _read_kit=lambda *a: None,
                                     require_inputs_off_scratch=lambda *a: None):
                return restore_command.repair_payloads(self.inst, archive_name="", kit_path="", recovery_key="")

        def staging_task(revision, ref):
            ops.handlers["correction"].unpublished.add(revision)
            ops.publish_waiting()
            ops.publish_waiting()                   # the next one takes a purged text off its list
            self.assertEqual(ops.handlers["correction"].unpublished, set())

        def start(revision, ref):
            return capture.recover_publishes(committer, store)

        def own_request(revision, ref):
            return capture.ensure_published(committer, store, revision)

        # name, the store that the cut is in, what the primary and the mirror hold, the call
        return (("read", store, "staged", "none", lambda revision, ref: self.call(
                    self.mcp, "expand", revision=revision, detail="full")),
                ("start", store, "staged", "none", start),
                ("staging task", store, "staged", "none", staging_task),
                ("its own request", store, "staged", "none", own_request),
                ("repair", store, "none", "none", repair),
                ("repair, over other bytes", store, "other", "none", repair),
                ("start, from the mirror", store, "none", "object", start),
                ("its own request, on the mirror", second, "object", "staged", own_request),
                ("mirror task, a staged copy", second, "object", "staged", start),
                ("mirror task, no copy", second, "object", "none", start),
                ("repair, on the mirror", second, "none", "none", repair),
                ("repair, over other bytes on the mirror", second, "none", "other", repair))

    def second(self):
        second = ObjectStore(tempfile.mkdtemp(dir=self.inst.cfg.data_dir))
        self.addCleanup(second.close)
        return second

    def test_p42r_no_lock_is_held_while_a_file_is_read_hashed_written_or_synchronized(self):
        """D4 §13.2 (F-GP42-03): a disk that hangs there stops neither a commit nor another operation. Only the final
        name is given under the commit lock."""
        committer, ops, store, second = self.inst.committer, self.inst.logged, self.inst.store, self.second()
        held, naming = [], []

        def looks(name, real):
            def looking(*args, **options):
                (naming if name in ("link", "replace") else held).append(
                    (name, committer._commit_lock._is_owned(), len(ops._lock._turns)))
                return real(*args, **options)
            return looking

        for name, cut, primary, copy, act in self.ways(store, second):
            with self.subTest(name):
                revision, ref, unit = self.text(second, primary, copy)
                held.clear()
                naming.clear()
                with mock.patch.object(mirror, "pending_copy", return_value=second if copy != "none" or cut is second
                                       else None), \
                        mock.patch.object(capture, "expire_uncommitted"), \
                        mock.patch.multiple(objectstore, **{step: looks(step, getattr(objectstore, step))
                                                            for step in ("_read_regular", "_write_all", "_digest")}), \
                        mock.patch.multiple(objectstore.os, **{step: looks(step, getattr(os, step))
                                                               for step in ("fsync", "link", "replace")}):
                    act(revision, ref)
                self.assertTrue(cut.exists(unit))
                self.assertLessEqual({"_write_all", "_digest", "fsync"}, {step for step, *_ in held})
                self.assertEqual([step for step in held if step[1:] != (False, 0)], [])
                self.assertEqual("replace" in {step for step, *_ in naming}, "over other bytes" in name)
                self.assertEqual([step for step in naming if step[1:] != (True, 0)], [])

    def test_p42r_a_mirror_that_is_switched_off_during_a_copy_gets_no_file(self):
        """D4 §14.5 (F-GP42-03): the disable does not wait for the file, and no copy is owed any more."""
        store, second = self.inst.store, self.second()
        for name, cut, primary, copy, act in self.ways(store, second):
            if cut is not second:
                continue
            with self.subTest(name):
                revision, ref, unit = self.text(second, primary, copy)
                active, link = [second], os.link

                def linking(source, target, **options):
                    try:
                        return link(source, target, **options)
                    finally:                        # the name is taken: the next step would replace the file
                        active[:] = [None]

                def writing(fd, data, write=objectstore._write_all):
                    write(fd, data)
                    if os.readlink(f"/proc/self/fd/{fd}").startswith(os.path.realpath(second.objects)):
                        if copy == "other":
                            self.enterContext(mock.patch.object(objectstore.os, "link", linking))
                        else:
                            active[:] = [None]

                with mock.patch.object(mirror, "pending_copy", lambda committer: active[0]), \
                        mock.patch.object(objectstore, "_write_all", writing):
                    act(revision, ref)
                self.assertEqual(active, [None])
                self.assertEqual(second.exists(unit), copy == "other")
                if copy == "other":
                    self.assertEqual(Path(second._committed_path(unit)).read_bytes(), b"other bytes")
                self.assertTrue(store.exists(unit))

    def test_p42r_a_text_that_leaves_the_repair_list_during_a_repair_stays_off_it(self):
        """W-79: after the kit takes its snapshot, a recheck removes another text before the kit can publish."""
        store, second = self.inst.store, self.second()
        self.enterContext(mock.patch.object(self.inst, "repairs", capture.RepairList()))
        repair = next(act for name, *_, act in self.ways(store, second) if name == "repair")
        revision, ref, unit = self.text(second, "none", "none")
        other = self.direct("Synthetic text that can be read again " + new_id())
        (other_ref,), = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (other,))
        self.inst.repairs.scan(lambda: {other: other_ref})
        owner = self.connection("cli")
        read_part = archive.Validated.read_part

        def during(source, name):
            if name == f"payloads/{unit}":
                self.assertEqual(self.inst.payload_repairs, {revision: ref, other: other_ref})
                rechecks.submit(self.inst.recheck_repairs).result(15)
                self.assertEqual(self.inst.payload_repairs, {revision: ref})
                self.assertEqual(self.ok(owner, "status")["payload_repairs"],
                                 [{"revision_id": revision, "state": "payload_unavailable"}])
            return read_part(source, name)

        with ThreadPoolExecutor(max_workers=1) as rechecks, mock.patch.object(archive.Validated, "read_part", during):
            self.assertEqual(repair(revision, ref), {"repaired": 1})
        self.assertEqual(self.inst.payload_repairs, {})
        self.assertEqual(self.ok(owner, "status")["payload_repairs"], [])

    def test_p42r2_recovery_cannot_finish_from_an_older_secondary_generation(self):
        store, second = self.inst.store, self.second()
        revision, ref, unit = self.text(second, "none", "object")
        replica = SimpleNamespace(active=True, mirror=second, mirror_epoch=0)
        original = objectstore._write_all

        def resumed(fd, data):
            original(fd, data)
            replica.mirror_epoch += 1       # disable and re-enable the same bound store

        with mock.patch.object(self.inst.committer, "replica", replica), \
                mock.patch.object(objectstore, "_write_all", resumed):
            missing = capture.recover_publishes(self.inst.committer, store)
        _, digest, _ = capture.parse_payload_ref(ref)
        self.addCleanup(store.put, unit, digest, self.sealed)
        self.assertEqual(missing.get(revision), ref)
        self.assertFalse(store.exists(unit))
        self.assertTrue(second.exists(unit))

    def test_p42r2_retired_mirror_preflight_cannot_refuse_capture(self):
        store, second = self.inst.store, self.second()
        revision, _, _ = self.text(second, "object", "staged")
        replica = SimpleNamespace(active=True, mirror=second, mirror_epoch=0)

        def unable(*args, **kwargs):
            replica.active = False
            raise OSError(5, "synthetic")

        with mock.patch.object(self.inst.committer, "replica", replica), \
                mock.patch.object(second, "make_durable", unable):
            capture.ensure_published(self.inst.committer, store, revision)

    def test_p42r2_a_newer_owner_repair_wins_over_a_recovery_scan(self):
        inst, second = self.inst, self.second()
        revision, ref, unit = self.text(second, "none", "none")
        recover = capture.recover_publishes
        if hasattr(inst, "repairs"):
            inst.repairs.scan(lambda: {revision: ref})
        else:
            inst.payload_repairs[revision] = ref
        unit, digest, _ = capture.parse_payload_ref(ref)
        saved = Path(inst.cfg.data_dir) / ("archived-" + unit)
        saved.write_bytes(self.sealed)
        self.addCleanup(saved.unlink)
        source = OneText("archive", {
            "tenant_id": self.tenant, "parts": {f"payloads/{unit}": digest}}, str(saved))

        def scan(*args, **kwargs):
            missing = recover(*args, **kwargs)
            self.assertEqual(missing.get(revision), ref)
            with mock.patch.multiple(restore_command, _archive_source=lambda *a: source, _read_kit=lambda *a: None,
                                     require_inputs_off_scratch=lambda *a: None):
                self.assertEqual(restore_command.repair_payloads(
                    inst, archive_name="", kit_path="", recovery_key=""), {"repaired": 1})
            return missing

        with mock.patch.object(capture, "recover_publishes", scan):
            inst.recover_payloads()
        self.assertTrue(inst.store.exists(unit))
        self.assertNotIn(revision, inst.payload_repairs)

    def test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when(self):
        inst, committer, second = self.inst, self.inst.committer, self.second()
        revision = self.direct("Synthetic mirrored text " + new_id())
        window, recorded = [(None, None, None)], []
        core = replica.Core(None, None, None, mirror=second)
        core.active = core.kms_ready = True

        def check(*args, **kwargs):
            self.assertFalse(committer._commit_lock._is_owned())
            return "core_synchronized"

        core.status = check
        self.enterContext(mock.patch.object(inst, "replica", core))
        self.enterContext(mock.patch.object(committer, "replica", core))
        self.enterContext(mock.patch.object(inst, "_recover_payloads", False))
        self.enterContext(mock.patch.object(inst, "_mirror_history", deque()))
        self.enterContext(mock.patch.object(inst.logged, "retry_replica"))
        self.enterContext(mock.patch.object(daemon, "custody_window", lambda *args: window[0]))
        self.enterContext(mock.patch.object(backup, "current_config", return_value={"replica_enabled": True, "targets": []}))
        def record(*args, **options):
            if options["verify"]():
                recorded.append(1)
                return True
            return False

        self.enterContext(mock.patch.object(purge, "resynchronized", record))

        def shown(**options):
            with mock.patch.object(second, "make_durable", side_effect=AssertionError("read")), \
                    mock.patch.object(second, "has_copy", side_effect=AssertionError("read")), \
                    psycopg.connect(inst.core_conninfo, autocommit=True) as conn:
                return inst.protection(conn, **options)

        self.assertNotIn("replica_observation", shown())
        inst.retry_replica()
        at_before_refresh = daemon.datetime.now(daemon.timezone.utc)
        binding, disabled, position, began, ended, checked = inst._mirror_history[-1][1]
        inst._record_mirror((binding, disabled, position, began, daemon.datetime.now(daemon.timezone.utc), checked))
        earlier_view = shown(now=at_before_refresh)
        self.assertEqual(earlier_view["would_lose"]["row"], "replica")
        self.assertEqual(earlier_view["replica_observation"]["checked_at"], ended.isoformat())
        self.assertIsNone(earlier_view["l0_line"])
        second.remove(revision)
        state = shown()
        self.assertEqual(state["would_lose"]["row"], "replica")
        self.assertTrue(state["replica_synchronized"])
        observed = state["replica_observation"]
        self.assertEqual(observed["state"], "verified")
        self.assertGreaterEqual(state["mirror_seen_seconds_ago"], 0)
        self.assertIn(observed["checked_at"], state["would_lose"]["text"])
        self.assertIsNone(state["l0_line"])
        self.assertGreaterEqual(state["replica_core_checked_position"], observed["position"])
        self.assertIn("replica_core_checked_at", state)
        earlier = daemon.datetime.fromisoformat(observed["started_at"])
        self.assertFalse(shown(now=earlier)["replica_synchronized"])
        with mock.patch.object(capture, "recover_publishes", return_value={}):
            inst.retry_replica()
        self.assertEqual(shown()["replica_observation"]["state"], "incomplete")
        inst.retry_replica()
        self.assertEqual(shown()["replica_observation"]["state"], "verified")
        self.assertEqual(recorded, [1, 1])
        at = daemon.datetime.now(daemon.timezone.utc)
        with mock.patch.object(inst.logged.log, "_uncertain", True):
            self.assertEqual(shown(now=at)["would_lose"]["row"], "none")

        def failed_after_another_check(*args):
            binding, disabled, position, began, _, verified = inst._mirror_history[-1][1]
            inst._record_mirror((binding, disabled, position, began, daemon.datetime.now(daemon.timezone.utc), verified))
            return "resynchronizing"

        with mock.patch.object(core, "status", side_effect=failed_after_another_check):
            self.assertEqual(shown()["would_lose"]["row"], "none")
        self.assertEqual(shown(now=daemon.datetime.now(daemon.timezone.utc))["would_lose"]["row"], "none")
        self.assertEqual(shown(now=at)["would_lose"]["row"], "replica")
        inst.retry_replica()
        window[0] = (5, None, None)
        self.assertNotIn("replica_observation", shown())
        check_file = second.make_durable

        def disabled_meanwhile(*args, **kwargs):
            window[0] = (9, None, None)
            self.assertFalse(committer._commit_lock._is_owned())
            return check_file(*args, **kwargs)

        with mock.patch.object(second, "make_durable", disabled_meanwhile):
            inst.retry_replica()
        self.assertNotIn("replica_observation", shown())
        self.assertEqual(recorded, [1, 1, 1])
        listed = mirror.live_references

        def deleted_since(*args):
            gone = new_id()
            return [*listed(*args), (gone, f"{gone}:{'0' * 64}:{new_id()}")]

        with mock.patch.object(mirror, "live_references", deleted_since):
            inst.retry_replica()
        self.assertEqual(shown()["replica_observation"]["state"], "verified")
        with mock.patch.object(inst.logged, "retry_replica", side_effect=OSError), self.assertRaises(OSError):
            inst.retry_replica()
        self.assertEqual(shown(now=daemon.datetime.now(daemon.timezone.utc))["would_lose"]["row"], "none")
        self.assertIsNone(inst._mirror_history[-1][1])

    def test_T178_a_replica_that_stops_counting_warns_in_the_status_at_once_and_on_L0_after_five_minutes(self):
        """BK-6, T178 and C-14.5-17 with Amendment 26 (D-237): core §12.7. The clock counts sleep."""
        inst, committer, second = self.inst, self.inst.committer, self.second()
        self.direct("Synthetic mirrored text " + new_id())

        def standby():
            core = replica.Core(None, None, None, mirror=second)
            core.active = core.kms_ready = True
            core.status = mock.Mock(return_value="core_synchronized")
            core.transaction = lambda conn, tenant, **options: conn.transaction()       # a commit needs no standby here
            return core

        core, owner, clock = standby(), self.connection("cli"), mock.Mock(return_value=1000.0)
        self.enterContext(mock.patch.object(process, "elapsed", clock))
        for place, name, value in (
                (inst, "replica", core), (committer, "replica", core), (committer, "replica_protection", inst.protection),
                (inst, "_recover_payloads", False), (inst, "_mirror_history", deque()), (inst, "_replica_counted", (None, 0)),
                (inst.logged, "retry_replica", lambda: None),
                (purge, "resynchronized", lambda *args, verify, **options: verify())):
            self.enterContext(mock.patch.object(place, name, value))
        warned = {"no_verified_off_machine_copy": "no verified off-machine archive",
                  "could_not_check": "protection could not be checked"}

        def shown(on_status, on_l0, found="no_verified_off_machine_copy"):
            look = backup._archive_status

            def archives(*args):
                return {**look(*args), "warnings": {found}}

            with mock.patch.object(backup, "current_config", return_value={"replica_enabled": True, "targets": []}), \
                    mock.patch.object(backup, "_archive_status", archives):
                state = self.ok(owner, "status")["protection"]
                page = json.loads(self.ok(owner, "get_overview", level="L0", detail="index")["result"])
            line = f"Backup: {warned[found]}; see upms backup status"
            self.assertEqual(state["warnings"], [found] if on_status else [])
            self.assertEqual((page.get("backup_warning"), state["l0_line"]), (line if on_l0 else None,) * 2)

        def stops():
            core.status.return_value = "resynchronizing"
            inst.retry_replica()

        for found in warned:
            with self.subTest("it never counted in this run", found=found):
                shown(True, True, found)
        inst.retry_replica()
        shown(False, False)
        clock.return_value += 4000
        shown(True, True)                                      # the last completed check aged out
        inst.retry_replica()                                    # a new completed check earns credit
        shown(False, False)
        stops()
        for after, on_l0 in ((0, False), (299.9, False), (300, True)):      # by the clock, and no matter who waited
            clock.return_value = 5000 + after
            for found in warned:
                with self.subTest("it stopped", after=after, found=found):
                    shown(True, on_l0, found)
        core.status.return_value = "core_synchronized"
        inst.retry_replica()
        shown(False, False)
        stops()
        clock.return_value += 200
        core.status.return_value = "core_synchronized"
        inst.retry_replica()                                    # back in time: a new five minutes
        stops()
        clock.return_value += 200
        shown(True, False)
        with self.subTest("the clock cannot be read"):
            clock.return_value, before = float("inf"), clock.return_value
            shown(True, True)
            clock.return_value = before
        with self.subTest("another replica is enabled"):
            other = standby()
            other.status.return_value = "resynchronizing"
            with mock.patch.object(inst, "replica", other), mock.patch.object(committer, "replica", other):
                shown(True, True)
        shown(True, False)
        with self.subTest("the next run of the service"):
            following = daemon.Instance(self.cfg, core_conninfo=self.core_dsn, kms=self.kms, sizer=self.sizer)
            try:
                with mock.patch.object(inst, "_replica_counted", following._replica_counted):
                    shown(True, True)
            finally:
                following.store.close()
        with self.subTest("the checks go on, and the log conflicts"):
            core.status.return_value = "core_synchronized"
            inst.retry_replica()
            shown(False, False)
            core.log_conflicted = True
            clock.return_value += 300
            inst.retry_replica()
            shown(True, True)

    def test_p42r4_failed_live_check_never_uses_commit_lock(self):
        inst, committer, second = self.inst, self.inst.committer, self.second()
        self.text(second, "object", "object")
        core = replica.Core(None, None, None, mirror=second)
        core.active = core.kms_ready = True
        core.status = mock.Mock(return_value="core_synchronized")
        with mock.patch.object(inst, "replica", core), mock.patch.object(committer, "replica", core), \
                mock.patch.object(inst, "_recover_payloads", False), mock.patch.object(inst.logged, "retry_replica"), \
                mock.patch.object(backup, "current_config", return_value={"replica_enabled": True, "targets": []}):
            inst.retry_replica()
            core.status.return_value = "resynchronizing"
            refuse_lock = mock.MagicMock()
            refuse_lock.__enter__.side_effect = AssertionError("status tried to join a stalled commit")
            with mock.patch.object(committer, "_commit_lock", refuse_lock), \
                    psycopg.connect(inst.core_conninfo, autocommit=True) as conn:
                self.assertEqual(inst.protection(conn)["would_lose"]["row"], "none")
                self.assertEqual(inst.protection(conn, now=daemon.datetime.now(daemon.timezone.utc))
                                 ["would_lose"]["row"], "none")

    def test_outage_shows_at_once_after_the_clock_went_back(self):
        inst, committer, second = self.inst, self.inst.committer, self.second()
        self.text(second, "object", "object")
        core = replica.Core(None, None, None, mirror=second)
        core.active = core.kms_ready = True
        core.status = mock.Mock(return_value="core_synchronized")
        with mock.patch.object(inst, "replica", core), mock.patch.object(committer, "replica", core), \
                mock.patch.object(inst, "_recover_payloads", False), mock.patch.object(inst.logged, "retry_replica"), \
                mock.patch.object(backup, "current_config", return_value={"replica_enabled": True, "targets": []}), \
                psycopg.connect(inst.core_conninfo, autocommit=True) as conn:
            def row():
                return inst.protection(conn, now=daemon.datetime.now(daemon.timezone.utc))["would_lose"]["row"]

            inst.retry_replica()
            when, good = inst._mirror_history[-1]
            later = when + daemon.timedelta(hours=1)
            for outage in ("recorded", "seen by status"):
                with self.subTest(outage):
                    inst._mirror_history = deque([(when, good), (later, good)])
                    self.assertEqual(row(), "replica")
                    if outage == "recorded":
                        inst._record_mirror()
                    else:
                        core.status.return_value = "resynchronizing"
                        self.assertEqual(inst.protection(conn)["would_lose"]["row"], "none")
                        core.status.return_value = "core_synchronized"
                    self.assertEqual(row(), "none")

    def test_p42r4_failed_status_fences_the_first_check_still_running(self):
        inst, committer, second = self.inst, self.inst.committer, self.second()
        self.text(second, "object", "object")
        core = replica.Core(None, None, None, mirror=second)
        core.active = core.kms_ready = True
        core.status = mock.Mock(return_value="core_synchronized")

        def fail_before_recording(*args, **kwargs):
            with mock.patch.object(core, "status", return_value="resynchronizing"), \
                    psycopg.connect(inst.core_conninfo, autocommit=True) as conn:
                self.assertEqual(inst.protection(conn)["would_lose"]["row"], "none")
            return True

        with mock.patch.object(inst, "replica", core), mock.patch.object(committer, "replica", core), \
                mock.patch.object(inst, "_recover_payloads", False), mock.patch.object(inst.logged, "retry_replica"), \
                mock.patch.object(inst, "_mirror_history", deque(), create=True), \
                mock.patch.object(backup, "current_config", return_value={"replica_enabled": True, "targets": []}), \
                mock.patch.object(mirror, "current", return_value=True), \
                mock.patch.object(purge, "resynchronized", side_effect=fail_before_recording):
            inst.retry_replica()
            with psycopg.connect(inst.core_conninfo, autocommit=True) as conn:
                self.assertEqual(inst.protection(conn, now=daemon.datetime.now(daemon.timezone.utc))
                                 ["would_lose"]["row"], "none")

    def test_p42r3_resync_counts_under_steady_commits_and_preserves_disabled_copy(self):
        inst, committer, second = self.inst, self.inst.committer, self.second()
        revision, _, unit = self.text(second, "object", "object")
        core = replica.Core(None, None, None, mirror=second)
        core.active = True
        core.locally_ready = lambda log: True

        def advance(*args, **kwargs):
            self.assertFalse(committer._commit_lock._is_owned())
            self.sql("UPDATE upms_meta.tenant SET last_position = last_position + 1 WHERE tenant_id = %s",
                     (self.tenant,))
            return "core_synchronized"

        core.status = advance
        with mock.patch.object(inst, "replica", core), mock.patch.object(committer, "replica", core), \
                mock.patch.object(inst, "_recover_payloads", False), mock.patch.object(inst.logged, "retry_replica"), \
                mock.patch.object(purge, "resynchronized", return_value=True) as record:
            for count in range(1, 4):
                (position,), = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s", (self.tenant,))
                inst.retry_replica()
                self.assertEqual(record.call_count, count)
                self.assertEqual(record.call_args.kwargs["through"], position)
                self.assertEqual(inst._mirror_history[-1][1][2], position)
                self.assertTrue(inst._mirror_history[-1][1][-1])

            def disable(*args):
                core.active = False
                return False

            with mock.patch.object(mirror, "current", disable), \
                    mock.patch.object(mirror, "tombstones", return_value={revision}):
                inst.retry_replica()
            self.assertTrue(second.exists(unit))
            self.assertEqual(record.call_count, 3)

    def test_p42r3_mirror_cleanup_finds_residue_outside_short_lock_batches(self):
        inst, committer, second = self.inst, self.inst.committer, self.second()
        core = replica.Core(None, None, None, mirror=second)
        core.active = True
        core.locally_ready = lambda log: True
        core.status = lambda *args, **kwargs: "core_synchronized"
        tombstones = sorted(new_id() for _ in range(70))
        residues = set(tombstones[:65:2])
        batches = []

        def has_copy(units):
            self.assertFalse(committer._commit_lock._is_owned())
            return bool(residues.intersection(units))

        def remove(store, units, *, admit):
            self.assertIs(store, second)
            self.assertFalse(committer._commit_lock._is_owned())
            with admit():
                self.assertTrue(committer._commit_lock._is_owned())
            batches.append(units)

        with mock.patch.object(inst, "replica", core), mock.patch.object(committer, "replica", core), \
                mock.patch.object(inst, "_recover_payloads", False), mock.patch.object(inst.logged, "retry_replica"), \
                mock.patch.object(capture, "recover_publishes", return_value={}), \
                mock.patch.object(mirror, "current", side_effect=[False, True]), \
                mock.patch.object(mirror, "tombstones", return_value=tombstones), \
                mock.patch.object(second, "has_copy", has_copy), mock.patch.object(mirror, "purge", remove):
            inst.retry_replica()
        self.assertEqual(set().union(*batches), residues)
        self.assertEqual(len(batches), 3)
        self.assertLessEqual(max(map(len, batches)), 32)

    def test_p42r2_io_during_payload_lookup_and_reread_is_typed(self):
        revision, ref, unit = self.text(self.second(), "object", "none")
        store = self.inst.store
        missing = objectstore.ObjectUnavailable(unit, "missing")
        io_error = OSError(5, "synthetic disk failure")
        for errors in ([io_error], [missing, io_error]):
            with self.subTest(reread=len(errors) == 2), mock.patch.object(store, "get", side_effect=errors), \
                    self.assertRaises(UpmsError) as error:
                reads._text(self.inst.committer, store, SimpleNamespace(payload_ref=ref, opening=None))
            self.assertEqual(error.exception.to_dict(), {"error": "payload_unavailable", "reason": "payload_io"})

    def test_p42r2_kit_read_and_store_write_faults_keep_their_refusal_types(self):
        inst, second = self.inst, self.second()
        revision, ref, unit = self.text(second, "none", "none")
        _, digest, _ = capture.parse_payload_ref(ref)
        saved = Path(inst.cfg.data_dir) / ("archived-" + unit)
        saved.write_bytes(self.sealed)
        self.addCleanup(saved.unlink)
        if hasattr(inst, "repairs"):
            inst.repairs.scan(lambda: {revision: ref})
        else:
            inst.payload_repairs[revision] = ref
        source = OneText("archive", {
            "tenant_id": self.tenant, "parts": {f"payloads/{unit}": digest}}, str(saved))
        with mock.patch.multiple(restore_command, _archive_source=lambda *a: source, _read_kit=lambda *a: None,
                                 require_inputs_off_scratch=lambda *a: None):
            for target, method, code, reason in (
                    (source, "open_part", "archive_failed", "verification_failed"),
                    (inst.store, "put", "payload_unavailable", "payload_io"),
                    (inst.store, "remove_staged", "payload_unavailable", "payload_io")):
                with self.subTest(method), mock.patch.object(target, method, side_effect=OSError(5, "synthetic")), \
                        self.assertRaises(UpmsError) as error:
                    restore_command.repair_payloads(inst, archive_name="", kit_path="", recovery_key="")
                self.assertEqual((error.exception.code, error.exception.fields["reason"]), (code, reason))
                self.assertIn(revision, inst.payload_repairs)

    def test_p42r_a_text_that_is_purged_during_its_publication_does_not_come_back(self):
        """D4 §§8.2, 12.6, 14.3 (F-P42R-01). The file waits before it has any name, or after its bytes are written. The
        deletion commits without waiting for it. For an expand reader, confirmation waits for clearance.
        Purge leaves nothing that a later step could bring back (F-GP42-03)."""
        for _ in range(4):
            self.direct("Synthetic note " + new_id())
        store, second = self.inst.store, self.second()
        with ThreadPoolExecutor(1) as other:
            for name, cut, primary, copy, act in self.ways(store, second):
                for place in ("no name", "written"):
                    with self.subTest(name, waits=place):
                        self.cut_by_a_deletion(other, second, cut, primary, copy, act, place, reading=name == "read")

    def text(self, second, primary, copy):
        """A committed text whose file is, in either store, in its place, only staged, absent, or has other bytes."""
        store, revision = self.inst.store, self.direct("Synthetic target " + new_id())
        (ref,), = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (revision,))
        unit, digest, run = capture.parse_payload_ref(ref)
        self.sealed = store.get(unit, digest)
        for target, state in ((store, primary), (second, copy)):
            if state != "object":
                target.remove(unit)
            if state == "other" or state == "object" and target is second:
                target.publish(target.stage(run, unit, self.sealed if state == "object" else b"other bytes"))
            elif state == "staged":
                target.stage(run, unit, self.sealed)
        return revision, ref, unit

    def cut_by_a_deletion(self, other, second, cut, primary, copy, act, place, *, reading):
        store, mirrored = self.inst.store, cut is second or copy != "none"
        revision, ref, unit = self.text(second, primary, copy)
        waiting, go, worker, late = threading.Event(), threading.Event(), [], []
        named, write = objectstore.secrets.token_hex, objectstore._write_all
        if reading:
            token, _, _ = self.preview([revision])
            request = new_id()

        def wait():
            if threading.get_ident() in worker and not waiting.is_set():
                waiting.set()
                go.wait(30)

        def naming(size):                           # the bytes are read, and get their first name next
            if place == "no name":
                wait()
            return named(size)

        def writing(fd, data):
            path = os.readlink(f"/proc/self/fd/{fd}")
            if go.is_set() and unit in path:
                late.append(path)
            write(fd, data)
            if place == "written" and path.startswith(os.path.realpath(cut.objects)):
                wait()

        def publication():
            worker.append(threading.get_ident())
            try:
                return act(revision, ref)
            except UpmsError as error:
                return error

        def purge_files(identity):
            for _ in range(32):
                if not self.sql("SELECT 1 FROM canonical.event WHERE revision_id = %s", (revision,)):
                    return identity
                self.inst.purge.tick()
            self.fail(f"not purged: {self.state_of(identity)}")

        def purge():
            if not reading:
                return purge_files(self.drop([revision])["deletion_id"])
            pending = self.call(self.connection("cli"), "delete_confirm", confirmation_token=token, request_id=request)
            self.assertEqual(pending, {"id": 7, "error": "barrier_deadline_failed"})
            self.assertEqual(self.sql("SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                      (revision,)), [(1,)])
            identity, = self.sql("SELECT deletion_id FROM canonical.deletion WHERE target_revisions ? %s",
                                 (revision,))[0]
            return identity

        with mock.patch.object(mirror, "pending_copy", return_value=second if mirrored else None), \
                mock.patch.object(objectstore.secrets, "token_hex", naming), \
                mock.patch.object(objectstore, "_write_all", writing):
            job = other.submit(publication)
            self.assertTrue(waiting.wait(20), "the case does not reach the file")
            with ThreadPoolExecutor(1) as deleting:
                try:
                    deletion_done = deleting.submit(purge)
                    identity = deletion_done.result(20)
                    if "repair" in act.__name__:
                        self.assertIn(self.state_of(identity), ("purging", "purged_live"))
                finally:
                    go.set()
            outcome = job.result(30)
        if reading:
            confirmed = self.envelope(self.confirm(token, request=request))
            self.assertIsNone(confirmed["error"])
            self.assertEqual(confirmed["result"]["deletion_id"], identity)
            purge_files(identity)
        if isinstance(outcome, dict):               # nothing to repair, and nothing was repaired
            self.assertNotIn(revision, outcome)
            self.assertEqual(outcome.get("repaired", 0), 0)
        self.assertEqual(late, [], "a purged text is written again")
        (key,), = self.sql("SELECT state FROM canonical.key_inventory WHERE subject_ref = %s"
                           " AND key_kind = 'unit_data'", (revision,))
        self.assertIn(key, ("destroy_pending", "destroyed"))
        names = [name for target in (store, second) for _, _, files in os.walk(target.root)
                 for name in files if unit in name]
        self.assertEqual(names, [], f"a purged text is in a store again; its key is {key}")


def _commit_archive_barrier_then_die(conninfo, tenant, keys_path, log_path, objects, owner, preview, scope):
    from upms import recovery_log
    from upms.committer import Committer, derive_request_key
    from .test_backup import LOG_KEY

    kms = crypto.LocalKeyStore(keys_path, create=False)
    c = Committer(conninfo, tenant, kms, derive_request_key(LOG_KEY))
    c.acquire()
    c.predecessor = None            # the test process stands for a daemon that has ended
    log = recovery_log.RecoveryLog(LOG_KEY, recovery_log.FileLogCopy.open_local(log_path), None)
    seal = Txn.seal

    def hold_cancellation(txn, subject, scope_id, purpose, value):
        if purpose == "result" and isinstance(value, dict) and value.get("status") == "cancelled":
            raise crypto.KmsUnavailable()
        return seal(txn, subject, scope_id, purpose, value)

    with closing(ObjectStore(objects)) as store, mock.patch.object(Txn, "seal", hold_cancellation):
        ops = LoggedOperations(c, log, restore.handlers(tenant, committer=c, store=store))
        result = ops.run(principal=owner, request_id=new_id(), operation="deletion_barrier",
                         args={"preview_id": preview, "scope_id": scope, "actor_session": None})
        deletion.finish(ops, result.result["deletion_id"])
        os.kill(os.getpid(), signal.SIGKILL)


class ReplayDeletion(test_restore.RestoreCase):
    def archive_preview(self, target):
        scope = self.ids["scope"]
        caller = authz.Caller(self.owner)
        draft = deletion.preview(self.committer, caller, scope, new_id(), {"targets": [target]})
        out = deletion.preview_page(delivery.Delivery(self.committer, refsize.StandInTokens()), os.urandom(32),
                                    caller, scope, new_id(), str(os.getpid()), {}, "delete_preview",
                                    draft.result_id)
        release.begin_send(self.committer, out.right_id)
        release.end_send(self.committer, out.right_id)
        return draft.result_id

    def archive_deletion(self, target):
        ops = LoggedOperations(self.committer, self.log,
                               restore.handlers(self.tenant, committer=self.committer, store=self.store))
        preview = ReplayDeletion.archive_preview(self, target)
        confirmed = ops.run(principal=self.owner, request_id=new_id(), operation="deletion_barrier",
                            args={"preview_id": preview, "scope_id": self.ids["scope"], "actor_session": None})
        self.assertEqual(confirmed.outcome, "committed")
        identity = confirmed.result["deletion_id"]
        deletion.finish(ops, identity)
        return ops, identity

    def test_W66_barrier_can_pass_archive_copy_waiting_for_sealing(self):
        target = capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                        scope=self.ids["scope"], text=b"W66 barrier behind an archive").result["revision_id"]
        seal = Txn.seal

        def hold_archive(txn, subject, scope, purpose, value):
            if purpose == "result" and isinstance(value, dict) and "backup_id" in value:
                raise crypto.KmsUnavailable()
            return seal(txn, subject, scope, purpose, value)

        archive_id = archive.new_archive_id()
        now = backup._now()
        with mock.patch.object(Txn, "seal", hold_archive):
            with self.assertRaises(UpmsError) as refused:
                self.writer().record(archive_id=archive_id, target_id=self.target["target_id"],
                                     name=archive.archive_name(self.instance, now, archive_id),
                                     cut=0, cut_at=now.isoformat(), closure={"closure": "unknown"},
                                     state="staged", prior_state=None, may_exist=False, claimed=[], off_machine=False)
            self.assertEqual(refused.exception.fields["reason"], "kms")
            position = self.log.head
            ops, identity = self.archive_deletion(target)
            self.assertNotIn(position, self.log.resolved())
            self.assertNotIn(archive_id, [copy["archive_id"] for copy in self.writer().copies()])
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion WHERE deletion_id = %s",
                                      (identity,)), [(1,)])
        ops.resolve_unresolved()
        self.assertEqual(self.log.resolved()[position].body["kind"], "commit")

    def test_RP47_restored_marker_seals_the_original_receipt(self):
        target = capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                        scope=self.ids["scope"], text=b"RP47 deferred receipt").result["revision_id"]
        seal = Txn.seal

        def hold(txn, subject, scope, purpose, value):
            if purpose == "result" and value.get("status") == "requested":
                raise crypto.KmsUnavailable()
            return seal(txn, subject, scope, purpose, value)

        with mock.patch.object(Txn, "seal", hold):
            original, identity = self.archive_deletion(target)
        [(result_id,)] = self.sql(
            "SELECT i.result_ref FROM canonical.idempotency i JOIN canonical.deletion d"
            " ON d.tenant_id = i.tenant_id AND d.log_position = i.log_position WHERE d.deletion_id = %s",
            (identity,))
        path = self.archive_cls()
        frames = self.log.local.raw()
        for intact in (True, False):
            with self.subTest(intact=intact):
                loaded = self.restore(path, surviving=frames if intact else None, in_place=intact)
                committer, _, _, ops = self.opened(loaded)
                conn = committer._connection()
                query = "SELECT deletion_receipt, sealed IS NOT NULL FROM canonical.result_record WHERE result_id = %s"
                self.assertEqual(conn.execute(query, (result_id,)).fetchone(), (True, False))
                deletion.seal_pending_receipt(ops, result_id)
                self.assertEqual(conn.execute(query, (result_id,)).fetchone(), (None, True))
                self.assertEqual(committer.open_result(conn, result_id), {"deletion_id": identity, "status": "requested"})
        deletion.seal_pending_receipt(original, result_id)

    def test_W66_archive_cut_restores_later_barrier_and_holds_earlier_cancellation(self):
        def capture_target(text):
            return capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                          scope=self.ids["scope"], text=text).result["revision_id"]

        target = capture_target(b"W66 archivable target")
        other = capture_target(b"W66 scheduled independently")
        scope = self.ids["scope"]
        ops = LoggedOperations(self.committer, self.log,
                               restore.handlers(self.tenant, committer=self.committer, store=self.store))
        caller = authz.Caller(self.owner)
        [logical], = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (other,))
        draft = deletion.preview(self.committer, caller, scope, new_id(),
                                 {"targets": {"plan": {"logical_id": logical}}})
        out = deletion.preview_page(delivery.Delivery(self.committer, refsize.StandInTokens()), os.urandom(32),
                                    caller, scope, new_id(), str(os.getpid()), {}, "delete_preview",
                                    draft.result_id)
        release.begin_send(self.committer, out.right_id)
        release.end_send(self.committer, out.right_id)
        schedule = ops.run(principal=self.owner, request_id=new_id(), operation="deletion_schedule",
                           args={"preview_id": draft.result_id, "scope_id": scope, "actor_session": None})
        path = self.archive_cls()

        def hold_cancellation(txn, subject, scope_id, purpose, value):
            if purpose == "result" and isinstance(value, dict) and value.get("status") == "cancelled":
                raise crypto.KmsUnavailable()
            return seal(txn, subject, scope_id, purpose, value)

        seal = Txn.seal
        with mock.patch.object(Txn, "seal", hold_cancellation):
            with self.assertRaises(UpmsError) as refusal:
                ops.run(principal=self.owner, request_id=new_id(), operation="deletion_cancel",
                        args={"deletion_id": schedule.result["deletion_id"], "actor_session": None})
            self.assertEqual(refusal.exception.fields["reason"], "kms")
            cancellation_position = self.log.head
            preview = self.archive_preview(target)
            self.committer.close()
            try:
                script = ("import sys; from tests.test_deletion import _commit_archive_barrier_then_die; "
                          "_commit_archive_barrier_then_die(*sys.argv[1:])")
                result = subprocess.run([sys.executable, "-c", script, self.core_dsn, self.tenant,
                                         os.path.join(self.keydir, "scope_keys.json"), self.log.local.path,
                                         os.path.join(self.tmp, "objects"), self.owner, preview, scope],
                                        capture_output=True, text=True, timeout=35)
                self.assertEqual(result.returncode, -signal.SIGKILL, result.stderr)
            finally:
                self.committer.acquire()
                self.log._reload()
            (identity, barrier), = self.sql("SELECT deletion_id, log_position FROM canonical.deletion"
                                            " WHERE target_revisions ? %s", (target,))
            self.assertEqual(self.log.resolved()[barrier].body["kind"], "commit")
            self.assertNotIn(cancellation_position, self.log.resolved())
            controller = purge.Controller(ops, IndexJobs(self.committer, self.store), self.store)
            with reads.read_snapshot(self.core_dsn) as conn:
                row = deletion._row(conn, self.tenant, identity)
                inventory, _, _ = deletion._copies(conn, self.tenant, row)
            self.assertTrue(any(copy["kind"] == "archive" and copy["exit_basis"] is None for copy in inventory))
            frames = self.log.local.raw()
            for _ in range(12):
                controller.tick()
            self.assertEqual(self.sql("SELECT state FROM canonical.deletion WHERE deletion_id = %s", (identity,)),
                             [("purged_live",)])
            with reads.read_snapshot(self.core_dsn) as conn:
                inventory, _, _ = deletion._copies(conn, self.tenant, deletion._row(conn, self.tenant, identity))
            self.assertTrue(any(copy["kind"] == "archive" and copy["exit_basis"] is None for copy in inventory))

        loaded = self.restore(path, surviving=frames, in_place=True)
        _, _, _, restored_ops = self.opened(loaded)
        self.assertIn(cancellation_position, restored_ops.unresolved)
        self.assertEqual(self.q(loaded["core"], "SELECT count(*) FROM canonical.tombstone"
                                               " WHERE logical_or_revision_id = %s", (target,)), [(1,)])
        # The restored copy intentionally holds the cancellation. Settle the
        # original, whose writer and log are shared by later tests in this class.
        ops.resolve_unresolved()
        self.assertEqual(self.log.resolved()[cancellation_position].body["kind"], "commit")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.outbox WHERE event_kind = 'deletion_barrier'"
                                  " AND refs ? %s", (identity,)), [(1,)])

    def test_BK1_I131_replay_blocks_ingestion_even_when_original_is_after_cut(self):
        path = self.archive_cls()
        original = {"principal": self.owner, "scope": self.ids["scope"],
                    "source_message_id": new_id(), "text": b"post-cut transient payload"}
        captured = capture.capture_direct(self.committer, self.store, request_id=new_id(), **original)
        target = captured.result["revision_id"]
        self.archive_deletion(target)
        frames = b"".join(self.log.local.frames())
        loaded = self.restore(path, surviving=frames)
        committer, _, _, _ = self.opened(loaded)
        store = ObjectStore(restore.Places(loaded["data"]).objects)
        self.addCleanup(store.close)
        self.assertFalse(store.exists(target))
        self.assertEqual(self.q(loaded["core"], "SELECT 1 FROM canonical.tombstone"
                                              " WHERE logical_or_revision_id = %s", (target,)), [(1,)])
        observed = capture.capture_direct(committer, store, request_id=new_id(), **original)
        self.assertEqual(observed.result, {"error": "capture_rejected", "reason": "ingestion_identity_conflict"})

    def test_W90_R3_a_cut_between_the_barrier_and_the_purge_restores_no_reading_of_the_deleted(self):
        """The cut already holds a blocked unit. A proved and an unproved restore both keep it refused. Where the log that
        is left does not have the removal, the owner is told of the interval before the instance opens."""
        def kept(text):
            return capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                          scope=self.ids["scope"], text=text).result["revision_id"]

        target, note = kept(b"blocked but not purged"), kept(b"a note that stays")
        earlier = self.archive_cls()
        _, identity = self.archive_deletion(target)
        self.assertTrue(self.store.exists(target))
        between = self.archive_cls()
        self.assertEqual(self.q(self.core_dsn, "SELECT state, purged_position FROM canonical.deletion WHERE deletion_id = %s",
                                (identity,)), [("serving_blocked", None)])
        self.assertEqual([f"payloads/{target}" in self.validated(path).manifest["parts"] for path in (earlier, between)],
                         [True, False])
        log = b"".join(self.log.local.frames())
        for name, path, surviving, proof, refused in (
                ("proved, and the log brings the removal", earlier, log, "proven", True),
                ("proved", between, log, "proven", True),
                ("unproved", between, None, "unproven_acknowledged", True),
                ("the removal is not in the log", earlier, None, "unproven_acknowledged", False)):
            with self.subTest(restore=name):
                out = self.restore(path, surviving=surviving, in_place=surviving is not None)
                self.assertEqual((out["state"], out["proof"]), ("open", proof))
                if proof != "proven":
                    self.assertEqual(out["first"]["state"], "restore_unproven")
                self.assertEqual(self.q(out["core"], "SELECT unproven_interval IS NOT NULL FROM canonical.restore_record"),
                                 [(proof != "proven",)])
                self.assertEqual(self.q(out["core"], "SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                        (target,)), [(1,)] * refused)
                committer, _, _, _ = self.opened(out)
                with closing(ObjectStore(restore.Places(out["data"]).objects)) as store:
                    self.assertEqual(store.exists(target), not refused)             # purged before anything is served

                    def read(revision):
                        with reads.read_snapshot(out["core"]) as conn:
                            return reads._text(committer, store, reads.target(
                                conn, authz.Caller(self.owner), self.tenant, revision))

                    self.assertEqual(read(note), b"a note that stays")
                    if refused:
                        with self.assertRaises(UpmsError) as error:
                            read(target)
                        self.assertEqual(error.exception.code, "not_found_or_unauthorized")
                    else:
                        self.assertEqual(read(target), b"blocked but not purged")
                    # The same with the time of the read over: that hides no refusal, and the restore opens nothing by it.
                    cache, late = committer.key_cache, [0]
                    clock = cache.clock
                    with mock.patch.object(cache, "clock", lambda: clock() + late[0]), cache.attempt():
                        self.assertEqual(read(note), b"a note that stays")
                        late[0] = 60
                        for revision, code in ((note, "key_deadline"),
                                               (target, "not_found_or_unauthorized" if refused else "key_deadline")):
                            with self.assertRaises(UpmsError) as error:
                                read(revision)
                            self.assertEqual(error.exception.fields.get("reason", error.exception.code), code)
                    self.assertEqual(read(note), b"a note that stays")

    def test_W90_R3_a_restore_without_the_removal_names_its_gap_before_it_opens_and_records_it(self):
        target = capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                        scope=self.ids["scope"], text=b"removed after the backup").result["revision_id"]
        path = self.archive_cls()
        self.archive_deletion(target)
        (removed_at,), = self.q(self.core_dsn, "SELECT committed_at FROM canonical.tombstone"
                                               " WHERE logical_or_revision_id = %s", (target,))
        admin, core, data = self.fresh()
        places, source, shown = self.places(), self.validated(path), []
        rid = restore.begin(source, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=test_restore.PG_BIN,
                            confirm=lambda info: True, credentials=places)["restore_id"]

        def closed():
            """No committer opens it, nothing of a gap is in its records, and its status names the interval."""
            with self.assertRaises(UpmsError) as refused:
                test_restore.Committer(core, self.tenant, crypto.LocalKeyStore(restore.Places(data).keys), os.urandom(32)).acquire()
            self.assertEqual((refused.exception.code, refused.exception.fields["restore_id"]), ("restore_unproven", rid))
            self.assertEqual(self.q(core, "SELECT 1 FROM canonical.restore_record"), [])
            with psycopg.connect(core, autocommit=True) as conn:
                status = restore.status(conn, self.tenant)
            said, told = ([datetime.fromisoformat(end) for end in answer["interval"]]
                          for answer in (status["restore_unproven"], refused.exception.fields))
            self.assertEqual(said, told)
            return said

        start, end = closed()
        self.assertEqual(start, datetime.fromisoformat(source.manifest["cut_at"]))
        self.assertTrue(start < removed_at < end, "the removal is not in the interval that the owner is told")
        for answer in (False, True):
            self.assertEqual(closed(), [start, end])
            out = restore.acknowledge_unproven(rid, core_conninfo=core, data_dir=data, **self.entry_at(core, data, places),
                                               confirm_warning=lambda text, answer=answer: shown.append(text) or answer)
        self.assertEqual((out["state"], out["proof"]), ("open", "unproven_acknowledged"))
        for warning in shown:
            self.assertIn(f"after {start.astimezone(timezone.utc).isoformat()} may be missing", warning)
            self.assertIn("deleted content may return", warning)
        self.assertEqual(self.q(core, "SELECT lower(unproven_interval), upper(unproven_interval), gap_interval @> %s"
                                      " FROM canonical.restore_record WHERE restore_id = %s", (removed_at, rid)),
                         [(start, end, True)])
        self.assertEqual(self.q(core, "SELECT DISTINCT containment FROM canonical.scope"), [(rid,)])

    def test_BK5_an_older_archive_keeps_the_base_backup_that_can_hold_a_deleted_key_listed(self):
        captured = capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                          scope=self.ids["scope"], text=b"deleted before the base backup")
        ops, identity = self.archive_deletion(captured.result["revision_id"])
        controller = purge.Controller(ops, IndexJobs(self.committer, self.store), self.store)
        purged = None
        for _ in range(10):
            controller.tick()
            (purged,), = self.q(self.core_dsn, "SELECT purged_position FROM canonical.deletion WHERE deletion_id = %s",
                                (identity,))
            if purged is not None:
                break
        # The first builds with a replica (schema 17) gave a base backup only its own cut as its range. Its files
        # still hold the removed row of a key that was destroyed before the cut.
        base = new_id()
        older, _ = self.older_archive(17, "INSERT INTO canonical.backup_inventory (backup_id, tenant_id,"
                                      " commit_position, committed_at, kind, covered_positions, location, target, state)"
                                      " SELECT %(base)s, tenant_id, last_position, now(), 'base', int8range("
                                      " last_position, last_position + 1), 'x/base.age', 'secondary', 'current'"
                                      " FROM upms_meta.tenant", params={"base": base})
        with mock.patch.object(self, "validated", return_value=older):
            loaded = self.restore(None, surviving=b"".join(self.log.local.frames()), in_place=True)
        self.assertEqual(loaded["state"], "open")
        with reads.read_snapshot(loaded["core"]) as conn:
            _, details = deletion._status(conn, self.tenant, authz.Caller(self.owner),
                                          deletion._row(conn, self.tenant, identity))
        self.assertGreater(older.manifest["cut"], purged)
        self.assertEqual([(copy["kind"], copy["may_exist"]) for copy in details["backups"] if copy["copy"] == base],
                         [("base", True)])

    def test_BK5_failed_copy_attestation_replays_after_restore(self):
        captured = capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                          scope=self.ids["scope"], text=b"failed archive replay fixture")
        self.assertEqual(captured.outcome, "committed")
        path = self.archive_cls()
        # Both the failed row and its owner attestation are after the restore source's cut.
        writer = self.writer()
        created, archive_id = backup._now(), archive.new_archive_id()
        name = archive.archive_name(self.instance, created, archive_id)
        common = {"archive_id": archive_id, "target_id": self.target["target_id"], "name": name,
                  "cut": captured.position, "cut_at": created.isoformat(), "may_exist": True,
                  "closure": {"closure": "undecided", "positions": [1]},
                  "claimed": [name + ".partial"], "off_machine": False}
        copy = writer.record(**common, state="staged", prior_state=None)
        writer.record(**common, state="failed", prior_state="staged", backup_id=copy,
                      failure="shutdown_timeout", attempt="failed")
        inventory = ("SELECT state, may_exist, exit_basis, attempt, attempt_at, failure, claimed_names, closure"
                     " FROM canonical.backup_inventory WHERE backup_id = %s")
        (before,) = self.q(self.core_dsn, inventory, (copy,))
        self.assertEqual(before[:3], ("failed", True, None))

        ops, identity = self.archive_deletion(captured.result["revision_id"])
        controller = purge.Controller(ops, IndexJobs(self.committer, self.store), self.store)
        for _ in range(10):
            controller.tick()
            (state,), = self.q(self.core_dsn, "SELECT state FROM canonical.deletion WHERE deletion_id = %s",
                               (identity,))
            if state == "purged_live":
                break
        self.assertEqual(state, "purged_live")
        args = {"kind": "attest_copy", "deletion_id": identity, "copy": copy}
        receipt = ops.run(principal=self.owner, request_id=new_id(), operation="attestation", args=args)
        self.assertEqual(receipt.outcome, "committed", receipt.result)
        loaded = self.restore(path, surviving=b"".join(self.log.local.frames()))
        self.assertEqual(self.q(loaded["core"], inventory, (copy,)),
                         [("attested_destroyed", False, "attested", *before[3:])])
        (attestations,), = self.q(loaded["core"], "SELECT attestations FROM canonical.deletion WHERE deletion_id = %s",
                                  (identity,))
        self.assertEqual([{k: v for k, v in item.items() if k != "time"} for item in attestations],
                         [{**args, "principal": self.owner}])

    def test_BK2_post_purge_archive_holds_wrapped_key_after_first_archive_exits(self):
        captured = capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                          scope=self.ids["scope"], text=b"two archive deletion fixture")
        target = captured.result["revision_id"]
        first = self.archive_cls()
        ops, identity = self.archive_deletion(target)
        controller = purge.Controller(ops, IndexJobs(self.committer, self.store), self.store)

        for _ in range(10):
            controller.tick()
            state, = self.q(self.super_dsn, "SELECT state FROM canonical.deletion WHERE deletion_id = %s",
                            (identity,))[0]
            if state == "purged_live":
                break
        self.assertEqual(state, "purged_live")
        self.assertFalse(self.store.exists(target))
        get_key = ("SELECT key_id, key_version, wrapped_key, scope_key_ref, unused_position, state"
                   " FROM canonical.key_inventory WHERE key_kind = 'unit_data' AND subject_ref = %s")
        key, version, wrapped, wrapper, unused, state = self.q(self.super_dsn, get_key, (target,))[0]
        self.assertEqual(state, "destroy_pending")
        self.assertEqual(bytes(wrapped), b"")

        second = self.archive_cls()
        verified = self.validated(second)
        dump = verified.part("db/canonical.dump")
        self.assertGreater(verified.manifest["cut"], unused)
        self.assertNotIn(target, archive.snapshot_payload_units(test_restore.PG_BIN, dump))
        archived_keys = archive._copy_column(test_restore.PG_BIN, dump, "key_inventory",
                                             ["key_id", "key_version", "wrapped_key", "scope_key_ref"])
        self.assertTrue(any((ref, int(v), scope_key) == (key, version, wrapper)
                            and material.lstrip("\\") == "x" + bytes(wrapped).hex()
                            for ref, v, material, scope_key in archived_keys))
        self.assertIn(wrapper, verified.keys()["scope_keys"])

        destination = backup.LocalTarget(self.target["target_id"], self.target["locator"]["path"])
        writer = self.writer()
        policy = {**self.target, "keep_latest": 1}
        prior = backup.current_config(self.committer._connection(), self.tenant)
        changed = backup.set_config(self.ops, owner=self.owner, replica_enabled=False, targets=[policy],
                                    recovery_public_key=prior["recovery_public_key"],
                                    signing_public_key=prior["signing_public_key"])
        self.assertEqual(changed.outcome, "committed")
        self.addCleanup(backup.set_config, self.ops, owner=self.owner, replica_enabled=False, targets=[self.target],
                        recovery_public_key=prior["recovery_public_key"], signing_public_key=prior["signing_public_key"])
        removed = writer._apply_policy(policy, destination)
        self.assertIn(os.path.basename(first), removed)
        self.assertIn((os.path.basename(second), "current"), self.state_of(self.target["target_id"]))
        self.assertTrue(os.path.isfile(second))
        controller.tick()
        self.assertEqual(self.q(self.super_dsn, get_key, (target,))[0][-1], "destroyed")
        with reads.read_snapshot(self.core_dsn) as conn:
            row = deletion._row(conn, self.tenant, identity)
            state, details = deletion._status(conn, self.tenant, authz.Caller(self.owner), row)
        second_copy, = (copy for copy in writer.copies(self.target["target_id"])
                        if copy["name"] == os.path.basename(second))
        self.assertEqual(state["state"], "managed_complete")
        self.assertNotIn(second_copy["backup_id"], {copy["copy"] for copy in details["backups"]})


class HubDeletion(DeletionFixture):
    def test_p67_new_deletion_withdraws_the_hub_line_during_kms_outage(self):
        target = self.direct("materialized event to delete")
        survivor = self.direct("unrelated retained event")
        self.inst.projection.drain_ready(1024)

        def materialized():
            return {handle for handle, in self.sql("SELECT handle FROM serving.hub_line")}

        self.assertEqual(materialized(), {target, survivor})
        cli_conn = self.connection("cli")
        token, _, _ = self.preview([target], cli_conn)
        request = new_id()
        with mock.patch.object(self.kms, "available", False):
            refused = self.envelope(self.confirm(token, cli_conn, request))
            self.assertEqual(refused["error"]["reason"], "kms")
            self.assertEqual(materialized(), {survivor})
            identity, = self.sql("SELECT deletion_id FROM canonical.deletion WHERE target_revisions ? %s",
                                 (target,))[0]
            self.assertEqual(self.state_of(identity), "serving_blocked")
        acknowledged = self.envelope(self.confirm(token, cli_conn, request))
        self.assertIsNone(acknowledged["error"])
        self.assertEqual(acknowledged["result"]["deletion_id"], identity)
        self.assertEqual(materialized(), {survivor})
