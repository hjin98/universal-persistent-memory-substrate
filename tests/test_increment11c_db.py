"""RF-1 through daemon dispatch, the pinned tokenizer and canonical release accounting."""
from __future__ import annotations

import json
import os
from types import SimpleNamespace
from unittest import SkipTest, TestCase, mock

import psycopg

from upms import (authz, coordination, deletion, delivery, discover, escalation, history, mcp, overview, reads,
                  refsize, restore_coverage, search)
from upms.errors import UpmsError
from upms.ids import is_id, new_id

from . import test_deletion
from .test_overview import SCAN_CLOCK


class PageSizing(TestCase):
    def test_R2_02_measures_a_terminal_pair_without_its_token(self):
        sizer = SimpleNamespace(count=len)
        candidates = {2: ("first plus token", ""), 3: ("first last", "")}
        self.assertEqual(reads.later_page_size(sizer, 1, 3, candidates.__getitem__), 10)
        self.assertEqual(reads.fit_page(sizer, 10, 1, 3, candidates.__getitem__)[0], 3)
        self.assertEqual(reads.later_page_size(sizer, 0, 3, candidates.__getitem__), 0)
        self.assertEqual(reads.later_page_size(sizer, 3, 3, candidates.__getitem__), 0)


class RecoveryFixture(test_deletion.DeletionFixture):
    @classmethod
    def setUpClass(cls):
        path = refsize.default_path(os.environ.get("UPMS_TOKENIZER_DIR", "/nonexistent"))
        if not os.path.isfile(path):
            raise SkipTest("requires the pinned reference tokenizer")
        cls.sizer = refsize.ReferenceTokens(path)
        super().setUpClass()

    def escaped_task(self, over=False):
        task = '"' * (29 + int(over)) + "x"
        self.assertLessEqual(len(task), 128)
        self.assertEqual(self.sizer.count(json.dumps(task, ensure_ascii=False)), 33 if over else 32)
        return task

    def tool(self, operation, conn=None, **args):
        return self.send(conn or self.mcp, operation, **mcp.tool_args("upms_" + operation, args))

    def follow(self, call):
        return self.tool(mcp.TOOL_OPERATIONS[call["tool"]], **call["args"])

    def page(self, out):
        self.assertIsNotNone(out["result"], self.envelope(out)["status"])
        return json.loads(out["result"])

    def recovery(self, out, operation, task, fields):
        envelope = self.envelope(out)
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertIsNone(out["result"])
        self.assertIsNone(out["content"])
        if operation == "search":
            self.assertIsNotNone(out["right_id"])
            self.assertEqual(self.release_row(envelope["release_record_ref"])[:2], ("content", 0))
        else:
            self.assertIsNone(out["right_id"])
        self.assertNotIn("next_calls_omitted", envelope)
        self.assertEqual(len(envelope["next_calls"]), 1)
        call, = envelope["next_calls"]
        self.assertEqual(call.get("tool"), "upms_" + operation)
        self.assertEqual(set(call["args"]), {*fields, "task_ref"})
        self.assertTrue(call["args"]["task_ref"] == task, "recovery lost the task reference")
        self.assertIs(type(call.get("estimated_content_ref")), int)
        self.assertGreaterEqual(call["estimated_content_ref"], 0)
        size = self.sizer.count(out["envelope"])
        self.assertEqual(size, envelope["sizes"]["envelope_ref"])
        self.assertLessEqual(size, 256)
        return call

    def remaining(self, task):
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        allowance = self.inst.delivery.allowance(caller, task)
        return self.inst.delivery.remaining(caller, allowance)

    def set_remaining(self, task, remaining):
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        allowance = self.inst.delivery.allowance(caller, task)
        increase = remaining - self.remaining(task)
        self.sql("UPDATE canonical.task_allowance SET content_ref_tokens = content_ref_tokens + %s"
                 " WHERE tenant_id = %s AND session_id = %s AND task_key = %s",
                 (increase, self.tenant, caller.session_id, allowance.task_key))
        self.assertEqual(self.remaining(task), remaining)

    def later_escalation(self, initial, operation, args, token, *, notice=False):
        remaining = 1100
        self.assertLess(self.envelope(initial)["sizes"]["content_ref"], remaining)
        self.assertIsNotNone(token)
        self.set_remaining(args["task_ref"], remaining)
        later = self.tool(operation, **args, continuation_token=token)
        env = self.envelope(later)
        self.assertEqual(env["bounds"]["task_remaining"], remaining)
        self.assertEqual(env["status"], "budget_limited")
        if notice:                      # a row of coordination content: the notice alone (Amendment 16)
            offer = json.loads(later["result"])["key_offer"]
            self.assertEqual((offer["similar_open_records"], offer["returned"], offer["continuation_token"]), ([], 0, None))
            self.assertIn("may also exist", offer["notice"])
        else:
            self.assertIsNone(later["result"])
        self.assertNotIn("recovery_unavailable", env)
        self.assertNotIn("next_calls_omitted", env)
        self.assertEqual(len(env["next_calls"]), 1)
        call, = env["next_calls"]
        self.assertEqual((call.get("call"), call.get("by")), ("escalate", "owner_direct_entry"))
        self.assertGreater(call["estimated_content_ref"], remaining)
        self.assertLessEqual(call["estimated_content_ref"], delivery.CLASS_LIMITS["recall"])
        self.assertLessEqual(self.sizer.count(later["envelope"]), 256)
        # Q3-9 (p3): below both pages, the estimate is still the later page's, not the first page's
        # (D4 0.69 §10.10, D-202). The first page is below `remaining` and the later page above it;
        # the later page is measured again with a freshly issued token, so its size can differ slightly.
        self.set_remaining(args["task_ref"], 1)
        short = self.envelope(self.tool(operation, **args, continuation_token=token))
        self.assertEqual(short["bounds"]["task_remaining"], 1)
        self.assertEqual(len(short["next_calls"]), 1)
        again, = short["next_calls"]
        self.assertEqual((again.get("call"), again.get("by")), ("escalate", "owner_direct_entry"))
        self.assertGreater(again["estimated_content_ref"], remaining)
        self.assertLessEqual(again["estimated_content_ref"], delivery.CLASS_LIMITS["recall"])

    def follow_same_task(self, limited, call, *, charged=True):
        self.assertIn("task_ref", call["args"])
        task = call["args"]["task_ref"]
        before = self.remaining(task)
        default_before = self.remaining(None)
        out = self.follow(call)
        envelope = self.envelope(out)
        amount = envelope["sizes"]["content_ref"] + envelope["sizes"].get("structure_ref", 0)
        self.assertIn(envelope["status"], {"complete", "cut"})
        self.assertEqual(envelope["bounds"]["task_remaining"], before)
        self.assertEqual(self.remaining(task), before - amount)
        self.assertEqual(self.remaining(None), default_before)
        self.assertEqual(amount > 0, charged)
        probe = self.release_row(self.envelope(limited)["release_record_ref"])
        followed = self.release_row(envelope["release_record_ref"])
        self.assertIsNotNone(probe[4])
        self.assertTrue(probe[4] == followed[4], "release was attributed to another task")
        default_key = self.inst.delivery.allowance(authz.Caller(self.ids["owner"], self.mcp.session_id), None)
        self.assertNotEqual(followed[4], default_key.task_key)
        return out

    def deletion_state(self):
        tables = ("deletion", "tombstone", "result_record", "idempotency")
        counts = [self.sql(f"SELECT count(*) FROM canonical.{table} WHERE tenant_id = %s", (self.tenant,))[0][0]
                  for table in tables]
        schedules = self.sql("SELECT deletion_id, state, execute_at, barrier_position, fresh_result_ref"
                             " FROM canonical.deletion WHERE tenant_id = %s ORDER BY deletion_id", (self.tenant,))
        previews = self.sql("SELECT result_id, sealed, deletion_binding FROM canonical.result_record"
                            " WHERE tenant_id = %s AND operation IN"
                            " ('delete_preview', 'deletion_barrier', 'deletion_schedule', 'deletion_cancel')"
                            " ORDER BY result_id", (self.tenant,))
        return counts, schedules, previews

    def check_preview_pages(self, out, task, status, state):
        rows = []
        for _ in range(30):
            self.assertTrue(self.deletion_state() == state, "preview delivery changed deletion state")
            page = self.page(out)
            self.assertEqual(page["status"], status)
            rows.extend(item["revision_id"] for item in page["items"])
            if "continuation_token" not in page:
                self.assertIn("confirmation_token", page)
                return rows, page["confirmation_token"]
            self.assertNotIn("confirmation_token", page)
            call, = self.envelope(out)["next_calls"]
            self.assertTrue(call["args"].get("task_ref") == task)
            out = self.follow_same_task(out, call)
        self.fail("preview did not complete")


