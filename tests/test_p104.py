"""D-249 witnesses for reviewed binding renewal, exposure and cancellation."""
import json
from contextlib import nullcontext, redirect_stdout
from io import StringIO
from unittest import TestCase, mock

from upms import cli, deferred_language, deletion, lang, release, restore
from upms.errors import UpmsError
from upms.ids import new_id

from . import test_coordination, test_deletion, test_increment16c6b_db, test_restore


class RenewalCommand(TestCase):
    def test_W118_cli_confirms_the_exact_new_binding(self):
        scope = new_id()
        offered = {"scope": scope, "review_ref": new_id(), "expected_revision": 2, "language_binding": lang.binding()}
        client = mock.Mock(hello={})
        client.call.side_effect = [offered, {"outcome": "committed"}]
        with (mock.patch.object(cli.config, "load"), mock.patch.object(cli, "_client", return_value=nullcontext(client)),
              mock.patch.object(cli, "_backup_authorization", return_value={"credential": "fixture", "reason": "fixture"}),
              mock.patch("upms.restore_command._approved", return_value=True), redirect_stdout(StringIO())):
            self.assertEqual(cli.main(["--config", "fixture", "restore", "review", scope, "--renew-binding",
                                       "--reason", "fixture"]), 0)
        view, submit = client.call.call_args_list
        self.assertEqual(view.args, ("restore_review",))
        self.assertTrue(view.kwargs["renew_binding"])
        self.assertEqual(submit.args, ("restore_review",))
        self.assertEqual({key: submit.kwargs[key] for key in offered}, offered)
        self.assertTrue(submit.kwargs["request_id"])


