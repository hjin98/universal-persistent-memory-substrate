"""Increment 14a cases through the committer, send owner, and real serving stores."""
from __future__ import annotations

import io
import json
import os
from time import perf_counter
import unittest
from unittest import mock

import psycopg

from psycopg.types.range import Range

from upms import archive, authz, backup, capture, cli, crypto, deletion, delivery, e2, index, keys, mcp, purge
from upms import reads, refsize, release, restore
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import IndexJobs
from upms.logged import LoggedOperations
from upms.objectstore import ObjectStore

from .key_cache_build import snapshot
from .test_index import ServingCase
from .test_lifecycle import LifecycleCase
from .test_session_capture import fields
from . import test_restore


class PureDeletion(unittest.TestCase):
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
        out = self.envelope(self.confirm(token, conn))
        self.assertIsNone(out["error"], out)
        return out["result"]

    def state_of(self, identity):
        return self.sql("SELECT state FROM canonical.deletion WHERE deletion_id = %s", (identity,))[0][0]

    def finish_purge(self, identity, states=("purged_live", "managed_complete", "complete")):
        for _ in range(32):
            if self.state_of(identity) in states:
                return
            self.inst.purge.tick()
        self.fail(f"deletion did not reach one of {states}; saw {self.state_of(identity)}")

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


