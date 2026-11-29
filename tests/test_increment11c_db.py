"""RF-1 through daemon dispatch, the pinned tokenizer and canonical release accounting."""
from __future__ import annotations

import json
import os
from unittest import SkipTest, mock

from upms import authz, delivery, mcp, overview, refsize
from upms.ids import new_id

from . import test_deletion
from .test_overview import SCAN_CLOCK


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
        self.assertIsNone(out["right_id"])
        self.assertNotIn("next_calls_omitted", envelope)
        self.assertEqual(len(envelope["next_calls"]), 1)
        call, = envelope["next_calls"]
        self.assertEqual(call["tool"], "upms_" + operation)
        self.assertEqual(set(call["args"]), {*fields, "task_ref"})
        self.assertTrue(call["args"]["task_ref"] == task, "recovery lost the task reference")
        size = self.sizer.count(out["envelope"])
        self.assertEqual(size, envelope["sizes"]["envelope_ref"])
        self.assertLessEqual(size, 256)
        return call

    def remaining(self, task):
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        allowance = self.inst.delivery.allowance(caller, task)
        return self.inst.delivery.remaining(caller, allowance)

    def follow_same_task(self, limited, call, *, charged=True):
        task = call["args"]["task_ref"]
        before = self.remaining(task)
        out = self.follow(call)
        envelope = self.envelope(out)
        amount = envelope["sizes"]["content_ref"]
        self.assertIn(envelope["status"], {"complete", "cut"})
        self.assertEqual(envelope["bounds"]["task_remaining"], before)
        self.assertEqual(self.remaining(task), before - amount)
        self.assertEqual(amount > 0, charged)
        probe = self.release_row(self.envelope(limited)["release_record_ref"])
        followed = self.release_row(envelope["release_record_ref"])
        self.assertIsNotNone(probe[4])
        self.assertTrue(probe[4] == followed[4], "release was attributed to another task")
        return out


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
        followed = self.follow_same_task(out, call)
        page = self.page(followed)
        self.assertTrue(page["result_id"] == call["args"]["preview_ref"])
        self.assertTrue(page["items"][0]["revision_id"] == min(targets))
        seen = []
        self.assertIn("continuation_token", page)
        while "continuation_token" in page:
            self.assertNotIn("confirmation_token", page)
            seen.extend(item["revision_id"] for item in page["items"])
            page = self.page(self.tool("delete_preview", **call["args"],
                                       continuation_token=page["continuation_token"]))
        seen.extend(item["revision_id"] for item in page["items"])
        self.assertTrue(seen == sorted(targets))
        self.assertEqual(self.envelope(self.confirm(page["confirmation_token"], self.mcp,
                                                    task_ref=task))["result"]["status"], "scheduled")


class PreviewRecovery(PreviewFixture):
    def test_RF1_b_confirm_fresh_preview_recovery_keeps_preview_changed(self):
        task, tag = self.escaped_task(), "fixture_rf1_confirm"
        with mock.patch.dict(authz.TAG_SEMANTICS, {tag: lambda caller: True}):
            first = self.own("first eligible record")
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], first))
            token, _, _ = self.preview({"plan": {"tag": tag}}, self.mcp)
            added = self.own("second eligible record")
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], added))
            out = self.confirm(token, self.mcp, task_ref=task, max_content=1)
            call = self.preview_recovery(out, task)
            followed = self.follow_same_task(out, call)
            page = self.page(followed)
            self.assertEqual(self.envelope(followed)["error"], {"error": "preview_changed"})
            self.assertEqual(page["status"], "preview_changed")
            self.assertTrue({item["revision_id"] for item in page["items"]} == {first, added})
            self.assertEqual(self.envelope(self.confirm(page["confirmation_token"], self.mcp))["result"]["status"],
                             "scheduled")

    def test_RF1_c_preview_recovery_from_continuation_starts_again(self):
        task = self.escaped_task()
        _, args, original = self.initial(24, task, 550)
        first = self.page(original)
        self.assertIn("continuation_token", first)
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
        for args in ({"targets": [target]}, {"request_id": new_id()}, {"unknown": True}):
            refused = self.tool("delete_preview", preview_ref=identity, **args)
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


