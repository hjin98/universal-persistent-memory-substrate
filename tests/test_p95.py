"""D4 §§5.4, 9.1 and 12.6, with the earlier worker and confirmation wire formats."""
import contextlib
from dataclasses import replace
import hashlib
import io
import json
import os
import unittest
from unittest import mock

from upms import authz, canonical, cli, client, daemon, deletion, embedding, upgrade_mark, worker
from upms.client import IndexClient
from upms.errors import UpmsError
from upms.index_jobs import REBUILD
from upms.protocol import encode_frame

from . import test_deletion, test_index


class WorkerAdmission(test_index.ServingCase):
    def greeting(self):
        return IndexClient(self.inst.cfg.socket, self.inst.places).greeting()

    def wire(self, greeting, *ops):
        conn = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.getuid(), os.getgid()))
        supplied = [greeting, *({"id": n, "op": op, "args": {}} for n, op in enumerate(ops, 1))]
        written, log = io.BytesIO(), io.StringIO()
        with contextlib.redirect_stderr(log):
            self.d.serve(conn, io.BytesIO(b"".join(map(encode_frame, supplied))), written)
        return [json.loads(line) for line in written.getvalue().splitlines()], log.getvalue()

    def test_p95_only_the_current_build_can_take_work(self):
        """§5.4 refuses a stale worker before serving any operation. §9.1 binds exact search to its analyzer."""
        greeting = self.greeting()
        old = {key: greeting[key] for key in ("op", "credential")}
        build = greeting["build"]
        former_registry = {key: value for key, value in build["registry"].items() if key != max(build["registry"], key=int)}
        variants = [("old greeting", old), ("registry", {**greeting, "build": {**build, "registry": former_registry}})]
        for field in ("analyzer", "extractor", "compiler"):
            variants.append((field, {**greeting, "build": {**build, field: "previous"}}))
        for field in ("model_hash", "tokenizer_hash"):
            former = replace(embedding.VERSIONS[1], **{field: "previous"})
            variants.append((field, {**greeting, "build": {**build, "embedding": [former.identity, *build["embedding"][1:]]}}))
        operations = [op for op, (roles, _) in daemon.OPERATIONS.items() if "indexer" in roles]
        self.assertIn("index_schedule", operations)
        self.assertIn("index_publish", operations)
        self.assertIn("index_revoked", operations)
        text = "数据库备份完成"
        self.put(text, ((text, "zh", "Hani"),))
        for kind, frame in variants:
            with self.subTest(kind=kind):
                replies, log = self.wire(frame, *operations)
                self.assertEqual(replies, [{"error": "schema_unsupported", "reason": "worker_build_mismatch"}])
                self.assertIn("index_worker_refused reason=worker_build_mismatch", log)
        replies, log = self.wire(greeting, "index_schedule")
        self.assertIn("work", replies[1]["result"])
        self.assertNotIn("index_worker_refused", log)
        for tier in ("E1", "E2"):
            self.assertIsNotNone(self.builder().build(self.scope, REBUILD, tier=tier))
        reply = self.connection("cli").handle({"id": 1, "op": "search", "args": {"query_text": "备份"}})
        counts = json.loads(reply["result"]["envelope"])["counts"]
        self.assertEqual((counts["total"], counts["total_status"]), (1, "exact"))

    def test_p95_only_another_build_ends_a_running_lane(self):
        """§5.4: a worker of another build must be started anew. Any other refusal can pass, so the lane goes on (Gate B W12)."""
        cfg = self.inst.cfg
        for reason, ends in (("worker_build_mismatch", True), ("protected_transaction_held_by_b0d", False)):
            refused = UpmsError("schema_unsupported", reason=reason)
            for place, name in ((worker, "IndexClient"), (worker.gateb_entry, "admit")):
                with self.subTest(reason=reason, place=name), mock.patch.object(place, name, side_effect=refused), \
                        mock.patch.object(worker, "_say"):
                    if ends:
                        with self.assertRaises(UpmsError) as caught:
                            worker._serve_lane(cfg, "ordinary")
                        self.assertIs(caught.exception, refused)
                    else:
                        self.assertFalse(worker._serve_lane(cfg, "ordinary"))
        # The daemon's own refusal, as the worker's client reads it, says which of the two it is.
        reply, = self.wire({**self.greeting(), "build": {}})[0]
        with self.assertRaises(UpmsError) as caught:
            client._raise(reply)
        self.assertEqual((caught.exception.code, caught.exception.fields["reason"]),
                         ("schema_unsupported", "worker_build_mismatch"))

    def test_p95_index_attempt_is_named_by_its_worker(self):
        """§§13.2 and 15, the worker and daemon use the same attempt for its leases and revocation."""
        conn = test_index.LocalIndexer(self).connection
        self.addCleanup(conn.closed)
        response = conn.handle({"id": 1, "op": "index_begin", "args": {"scope": self.scope, "mode": REBUILD}})
        self.assertEqual(response, {"id": 1, "error": "plan_invalid", "reason": "index_job"})
        self.assertIsNone(conn.index_job)


