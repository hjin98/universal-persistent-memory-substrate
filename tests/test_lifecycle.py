"""Increment 13b branches through the daemon, the scripted MCP owner and canonical reads."""
from __future__ import annotations

import concurrent.futures
import io
import json
import os
import select
import socket
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock

from upms import cli, daemon, delivery, history, lifecycle, mcp, recovery_log, refsize
from upms.errors import UpmsError
from upms.ids import new_id

from . import test_skeleton as skeleton
from .test_coordination import CoordinationCase
from .test_recovery_log import Unavailable
from .test_session_capture import NONE, fields


class PureLifecycle(unittest.TestCase):
    def test_T04_X23_utf8_retained_bytes_and_offsets(self):
        raw = "Aé中🙂B".encode()
        kept, offsets = lifecycle.retain(raw, [[1, 3], [6, 10]])
        self.assertEqual(kept, "A中B".encode())
        self.assertEqual(offsets, [[0, 1, 0], [1, 4, 3], [4, 5, 10]])
        self.assertEqual(lifecycle.retain(raw, [[0, len(raw)]]), (b"", []))
        for ranges in ([[2, 3]], [[1, 5]], [[-1, 1]], [[1, len(raw) + 1]], [[1, 6], [3, 6]]):
            with self.subTest(ranges=ranges), self.assertRaises(UpmsError) as refusal:
                lifecycle.retain(raw, ranges)
            self.assertEqual(refusal.exception.to_dict(),
                             {"error": "capture_rejected", "reason": "redaction_boundary"})

    def test_HIST1_excerpt_preserves_changed_spelling(self):
        self.assertEqual(history._changed("Ship naïve v1 now.", "Ship naïve v2 now."),
                         {"offset": 12, "old": "1", "new": "2"})

    def test_X23_V66_new_tool_routes_and_cli_history_send_order(self):
        for operation in (*lifecycle.WRITE_OPERATIONS, "get_history", "get_evidence"):
            tool = "upms_" + operation
            self.assertEqual(mcp.TOOL_OPERATIONS[tool], operation)
            self.assertEqual(len([t for t in mcp.TOOLS if t["name"] == tool]), 1)
            if operation in lifecycle.WRITE_OPERATIONS:
                self.assertIn("request_id", mcp.tool_args(tool, {}))
        defs = json.dumps(mcp.TOOLS, separators=(",", ":"))
        # The binding 2,000-token bound is the pinned tokenizer's (test_skeleton.Tokenizer, 11a SRCH-1);
        # the stand-in overcounts this text by about a fifth, so its proxy bound is 2,400 (as in 11a).
        self.assertLessEqual(refsize.StandInTokens().count(defs), 2400)
        client = mock.MagicMock()
        client.__enter__.return_value = client
        client.call.side_effect = [
            {"envelope": '{"error":null}', "result": '{"revisions":[]}', "content": "revision history",
             "right_id": "right"}, {}, {}]
        logical = new_id()
        with mock.patch.object(cli, "disable_dumps"), mock.patch.object(cli.config, "load"), \
                mock.patch.object(cli, "_client", return_value=client), mock.patch("sys.stdout", io.StringIO()):
            self.assertEqual(cli.main(["history", logical]), 0)
        self.assertEqual(client.call.call_args_list, [mock.call("get_history", logical_id=logical),
                                                     mock.call("begin_send", right_id="right"),
                                                     mock.call("end_send", right_id="right")])


class LifecycleCase(CoordinationCase):
    def setUp(self):
        super().setUp()
        self.inst.failpoints = delivery.Failpoints()

    def mutate(self, op, target, *, conn=None, **args):
        field = "event_revision" if op == "redact" else "target_revision"
        args.setdefault("request_id", new_id())
        return self.envelope(self.ok(conn or self.mcp, op, **{field: target}, **args))

    def applied(self, op, target, **args):
        answer = self.mutate(op, target, **args)
        self.assertIsNone(answer["error"], answer)
        return answer["result"]

    def inspect(self, op, conn=None, **args):
        reply = self.send(conn or self.mcp, op, **args)
        self.assertIsNone(self.envelope(reply)["error"])
        self.assertIsNotNone(reply["result"], self.envelope(reply))
        return json.loads(reply["result"])

    def own(self, text, conn=None, **args):
        return self.note(conn=conn, text=text, **args)["result"]["revision_id"]

    def logical(self, revision):
        return self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))[0][0]

    def revisions(self, revision, **args):
        return self.inspect("get_history", logical_id=self.logical(revision), **args)["revisions"]

    def applied_rendering(self, revision, conn=None, link=None):
        out = self.ok(conn or self.mcp, "add_rendering", request_id=new_id(), of_revision=revision, of_span=0,
                      edits=[{"insert_at": 0, "text": "Topic ", "link_ref": link or revision,
                              "basis": "author context"}], declarations=NONE)
        return self.envelope(out)["result"]["revision_id"]

    def state(self, right):
        return self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,))[0][0]

    def hub(self, op="get_overview", conn=None, **args):
        lines, continuation = [], None
        for _ in range(30):
            body = self.inspect(op, conn, **args, **({"continuation_token": continuation} if continuation else {}))
            lines.extend(body["lines"])
            continuation = body["continuation_token"]
            if continuation is None:
                return lines
        self.fail("overview did not finish paging")