class PreviewFixture(RecoveryFixture):
    def initial(self, count, task, maximum):
        targets = [self.own("preview fixture") for _ in range(count)]
        args = dict(targets=targets, request_id=new_id(), task_ref=task, max_content=maximum)
        return targets, args, self.tool("delete_preview", **args)

    def preview_recovery(self, out, task):
        call = self.recovery(out, "delete_preview", task, {"preview_ref", "max_content"})
        self.assertEqual(call["args"]["max_content"], 4000)
        return call


class LargePreviewRecovery(PreviewFixture):
    def test_RF1_a_large_preview_restarts_and_confirms_only_after_last_page(self):
        task = self.escaped_task()
        targets, _, out = self.initial(180, task, 1)
        call = self.preview_recovery(out, task)
        self.assertGreater(call["estimated_content_ref"], 1)
        state = self.deletion_state()
        # The production envelope can omit continuations. Expose the genuine call for the matrix.
        with mock.patch.object(delivery, "ENVELOPE_LIMIT", 1024):
            followed = self.follow_same_task(out, call)
            page = self.page(followed)
            self.assertTrue(page["result_id"] == call["args"]["preview_ref"])
            self.assertTrue(page["items"][0]["revision_id"] == min(targets))
            self.assertIn("continuation_token", page)
            seen, token = self.check_preview_pages(followed, task, "preview", state)
        self.assertTrue(seen == sorted(targets))
        self.assertEqual(self.envelope(self.confirm(token, self.mcp,
                                                    task_ref=task))["result"]["status"], "scheduled")


class PreviewRecovery(PreviewFixture):
    def test_RF1_b_confirm_fresh_preview_recovery_keeps_preview_changed(self):
        task, tag = self.escaped_task(), "fixture_rf1_confirm"
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            first = self.own("first eligible record")
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], first))
            token, _, _ = self.preview({"plan": {"tag": tag}}, self.mcp)
            added = [self.own("new eligible record") for _ in range(20)]
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = ANY(%s)", ([tag], added))
            request = new_id()
            out = self.confirm(token, self.mcp, request=request, task_ref=task, max_content=1)
            call = self.preview_recovery(out, task)
            state = self.deletion_state()
            followed = self.follow_same_task(out, call)
            page = self.page(followed)
            self.assertTrue(self.deletion_state() == state)
            self.assertEqual(self.envelope(followed)["error"], {"error": "preview_changed"})
            self.assertEqual(page["status"], "preview_changed")
            self.assertTrue({item["revision_id"] for item in page["items"]} == {first, *added})
            with mock.patch.object(delivery, "ENVELOPE_LIMIT", 1024):
                replay = self.confirm(token, self.mcp, request=request, task_ref=task, max_content=700)
                self.assertIn("continuation_token", self.page(replay))
                legacy_call, = self.envelope(replay)["next_calls"]
                self.assertEqual(legacy_call["tool"], "upms_delete_confirm")
                self.assertTrue(legacy_call["args"].get("task_ref") == task)
                self.assertEqual(self.page(self.follow_same_task(replay, legacy_call))["status"], "preview_changed")
                self.assertTrue(self.deletion_state()[:2] == state[:2])
            self.assertEqual(self.envelope(self.confirm(page["confirmation_token"], self.mcp))["result"]["status"],
                             "scheduled")

    def test_RF1_c_preview_recovery_from_continuation_starts_again(self):
        task = self.escaped_task()
        with mock.patch.object(delivery, "ENVELOPE_LIMIT", 2048):
            _, args, original = self.initial(24, task, 670)
        first = self.page(original)
        self.assertIn("continuation_token", first)
        continuation, = self.envelope(original)["next_calls"]
        self.assertTrue(continuation["args"].get("task_ref") == task)
        second = self.page(self.follow_same_task(original, continuation))
        self.assertTrue(second["items"][0] != first["items"][0])
        next_page = self.tool("delete_preview", **{**args, "max_content": 1},
                              continuation_token=first["continuation_token"])
        call = self.preview_recovery(next_page, task)
        recovered = self.page(self.follow_same_task(next_page, call))
        self.assertTrue(recovered["items"][:len(first["items"])] == first["items"])

    def test_RF1_e_preview_ref_authorization_shape_and_idempotency(self):
        task = self.escaped_task()
        target = self.own("reference authorization fixture")
        non_preview, = self.sql("SELECT result_id FROM canonical.result_record WHERE tenant_id = %s"
                                " AND operation = 'session_open' ORDER BY commit_position DESC LIMIT 1",
                                (self.tenant,))[0]
        out = self.tool("delete_preview", targets=[target], task_ref=task, max_content=1)
        identity = self.preview_recovery(out, task)["args"]["preview_ref"]
        peer = self.session()
        # Direct entry admits a local principal independently of a session.
        # Use the same (None) session on both sides to exercise the principal check alone.
        direct = self.connection("cli")
        direct_ref = self.page(self.tool("delete_preview", direct, targets=[target]))["result_id"]
        other = self.connection("cli")
        other._home = self.ids["scope"]
        other.owner = self.ids["services"]["cli"]
        absent = {"error": "not_found_or_unauthorized"}
        for conn, ref in ((peer, identity), (other, direct_ref), (self.mcp, new_id()), (self.mcp, non_preview)):
            refused = self.tool("delete_preview", conn, preview_ref=ref, task_ref=task)
            self.assertEqual(self.envelope(refused)["error"], absent)
            self.assertIsNone(refused["result"])
        for conn, ref in ((self.mcp, identity), (peer, identity), (self.mcp, new_id())):
            for args in ({"targets": [target]}, {"request_id": new_id()}, {"unknown": True}):
                refused = self.tool("delete_preview", conn, preview_ref=ref, **args)
                self.assertEqual(self.envelope(refused)["error"], {"error": "plan_invalid", "reason": "argument"})
        query = "SELECT count(*) FROM canonical.result_record WHERE tenant_id = %s"
        before = self.sql(query, (self.tenant,))
        view = self.page(self.tool("delete_preview", preview_ref=identity, task_ref=task))
        self.assertTrue(view["result_id"] == identity)
        self.assertEqual(self.sql(query, (self.tenant,)), before)
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['opaque'] WHERE revision_id = %s", (target,))
        stale = self.tool("delete_preview", preview_ref=identity, task_ref=task)
        self.assertEqual(self.envelope(stale)["error"], {"error": "preview_changed"})
        self.assertIsNone(stale["result"])

    def test_RF1_i_changed_effect_is_refused_without_a_token(self):
        task = self.escaped_task()
        target = self.own("target fixture")
        out = self.tool("delete_preview", targets=[target], task_ref=task, max_content=1)
        call = self.preview_recovery(out, task)
        self.own("authored descendant fixture", declarations=[
            {"kind": "referent", "referent_ref": target, "mention": "descendant"}])
        state = self.deletion_state()
        refused = self.follow(call)
        self.assertEqual(self.envelope(refused)["error"], {"error": "preview_changed"})
        self.assertIsNone(refused["result"])
        self.assertTrue(self.deletion_state() == state)

    def test_RF1_e_reference_is_unavailable_when_its_first_accounting_fails(self):
        task = self.escaped_task()
        target = self.own("interrupted preview fixture")
        args = {"targets": [target], "task_ref": task, "max_content": 0, "request_id": new_id()}
        with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            reply = self.call(self.mcp, "delete_preview", **args)
        self.assertEqual(reply.get("error"), "release_unavailable")
        ref, = self.sql("SELECT result_id FROM canonical.result_record WHERE tenant_id = %s"
                        " AND operation = 'delete_preview' ORDER BY commit_position DESC LIMIT 1", (self.tenant,))[0]
        refused = self.tool("delete_preview", preview_ref=ref, task_ref=task)
        self.assertEqual(self.envelope(refused)["error"], {"error": "not_found_or_unauthorized"})
        resumed = self.tool("delete_preview", **args)
        call = self.preview_recovery(resumed, task)
        self.assertTrue(call["args"]["preview_ref"] == ref)
        self.page(self.follow_same_task(resumed, call))

    def test_C05_legacy_preview_needs_a_release_then_redelivers_and_confirms(self):
        task = self.escaped_task()
        target = self.own("legacy preview fixture")
        self.own("unselected fixture")
        args = {"targets": [target], "request_id": new_id(), "task_ref": task}
        original = self.page(self.tool("delete_preview", **args))
        ref, token = original["result_id"], original["confirmation_token"]
        self.sql("UPDATE canonical.result_record SET deletion_binding = NULL WHERE result_id = %s", (ref,))
        self.sql("UPDATE canonical.release SET deletion_preview_ref = NULL WHERE deletion_preview_ref = %s", (ref,))
        absent = {"error": "not_found_or_unauthorized"}
        before = self.deletion_state()
        self.assertEqual(self.envelope(self.tool("delete_preview", preview_ref=ref, task_ref=task))["error"], absent)
        self.assertEqual(self.envelope(self.confirm(token, self.mcp, task_ref=task))["error"], absent)
        after_refusals = self.deletion_state()
        self.assertEqual(after_refusals[0][:2], before[0][:2])
        self.assertTrue(after_refusals[1] == before[1])

        # Retry the original operation to publish a release for the legacy preview.
        replay = self.tool("delete_preview", **args)
        self.assertTrue(self.page(replay)["result_id"] == ref)
        replayed = self.tool("delete_preview", preview_ref=ref, task_ref=task)
        page = self.page(replayed)
        self.assertTrue(page["items"] == original["items"])
        self.assertTrue(self.deletion_state() == after_refusals)
        confirmed = self.envelope(self.confirm(page["confirmation_token"], self.mcp, task_ref=task))
        self.assertIsNone(confirmed["error"])
        self.assertIn("deletion_id", confirmed["result"])

    def test_R2_04_complete_legacy_preview_needs_no_reference_release(self):
        task = self.escaped_task()
        target = self.own("complete legacy preview fixture")
        self.own("unselected fixture")
        original = self.page(self.tool("delete_preview", targets=[target], task_ref=task))
        ref = original["result_id"]
        self.sql("UPDATE canonical.result_record SET deletion_binding = deletion_binding - 'requires_release'"
                 " WHERE result_id = %s", (ref,))

        def clear_publications():
            self.sql("UPDATE canonical.release SET deletion_preview_ref = NULL WHERE deletion_preview_ref = %s",
                     (ref,))

        clear_publications()
        before = self.deletion_state()
        page = self.page(self.tool("delete_preview", preview_ref=ref, task_ref=task))
        self.assertTrue(page["items"] == original["items"])
        self.assertIn("confirmation_token", page)
        self.assertTrue(self.deletion_state() == before)
        clear_publications()
        confirmed = self.envelope(self.confirm(page["confirmation_token"], self.mcp, task_ref=task))
        self.assertIsNone(confirmed["error"])
        self.assertIn("deletion_id", confirmed["result"])

    def test_R2_04_preview_later_row_exhausts_the_allowance(self):
        task = self.escaped_task()
        snapshot = deletion.snapshot

        def wide_second_row(*args):
            document = snapshot(*args)
            document["visible"][1][3] = "long fixture " * 950
            return document

        with mock.patch.object(deletion, "snapshot", side_effect=wide_second_row):
            _, args, initial = self.initial(2, task, 900)
            page = self.page(initial)
            self.assertEqual(len(page["items"]), 1)
            args.pop("max_content")
            self.later_escalation(initial, "delete_preview", args, page.get("continuation_token"))

    def test_C06_accounting_validation_preserves_preview_changed(self):
        task = self.escaped_task()
        _, _, original = self.initial(1, task, 0)
        call = self.preview_recovery(original, task)
        read = deletion.snapshot
        calls = 0

        def change_before_accounting(*args):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise UpmsError("not_found_or_unauthorized")
            return read(*args)

        with mock.patch.object(deletion, "snapshot", side_effect=change_before_accounting):
            out = self.tool("delete_preview", preview_ref=call["args"]["preview_ref"], task_ref=task, max_content=0)
        self.assertEqual(calls, 2)
        self.assertEqual(self.envelope(out)["error"], {"error": "preview_changed"})