class DeletionCase(DeletionFixture):
    def test_T153_changed_target_set_paginates_fresh_preview(self):
        previous = self.sql("SELECT count(*) FROM canonical.deletion WHERE tenant_id = %s", (self.tenant,))
        tag = "fixture_deletion_tag"
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            refs = [self.own("previewed record") for _ in range(12)]
            for ref in refs:
                self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], ref))
            token, items, pages = self.preview({"plan": {"tag": tag}}, self.mcp, max_content=300)
            self.assertGreater(pages, 1)
            self.assertEqual({i["revision_id"] for i in items}, set(refs))
            added = self.own("changed selection")
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], added))
            request, args, all_items = new_id(), {"max_content": 300}, []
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
        target = self.direct("hidden dependency subject")
        self.direct("retained readable record")
        token, visible, _ = self.preview([target])
        dependent = self.own("hidden dependent", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": target}])
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture'] WHERE revision_id = %s",
                 (dependent,))
        _, fresh_rows, _ = self.preview([target])
        self.assertEqual(fresh_rows, visible)
        reply = self.envelope(self.confirm(token))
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
                       "kind_or_label": "input deleted"}, current_rows)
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
                      visible)
        receipt = self.envelope(self.confirm(token, self.mcp))["result"]
        self.finish_purge(receipt["deletion_id"])
        self.assertTrue(self.inst.store.exists(rendered))
        self.assertEqual(self.sql("SELECT 1 FROM serving.rendering_retired WHERE revision_id = %s", (rendered,)), [])
        evidence = [row for page in self.evidence_pages(rendered) for row in page["evidence"]]
        self.assertIn({"kind": "rendering_link", "endpoint": "input deleted"}, evidence)

    def test_CH3_hidden_copy_changes_confirmation_without_showing_its_identity(self):
        target = self.direct("hidden copied source")
        self.direct("retained readable record")
        direct = self.connection("cli")
        token, visible, _ = self.preview([target], direct)
        rendered = self.applied_rendering(target)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture'] WHERE revision_id = %s",
                 (rendered,))
        fresh, items = self.refreshed_preview(token, direct)
        self.assertEqual(items, visible)
        receipt = self.envelope(self.confirm(fresh, direct))["result"]
        self.finish_purge(receipt["deletion_id"])
        self.assertFalse(self.inst.store.exists(rendered))

    def test_BULK1_whole_scope_counts_readable_population(self):
        # Lock every earlier fixture record behind the same unbound tag for
        # this test, then restore their actual tags before the next test.
        target = self.own("only readable member fixture")
        prior = self.sql("SELECT revision_id, restriction_tags FROM canonical.record WHERE tenant_id = %s"
                         " AND revision_id <> %s AND kind = ANY(%s)", (self.tenant, target, list(deletion.KINDS)))
        self.addCleanup(self.restore_tags, prior)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['hidden_fixture']"
                 " WHERE revision_id = ANY(%s)", ([ref for ref, _ in prior],))
        receipt = self.drop([target], self.mcp)
        self.assertEqual(receipt["status"], "scheduled")
        cancelled = self.envelope(self.send(self.mcp, "cancel_deletion", request_id=new_id(),
                                            deletion_id=receipt["deletion_id"]))
        self.assertEqual(cancelled["result"]["status"], "cancelled")

    def restore_tags(self, rows):
        with psycopg.connect(self.super_dsn) as conn:
            with conn.cursor() as cur:
                cur.executemany("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s",
                                [(tags, ref) for ref, tags in rows])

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
        held_reply = self.ok(self.mcp, "expand", revision=would_send)
        sending = self.ok(self.mcp, "expand", revision=in_send)
        self.ok(self.mcp, "begin_send", right_id=sending["right_id"])
        request = new_id()
        timed_out = self.envelope(self.confirm(token, cli_conn, request))
        self.assertEqual(timed_out["error"], {"error": "barrier_deadline_failed"})
        self.assertEqual(self.state(held_reply["right_id"]), "fenced")
        self.assertEqual(self.call(self.mcp, "begin_send", right_id=held_reply["right_id"])["error"],
                         "release_revoked")
        self.ok(self.mcp, "end_send", right_id=sending["right_id"])
        result = self.envelope(self.confirm(token, cli_conn, request))["result"]
        self.assertTrue(result["replayed"])
        self.assertEqual(result["status"], "serving_blocked")
        exposures = self.status(result["deletion_id"])["releases"]
        self.assertIn(json.loads(sending["envelope"])["release_record_ref"], {r["release_id"] for r in exposures})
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
        self.finish_purge(identity, states=("complete",))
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
        # Index jobs use uncached leases. Populate the scope-index cache entry
        # through the same cached unwrap used by coordination.
        for key_id, version, kind, subject, wrapped, wrapper in key_rows:
            if kind == "scope_index":
                self.inst.committer.unwrap(key_id, version, subject, bytes(wrapped), wrapper)
        kinds = {(row[0], row[1]): row[2] for row in key_rows}
        cache = self.inst.committer.key_cache
        self.assertEqual({(item["key_id"], item["version"]) for item in snapshot(cache, kinds)},
                         kinds.keys())
        result = self.drop([first])
        self.assertEqual(snapshot(cache, kinds), [])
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
        self.finish_purge(identity, states=("complete",))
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
            self.assertEqual(refused["error"], {"error": "payload_unavailable", "reason": "kms"})
            (identity,), = self.sql("SELECT deletion_id FROM canonical.deletion WHERE target_revisions ? %s", (delete,))
            self.assertEqual(self.state_of(identity), "serving_blocked")
            self.inst.purge.tick()
            self.inst.purge.tick()
            self.assertEqual(self.status(identity, cli_conn)["state"], "purge_failed")
        acknowledged = self.envelope(self.confirm(token, cli_conn, request))["result"]
        self.assertEqual(acknowledged["deletion_id"], identity)
        self.assertTrue(acknowledged["replayed"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.result_record WHERE deletion_receipt IS NOT NULL"), [(0,)])
        self.finish_purge(identity, states=("complete",))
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
        self.finish_purge(identity, states=("complete",))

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
        direct = self.connection("cli")
        result = self.envelope(self.send(direct, "deletion_attest", deletion_id=identity,
                                         request_id=new_id(), kind="attest_no_outside_copies"))
        self.assertIsNone(result["error"], result)
        self.finish_purge(identity, states=("complete",))
        self.assertIsNone(self.status(identity)["outside_notice"])

    def test_BK4_contained_scope_purges_without_processing(self):
        target = self.direct("contained payload")
        self.direct("still retained")
        scope = self.ids["scope"]
        self.addCleanup(self.sql, "UPDATE canonical.scope SET containment = NULL WHERE scope_id = %s", (scope,))
        restore_id = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": restore_id, "fault_class": "machine_loss", "log_position_applied": 0, "proof": "proven",
        }))
        self.sql("UPDATE canonical.scope SET containment = %s WHERE scope_id = %s", (restore_id, scope))
        count = self.sql("SELECT count(*) FROM canonical.processing WHERE tenant_id = %s", (self.tenant,))
        identity = self.drop([target], self.connection("cli"))["deletion_id"]
        self.finish_purge(identity)
        self.assertFalse(self.inst.store.exists(target))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.processing WHERE tenant_id = %s", (self.tenant,)),
                         count)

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
class ReplayDeletion(test_restore.RestoreCase):
    def archive_deletion(self, target):
        ops = LoggedOperations(self.committer, self.log,
                               restore.handlers(self.tenant, committer=self.committer, store=self.store))
        scope = self.ids["scope"]
        caller = authz.Caller(self.owner)
        draft = deletion.preview(self.committer, caller, scope, new_id(), {"targets": [target]})
        out = deletion.preview_page(delivery.Delivery(self.committer, refsize.StandInTokens()), os.urandom(32),
                                    caller, scope, new_id(), str(os.getpid()), {}, "delete_preview",
                                    draft.result_id, draft.result["preview"])
        release.begin_send(self.committer, out.right_id)
        release.end_send(self.committer, out.right_id)
        confirmed = ops.run(principal=self.owner, request_id=new_id(), operation="deletion_barrier",
                            args={"preview_id": draft.result_id, "scope_id": scope, "actor_session": None})
        self.assertEqual(confirmed.outcome, "committed")
        identity = confirmed.result["deletion_id"]
        deletion.finish(ops, identity)
        return ops, identity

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
        removed = writer._apply_policy({**self.target, "keep_latest": 1}, destination)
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