class HistoryAndVisibility(LifecycleCase):
    @staticmethod
    def recent_event_revisions(lines):
        return {source["revision_id"] for line in lines if line["title"] == "Recent event"
                for source in line["sources"]}

    def test_HIST1_V44_V47_revisions_and_private_evidence(self):
        first = self.own("prior version")
        cited = self.own("note citing a readable source", declarations=[
            {"kind": "referent", "referent_ref": first, "mention": "source"}])
        interpretation = self.applied_rendering(cited)
        second = self.applied("correct", first, replacement="second version")["revision_id"]
        third = self.applied("correct", second, replacement="Keep private Tail.")["revision_id"]
        fourth = self.applied("redact", third, remove_spans=[{"byte_start": 5, "byte_end": 13}])["revision_id"]
        self.assertEqual(self.sql("SELECT prior_revision FROM canonical.record WHERE revision_id = %s",
                                  (second,)), [(first,)])
        rows = self.revisions(first)
        self.assertEqual([r["revision_id"] for r in rows], [first, second, third, fourth])
        self.assertEqual([r["controls"][0]["replacement"] for r in rows[:-1]], [second, third, fourth])
        whole = self.revisions(first, detail="full")
        self.assertEqual([r.get("text") for r in whole], ["prior version", "second version", None, "Keep Tail."])
        self.assertEqual(whole[2]["status"], "redacted")
        self.assertNotIn("availability", whole[2])
        excerpt = self.revisions(first, detail="excerpt")[0]["controls"][0]["changes"]
        self.assertIn("prior", excerpt["old"])
        self.assertIn("second", excerpt["new"])
        self.assertIn("note citing a readable source", self.expand(revision=cited)["content"])
        evidence = self.inspect("get_evidence", item=cited)["evidence"]
        self.assertTrue(any(row.get("endpoint") == interpretation and row["kind"] == "rendering" for row in evidence))
        self.assertTrue(any(row.get("referent") == first for row in evidence))
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['opaque'] WHERE revision_id = %s", (first,))
        hidden = self.inspect("get_evidence", item=cited)["evidence"]
        self.assertTrue(any(row.get("referent") == "private source" for row in hidden))
        self.assertNotIn(first, json.dumps(hidden))

    def test_SUPP1_context_overview_history_expand_lift_and_retry(self):
        task = new_id()
        values = {**fields(task), "objective": "unique checkpoint objective"}
        rev = self.checkpoint(values, declarations=NONE)["result"]["revision_id"]
        checkpoint_ids = lambda: {x.get("revision_id") for x in self.hub("get_context", task_ref=task)}
        overview_ids = lambda: {x.get("revision_id") for x in self.hub(level="L0")}
        before = self.expand(revision=rev, detail="full")
        self.assertIn(rev, checkpoint_ids())
        self.assertIn(rev, overview_ids())
        request = new_id()
        first = self.applied("suppress", rev, request_id=request)
        retry = self.applied("suppress", rev, request_id=request, max_content=1, task_ref="delivery only")
        self.assertEqual(first["control_id"], retry["control_id"])
        self.assertTrue(retry["replayed"])
        self.assertNotIn(rev, checkpoint_ids())
        self.assertNotIn(rev, overview_ids())
        while_suppressed = self.expand(revision=rev, detail="full")
        original, recalled = (json.loads(out["result"])["items"][0] for out in (before, while_suppressed))
        self.assertEqual(recalled["checkpoint"], original["checkpoint"])
        self.assertEqual(recalled["status"], "suppressed")
        self.assertEqual(self.revisions(rev)[0]["status"], "suppressed")
        lifted = self.applied("lift_suppression", rev)
        self.assertIn(rev, checkpoint_ids())
        self.assertIn(rev, overview_ids())
        self.assertEqual([c["state"] for c in self.revisions(rev)[0]["controls"]], ["active", "lifted"])
        shown = {line.get("revision_id") for line in self.hub(level="L1") if line.get("kind") == "suppression"}
        self.assertTrue({first["control_id"], lifted["control_id"]} <= shown)
        coord = self.create(value="retained coordination value")["revision_id"]
        self.applied("suppress", coord)
        line = self.line(coord)
        self.assertEqual((line["status"], line["coordination_status"], line["value"]),
                         ("suppressed", "open", "retained coordination value"))

    def test_SUPP1_explicit_committed_release_keeps_its_send_right(self):
        target = self.own("checkpoint reading remains explicit")
        recalled = self.ok(self.mcp, "expand", revision=target)
        proactive = self.ok(self.mcp, "get_overview", level="L1")
        self.assertIsNone(self.envelope(proactive)["error"])
        self.assertIsNotNone(proactive["right_id"], self.envelope(proactive))
        self.applied("suppress", target)
        self.assertEqual(self.state(proactive["right_id"]), "fenced")
        self.assertEqual(self.state(recalled["right_id"]), "committed")
        self.ok(self.mcp, "begin_send", right_id=recalled["right_id"])
        self.ok(self.mcp, "end_send", right_id=recalled["right_id"])

    def test_OV2_T36_advances_current_event_and_coordination_lines(self):
        first = self.own("before correction")
        rendering = self.applied_rendering(first)
        self.assertIn("r", self.explain(rendering)["rights"])
        old_coord = self.create(value="old coordination")["revision_id"]
        snapshot = self.recent_event_revisions(self.hub(level="L1", max_content=3000))
        self.assertIn(first, snapshot)
        self.assertNotIn(rendering, snapshot)
        current = self.applied("correct", first, replacement="after correction")["revision_id"]
        coord = self.applied("correct", old_coord, replacement="new coordination")["revision_id"]
        self.assertEqual(self.line(coord)["value"], "new coordination")
        visible = self.recent_event_revisions(self.hub(level="L1", max_content=3000))
        self.assertNotIn(first, visible)
        self.assertIn(current, visible)
        self.assertEqual(self.logical(old_coord), self.logical(coord))
        self.assertEqual(self.sql("SELECT supersedes FROM canonical.coordination WHERE revision_id = %s", (coord,)),
                         [(old_coord,)])
        redacted = self.applied("redact", current, remove_spans=[{"byte_start": 0, "byte_end": 6}])["revision_id"]
        visible = self.recent_event_revisions(self.hub(level="L1", max_content=3000))
        self.assertNotIn(current, visible)
        self.assertIn(redacted, visible)

    def test_OV2_grant_narrowing_fences_held_overview(self):
        rev = self.own("grant-visible note")
        reader = self.session()
        args = {"level": "L1"}
        for _ in range(30):
            old = self.ok(reader, "get_overview", **args)
            envelope = self.envelope(old)
            self.assertIsNone(envelope["error"])
            self.assertIsNotNone(old["right_id"], envelope)
            page = json.loads(old["result"])
            if rev in self.recent_event_revisions(page["lines"]):
                self.assertIn(rev, self.release_row(page["release_record_ref"])[5])
                break  # Leave the target-bearing page committed but unsent.
            self.ok(reader, "begin_send", right_id=old["right_id"])
            self.ok(reader, "end_send", right_id=old["right_id"])
            continuation = page["continuation_token"]
            self.assertIsNotNone(continuation, "Overview ended before showing the target event")
            args["continuation_token"] = continuation
        else:
            self.fail("Overview did not finish paging")
        self.assertEqual(self.revise(session=reader.session_id, read=False)["result"]["outcome"], "committed")
        self.assertEqual(self.call(reader, "begin_send", right_id=old["right_id"])["error"], "release_revoked")
        after = self.ok(reader, "get_overview", level="L1")
        self.assertIsNone(after["result"], self.envelope(after))
        self.assertIsNone(after["right_id"])

    def test_DEC1_W15_R4_3_retraction_and_retired_interpretation_labels(self):
        source = self.own("decision basis")
        rendering = self.applied_rendering(source)
        def decision(ref):
            return self.create(kind="decision", decision={
                "status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
                "authority_basis_ref": new_id(), "purpose": "report",
                "effective_interval": [None, None], "basis_records": [ref]})["revision_id"]

        earlier, interpreted = decision(source), decision(rendering)
        self.applied("correct", source, retraction=True)
        later = decision(source)
        for chosen in (earlier, later):
            self.assertIn("cites a withdrawn record", self.line(chosen)["decision"]["labels"])
        self.assertIn("cites an interpretation", self.line(interpreted)["decision"]["labels"])
        self.assertEqual(self.envelope(self.expand(revision=source))["error"]["error"],
                         "not_found_or_unauthorized")
        self.assertEqual(self.revisions(source, detail="full")[0]["text"], "decision basis")

    def test_T55_T150_correction_versions_coordination_and_checkpoint(self):
        ref = self.own("readable wrong referent")
        declared = [{"kind": "referent", "mention": "someone else", "referent_ref": ref}]
        coord = self.create(kind="ownership_claim", declarations=declared)["revision_id"]
        revised = self.applied("correct", coord, replacement="revised attribution")["revision_id"]
        self.assertEqual(self.line(revised)["author"], "session:" + self.mcp.session_id)
        self.assertEqual(self.line(revised)["value"], "revised attribution")
        v = fields()
        cp = self.checkpoint(v, declarations=NONE)["result"]["revision_id"]
        new = self.applied("correct", cp, replacement={**v, "objective": "superseding objective"})["revision_id"]
        self.assertEqual(self.envelope(self.expand(revision=cp))["error"]["error"], "not_found_or_unauthorized")
        self.assertIn("superseding objective", self.expand(revision=new, detail="full")["content"])