class StatusRecovery(RecoveryFixture):
    def test_RF1_d_status_continuation_restarts_and_fresh_retrieval_keeps_task(self):
        task = self.escaped_task()
        revision = self.own("status fixture")
        self.own("whole-scope deletion guard")
        for _ in range(10):
            self.page(self.tool("expand", revision=revision))
        identity = self.drop([revision], self.mcp)["deletion_id"]
        with mock.patch.object(delivery, "ENVELOPE_LIMIT", 1024):
            first_out = self.tool("deletion_status", deletion_id=identity, task_ref=task, max_content=750)
        first = self.page(first_out)
        self.assertIsNotNone(first["continuation_token"])
        continuation, = self.envelope(first_out)["next_calls"]
        self.assertTrue(continuation["args"].get("task_ref") == task)
        self.page(self.follow_same_task(first_out, continuation))
        out = self.tool("deletion_status", deletion_id=identity, task_ref=task, max_content=1,
                        continuation_token=first["continuation_token"])
        call = self.recovery(out, "deletion_status", task, {"deletion_id", "max_content"})
        self.assertEqual(call["args"]["max_content"], 4000)
        restarted = self.page(self.follow_same_task(out, call))
        self.assertGreater(len(first["surfaces"]), 0)
        self.assertTrue(restarted["surfaces"][:len(first["surfaces"])] == first["surfaces"])

        tag = "fixture_rf1_due"
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            a, b = self.own("scheduled fixture"), self.own("changed scheduled fixture")
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], a))
            scheduled = self.drop({"plan": {"tag": tag}}, self.mcp)["deletion_id"]
            for _ in range(10):
                self.page(self.tool("expand", revision=a))
            targets = [a, b, *(self.own("changed scheduled fixture") for _ in range(22))]
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = ANY(%s)",
                     ([tag], targets))
            self.sql("UPDATE canonical.deletion SET execute_at = now() - interval '1 second' WHERE deletion_id = %s",
                     (scheduled,))
            self.inst.purge.tick()
            with mock.patch.object(delivery, "ENVELOPE_LIMIT", 1024):
                limit = self.tool("deletion_status", deletion_id=scheduled, task_ref=task, max_content=750)
            cancelled = self.page(limit)
            self.assertEqual(cancelled["state"], "cancelled")
            # The body always holds the token. The envelope may leave its call out when it has no room (D4 §10.10).
            self.assertIsNotNone(cancelled["continuation_token"], self.envelope(limit))
            exhausted = self.tool("deletion_status", deletion_id=scheduled, task_ref=task, max_content=1,
                                  continuation_token=cancelled["continuation_token"])
            restart = self.recovery(exhausted, "deletion_status", task, {"deletion_id", "max_content"})
            status = self.follow_same_task(exhausted, restart)
            retrieve, = self.envelope(status)["next_calls"]
            self.assertEqual(retrieve["tool"], "upms_deletion_status")
            self.assertTrue(retrieve["args"] == {"deletion_id": scheduled, "fresh_preview": True, "task_ref": task})
            state = self.deletion_state()
            with mock.patch.dict(delivery.CLASS_LIMITS, {"recall": 700}):
                with mock.patch.object(delivery, "ENVELOPE_LIMIT", 1024):
                    fresh = self.follow_same_task(status, retrieve)
                    initial = self.page(fresh)
                    self.assertIn("continuation_token", initial)
                    seen, _ = self.check_preview_pages(fresh, task, "preview_changed", state)
                    self.assertTrue(seen == sorted(targets))
                empty = self.tool("deletion_status", **retrieve["args"], max_content=1)
                call = self.recovery(empty, "delete_preview", task, {"preview_ref", "max_content"})
                self.assertTrue(call["args"]["preview_ref"] == initial["result_id"])
                with mock.patch.object(delivery, "ENVELOPE_LIMIT", 1024):
                    fresh = self.follow_same_task(empty, call)
                    self.assertIn("continuation_token", self.page(fresh))
                    seen, _ = self.check_preview_pages(fresh, task, "preview_changed", state)
                    self.assertTrue(seen == sorted(targets))
            other = self.tool("delete_preview", self.connection("cli"), preview_ref=initial["result_id"])
            self.assertEqual(self.envelope(other)["error"], {"error": "not_found_or_unauthorized"})

    def test_R2_04_status_later_row_exhausts_the_allowance(self):
        target = self.own("status allowance fixture")
        self.own("unselected fixture")
        identity = self.drop([target], self.mcp)["deletion_id"]
        args = {"deletion_id": identity, "task_ref": self.escaped_task()}
        status = deletion._status

        def wide_second_surface(*args, **kwargs):
            summary, categories = status(*args, **kwargs)
            categories["surfaces"][1]["state"] = "long fixture " * 950
            return summary, categories

        with mock.patch.object(deletion, "_status", side_effect=wide_second_surface):
            initial = self.tool("deletion_status", **args, max_content=1000)
            page = self.page(initial)
            self.assertEqual(len(page["surfaces"]), 1)
            self.later_escalation(initial, "deletion_status", args, page["continuation_token"])