class UpgradeGuidance(unittest.TestCase):
    def test_p95_upgrade_explains_every_refusal(self):
        """§5.4 points 1–5. Check the in-place, fallback, and command admission/retirement reasons."""
        reasons = """
            instance_busy cluster_target_unverified cluster_status_unknown runtime_directory
            child_reaping_unavailable configuration_unreadable
            maintenance_profile socket_path superuser_name recovery_key_required not_confirmed no_verified_archive
            recovery_key_mismatch archive_failed archive_signature_invalid archive_identity_mismatch plan_invalid
            archive_schema_not_admitted archive_selection_changed archive_ahead_of_store fallback_not_checked
            fallback_store_unavailable test_restore_running test_restore_directory restore_staging_cleanup
            recovery_log_unavailable log_too_short log_contradicts_store key_deadline
            online_replica synchronous_replica instance_mismatch registry_changed registry_not_admitted unknown_step
            migration_definition_changed step_recorded_twice step_unfinished registry_missing schema_record_missing step_failed
            observed_precision registry_not_current schema_difference rows_changed sequence_moved step_moves_sequence
            step_outside_transaction step_not_declared mark_of_another_instance mark_mismatch mark_unreadable
            upgrade_complete no_mark upgrade_interrupted maintenance maintenance_journal_invalid
            maintenance_journal_unverified recovery_profile_unavailable no_prepared_attempt migration_already_started
            retirement_uncertain gate_b protected_transaction_held_by_b0d target_allocation_unproved
            scratch_target_unadmitted gate_b_enablement_closed gate_b_observation_unproved
            lifecycle_lock_unavailable owner_enrollment_line_missing
            no_owner_authorization stopped_source_unproved
        """
        with mock.patch.object(upgrade_mark, "require_none"):
            for reason in [*reasons.split(), "future_host_refusal"]:
                with self.subTest(reason=reason), contextlib.redirect_stderr(io.StringIO()) as stderr:
                    cli._explain_upgrade(None, UpmsError("schema_unsupported", reason=reason))
                    line, = stderr.getvalue().splitlines()
                    if reason == "future_host_refusal":
                        self.assertIn("give the reason above to the maintainer", line)
                    else:
                        self.assertIn(reason, cli._UPGRADE_HELP)
                        self.assertTrue(line.removeprefix("upms: ").strip())
                    if reason == "maintenance_profile":
                        self.assertIn("Set archive_mode=off", line)


class EarlierConfirmation(test_deletion.DeletionFixture):
    def leave_undecided(self, revision):
        token, _, _ = self.preview([revision])
        ops = self.inst.logged
        handler = ops.handlers["deletion_barrier"]
        prepare = handler.prepare

        def earlier(conn, principal, state):
            prepared = prepare(conn, principal, state)
            saved = prepared.replayable_state
            self.assertFalse(saved["bulk"])
            self.assertIsNone(saved["actor_session"])
            caller = authz.Caller(principal)
            facts = deletion.snapshot(conn, self.inst.committer, caller, self.scope, saved["selection"])
            rights = sorted(authz.scope_rights(conn, principal, self.scope))
            old = [facts["targets"], facts["units"], facts["visible"], [[self.scope, rights, None]], False]
            saved["digest"] = hashlib.sha256(canonical.dumps(old)).hexdigest()
            del saved["effect_digest"]
            return prepared

        with (mock.patch.object(handler, "prepare", side_effect=earlier),
              mock.patch.object(ops, "_resolve", side_effect=RuntimeError("fixture stops after logging"))):
            with self.assertRaisesRegex(RuntimeError, "fixture stops after logging"):
                self.confirm(token)
        position, = ops.log.unresolved_positions()
        return position

    def test_p95_older_unchanged_confirmation_commits_after_restart(self):
        """§12.6. The logged earlier format binds the same targets, effects, rights and immediate class."""
        self.put("A survivor keeps this an immediate deletion.")
        target = self.put("Earlier confirmation of this event.")
        position = self.leave_undecided(target)
        self.restart()
        self.assertEqual(self.inst.logged.log.resolved()[position].body["kind"], "commit")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                  (target,)), [(1,)])

    def test_p95_older_changed_confirmation_still_voids(self):
        """§12.6. A changed authorization binding refuses even if the caller can still delete."""
        self.put("A survivor keeps this an immediate deletion.")
        target = self.put("Earlier confirmation before a change in authorization.")
        position = self.leave_undecided(target)
        scope_rights = authz.scope_rights

        def revised_rights(conn, principal, scope):
            rights = scope_rights(conn, principal, scope)
            return rights - {"m"} if principal == self.ids["owner"] and scope == self.scope else rights

        with mock.patch.object(authz, "scope_rights", side_effect=revised_rights):
            self.restart()
        decision = self.inst.logged.log.resolved()[position].body
        self.assertEqual((decision["kind"], decision["receipt"]["error"]), ("void", "preview_changed"))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                  (target,)), [(0,)])