class HistoryReview(LifecycleCase):
    def test_A01_history_qualifies_both_sides_and_accounts_for_decision_support(self):
        rendered = self.applied_rendering(self.own("source of interpretation"))
        withdrawn = self.own("source to retract")
        for basis, label in ((rendered, "cites an interpretation"), (withdrawn, "cites a withdrawn record")):
            with self.subTest(label=label):
                decision = {"status": "reported", "decision_kind": "outcome", "decider": self.ids["owner"],
                            "authority_basis_ref": new_id(), "purpose": "record the decision",
                            "effective_interval": [None, None], "basis_records": [basis]}
                first = self.create(kind="decision", value="Use left route.", decision=decision)["revision_id"]
                support = {basis}
                if basis == withdrawn:
                    support.add(self.applied("correct", withdrawn, retraction=True)["control_id"])
                second = self.applied("correct", first, replacement="Use right route.")["revision_id"]
                logical = self.logical(first)

                def check_decision(fields):
                    for key in ("status", "decider", "authority_basis_ref", "purpose"):
                        self.assertEqual(fields[key], decision[key])
                    self.assertIn(label, fields["labels"])
                    self.assertIn("evidential routes: none recorded in Slice 1", fields["labels"])

                full = self.inspect("get_history", logical_id=logical, detail="full")
                self.assertEqual([row["revision_id"] for row in full["revisions"]], [first, second])
                self.assertEqual([row["text"] for row in full["revisions"]], ["Use left route.", "Use right route."])
                for row in full["revisions"]:
                    self.assertIn("decision", row)
                    check_decision(row["decision"])
                self.assertTrue(support <= set(self.release_row(full["release_record_ref"])[5]))

                excerpt = self.inspect("get_history", logical_id=logical, detail="excerpt")
                changes = excerpt["revisions"][0]["controls"][0]["changes"]
                self.assertIn("lef", changes["old"])
                self.assertIn("righ", changes["new"])
                check_decision(changes["old_decision"])
                check_decision(changes["new_decision"])
                self.assertTrue(support <= set(self.release_row(excerpt["release_record_ref"])[5]))

    def test_A02_history_marks_unavailable_body_and_comparison_sides(self):
        first = self.own("previous payload")
        second = self.applied("correct", first, replacement="current payload")["revision_id"]
        os.unlink(self.inst.store._committed_path(first))
        old, new = self.revisions(first, detail="full")
        self.assertEqual(old.get("availability"), "payload_unavailable")
        self.assertNotIn("text", old)
        self.assertEqual(new["text"], "current payload")
        old = self.revisions(first, detail="excerpt")[0]
        self.assertEqual(old["availability"], "payload_unavailable")
        changes = old["controls"][0]["changes"]
        self.assertEqual(changes, {"old": None, "new": "current payload", "old_availability": "payload_unavailable"})
        os.unlink(self.inst.store._committed_path(second))
        old, new = self.revisions(first, detail="excerpt")
        self.assertEqual(new["availability"], "payload_unavailable")
        self.assertEqual(old["controls"][0]["changes"]["new_availability"], "payload_unavailable")

    def test_N3_full_history_marks_withheld_bodies_and_checkpoint_refs(self):
        note = self.note(text="source for display markers")
        source = note["result"]["revision_id"]
        rendered = self.applied_rendering(source)
        control = self.applied("suppress", source)["control_id"]
        registry = self.create()["key_id"]
        (processing,), = self.sql("SELECT revision_id FROM canonical.processing WHERE output_ref = %s", (source,))
        for kind, revision in (("rendering", rendered), ("control", control), ("key_registry_entry", registry),
                               ("processing", processing), ("release", note["release_record_ref"])):
            with self.subTest(kind=kind):
                row, = self.revisions(revision, detail="full")
                self.assertEqual(row["kind"], kind)
                self.assertEqual(row["body"], "not_served_in_slice")
                self.assertNotIn("text", row)
                self.assertNotIn("availability", row)

        values = {**fields(), "artifact_refs": [source],
                  "confirmed_work": [{"text": "Referenced work", "evidence_refs": [source]}]}
        checkpoint = self.checkpoint(values, declarations=NONE)["result"]["revision_id"]
        row, = self.revisions(checkpoint, detail="full")
        self.assertEqual(row["refs"], "not_served_in_slice")
        document = json.loads(row["text"])
        self.assertEqual(document["objective"], values["objective"])
        for field in ("decision_refs", "obligation_refs", "artifact_refs"):
            self.assertNotIn(field, document)
        self.assertNotIn("evidence_refs", document["confirmed_work"][0])

        self.applied("correct", checkpoint, replacement={**values, "objective": "changed objective"})
        old, _ = self.revisions(checkpoint, detail="excerpt")
        changes = old["controls"][0]["changes"]
        self.assertEqual(changes["old_refs"], "not_served_in_slice")
        self.assertEqual(changes["new_refs"], "not_served_in_slice")