class ReadRecovery(RecoveryFixture):
    def test_RF1_f_event_expand_recovery_keeps_task(self):
        task = self.escaped_task()
        revision = self.own("small event to expand")
        for maximum in (0, 1):
            with self.subTest(maximum=maximum):
                out = self.tool("expand", revision=revision, detail="full", task_ref=task, max_content=maximum)
                call = self.recovery(out, "expand", task, {"revision", "neighbors", "detail", "max_content"})
                self.assertTrue(self.page(self.follow_same_task(out, call))["items"][0]["revision_ref"] == revision)

    def test_RF1_f_event_expand_continuation_keeps_task(self):
        task = self.escaped_task()
        revision = self.own("event page fixture " * 600)
        # Allow this continuation call to appear in the envelope so we can follow it.
        with mock.patch.object(delivery, "ENVELOPE_LIMIT", 512):
            original = self.tool("expand", revision=revision, task_ref=task, detail="full", max_content=2800)
        token = self.page(original)["continuation_token"]
        self.assertIsNotNone(token)
        call, = self.envelope(original)["next_calls"]
        self.assertTrue(call["args"] == {"continuation": token, "task_ref": task})
        result = self.page(self.follow_same_task(original, call))
        self.assertGreater(result["items"][0]["selected_span"]["bytes"][0], 0)

    def test_F_11D_01_event_expand_later_page_controls_recovery(self):
        # Q3-9 (p2), (p3) for event expansion (D4 0.69 §10.10, D-202; F-11D-01): the first page starts
        # in ASCII and the continuation in a character the sizer weights. An expansion page can
        # be one character, so with the reference tokenizer alone the smallest later page exceeds
        # the smallest first page by a few tokens, as much as a freshly issued token's size varies;
        # the weight makes the later page plainly the larger. Both measurements are read from the raise.
        task = self.escaped_task()
        heavy = "\U0001f9ea"
        revision = self.own("a" * 4000 + heavy * 10000)
        with mock.patch.object(delivery, "ENVELOPE_LIMIT", 512):
            original = self.tool("expand", revision=revision, task_ref=task, detail="full", max_content=2800)
        token = self.page(original)["continuation_token"]
        self.assertIsNotNone(token)
        # The first page stops inside the weighted characters, well past the ASCII prefix.
        self.assertGreater(self.page(original)["items"][0]["selected_span"]["bytes"][1], 4000 + 40)
        raised = []
        reference = self.inst.delivery.sizer

        class Weighted:
            identity = reference.identity

            def count(self, text):
                return reference.count(text) + 200 * text.count(heavy)

        class Recording(delivery.NothingFits):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                raised.append(self)

        def later(remaining):
            self.set_remaining(task, remaining)
            raised.clear()
            with mock.patch.object(reads, "NothingFits", Recording), \
                    mock.patch.object(self.inst.delivery, "sizer", Weighted()):
                out = self.tool("expand", continuation=token, task_ref=task)
            env = self.envelope(out)
            self.assertEqual(env["bounds"]["task_remaining"], remaining)
            return out, env

        # (p3) Below both pages: the estimate is the later page's.
        out, env = later(1)
        self.assertIsNone(out["result"])
        measured, = raised
        first, row = measured.minimum, measured.later_minimum
        self.assertLess(first + 1, row)
        self.assertLessEqual(row, delivery.CLASS_LIMITS["recall"])
        call, = env["next_calls"]
        self.assertTrue(is_id(call["approval_ref"]))
        self.assertEqual(env["next_calls"], [{"call": "escalate", "by": "owner_direct_entry",
                                             "estimated_content_ref": row,
                                             "approval_ref": call["approval_ref"], "task_ref": task}])
        # (p2) Between the pages: an escalation for the later page, never a restart that could
        # only send again the bytes the agent holds.
        between = (first + row) // 2
        out, env = later(between)
        self.assertIsNone(out["result"])
        measured, = raised
        self.assertLess(measured.minimum, between)
        self.assertLess(between, measured.later_minimum)
        call, = env["next_calls"]
        self.assertTrue(is_id(call["approval_ref"]))
        self.assertEqual(env["next_calls"], [{"call": "escalate", "by": "owner_direct_entry",
                                             "estimated_content_ref": measured.later_minimum,
                                             "approval_ref": call["approval_ref"], "task_ref": task}])
        # With the later page's measure and a margin for a fresh token, the continuation is served.
        out, env = later(row + 40)
        self.assertEqual(raised, [])
        self.assertGreater(self.page(out)["items"][0]["selected_span"]["bytes"][0], 0)

    def test_RF1_f_overview_fallbacks_keep_task_and_selection(self):
        self.own("overview fixture")
        task, scope = self.escaped_task(), self.ids["scope"]
        for operation in ("get_overview", "get_context"):
            for maximum, expired in ((0, False), (0, True), (1, False), (1, True)):
                with self.subTest(operation=operation, maximum=maximum, expired=expired):
                    with mock.patch.object(overview, "time", SCAN_CLOCK):
                        if expired:
                            with mock.patch.object(overview.Scan, "check", side_effect=overview.ScanExpired):
                                out = self.tool(operation, level="L1", scope=scope, task_ref=task, max_content=maximum)
                        else:
                            out = self.tool(operation, level="L1", scope=scope, task_ref=task, max_content=maximum)
                        call = self.recovery(out, operation, task, {"level", "scope", "detail"})
                        self.assertTrue(call["args"]["scope"] == scope)
                        self.assertEqual((call["args"]["level"], call["args"]["detail"]), ("L1", "index"))
                        follow = self.follow_same_task(out, call)
                    self.assertEqual(self.page(follow)["level"], "L1")

    def test_RF1_f_explain_access_fallback_accounts_to_same_task(self):
        task = self.escaped_task()
        target = self.own("access fixture")
        real_envelope = self.inst.delivery.envelope

        def full_overflows(fields):
            if fields["detail"] == "full":
                raise delivery.EnvelopeTooLarge()
            return real_envelope(fields)

        with mock.patch.object(self.inst.delivery, "envelope", side_effect=full_overflows):
            out = self.tool("explain_access", target=target, task_ref=task, detail="full")
        call = self.recovery(out, "explain_access", task, {"target", "detail"})
        self.assertEqual(call["args"]["detail"], "index")
        follow = self.follow_same_task(out, call, charged=False)
        self.assertEqual(self.envelope(follow)["result"]["decision"], "allowed")

    @mock.patch.object(overview, "time", SCAN_CLOCK)
    def test_RF1_f_overview_index_recovers_at_larger_content_bound(self):
        self.own("index fixture")
        task = self.escaped_task()
        for operation in ("get_overview", "get_context"):
            for maximum in (0, 1):
                with self.subTest(operation=operation, maximum=maximum):
                    out = self.tool(operation, detail="index", task_ref=task, max_content=maximum)
                    call = self.recovery(out, operation, task, {"detail", "max_content"})
                    self.assertEqual(call["args"]["max_content"], overview.LEVEL_LIMITS["L0"])
                    self.assertEqual(self.page(self.follow_same_task(out, call))["level"], "L0")

    @mock.patch.object(overview, "time", SCAN_CLOCK)
    def test_RF1_k_coordination_expand_fallback_preserves_task(self):
        revision = self.create()["revision_id"]
        task = self.escaped_task()
        for expired in (False, True):
            with self.subTest(expired=expired):
                if expired:
                    with mock.patch.object(overview.Scan, "check", side_effect=overview.ScanExpired):
                        out = self.tool("expand", revision=revision, detail="full", max_content=0, task_ref=task)
                else:
                    out = self.tool("expand", revision=revision, detail="full", max_content=0, task_ref=task)
                call = self.recovery(out, "expand", task, {"revision", "detail"})
                self.assertEqual(call["args"]["detail"], "index")
                self.assertTrue(self.page(self.follow_same_task(out, call))["lines"])