class StatusRecovery(RecoveryFixture):
    def test_RF1_d_status_continuation_restarts_and_fresh_retrieval_keeps_task(self):
        task = self.escaped_task()
        revision = self.own("status fixture")
        self.own("whole-scope deletion guard")
        for _ in range(10):
            self.page(self.tool("expand", revision=revision))
        identity = self.drop([revision], self.mcp)["deletion_id"]
        first = self.page(self.tool("deletion_status", deletion_id=identity, task_ref=task, max_content=750))
        self.assertIsNotNone(first["continuation_token"])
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
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s", ([tag], b))
            self.sql("UPDATE canonical.deletion SET execute_at = now() - interval '1 second' WHERE deletion_id = %s",
                     (scheduled,))
            self.inst.purge.tick()
            status = self.tool("deletion_status", deletion_id=scheduled, task_ref=task)
            retrieve, = self.envelope(status)["next_calls"]
            self.assertEqual(retrieve["tool"], "upms_deletion_status")
            self.assertTrue(retrieve["args"] == {"deletion_id": scheduled, "fresh_preview": True, "task_ref": task})
            fresh = self.page(self.follow_same_task(status, retrieve))
            self.assertEqual(fresh["status"], "preview_changed")
            empty = self.follow({**retrieve, "args": {**retrieve["args"], "max_content": 1}})
            call = self.recovery(empty, "delete_preview", task, {"preview_ref", "max_content"})
            self.assertTrue(call["args"]["preview_ref"] == fresh["result_id"])
            page = self.page(self.follow_same_task(empty, call))
            self.assertEqual(page["status"], "preview_changed")
            self.assertTrue({item["revision_id"] for item in page["items"]} == {a, b})
            other = self.tool("delete_preview", self.connection("cli"), preview_ref=page["result_id"])
            self.assertEqual(self.envelope(other)["error"], {"error": "not_found_or_unauthorized"})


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

    def test_RF1_f_overview_fallbacks_keep_task_and_selection(self):
        self.own("overview fixture")
        task, scope = self.escaped_task(), self.ids["scope"]
        for operation in ("get_overview", "get_context"):
            for maximum, expired in ((0, False), (1, False), (1, True)):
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
            ("get_evidence", {"item": evidence}, "evidence", 620),
        ):
            with self.subTest(operation=operation):
                original = self.tool(operation, **args, max_content=maximum, task_ref=task)
                page = self.page(original)
                self.assertGreater(len(page[name]), 0)
                self.assertGreater(self.envelope(original)["counts"]["remaining"], 0)
                self.assertIn("continuation_token", page)
                later = self.tool(operation, **args, max_content=1, task_ref=task,
                                  continuation_token=page["continuation_token"])
                call = self.recovery(later, operation, task, {*args, "detail", "max_content"})
                again = self.page(self.follow_same_task(later, call))
                self.assertTrue(again[name][:len(page[name])] == page[name])
                zero = self.tool(operation, **args, max_content=0, task_ref=task)
                call = self.recovery(zero, operation, task, {*args, "detail", "max_content"})
                self.page(self.follow_same_task(zero, call))

    def test_RF1_h_explain_access_enforces_shared_escaped_task_bound(self):
        task = self.escaped_task(over=True)
        for operation, args in (("explain_access", {}), ("search", {"query_text": "fixture"})):
            with self.subTest(operation=operation):
                out = self.tool(operation, **args, task_ref=task)
                self.assertEqual(self.envelope(out)["error"], {"error": "plan_invalid", "reason": "task_ref"})
                self.assertIsNone(out["result"])