class QuotaBarrier(LifecycleCase):
    def test_C01_replacement_refused_unlogged_but_restrictions_apply_at_quota(self):
        redact = self.own("remove this prefix")
        correct = self.own("replace this event")
        rendered = self.applied_rendering(correct)
        coord = self.create(value="replace this commitment")["revision_id"]
        values = fields()
        checkpoint = self.checkpoint(values, declarations=NONE)["result"]["revision_id"]
        scope = self.ids["scope"]
        self.sql("UPDATE canonical.scope_config SET quota_bytes = (SELECT sum(payload_bytes) FROM ("
                 " SELECT e.payload_bytes FROM canonical.event e JOIN canonical.record r USING (revision_id)"
                 " WHERE r.home_scope = %s UNION ALL SELECT payload_bytes FROM canonical.coordination WHERE scope = %s"
                 " UNION ALL SELECT payload_bytes FROM canonical.key_registry_entry WHERE scope = %s) used)"
                 " WHERE scope_id = %s", (scope, scope, scope, scope))
        self.assertEqual(self.note(text="new capture at quota")["error"]["error"], "quota_exceeded")
        log = self.inst.logged.log.entries()
        new_rendering = {"edits": [{"insert_at": 0, "text": "Revised ", "link_ref": correct,
                                    "basis": "author context"}]}
        for kind, target, replacement in (
                ("event", correct, "corrected event"),
                ("coordination", coord, "corrected commitment"),
                ("rendering", rendered, new_rendering),
                ("checkpoint", checkpoint, {**values, "objective": "corrected checkpoint"})):
            with self.subTest(kind=kind):
                request_id = new_id()
                args = {"request_id": request_id, "replacement": replacement}
                # Step 1 refuses before any staging transaction (the stage re-check is defence in depth).
                staged = []
                original = lifecycle.Barrier.stage
                with mock.patch.object(lifecycle.Barrier, "stage", autospec=True,
                                       side_effect=lambda *a, **k: staged.append(1) or original(*a, **k)):
                    refusal = self.mutate("correct", target, **args)["error"]
                self.assertEqual(staged, [])
                self.assertEqual(refusal, {"error": "quota_exceeded"})
                self.assertEqual(self.mutate("correct", target, **args)["error"], refusal)
                self.assertEqual(self.mutate("correct", target, request_id=request_id, retraction=True)["error"],
                                 {"error": "idempotency_conflict"})
        self.assertEqual(self.inst.logged.log.entries(), log)
        self.assertEqual(self.sql(
            "SELECT i.outcome, r.error_code, i.log_position FROM canonical.idempotency i"
            " JOIN canonical.result_record r ON r.result_id = i.result_ref"
            " WHERE i.tenant_id = %s AND i.operation = 'correction'", (self.tenant,)),
            [("void", "quota_exceeded", None)] * 4)

        removed = self.applied("redact", redact, remove_spans=[{"byte_start": 0, "byte_end": 7}])
        self.assertEqual(removed["status"], "applied")
        withdrawn = self.applied("correct", correct, retraction=True)
        self.assertEqual(withdrawn["status"], "applied")
        self.assertEqual(withdrawn["revision_id"], withdrawn["control_id"])