class InspectionRecovery(RecoveryFixture):
    def test_RF1_g_history_and_evidence_continuation_recoveries_restart(self):
        first = revision = self.own("initial history fixture")
        for _ in range(10):
            revision = self.applied("correct", revision, replacement="updated fixture")["revision_id"]
        evidence = self.own("evidence fixture")
        for _ in range(12):
            self.applied_rendering(evidence)
        task = self.escaped_task()
        for operation, args, name, maximum in (
            ("get_history", {"logical_id": self.logical(first)}, "revisions", 950),
            ("get_evidence", {"item": evidence}, "evidence", 800),
        ):
            with self.subTest(operation=operation):
                with mock.patch.object(delivery, "ENVELOPE_LIMIT", 1024):
                    original = self.tool(operation, **args, max_content=maximum, task_ref=task)
                page = self.page(original)
                self.assertGreater(len(page[name]), 0)
                envelope = self.envelope(original)
                self.assertGreater(envelope["counts"]["remaining"], 0)
                self.assertEqual(envelope["detail"], "index" if operation == "get_history" else "full")
                self.assertIn("continuation_token", page)
                continuation, = envelope["next_calls"]
                self.assertEqual(continuation["args"]["detail"], envelope["detail"])
                self.assertTrue(continuation["args"].get("task_ref") == task)
                continued = self.page(self.follow_same_task(original, continuation))
                self.assertTrue(continued[name][0] != page[name][0])
                later = self.tool(operation, **args, max_content=1, task_ref=task,
                                  continuation_token=page["continuation_token"])
                call = self.recovery(later, operation, task, {*args, "detail", "max_content"})
                again = self.page(self.follow_same_task(later, call))
                self.assertTrue(again[name][:len(page[name])] == page[name])
                zero = self.tool(operation, **args, max_content=0, task_ref=task)
                call = self.recovery(zero, operation, task, {*args, "detail", "max_content"})
                self.page(self.follow_same_task(zero, call))

    def test_RF1_k_history_full_falls_back_to_index(self):
        revision = self.own("full history fixture " * 1700)
        task = self.escaped_task()
        out = self.tool("get_history", logical_id=self.logical(revision), detail="full", task_ref=task)
        call = self.recovery(out, "get_history", task, {"logical_id", "detail", "max_content"})
        self.assertEqual(call["args"]["detail"], "index")
        self.page(self.follow_same_task(out, call))

    def test_C01_history_later_full_row_over_limit_steps_down(self):
        first = self.own("small revision fixture")
        second = self.applied("correct", first, replacement="large revised fixture " * 1700)["revision_id"]
        args = {"logical_id": self.logical(first), "task_ref": self.escaped_task(), "detail": "full"}
        initial = self.tool("get_history", **args)
        page = self.page(initial)
        self.assertTrue([row["revision_id"] for row in page["revisions"]] == [first])
        self.assertEqual(self.envelope(initial)["status"], "cut")

        later = self.tool("get_history", **args, continuation_token=page["continuation_token"])
        retry = self.recovery(later, "get_history", args["task_ref"], {"logical_id", "detail", "max_content"})
        self.assertEqual(retry["args"]["detail"], "index")
        rows = self.page(self.follow_same_task(later, retry))["revisions"]
        self.assertTrue([row["revision_id"] for row in rows] == [first, second])

        self.set_remaining(args["task_ref"], 150)
        measured = []
        later_page_size = reads.later_page_size

        def measure(*args):
            size = later_page_size(*args)
            measured.append(size)
            return size

        with mock.patch.object(reads, "later_page_size", side_effect=measure):
            exhausted = self.tool("get_history", **args, continuation_token=page["continuation_token"])
        env = self.envelope(exhausted)
        self.assertEqual(env["bounds"]["task_remaining"], 150)
        self.assertEqual(len(measured), 2)
        full_size, index_size = measured
        self.assertGreater(full_size, delivery.CLASS_LIMITS["recall"])
        self.assertLess(150, index_size)
        self.assertLess(index_size, delivery.CLASS_LIMITS["recall"])
        call, = env["next_calls"]
        self.assertTrue(is_id(call["approval_ref"]))
        self.assertEqual(env["next_calls"], [{"call": "escalate", "by": "owner_direct_entry",
                                             "estimated_content_ref": index_size,
                                             "approval_ref": call["approval_ref"], "task_ref": args["task_ref"]}])

    def test_F_11D_02_index_history_later_row_controls_recovery(self):
        # Q3-9 (p2), (p3) for `get_history` at index, with no fallback (D4 0.69 §10.10, D-202;
        # F-11D-02). An index row grows only with its controls, so the later revision is given
        # fixed control rows; the row stays the same between calls, as the history fingerprint needs.
        first = self.own("small revision fixture")
        second = self.applied("correct", first, replacement="small replacement fixture")["revision_id"]
        revisions = history._revisions

        def wide_second(*args):
            rows = revisions(*args)
            for item, *_ in rows:
                if item["revision_id"] == second:
                    item["controls"] += [{"control_id": f"fixture-control-{n:03}", "kind": "suppression",
                                          "state": "active", "time": item["committed_at"]} for n in range(25)]
            return rows

        args = {"logical_id": self.logical(first), "detail": "index", "task_ref": self.escaped_task()}
        with mock.patch.object(history, "_revisions", side_effect=wide_second):
            initial = self.tool("get_history", **args, max_content=1000)
            page = self.page(initial)
            self.assertTrue([row["revision_id"] for row in page["revisions"]] == [first])
            self.later_escalation(initial, "get_history", args, page["continuation_token"])

    def test_R2_01_full_history_steps_down_when_later_row_exhausts_allowance(self):
        first = self.own("small revision fixture")
        second = self.applied("correct", first, replacement="long later fixture " * 420)["revision_id"]
        args = {"logical_id": self.logical(first), "detail": "full", "task_ref": self.escaped_task()}
        initial = self.tool("get_history", **args, max_content=1000)
        page = self.page(initial)
        self.assertTrue([row["revision_id"] for row in page["revisions"]] == [first])
        self.assertIn("continuation_token", page)
        self.assertLess(self.envelope(initial)["sizes"]["content_ref"], 1100)
        self.set_remaining(args["task_ref"], 1100)
        later = self.tool("get_history", **args, continuation_token=page["continuation_token"])
        retry = self.recovery(later, "get_history", args["task_ref"], {"logical_id", "detail", "max_content"})
        self.assertEqual(retry["args"]["detail"], "index")
        self.assertLess(retry["estimated_content_ref"], 1100)
        rows = self.page(self.follow_same_task(later, retry))["revisions"]
        self.assertTrue([row["revision_id"] for row in rows] == [first, second])

        self.set_remaining(args["task_ref"], 1)
        exhausted = self.tool("get_history", **args, continuation_token=page["continuation_token"])
        calls = self.envelope(exhausted)["next_calls"]
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].get("call"), "escalate")
        self.assertGreater(calls[0]["estimated_content_ref"], 1)
        self.assertLess(calls[0]["estimated_content_ref"], 1100)

    def test_C07_explain_access_refusal_accounts_to_validated_task(self):
        task = self.escaped_task()
        out = self.tool("explain_access", target="invalid", task_ref=task)
        env = self.envelope(out)
        self.assertEqual(env["error"], {"error": "not_found_or_unauthorized"})
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        task_key = self.inst.delivery.allowance(caller, task).task_key
        self.assertTrue(self.release_row(env["release_record_ref"])[4] == task_key)

    def test_RF1_h_explain_access_enforces_shared_escaped_task_bound(self):
        task = self.escaped_task(over=True)
        for operation, args in (("explain_access", {}), ("search", {"query_text": "fixture"})):
            with self.subTest(operation=operation):
                out = self.tool(operation, **args, task_ref=task)
                self.assertEqual(self.envelope(out)["error"], {"error": "plan_invalid", "reason": "task_ref"})
                self.assertIsNone(out["result"])