class Renewal(test_restore.RestoreCase):
    record = test_increment16c6b_db.Recovery.record
    restored_jobs = test_increment16c6b_db.Recovery.restored_jobs

    def test_W118_replay_review_and_renewal_then_process_only_on_current_approval(self):
        path = self.archive_cls()
        first = self.restore(path)
        jobs, ops = self.restored_jobs(first)
        c, scope = jobs.committer, self.ids["scope"]
        pending = self.record(c, jobs.store, "A synthetic passage waiting for detection after restore.")
        previous = {**lang.binding(), "version": "earlier fixture rule"}
        items = restore.review_items(c._connection(), scope)
        with mock.patch.object(lang, "binding", return_value=previous):
            review = restore.review(ops, **self.entry(first), scope_id=scope, restore_id=first["restore_id"],
                                    eligible_processors=["upms.lang"], entries=items["permission_entries"],
                                    default_session_grant=items["default_session_grant"], language_binding=previous)
        self.assertEqual(review.outcome, "committed", review.result)
        self.assertFalse(deferred_language.run_once(jobs, None, lambda _: None))
        review_head = ops.log.head
        offer = restore.renewal_items(c._connection(), scope)
        args = {key: value for key, value in offer.items() if key != "scope"}
        expected_policy = ("eligible_processors", "narrative_language", "quota_bytes", "default_session_grant")

        def policy(core):
            return self.q(core, "SELECT " + ", ".join(expected_policy) + " FROM canonical.scope_config"
                          " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,))
        before = policy(first["core"])
        req = new_id()
        with mock.patch.dict(c.contained, {scope: 1}), self.assertRaises(UpmsError) as closed:
            restore.review(ops, **self.entry(first), scope_id=scope, request_id=new_id(), **args)
        self.assertEqual(closed.exception.code, "restore_unresolved")
        stale = restore.review(ops, **self.entry(first), scope_id=scope, request_id=new_id(),
                               **{**args, "expected_revision": offer["expected_revision"] - 1})
        self.assertEqual(stale.result["error"], "revision_conflict")
        approved = restore.review(ops, **self.entry(first), scope_id=scope, request_id=req, **args)
        self.assertEqual(approved.outcome, "committed", approved.result)
        self.assertTrue(restore.review(ops, **self.entry(first), scope_id=scope, request_id=req, **args).replayed)
        self.assertEqual(policy(first["core"]), before)
        self.assertTrue(deferred_language.run_once(jobs, test_increment16c6b_db.Processing(), lambda _: None))
        self.assertEqual(self.q(first["core"], "SELECT language, language_deferred FROM canonical.span"
                                " WHERE revision_id = %s", (pending,)), [("en", None)])

        second = self.restore(path, acknowledge=False)
        c2, _, _, own = restore.instance(second["core"], second["data"], self.tenant, restoring=True)
        self.addCleanup(c2.close)
        replay = restore.LoggedOperations(c2, ops.log, own.handlers)
        projection = ("SELECT s.containment, s.config_revision, c.reviewed_language_binding,"
                      " (SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = s.scope_id)"
                      " FROM canonical.scope s JOIN canonical.scope_config c"
                      " ON (s.scope_id, s.config_revision) = (c.scope_id, c.revision_no) WHERE s.scope_id = %s")
        report = restore.replay(replay, second["restore_id"], review_head)
        self.assertEqual(report["unresolved_entries"], [])
        self.assertEqual(self.q(second["core"], projection, (scope,)),
                         [(None, review.result["config_revision"], previous, review.result["permission_revision"])])
        renewal, = [entry.body for entry in ops.log.entries()
                    if entry.body["kind"] == "restore_review" and "review_ref" in entry.body["replayable_state"]]
        handler = replay.handlers["restore_review"]

        def attempt_commit(entry):
            def apply(txn):
                handler.apply_live(txn, entry)
                self.fail("The renewal accepted changed scope state at commit")
            c2.internal(apply)

        with mock.patch.dict(c2.contained, {scope: 1}), self.assertRaises(UpmsError) as unresolved:
            attempt_commit(renewal)
        self.assertEqual(unresolved.exception.code, "restore_unresolved")
        for changed in (
                {"preconditions": {"config_revision": review.result["config_revision"] - 1}},
                {"replayable_state": {**renewal["replayable_state"], "review_ref": new_id()}}):
            with self.subTest(changed=tuple(changed)):
                with self.assertRaises(UpmsError) as stale_commit:
                    attempt_commit({**renewal, **changed})
                self.assertEqual(stale_commit.exception.code, "revision_conflict")
        report = restore.replay(replay, second["restore_id"], ops.log.head)
        self.assertEqual(report["unresolved_entries"], [])
        self.assertEqual(report["missing_references"], [])
        self.assertEqual(self.q(second["core"], projection, (scope,)),
                         [(None, approved.result["config_revision"], lang.binding(), review.result["permission_revision"])])
        self.assertEqual(policy(second["core"]), before)


class Status(test_deletion.DeletionFixture):
    decision = test_coordination.DecisionIntegrity.decision
    record_decision = test_coordination.DecisionIntegrity.record_decision

    def test_W120_stopped_replies_count_as_exposure_but_only_begun_sends_admit_decisions(self):
        owner = self.connection("cli")
        target = self.direct("synthetic possible exposure")
        self.direct("unrelated synthetic record")

        def view(reader):
            pending = self.ok(reader, "expand", revision=target)
            return pending["right_id"], self.envelope(pending)["release_record_ref"]

        cancelled_right, cancelled = view(owner)
        release.cancel(self.inst.committer, cancelled_right)
        fenced_right, fenced = view(self.mcp)
        self.inst.committer.internal(lambda txn: release.fence(txn, [self.scope]))
        self.assertEqual(self.state(fenced_right), "fenced")
        decision = self.decision(status="recorded")
        for reader, refs in ((owner, [cancelled]), (self.mcp, None)):
            refusal = self.record_decision({**decision, "exposure_ref": refs}, reader)
            self.assertEqual(refusal["error"], {"error": "exposure_required"})
        kept = self.create(kind="commitment", key=new_id(), conn=self.mcp)["revision_id"]
        before = self.inspect("get_evidence", self.mcp, item=kept)
        self.assertNotIn('"endpoint": "input deleted"', json.dumps(before))

        interrupted_right, interrupted = view(owner)
        self.ok(owner, "begin_send", right_id=interrupted_right)
        release.connection_lost(self.inst.committer, interrupted_right)
        self.assertEqual(self.state(interrupted_right), "uncertain")
        self.assertIsNone(self.record_decision({**decision, "exposure_ref": [cancelled, interrupted]}, owner)["error"])
        release.process_exited(self.inst.committer, interrupted_right)
        sent_right, sent = view(self.mcp)
        self.ok(self.mcp, "begin_send", right_id=sent_right)
        self.ok(self.mcp, "end_send", right_id=sent_right)
        self.assertIsNone(self.record_decision(decision, self.mcp)["error"])

        identity = self.drop([target], owner)["deletion_id"]
        for _ in range(2):
            rows = self.inspect("deletion_status", owner, deletion_id=identity)["releases"]
            states = {row["release_id"]: (row["state"], row["session_id"]) for row in rows}
            for ref, state in ((cancelled, "cancelled"), (interrupted, "aborted"), (fenced, "fenced"), (sent, "sent")):
                self.assertEqual(states.get(ref), (state, None if ref in (cancelled, interrupted) else self.mcp.session_id))
        evidence = self.inspect("get_evidence", self.mcp, item=kept)
        self.assertIn('"endpoint": "input deleted"', json.dumps(evidence))

    def test_W124_outside_copy_line_ends_on_cancellation_and_retries(self):
        owner = self.connection("cli")
        self.direct("synthetic deletion due for cancellation")
        identity = self.drop({"scope": self.scope}, owner)["deletion_id"]
        request = new_id()
        for cancelled in (False, True):
            for _ in range(2):
                if cancelled:
                    receipt = self.envelope(self.send(owner, "cancel_deletion", deletion_id=identity, request_id=request))
                    self.assertEqual(receipt["result"]["status"], "cancelled")
                out = self.send(owner, "deletion_status", deletion_id=identity)
                body = json.loads(out["result"])
                self.assertEqual(body["state"], "cancelled" if cancelled else "scheduled")
                self.assertEqual(body["outside_notice"], None if cancelled else deletion.OUTSIDE)
                self.assertEqual(deletion.OUTSIDE in out["content"], not cancelled)