class PendingQuota(LifecycleCase):
    def test_R2_A01_outage_reserves_replacement_bytes_until_replay(self):
        size = 1024
        first, second, third = (self.own(letter * size) for letter in "abc")
        scope = self.ids["scope"]

        def usage():
            (used,), = self.sql("SELECT sum(e.payload_bytes) FROM canonical.event e"
                                " JOIN canonical.record r USING (revision_id) WHERE r.home_scope = %s", (scope,))
            return used

        used = usage()
        quota = used + size
        self.sql("UPDATE canonical.scope_config SET quota_bytes = %s WHERE scope_id = %s", (quota, scope))
        logged = self.inst.logged
        offsite = Unavailable(recovery_log.FileLogCopy(os.path.join(self.root, "offsite.log")))
        offsite.up = True
        log = recovery_log.RecoveryLog(self.inst._log_key, logged.log.local, offsite)
        log.flush_pending()
        start = log.head
        offsite.up = False
        request_id = new_id()
        replacement = "x" * size
        capture_text = "captured during outage"
        capture_size = len(capture_text.encode("utf-8"))
        with mock.patch.object(logged, "log", log):
            self.assertEqual(self.mutate("correct", first, request_id=request_id, replacement=replacement)["error"],
                             {"error": "recovery_log_unavailable", "pending": True, "request_id": request_id})
            self.assertEqual(self.mutate("correct", second, replacement=replacement)["error"],
                             {"error": "quota_exceeded"})
            self.assertEqual(usage(), used)
            self.assertEqual(self.note(text=capture_text)["error"], {"error": "quota_exceeded"})

            # Make room for the intervening capture while preserving the reservation.
            self.sql("UPDATE canonical.scope_config SET quota_bytes = %s WHERE scope_id = %s",
                     (quota + capture_size, scope))
            self.own(capture_text)
            self.assertEqual(self.mutate("correct", third, replacement=replacement)["error"],
                             {"error": "quota_exceeded"})
            self.assertEqual(log.head, start + 1)
            offsite.up = True
            applied = self.applied("correct", first, request_id=request_id, replacement=replacement)
            self.assertEqual(applied["status"], "applied")
            self.assertEqual(usage(), used + size + capture_size)
            self.assertEqual([e.body["kind"] for e in log.entries()[start:]], ["correction", "commit"])
            self.assertEqual(log.local.raw(), offsite.inner.raw())
            self.assertEqual(self.sql("SELECT reserved_bytes FROM upms_meta.lifecycle_stage WHERE reserved_scope = %s",
                                      (scope,)), [])


class Grants(LifecycleCase):
    def test_GRANT1_X2_V18_checks_records_and_authorizes_before_revisions(self):
        cli_conn, other = self.connection("cli"), self.session()
        actions = {"correct": {"replacement": "amended"},
                   "redact": {"remove_spans": [{"byte_start": 0, "byte_end": 1}]},
                   "suppress": {}, "lift_suppression": {}}
        denied = []
        for operation, args in actions.items():
            own, direct, foreign = self.own("owned"), self.direct("direct"), self.own("foreign", conn=other)
            if operation == "lift_suppression":
                for record in (own, direct, foreign):
                    self.applied("suppress", record, conn=cli_conn)
            self.applied(operation, own, **args)
            for record in (direct, foreign):
                env = self.mutate(operation, record, expected_revision=new_id(), **args)
                self.assertEqual(env["error"], {"error": "forbidden"})
                self.assertNotIn("w", self.explain(record)["rights"])
                self.assertEqual(self.explain(record)["session_grant"]["source"], "default_session_grant")
                denied.append((operation, record, args))
        self.assertEqual(self.call(self.mcp, "set_session_grant")["error"], "forbidden")
        self.assertEqual(self.revise(write_others=True)["result"]["outcome"], "committed")
        for operation, record, args in denied:
            self.assertIn("w", self.explain(record)["rights"])
            self.applied(operation, record, **args)

    def test_X31_lifecycle_retry_does_not_repeat_or_change_replacement(self):
        first = self.own("original revision")
        self.assertEqual(self.mutate("correct", first, expected_revision=new_id(), replacement="stale")["error"],
                         {"error": "revision_conflict", "current_revision": first})
        request = new_id()
        a = self.applied("correct", first, replacement="replacement", request_id=request)
        b = self.applied("correct", first, replacement="replacement", request_id=request, max_content=7)
        self.assertEqual(a["revision_id"], b["revision_id"])
        self.assertTrue(b["replayed"])
        self.assertEqual(self.mutate("correct", first, replacement="different", request_id=request)["error"],
                         {"error": "idempotency_conflict"})
        self.assertEqual(len(self.revisions(first)), 2)
        pertinent = [e.body for e in self.inst.logged.log.entries() if e.body["kind"] == "correction"
                     and e.body["replayable_state"]["target"] == first]
        self.assertEqual(len(pertinent), 1)
        self.assertEqual(pertinent[0]["replayable_state"]["replacement"], a["revision_id"])
        self.assertNotIn("payload", pertinent[0]["replayable_state"])