class OfferRecovery(RecoveryFixture):
    def offer_state(self):
        counts = [self.sql(f"SELECT count(*) FROM canonical.{table} WHERE tenant_id = %s", (self.tenant,))[0][0]
                  for table in ("coordination", "key_registry_entry", "result_record", "idempotency")]
        non_release = self.sql("SELECT count(*) FROM canonical.record WHERE tenant_id = %s AND kind <> 'release'",
                               (self.tenant,))[0][0]
        return [*counts, non_release]

    def test_RF1_l_key_offer_recovers_and_all_released_pages_admit_the_second_call(self):
        task = self.escaped_task()
        label = "shared offer fixture"
        with mock.patch.dict(delivery.CLASS_LIMITS, {"recall": 16000}):
            first = self.create(key=label)
            for _ in range(14):
                self.create(key=label, choice={"reuse": first["key_id"]})
        args = {"kind": "commitment", "key": label, "value": "offer fixture", "declarations": [{"kind": "none"}]}
        with mock.patch.dict(delivery.CLASS_LIMITS, {"recall": 1300}):
            out = self.tool("record_coordination", **args, task_ref=task, max_content=1)
            call = self.recovery(out, "record_coordination", task, {"offer_ref", "max_content"})
            self.assertEqual(call["args"]["max_content"], 1300)
            self.assertGreater(call["estimated_content_ref"], 1)
            before = self.offer_state()
            with mock.patch.object(delivery, "ENVELOPE_LIMIT", 1024):
                page_out = self.follow_same_task(out, call)
                self.assertIsNotNone(self.page(page_out)["key_offer"]["continuation_token"])
                shown = 0
                for _ in range(15):
                    self.assertEqual(self.offer_state(), before)
                    page = self.page(page_out)["key_offer"]
                    self.assertTrue(page["offer_id"] == call["args"]["offer_ref"])
                    shown += len(page["similar_open_records"])
                    if page["continuation_token"] is None:
                        self.assertEqual(shown, page["total"])
                        break
                    next_call, = self.envelope(page_out)["next_calls"]
                    self.assertTrue(next_call["args"].get("task_ref") == task)
                    self.assertEqual(set(next_call["args"]), {"offer_ref", "continuation_token", "max_content", "task_ref"})
                    self.assertTrue(next_call["args"]["offer_ref"] == call["args"]["offer_ref"])
                    self.assertEqual(next_call["args"]["max_content"], call["args"]["max_content"])
                    page_out = self.follow_same_task(page_out, next_call)
                else:
                    self.fail("key offer did not complete")
        offer_ref = call["args"]["offer_ref"]
        peer = self.session()
        latest, = self.sql("SELECT result_id FROM canonical.result_record WHERE tenant_id = %s "
                           "AND operation = 'session_open' ORDER BY commit_position DESC LIMIT 1",
                           (self.tenant,))[0]
        for conn, identity in ((peer, offer_ref), (self.mcp, new_id()), (self.mcp, latest)):
            refused = self.tool("record_coordination", conn, offer_ref=identity)
            self.assertEqual(self.envelope(refused)["error"], {"error": "not_found_or_unauthorized"})
        forbidden = {"kind": "commitment", "key": label, "value": "fixture", "due": None, "supersedes": new_id(),
                     "decision": {}, "key_offer_ref": offer_ref, "key_choice": {}, "declarations": [],
                     "request_id": new_id(), "unknown": True}
        for conn, identity in ((self.mcp, offer_ref), (peer, offer_ref), (self.mcp, new_id())):
            for field, value in forbidden.items():
                refused = self.tool("record_coordination", conn, offer_ref=identity, **{field: value})
                self.assertEqual(self.envelope(refused)["error"], {"error": "plan_invalid", "reason": "argument"})
        committed = self.tool("record_coordination", **args, key_offer_ref=offer_ref,
                              key_choice={"reuse": first["key_id"]})
        self.assertIsNone(self.envelope(committed)["error"])
        self.assertIn("revision_id", self.envelope(committed)["result"])
        direct = self.connection("cli")
        own_offer = self.page(self.tool("record_coordination", direct, **args))["key_offer"]["offer_id"]
        other = self.connection("cli")
        other._home = self.ids["scope"]
        other.owner = self.ids["services"]["cli"]
        refused = self.tool("record_coordination", other, offer_ref=own_offer)
        self.assertEqual(self.envelope(refused)["error"], {"error": "not_found_or_unauthorized"})

    def test_C06_size_only_publication_does_not_complete_an_empty_offer(self):
        args = {"kind": "commitment", "key": "empty offer fixture", "value": "fixture",
                "declarations": [{"kind": "none"}]}
        task = self.escaped_task()
        out = self.tool("record_coordination", **args, task_ref=task, max_content=0)
        call = self.recovery(out, "record_coordination", task, {"offer_ref", "max_content"})
        choice = {"key_offer_ref": call["args"]["offer_ref"],
                  "key_choice": {"new": {"label": args["key"], "language": "en"}}}
        refused = self.tool("record_coordination", **args, **choice)
        self.assertEqual(self.envelope(refused)["error"], {"error": "plan_invalid", "reason": "key_offer_incomplete"})
        offer = self.page(self.follow_same_task(out, call))["key_offer"]
        self.assertEqual(offer["similar_open_records"], [])
        committed = self.tool("record_coordination", **args, **choice)
        self.assertIsNone(self.envelope(committed)["error"])
        self.assertIn("revision_id", self.envelope(committed)["result"])

    def test_R2_04_offer_later_row_exhausts_the_allowance(self):
        label = "chrysanthemum dendrochronology"
        first = self.create(key=label)
        second = self.create(key=label, choice={"reuse": first["key_id"]})
        args = {"kind": "commitment", "key": label, "value": "fixture",
                "declarations": [{"kind": "none"}], "task_ref": self.escaped_task()}
        items = coordination.offer_items

        def wide_second_item(*args):
            for item, refs, scope in items(*args):
                if item["revision_id"] == second["revision_id"]:
                    item["key"]["labels"]["en"] = "long later fixture " * 420
                yield item, refs, scope

        with mock.patch.object(coordination, "offer_items", side_effect=wide_second_item):
            initial = self.tool("record_coordination", **args, max_content=1000)
            offer = self.page(initial)["key_offer"]
            self.assertEqual(offer["total"], 2)
            self.assertTrue([item["revision_id"] for item in offer["similar_open_records"]] == [first["revision_id"]])
            self.later_escalation(initial, "record_coordination",
                                  {"offer_ref": offer["offer_id"], "task_ref": args["task_ref"]},
                                  offer["continuation_token"], notice=True)


class ZeroRecovery(RecoveryFixture):
    def check_recovery_allowance(self, operation, task, call, class_limit):
        args = call["args"]
        if "max_content" in args:
            self.assertEqual(args["max_content"], class_limit)
        need = call.get("estimated_content_ref", class_limit)
        if operation == "search":
            structure = call["estimated_structure_ref"]
            need += structure + search.reissue_margin(structure)
        if operation == "discover":
            need += search.reissue_margin(need)
        self.assertGreaterEqual(self.remaining(task), need)

    @mock.patch.object(overview, "time", SCAN_CLOCK)
    def test_RF1_m_zero_bound_recovers_each_route_and_empty_search(self):
        task = self.escaped_task()
        revision = self.own("zero-limit fixture")
        coordination = self.create()["revision_id"]
        routes = (
            ("search", {"query_text": revision, "consequence_class": "recall"}, {"plan_ref", "page_size"}),
            ("discover", {}, {"plan_ref", "max_content"}),
            ("expand", {"revision": coordination, "detail": "index"}, {"revision", "detail", "max_content"}),
            ("get_history", {"logical_id": self.logical(revision)}, {"logical_id", "detail", "max_content"}),
            ("delete_preview", {"targets": [revision]}, {"preview_ref", "max_content"}),
        )
        for operation, args, fields in routes:
            with self.subTest(operation=operation):
                out = self.tool(operation, **args, task_ref=task, max_content=0)
                call = self.recovery(out, operation, task, fields)
                self.check_recovery_allowance(operation, task, call, self.envelope(out)["bounds"]["class_limit"])
                page = self.page(self.follow_same_task(out, call))
                if operation == "search":
                    self.assertTrue(page["groups"]["exact"] == [revision])
        empty = self.tool("search", query_text=new_id(), consequence_class="recall", task_ref=task, max_content=0)
        call = self.recovery(empty, "search", task, {"plan_ref", "page_size"})
        self.check_recovery_allowance("search", task, call, self.envelope(empty)["bounds"]["class_limit"])
        out = self.follow_same_task(empty, call)
        self.assertEqual(self.page(out)["items"], [])
        self.assertEqual(self.envelope(out)["sizes"]["content_ref"], 0)
        self.assertGreater(self.envelope(out)["sizes"]["structure_ref"], 0)