class Redaction(LifecycleCase):
    def epochs(self):
        return self.sql("SELECT evidence_epoch, barrier_epoch FROM canonical.epoch WHERE scope_id = %s",
                        (self.ids["scope"],))[0]

    def stage_count(self):
        return self.sql("SELECT count(*) FROM upms_meta.lifecycle_stage WHERE tenant_id = %s", (self.tenant,))[0][0]

    def test_T04_X23_boundaries_exact_bytes_map_and_lineage(self):
        target = self.own("Aésecret🙂Z")
        before = self.stage_count()
        ranges = [{"byte_start": 2, "byte_end": 3}]
        self.assertEqual(self.mutate("redact", target, remove_spans=ranges)["error"],
                         {"error": "capture_rejected", "reason": "redaction_boundary"})
        self.assertEqual(self.stage_count(), before)
        revision = self.applied("redact", target, conn=self.connection("cli"),
                                remove_spans=[{"byte_start": 3, "byte_end": 9}])["revision_id"]
        self.assertIn("Aé🙂Z", self.expand(revision=revision, detail="full")["content"])
        self.assertEqual(self.envelope(self.expand(revision=target))["error"]["error"], "not_found_or_unauthorized")
        self.assertEqual(self.sql("SELECT redaction_offsets FROM canonical.event WHERE revision_id = %s", (revision,)),
                         [([[0, 3, 0], [3, 8, 9]],)])
        self.assertEqual(self.sql("SELECT edge_kind FROM canonical.ancestry_edge WHERE child_revision = %s"
                                  " AND parent_ref = %s", (revision, target)), [("redaction_of",)])
        def frame(ref):
            *metadata, sealed = self.sql(
                "SELECT session_id, session_unknown, frame_time, time_zone, frame_scope, preceding_turn_refs, sealed"
                " FROM canonical.context_frame WHERE revision_id = %s", (ref,))[0]
            return metadata, self.open_field(ref, "context_frame", sealed)

        self.assertEqual(frame(revision), frame(target))
        original_exposure = self.sql(
            "SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision = %s"
            " AND edge_kind = 'exposed_to_session_releases' ORDER BY parent_ref", (target,))
        self.assertEqual(len(original_exposure), 1)
        self.assertEqual(self.sql(
            "SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision = %s"
            " AND edge_kind = 'exposed_to_session_releases' ORDER BY parent_ref", (revision,)), original_exposure)
        self.assertEqual(self.sql("SELECT declarations_state FROM canonical.event WHERE revision_id = %s",
                                  (revision,)), [("present",)])
        self.assertEqual(self.sql("SELECT declaration_no FROM canonical.declaration WHERE revision_id = %s",
                                  (revision,)), [])

    def test_T04_V12_staging_and_atomic_interruption(self):
        for point in ("redact.after_stage", "commit.mid_canonical_transaction"):
            with self.subTest(point=point):
                target = self.own("keep redacted tail")
                request = new_id()
                args = {"request_id": request, "remove_spans": [{"byte_start": 5, "byte_end": 14}]}
                before = self.epochs()
                self.inst.failpoints = delivery.Failpoints({point: "fail"})
                self.assertEqual(self.mutate("redact", target, **args)["error"]["error"], "payload_unavailable")
                self.assertEqual(self.inst.failpoints.fired, [point])
                self.assertEqual(self.epochs(), before)
                rows = self.revisions(target)
                self.assertEqual([(r["revision_id"], r["controls"]) for r in rows], [(target, [])])
                self.assertEqual(self.stage_count(), 1)
                self.restart()
                self.mcp = self.session()
                rows = self.revisions(target)
                if point == "redact.after_stage":
                    self.assertEqual(len(rows), 1)
                else:
                    self.assertEqual(len(rows), 2)
                    self.assertEqual(rows[0]["controls"][0]["replacement"], rows[1]["revision_id"])
                    self.assertEqual(self.epochs(), tuple(x + 1 for x in before))
                self.assertEqual(self.stage_count(), 0)


class BarrierFixture(LifecycleCase):
    def prepare_delete(self, target):
        direct = self.connection("cli")
        fields = {"targets": [target], "request_id": new_id()}
        out = self.send(direct, "delete_preview", **fields)
        preview = json.loads(out["result"])
        if preview["bulk"]:
            self.direct("an unrelated retained record")
            out = self.send(direct, "delete_preview", **{**fields, "request_id": new_id()})
            preview = json.loads(out["result"])
        self.assertFalse(preview["bulk"])
        return preview["confirmation_token"]

    def change(self, operation, target, request=None, token=None):
        direct = self.connection("cli")
        if operation == "delete":
            return self.envelope(self.send(direct, "delete_confirm", confirmation_token=token,
                                           request_id=request or new_id()))
        if operation == "correct":
            args = {"replacement": "replacement value"}
        else:
            args = {"remove_spans": [{"byte_start": 0, "byte_end": 6}]}
        return self.mutate(operation, target, conn=direct,
                           request_id=request or new_id(), **args)

    def scripted(self, out):
        client = skeleton.FakeClient(self, self.connection("mcp"))
        server = mcp.Server(client, out, write_timeout=10)
        server.initialize({})
        return server, client

    def wait_until(self, condition):
        end = time.monotonic() + 5
        while not condition():
            if time.monotonic() > end:
                self.fail("timed out waiting for fixture state")
            time.sleep(0.01)


class ReleaseBarrier(BarrierFixture):
    def test_T02a_I2b_X15_unsent_release_revoked_and_bytes_absent(self):
        point = "release.after_commit_before_send"
        for operation in ("correct", "redact", "delete"):
            with self.subTest(operation=operation):
                output = io.BytesIO()
                server, client = self.scripted(output)
                marker = "secret release stimulus"
                target = self.direct(marker)
                token = self.prepare_delete(target) if operation == "delete" else None
                failpoint = delivery.Failpoints({point: "hold"})
                self.inst.delivery.failpoints = failpoint
                params = {"name": "upms_expand", "arguments": {"revision": target}}
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(server.tool_call, 7, params)
                    try:
                        self.wait_until(lambda: failpoint.fired == [point])
                        self.assertEqual(output.getvalue(), b"")
                        right, release_id, state = self.sql(
                            "SELECT rr.right_id, rr.release_id, rr.state FROM canonical.release_right rr"
                            " JOIN canonical.release r ON r.release_id = rr.release_id"
                            " WHERE r.tenant_id = %s AND r.session_id = %s AND r.released_revisions ? %s",
                            (self.tenant, client.conn.session_id, target))[0]
                        self.assertEqual(state, "committed")
                        ack = self.change(operation, target, token=token)
                        status = "serving_blocked" if operation == "delete" else "applied"
                        self.assertEqual((ack["error"], ack["result"]["status"]), (None, status))
                        self.assertEqual(self.state(right), "fenced")
                        self.assertEqual(self.sql(
                            "SELECT c.state, r.owner FROM canonical.control c JOIN canonical.record r USING (revision_id)"
                            " WHERE c.control_kind = 'release_revocation' AND c.target_refs ? %s", (release_id,)),
                            [("revoked", self.ids["owner"])])
                    finally:
                        failpoint.release(point)
                    future.result(5)
                oracle = json.dumps({"jsonrpc": "2.0", "id": 7, "result": {"content": [
                    {"type": "text", "text": '{"error":"release_revoked"}'}], "isError": True}},
                    separators=(",", ":")).encode() + b"\n"
                self.assertEqual(output.getvalue(), oracle)
                self.assertNotIn(marker.encode(), output.getvalue())

    def test_T02b_X15_sending_deadline_pending_retries_after_send(self):
        class GatedStream(io.BytesIO):
            def __init__(self):
                super().__init__()
                self.started, self.resume = threading.Event(), threading.Event()

            def write(self, data):
                self.started.set()
                if not self.resume.wait(8):
                    raise AssertionError("test did not resume its stream")
                return super().write(data)

        for operation in ("correct", "redact", "delete"):
            with self.subTest(operation=operation):
                stream = GatedStream()
                server, _ = self.scripted(stream)
                marker = "secret while sending"
                target = self.direct(marker)
                token = self.prepare_delete(target) if operation == "delete" else None
                request = new_id()
                params = {"name": "upms_expand", "arguments": {"revision": target}}
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(server.tool_call, 1, params)
                    try:
                        self.assertTrue(stream.started.wait(5))
                        result = self.change(operation, target, request, token)
                        self.assertEqual(result["error"], {"error": "barrier_deadline_failed"})
                        self.assertEqual(stream.getvalue(), b"")
                    finally:
                        stream.resume.set()
                    future.result(5)
                prior = stream.getvalue()
                self.assertIn(marker.encode(), prior)
                retry = self.change(operation, target, request, token)
                status = "serving_blocked" if operation == "delete" else "applied"
                self.assertEqual((retry["error"], retry["result"]["status"]), (None, status))
                self.assertTrue(retry["result"]["replayed"])
                self.assertEqual(stream.getvalue(), prior)

    def test_T02_V59_sent_and_X15_cancelled_rights_do_not_block(self):
        from upms import release

        target = self.direct("completed or cancelled view")
        sent = self.expand(revision=target)
        held = self.ok(self.mcp, "expand", revision=target)
        release.cancel(self.inst.committer, held["right_id"])
        self.assertEqual(self.state(sent["right_id"]), "sent")
        self.assertEqual(self.state(held["right_id"]), "cancelled")
        self.assertIsNone(self.change("correct", target)["error"])
        self.assertEqual(self.call(self.mcp, "begin_send", right_id=held["right_id"])["error"], "release_unavailable")


def _bound_peer_handle() -> bool:
    """Whether this host gives ``upmsd`` a kernel-bound peer handle (``SO_PEERPIDFD``, I-81).

    The barrier tests need the bound handle: only its exit aborts an ``uncertain`` right. The
    earlier condition, ``hasattr(os, "pidfd_open")``, tested the unbound fallback instead, so a
    Python built without ``pidfd_open`` skipped these tests on a kernel that supports the
    bound handle (found by the 12-to-14a mutant run, ``c13b_uncertain_nonblocking``)."""
    if not skeleton.UNIX:
        return False
    a, b = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        handle = daemon.ProcessHandle.of(a, os.getpid())
        if handle is None:
            return False
        handle.close()
        return handle.bound
    finally:
        a.close()
        b.close()