class TerminalRecovery(RecoveryFixture):
    def check_terminal(self, out, reason):
        envelope = self.envelope(out)
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertIsNone(out["result"])
        self.assertIsNone(out["content"])
        if envelope["operation"] == "search":
            self.assertIsNotNone(out["right_id"])
            self.assertEqual(self.release_row(envelope["release_record_ref"])[:2], ("content", 0))
        else:
            self.assertIsNone(out["right_id"])
        self.assertEqual(envelope["next_calls"], [])
        self.assertNotIn("next_calls_omitted", envelope)
        self.assertEqual(envelope.get("recovery_unavailable"), {"reason": reason})
        self.assertEqual(envelope["sizes"]["envelope_ref"], self.sizer.count(out["envelope"]))
        self.assertLessEqual(envelope["sizes"]["envelope_ref"], 256)

    def oversized_evidence_first_page(self):
        source = self.own("evidence source fixture")
        revision = self.own("evidence target fixture", declarations=[
            {"kind": "referent", "referent_ref": source, "mention": "long evidence fixture " * 1700}])
        args = {"item": revision, "task_ref": self.escaped_task()}
        initial = self.tool("get_evidence", **args)
        page = self.page(initial)
        self.assertEqual([row["kind"] for row in page["evidence"]], ["span"])
        self.assertEqual(self.envelope(initial)["status"], "cut")
        self.assertIn("continuation_token", page)
        return args, page["continuation_token"], self.envelope(initial)["sizes"]["content_ref"]

    def test_C01_later_evidence_row_over_limit_is_terminal(self):
        args, continuation, _ = self.oversized_evidence_first_page()
        later = self.tool("get_evidence", **args, continuation_token=continuation)
        self.check_terminal(later, "page_over_limits")
        # D-202 (D4 0.69 R-41): the over-limit later row is judged before the allowance, so a
        # remaining allowance below the first page gets page_over_limits, not an escalation (Q3-9 (p1)).
        self.set_remaining(args["task_ref"], 1)
        short = self.tool("get_evidence", **args, continuation_token=continuation)
        self.assertEqual(self.envelope(short)["bounds"]["task_remaining"], 1)
        self.check_terminal(short, "page_over_limits")

    def test_R3_01_over_limit_evidence_row_cannot_use_more_allowance(self):
        args, continuation, first_size = self.oversized_evidence_first_page()
        remaining = 3000
        self.assertLess(first_size, remaining)
        self.assertLess(remaining, delivery.CLASS_LIMITS["recall"])
        self.set_remaining(args["task_ref"], remaining)
        later = self.tool("get_evidence", **args, continuation_token=continuation)
        self.assertEqual(self.envelope(later)["bounds"]["task_remaining"], remaining)
        self.check_terminal(later, "page_over_limits")

    def test_R2_01_evidence_later_row_exhausts_the_allowance(self):
        source = self.own("evidence source fixture")
        revision = self.own("evidence target fixture", declarations=[
            {"kind": "referent", "referent_ref": source, "mention": "long later fixture " * 420}])
        args = {"item": revision, "task_ref": self.escaped_task()}
        initial = self.tool("get_evidence", **args, max_content=1000)
        page = self.page(initial)
        self.assertEqual([row["kind"] for row in page["evidence"]], ["span"])
        self.later_escalation(initial, "get_evidence", args, page.get("continuation_token"))

    def test_C06_explain_access_index_overflow_has_no_retry(self):
        task = self.escaped_task()
        target = self.own("access fixture")
        real_envelope = self.inst.delivery.envelope

        def index_overflows(fields):
            if fields["detail"] == "index":
                raise delivery.EnvelopeTooLarge()
            return real_envelope(fields)

        with mock.patch.object(self.inst.delivery, "envelope", side_effect=index_overflows):
            out = self.tool("explain_access", target=target, detail="index", task_ref=task)
        self.check_terminal(out, "page_over_limits")

    @mock.patch.object(overview, "time", SCAN_CLOCK)
    def test_RF1_n_overview_reports_terminal_page_and_unreadable_coverage(self):
        self.create()
        task = self.escaped_task()
        probe = self.tool("get_overview", detail="index")
        self.assertTrue(self.page(probe)["lines"])
        with mock.patch.dict(overview.LEVEL_LIMITS, {"L0": 1}):
            over = self.tool("get_overview", detail="index", max_content=1, task_ref=task)
        self.check_terminal(over, "page_over_limits")
        lines = ["Synthetic mandatory restore coverage fixture " * 20] * 100
        with mock.patch.object(restore_coverage, "gap_lines", return_value=lines):
            over = self.tool("get_overview", detail="index", task_ref=task)
        self.check_terminal(over, "page_over_limits")
        for allowance in (50_000, 1, 0):
            with self.subTest(allowance=allowance), \
                    mock.patch.object(self.inst.delivery, "initial_allowance", allowance), \
                    mock.patch.object(restore_coverage, "gap_lines",
                                      side_effect=psycopg.OperationalError) as failed:
                out = self.tool("get_overview", detail="index", max_content=0, task_ref=task)
                failed.assert_called_once()
                self.check_terminal(out, "coverage_unavailable")

    def test_RF1_n_search_and_discover_report_page_over_limits(self):
        revision = self.own("terminal search fixture")
        task = self.escaped_task()
        search_args = {"query_text": revision, "consequence_class": "recall"}
        probe = self.tool("search", **search_args)
        self.assertTrue(self.page(probe)["groups"]["exact"] == [revision])
        with mock.patch.dict(search.STRUCTURE_LIMITS, dict.fromkeys(search.STRUCTURE_LIMITS, 24)):
            self.check_terminal(self.tool("search", **search_args, task_ref=task), "page_over_limits")
        with mock.patch.dict(search.CLASS_CAPS, {"orientation": (10, 2000, 24)}):
            self.check_terminal(self.tool("discover", task_ref=task), "page_over_limits")

    def test_RF1_n_retrieval_reads_required_coverage_before_sizing(self):
        task = self.escaped_task()
        self.own("coverage fixture")
        lines = ["Synthetic required restore coverage."]
        for operation, args in (("search", {"query_text": new_id(), "consequence_class": "recall"}),
                                ("discover", {})):
            with self.subTest(operation=operation):
                with mock.patch.object(restore_coverage, "gap_lines", return_value=lines):
                    out = self.tool(operation, **args, task_ref=task)
                self.assertEqual(self.page(out)["coverage"]["restore"], lines)
                self.assertIn(lines[0], out["content"])
                with mock.patch.object(restore_coverage, "gap_lines", side_effect=psycopg.OperationalError), \
                        mock.patch.object(self.inst.delivery, "initial_allowance", 0):
                    out = self.tool(operation, **args, task_ref=task, max_content=0)
                self.check_terminal(out, "coverage_unavailable")