@unittest.skipUnless(_bound_peer_handle(), "requires Unix sockets and a kernel-bound peer process handle")
class SocketBarrier(BarrierFixture):
    # The child is deliberately adversarial: control loss does not close its
    # output stream. It writes only bytes handed over on a real release right.
    CHILD = r"""
import json, os, sys
from upms.client import Client
from upms.ids import new_id
path, owner, service, target, disconnect = json.loads(sys.stdin.buffer.readline())
c = Client(path, bytes.fromhex(owner), bytes.fromhex(service)).connect()
c.call("session_open", request_id=new_id(), integration={"name": "send owner fixture", "build": "1"})
out = c.call("expand", revision=target)
c.call("begin_send", right_id=out["right_id"])
data = out["content"].encode()
os.write(1, data[:8])
if disconnect:
    c.close()
if sys.stdin.buffer.read(1) == b"x":
    os.write(1, data[8:])
    sys.stdin.buffer.read(1)
os._exit(0)
"""

    def setUp(self):
        super().setUp()
        left, right = socket.socketpair()
        with left, right:
            handle = daemon.ProcessHandle.of(left, os.getpid())
            if handle is None:
                self.skipTest("peer process handle unavailable")
            handle.close()
            if not handle.bound:
                self.skipTest("kernel-bound peer process handle unavailable")
        self.d.bind()
        server = threading.Thread(target=self.d.serve_forever, daemon=True)
        server.start()
        self.addCleanup(self.stop_daemon, server)

    def stop_daemon(self, server):
        self.d.shutdown()
        server.join(5)
        self.d._stop.clear()

    def sender(self, target, *, disconnect):
        src = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
        env = {**os.environ, "PYTHONPATH": src}
        child = subprocess.Popen([sys.executable, "-B", "-c", self.CHILD], env=env,
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.addCleanup(self.finish_child, child)
        child.stdin.write((json.dumps([self.cfg.socket, self.secret["owner"].hex(),
                                       self.secret["mcp"].hex(), target, disconnect]) + "\n").encode())
        child.stdin.flush()
        return child

    @staticmethod
    def finish_child(child):
        if child.poll() is None:
            child.kill()
        child.wait(5)
        child.stdout.close()
        child.stdin.close()

    def receive(self, child, until):
        output = bytearray()
        deadline = time.monotonic() + 5
        while not until(output):
            ready, _, _ = select.select([child.stdout], [], [], max(0, deadline - time.monotonic()))
            self.assertTrue(ready, "send owner did not produce expected output")
            part = os.read(child.stdout.fileno(), 65536)
            self.assertTrue(part, "send owner closed output prematurely")
            output.extend(part)
        return bytes(output)

    def send_right(self, target, state):
        def find():
            return self.sql("SELECT rr.right_id, rr.release_id FROM canonical.release_right rr"
                            " JOIN canonical.release r USING (release_id)"
                            " WHERE rr.tenant_id = %s AND r.released_revisions ? %s AND rr.state = %s",
                            (self.tenant, target, state))
        self.wait_until(find)
        return find()[0]

    def test_T02c_X15_owner_exit_aborts_after_partial_write(self):
        for operation in ("correct", "redact", "delete"):
            with self.subTest(operation=operation):
                target = self.direct("secret prior exposure")
                token = self.prepare_delete(target) if operation == "delete" else None
                child = self.sender(target, disconnect=False)
                right, exposure = self.send_right(target, "sending")
                prefix = self.receive(child, lambda out: len(out) >= 8)
                self.assertEqual(prefix, delivery.DATA_NOTICE.encode()[:8])
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    mutation = pool.submit(self.change, operation, target, token=token)
                    try:
                        if operation == "delete":
                            self.wait_until(lambda: self.sql("SELECT 1 FROM canonical.tombstone"
                                                             " WHERE logical_or_revision_id = %s", (target,)))
                        else:
                            # The barrier can revoke a concurrent history reader's send right.
                            # Observe the committed replacement without releasing any content.
                            self.wait_until(lambda: self.sql("SELECT 1 FROM canonical.record WHERE tenant_id = %s"
                                                             " AND prior_revision = %s", (self.tenant, target)))
                        self.assertFalse(mutation.done())
                    finally:
                        child.kill()
                        child.wait(5)
                    ack = mutation.result(5)
                self.assertEqual(ack["error"], None)
                self.assertEqual(self.state(right), "aborted")
                self.assertEqual(self.release_row(exposure)[5], [target])
                self.assertEqual(child.stdout.read(), b"")

    def test_T02d_X15_control_loss_waits_through_resumed_output_until_exit(self):
        for operation in ("correct", "redact", "delete"):
            with self.subTest(operation=operation):
                marker = "secret prior exposure only"
                target = self.direct(marker)
                token = self.prepare_delete(target) if operation == "delete" else None
                child = self.sender(target, disconnect=True)
                right, exposure = self.send_right(target, "uncertain")
                request = new_id()
                result = self.change(operation, target, request, token)
                self.assertEqual(result["error"], {"error": "barrier_deadline_failed"})
                self.assertIsNone(child.poll())
                self.assertEqual(self.state(right), "uncertain")
                child.stdin.write(b"x")
                child.stdin.flush()
                prior = self.receive(child, lambda out: marker.encode() in out)
                self.assertTrue(prior.startswith(delivery.DATA_NOTICE.encode()))
                self.assertEqual(self.state(right), "uncertain")
                child.stdin.write(b"\n")
                child.stdin.flush()
                child.wait(5)
                self.wait_until(lambda: self.state(right) == "aborted")
                self.assertEqual(child.stdout.read(), b"")
                self.assertIsNone(self.change(operation, target, request, token)["error"])
                self.assertEqual(self.release_row(exposure)[5], [target])
                self.assertEqual(child.stdout.read(), b"")