@mock.patch.object(overview, "time", SCAN_CLOCK)
class LaterViewRecovery(RecoveryFixture):
    """Q3-9(g), (k), (q) and partial claims C-10.3-22, C-10.10-21, through dispatch and release."""

    def views(self, *, excerpt):
        refs = [self.own(f"Synthetic pagination source {i}.") for i in range(3)]
        authors = ("first author " * 85, "pending author " if excerpt else "pending author " * 175,
                   "third author " * 175)
        lines = [overview.Line(f"fixture-{i}", "Recent event", self.ids["scope"],
                               {"revision_id": ref, "kind": "direct_entry", "author": author,
                                "excerpt": "wide passage " * 185 if i == 1 and excerpt else "short"},
                               (overview.Source(ref, ("A",), ()),))
                 for i, (ref, author) in enumerate(zip(refs, authors, strict=True))]

        def assemble(state, scopes, position, detail, task, operation, home, revision, output):
            output.extend(lines)
            return 0, None

        def hits(conn, delivery, jobs, caller, query, processing, route, scopes, position,
                 home, cursor, budget, checkpoint, task, **kwargs):
            next_window = [1, refs[0], refs[1]] if excerpt and cursor is None else None
            return [], {"status": "complete"}, next_window

        with mock.patch.object(overview, "assemble", assemble), mock.patch.object(search, "context_hits", hits):
            for operation in ("get_overview", "get_context"):
                yield operation, {"task_ref": operation[-1], "detail": "excerpt" if excerpt else "index"}, refs

    def offered(self, out):
        env = self.envelope(out)
        self.assertIsNone(env["error"])
        self.assertNotIn("next_calls_omitted", env)
        self.assertLessEqual(self.sizer.count(out["envelope"]), 256)
        self.assertEqual(env["sizes"]["envelope_ref"], self.sizer.count(out["envelope"]))
        self.assertEqual(len(env["next_calls"]), 1)
        call, = env["next_calls"]
        return call

    def continuation(self, out, operation, args):
        if self.envelope(out).get("next_calls_omitted") == 1:
            # I-214 offers the same continuation in the result when it cannot ride in the envelope.
            token = self.page(out)["continuation_token"]
            self.assertIsNotNone(token)
            return {"tool": "upms_" + operation, "args": {**args, "continuation_token": token}}
        return self.offered(out)

    def first_request(self, operation, args, ref):
        zero = self.tool(operation, max_content=0, **args)
        quote = self.offered(zero)
        self.assertEqual(quote["args"]["detail"], "index")
        self.assertNotIn("continuation_token", quote["args"])
        request = {**args, "max_content": quote["estimated_content_ref"] + 35}
        first = self.tool(operation, **request)
        self.assertEqual([row["revision_id"] for row in self.page(first)["lines"]], [ref])
        return self.continuation(first, operation, request), quote["estimated_content_ref"]

    def test_p61_Q3_9_g_k_repeat_walks_the_pending_page_and_relaxes_the_bound(self):
        for operation, args, refs in self.views(excerpt=False):
            with self.subTest(operation=operation):
                first, _ = self.first_request(operation, args, refs[0])
                limited = self.follow(first)
                repeat = self.offered(limited)
                self.assertEqual(repeat, {"call": "repeat_without_max_content", "task_ref": args["task_ref"],
                                          "estimated_content_ref": repeat["estimated_content_ref"]})
                self.assertEqual(self.envelope(limited)["status"], "budget_limited")
                self.assertGreater(repeat["estimated_content_ref"], first["args"]["max_content"])
                request = {k: v for k, v in first["args"].items() if k != "max_content"}
                zero = self.tool(operation, max_content=0, **request)
                self.assertIsNone(zero["result"])
                self.assertEqual(self.offered(zero)["call"], "repeat_without_max_content")
                with mock.patch.object(restore_coverage, "gap_lines", side_effect=psycopg.OperationalError):
                    unavailable = self.envelope(self.tool(operation, max_content=0, **request))
                self.assertEqual((unavailable["next_calls"], unavailable["recovery_unavailable"]),
                                 ([], {"reason": "coverage_unavailable"}))
                left = self.remaining(args["task_ref"])
                out = self.follow({**first, "args": request})
                self.assertEqual(self.page(out)["lines"][0]["revision_id"], refs[1])
                self.assertEqual(left - self.remaining(args["task_ref"]), self.envelope(out)["sizes"]["content_ref"])
                onward = self.continuation(out, operation, args)
                self.assertNotIn("max_content", onward["args"])
                self.assertEqual(onward["args"]["task_ref"], args["task_ref"])
                self.assertEqual([row["revision_id"] for row in self.page(self.follow(onward))["lines"]], refs[2:])

    def test_p61_Q3_9_q_steps_down_or_approves_for_the_pending_page(self):
        for operation, args, refs in self.views(excerpt=True):
            with self.subTest(operation=operation):
                first, first_price = self.first_request(operation, args, refs[0])
                task = args["task_ref"]
                self.set_remaining(task, 1)
                exhausted = self.follow(first)
                pending = self.offered(exhausted)
                self.assertEqual(pending["call"], "escalate")
                price = pending["estimated_content_ref"]
                self.assertLess(price + 45, first_price)

                # Both index pages fit individually. One may have to pay again for the first page.
                self.set_remaining(task, first_price + 45)
                limited = self.follow(first)
                cost = self.envelope(limited)["sizes"]["content_ref"]
                self.assertEqual(self.page(limited)["lines"], [])
                self.set_remaining(task, price + cost - 45)
                limited = self.follow(first)
                cost = self.envelope(limited)["sizes"]["content_ref"]
                self.assertGreater(cost, 0)
                self.assertEqual(self.release_row(self.envelope(limited)["release_record_ref"])[1], cost)
                call = self.offered(limited)
                self.assertEqual(call.get("call"), "escalate", (price, cost, self.envelope(limited)))
                self.assertAlmostEqual(call["estimated_content_ref"], price, delta=25)

                # Force a bare envelope so the next choice sees exactly the task balance below.
                request = {**first["args"], "max_content": 0}
                self.set_remaining(task, (price + first_price) // 2)
                call = self.offered(self.tool(operation, **request))
                if operation == "get_overview":
                    self.assertEqual(call["call"], "escalate")  # the pending index page fits, its known restart does not
                    self.assertAlmostEqual(call["estimated_content_ref"], price, delta=25)
                    self.set_remaining(task, first_price + 45)
                    restart = self.offered(self.tool(operation, **request))
                    self.assertAlmostEqual(restart["estimated_content_ref"], first_price, delta=25)
                    self.set_remaining(task, (price + first_price) // 2)
                else:
                    restart = call
                    self.assertIsNone(restart["estimated_content_ref"])
                self.assertEqual(restart["args"], {"detail": "index", "task_ref": task})
                if operation == "get_overview":
                    state, = self.sql("SELECT state FROM canonical.retrieval_escalation WHERE approval_ref = %s",
                                      (call["approval_ref"],))[0]
                    replay = {k: v for k, v in request.items() if k not in ("task_ref", "max_content")}
                    self.assertEqual(state["arguments"], replay)
                    budget = {**state["budget"], "content_ref": state["budget"]["content_ref"] + 1}
                    other = escalation.offer(self.inst.delivery, authz.Caller(self.ids["owner"], self.mcp.session_id),
                                             self.ids["scope"], operation, task, budget, replay)
                    self.assertNotEqual(call["approval_ref"], other)
                    approved = self.ok(self.connection("cli"), "approve", approval_ref=call["approval_ref"])
                    estimate = call["estimated_content_ref"]
                    self.assertEqual(approved["budget"]["content_ref"], estimate + estimate // 20 + 64)
                    self.set_remaining(task, 1)
                    out = self.follow({**approved["next_call"], "args": {**approved["next_call"]["args"], "task_ref": task}})
                    self.assertEqual(self.page(out)["lines"][0]["revision_id"], refs[1])
                    self.assertEqual(self.envelope(out)["detail"], "index")
                else:
                    self.set_remaining(task, first_price + 45)
                    out = self.follow(restart)
                    self.assertEqual([row["revision_id"] for row in self.page(out)["lines"]], refs[:1])
                    out = self.follow(self.continuation(out, operation, restart["args"]))
                    call = self.offered(out)
                    self.assertEqual(call["call"], "escalate")
                    self.assertAlmostEqual(call["estimated_content_ref"], price, delta=25)


class AllowanceRecovery(RecoveryFixture):
    def escalation(self, out):
        envelope = self.envelope(out)
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertIsNone(out["result"])
        self.assertIsNone(out["content"])
        self.assertNotIn("recovery_unavailable", envelope)
        self.assertEqual(len(envelope["next_calls"]), 1)
        call, = envelope["next_calls"]
        self.assertEqual((call.get("call"), call.get("by")), ("escalate", "owner_direct_entry"))
        self.assertIs(type(call.get("estimated_content_ref")), int)
        self.assertGreater(call["estimated_content_ref"], 1)
        self.assertLessEqual(self.sizer.count(out["envelope"]), 256)
        return call

    @mock.patch.object(overview, "time", SCAN_CLOCK)
    def test_RF1_o_short_allowance_escalates_before_retry_or_class_reason(self):
        task = self.escaped_task()
        revision = self.own("short-allowance fixture")
        for operation, args in (
            ("get_history", {"logical_id": self.logical(revision), "detail": "index"}),
            ("delete_preview", {"targets": [revision]}),
        ):
            with self.subTest(operation=operation), mock.patch.object(self.inst.delivery, "initial_allowance", 1):
                self.escalation(self.tool(operation, **args, task_ref=task, max_content=0))
        with mock.patch.object(self.inst.delivery, "initial_allowance", 0):
            self.escalation(self.tool("get_overview", task_ref=task))

    def test_RF1_o_discover_allowance_includes_reissue_margin(self):
        self.own("discover margin fixture")
        task = self.escaped_task()
        with mock.patch.object(discover.tokens, "issue", return_value="fixture-token"):
            probe = self.tool("discover", task_ref=task, max_content=0)
            call = self.recovery(probe, "discover", task, {"plan_ref", "max_content"})
            need = call["estimated_content_ref"]
            allowance = need + search.reissue_margin(need) // 2
            self.assertLess(allowance, need + search.reissue_margin(need))
            with mock.patch.object(self.inst.delivery, "initial_allowance", allowance):
                out = self.tool("discover", task_ref=task, max_content=0)
            retry = self.escalation(out)
            self.assertLessEqual(retry["estimated_content_ref"], allowance)
            self.assertLess(allowance, retry["estimated_content_ref"] + search.reissue_margin(retry["estimated_content_ref"]))
