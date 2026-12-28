"""Amendment 19 witnesses on disposable archives and a real fixture log."""
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from threading import Event
from unittest import mock

import psycopg

from upms import archive, backup, cli, crypto, daemon, recovery_log as rl
from upms.errors import UpmsError
from upms.ids import new_id

from .test_backup import BackupCase, Crash, PG_BIN, crash_at
from .test_recovery_log import local_fault


class Amendment19(BackupCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(self.repair_log)

    def repair_log(self):
        """A test that fails over a damaged log leaves a whole one to the next."""
        frames = self.local_log.frames()
        if frames and not rl.authenticated_prefix(self.log.key, frames):
            self.flip_log()

    def test_current_row_without_sealed_result_earns_no_credit(self):
        target = self.local_target()
        kit = self.enable([target])
        writer = self.writer()
        first = writer.run()[0]
        row = self.committer._connection().execute(
            "SELECT result_ref FROM canonical.idempotency WHERE operation='archive_copy'"
            " ORDER BY log_position DESC LIMIT 1").fetchone()
        conn = self.committer._connection()
        copies = writer.copies()
        self.assertIn(first.backup_id, writer.proved(conn, copies, required=True))
        # Amendment 19 §14.5 "Published": the sealed result must be bound to
        # this transition. A readable result naming another copy gives no credit.
        open_result = self.committer.open_result

        def unrelated(conn, result_id, **options):
            opened = open_result(conn, result_id, **options)
            return {**opened, "backup_id": new_id()} if result_id == row[0] else opened

        with mock.patch.object(self.committer, "open_result", side_effect=unrelated):
            self.assertNotIn(first.backup_id, writer.proved(conn, copies, required=True))
        self.sql("UPDATE canonical.result_record SET sealed = NULL WHERE result_id = %s", row)
        self.assertNotIn(first.backup_id, writer.proved(conn, copies, required=True))
        statement = writer.protection(conn)
        self.assertIsNone(statement["targets"][0]["last_verified_success"])
        self.assertFalse(statement["targets"][0]["effective"])
        local = backup.open_target(target)
        best, _ = backup.discover(local, kit, self.dir("discover"), pg_bin=PG_BIN)
        self.assertEqual(best.name, first.name)

    def test_single_rechecks_successor_at_removal(self):
        target = self.local_target()
        self.enable([target])
        first = self.writer().run()[0]
        path = target["locator"]["path"]

        def remove_successor(point):
            if point == "archive.before_old_delete":
                for name in os.listdir(path):
                    if name != first.name:
                        os.unlink(os.path.join(path, name))

        out = self.writer(hook=remove_successor).run()[0]
        self.assertTrue(os.path.isfile(os.path.join(path, first.name)))
        self.assertEqual(out.state, "current")
        self.assertTrue(out.retention_failure)

    def test_p54x_each_removal_has_its_own_proof_and_its_refusal_stands_beside_every_outcome(self):
        """D4 §14.5 "Before each removal", step 4 "Show each recorded target outcome separately" (F-B59-06, -07): the
        log is damaged after the check that the removals began with, at the first and at the second removal."""
        damaged = {"error": "recovery_log_unavailable", "reason": "invalid_chain"}
        for kept in (0, 1):
            with self.subTest(removed_before=kept):
                first, second = self.local_target("dated", 1), self.local_target("dated", 1)
                self.enable([first, second])
                with mock.patch.object(backup.LocalTarget, "delete", side_effect=OSError):
                    older = [self.writer().run()[1].name for _ in range(2)]
                cuts = []

                def cut(point):
                    if point == "archive.before_old_delete":
                        cuts.append(point)
                        if len(cuts) == 2 + kept + 1:       # the first target has removed its two by then
                            self.flip_log()

                whole, late = self.writer(hook=cut).run()
                self.assertEqual((whole.state, len(whole.removed), whole.retention_failure), ("current", 2, None))
                self.assertEqual((late.state, late.removed, late.retention_failure), ("current", older[:kept], damaged))
                files = os.listdir(second["locator"]["path"])
                self.assertCountEqual(files, [*older[kept:], late.name])
                self.flip_log()
                cuts.clear()
                retry = self.writer(hook=lambda point: point == "archive.before_old_delete" and self.flip_log())
                with self.assertRaises(UpmsError) as refused:
                    retry.retry_retention([second["target_id"]])
                self.assertEqual(refused.exception.to_dict(), damaged)
                self.assertCountEqual(os.listdir(second["locator"]["path"]), files)
                self.flip_log()
                self.assertFalse(self.writer().retry_retention([second["target_id"]]))
                self.assertEqual(os.listdir(second["locator"]["path"]), [late.name])

    def test_rp51w_a_kept_copy_that_retention_finds_bad_is_no_longer_verified(self):
        """F-RP51W-01: the check before a removal read bad bytes, so the status names the older copy at once."""
        target = self.local_target()
        self.enable([target])
        first = self.writer().run()[0]
        saved = {}

        def corrupt(point):
            if point == "archive.before_old_delete":
                newest = next(p for p in Path(target["locator"]["path"]).iterdir() if p.name != first.name)
                saved[newest] = newest.read_bytes()
                newest.write_bytes(saved[newest][:-5] + b"wrong")

        writer = self.writer(hook=corrupt)
        out = writer.run()[0]
        self.assertEqual((out.state, out.retention_failure), ("current", "retention_verification_failed"))

        def seen():
            entry = writer.protection(self.committer._connection())["targets"][0]
            return entry["retention_failure"], {c["name"]: c["check_state"] for c in entry["archive_checks"]}[out.name]
        self.assertEqual(seen(), ("retention_verification_failed", "found_bad"))
        path, blob = saved.popitem()
        path.write_bytes(blob)
        self.assertFalse(self.writer().retry_retention([target["target_id"]]))
        self.assertEqual(os.listdir(target["locator"]["path"]), [out.name])

    def test_p54x_a_log_that_is_damaged_during_a_run_hides_the_outcome_of_no_target(self):
        """F-B59-07, D4 §14.5 step 4: the first publication is recorded and shown. Nothing is written after the proved
        damage (F-B62-01), so the second target stays as it was. Both keep their older copy."""
        targets = self.local_target(), self.local_target()
        self.enable([*targets])
        self.writer().run()
        points = []

        def cut(point):
            points.append(point)
            if point == "archive.after_record" and points.count(point) == 1:
                self.flip_log()

        with self.assertRaises(UpmsError) as caught:
            self.writer(hook=cut).run()
        answer = caught.exception.to_dict()
        damaged = {"error": "recovery_log_unavailable", "reason": "invalid_chain"}
        self.assertEqual([(o["target_id"], o["state"], o["retention_failure"]) for o in answer.pop("outcomes")],
                         [(targets[0]["target_id"], "current", damaged)])
        self.assertEqual(answer, damaged)
        self.assertEqual([len(os.listdir(t["locator"]["path"])) for t in targets], [2, 1])
        self.flip_log()
        self.assertEqual([out.state for out in self.writer().run()], ["current", "current"])

    def two_copies(self, policy, keep):
        """A target whose retention still has to remove its older copy. Returns it, its folder and both names."""
        target = self.local_target(policy, keep)
        self.enable([target])
        folder = Path(target["locator"]["path"])
        first, = self.writer().run()
        with mock.patch.object(backup.LocalTarget, "delete", side_effect=OSError):
            second, = self.writer().run()
        return target, folder, first.name, second.name

    def test_p70r_final_stamps_reject_changed_successor_and_replaced_predecessor(self):
        for which in ("newer", "older"):
            with self.subTest(which=which):
                target, folder, older, newer = self.two_copies("single", None)
                writer, stamps = self.writer(), backup.LocalTarget.stamps
                calls = 0

                def change_on_final(endpoint, names):
                    nonlocal calls
                    calls += 1
                    if calls == 2:
                        path = folder / (older if which == "older" else newer)
                        data = path.read_bytes()
                        path.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
                    return stamps(endpoint, names)

                with mock.patch.object(backup.LocalTarget, "stamps", change_on_final):
                    self.assertTrue(writer.retry_retention([target["target_id"]]))
                self.assertCountEqual(os.listdir(folder), [older, newer])

    def test_p70r_configuration_cannot_commit_during_removal(self):
        target, folder, older, newer = self.two_copies("single", None)
        cfg = backup.current_config(self.committer._connection(), self.tenant)
        changed = {**target, "policy": "dated", "keep_latest": 2}
        entered, finished = Event(), Event()
        lock, delete = self.ops.backup_config_lock, backup.LocalTarget.delete
        change_task = None

        def enter_config():
            entered.set()
            lock.acquire()

        observed = mock.MagicMock()
        observed.__enter__.side_effect = enter_config
        observed.__exit__.side_effect = lock.__exit__

        def change():
            try:
                return backup.set_config(self.ops, owner=self.owner, replica_enabled=False, targets=[changed],
                                         recovery_public_key=cfg["recovery_public_key"],
                                         signing_public_key=cfg["signing_public_key"])
            finally:
                finished.set()

        def delete_during_change(endpoint, name):
            nonlocal change_task
            self.assertTrue(lock.locked())
            entered.clear()
            change_task = pool.submit(change)
            self.assertTrue(entered.wait(10))
            self.assertFalse(finished.wait(0.3))
            self.assertEqual(backup.current_config(self.committer._connection(), self.tenant), cfg)
            return delete(endpoint, name)

        with ThreadPoolExecutor(max_workers=1) as pool, \
                mock.patch.object(self.ops, "backup_config_lock", observed), \
                mock.patch.object(backup.LocalTarget, "delete", delete_during_change):
            self.assertFalse(self.writer().retry_retention([target["target_id"]]))
            self.assertEqual(change_task.result(timeout=10).outcome, "committed")
        self.assertCountEqual(os.listdir(folder), [newer])

    def test_p73_a_slow_removal_does_not_hold_up_a_logged_change(self):
        target, folder, older, newer = self.two_copies("single", None)
        entered, resume = Event(), Event()
        delete = backup.LocalTarget.delete
        scope = self.ids["scope"]
        revision, = self.committer._connection().execute(
            "SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id=%s", (scope,)).fetchone()

        def slow(endpoint, name):
            self.assertEqual(name, older)
            entered.set()
            self.assertTrue(resume.wait(30))
            return delete(endpoint, name)

        with ThreadPoolExecutor(max_workers=2) as pool, mock.patch.object(backup.LocalTarget, "delete", slow):
            writer = self.writer()
            removal = pool.submit(writer.retry_retention, [target["target_id"]])
            try:
                self.assertTrue(entered.wait(15))
                change = pool.submit(self.ops.run, principal=self.owner, request_id=new_id(),
                                     operation="permission_revision", args={
                                         "scope_id": scope, "expected_revision": revision,
                                         "entries": [{"who": "owner", "rights": "rwcm"},
                                                     {"who": "other", "rights": "r---"}]})
                self.assertEqual(change.result(timeout=10).outcome, "committed")
                self.assertTrue((folder / older).exists())
            finally:
                resume.set()
            self.assertFalse(removal.result(timeout=15))
        self.assertCountEqual(os.listdir(folder), [newer])

    def test_p73_pending_settings_prevent_removal(self):
        target, folder, older, newer = self.two_copies("single", None)
        cfg = backup.current_config(self.committer._connection(), self.tenant)
        request = dict(owner=self.owner, replica_enabled=False,
                       targets=[{**target, "policy": "dated", "keep_latest": 2}],
                       recovery_public_key=cfg["recovery_public_key"], signing_public_key=cfg["signing_public_key"],
                       request_id=new_id())
        with mock.patch.object(self.log, "hook", crash_at("log.after_local_append")), self.assertRaises(Crash):
            backup.set_config(self.ops, **request)
        self.assertEqual(self.log.unresolved_positions(), [self.log.head])
        with mock.patch.object(backup.LocalTarget, "delete") as delete:
            self.assertTrue(self.writer().retry_retention([target["target_id"]]))
            delete.assert_not_called()
        self.assertEqual(backup.set_config(self.ops, **request).outcome, "committed")
        self.assertFalse(self.writer().retry_retention([target["target_id"]]))
        self.assertCountEqual(os.listdir(folder), [older, newer])

    def test_p70r_known_collision_survives_a_blocked_first_record(self):
        target = self.local_target()
        self.enable([target])
        writer = self.writer()
        with mock.patch.object(backup.LocalTarget, "names", side_effect=lambda *_: [writer.active_run[2]]), \
                mock.patch.object(writer, "record", side_effect=local_fault()), self.assertRaises(UpmsError) as error:
            writer.run()
        self.assertEqual(error.exception.to_dict(), {"error": "archive_failed", "reason": "name_exists"})

    def test_p70r_all_scratch_keeps_the_preflight_reason_when_settlement_fails(self):
        target = self.local_target()
        self.enable([target])
        writer = self.writer()
        with mock.patch.object(writer, "_preflight", return_value=[(target, None, "scratch_target_unadmitted")]), \
                mock.patch.object(writer, "_reconcile_log", side_effect=local_fault()), \
                self.assertRaises(UpmsError) as error:
            writer.run()
        self.assertEqual(error.exception.to_dict(), {"error": "archive_failed", "reason": "scratch_target_unadmitted"})
        self.assertFalse(writer.copies(target["target_id"]))

    def test_p70r_a_build_failure_keeps_an_earlier_target_refusal(self):
        a, b = self.local_target(), self.local_target()
        self.enable([a, b])
        writer = self.writer()
        checked = [(a, None, "target_unavailable"), (b, backup.open_target(b), None)]
        with mock.patch.object(writer, "_preflight", return_value=checked), \
                mock.patch.object(archive, "build", side_effect=OSError), self.assertRaises(UpmsError) as error:
            writer.run()
        self.assertEqual(error.exception.fields["reason"], "incomplete")
        self.assertEqual({out["target_id"]: out["failure"] for out in error.exception.fields["outcomes"]},
                         {a["target_id"]: "target_unavailable", b["target_id"]: "incomplete"})

    def test_p70r_cancellation_and_cleanup_preserve_all_recorded_outcomes(self):
        targets = [self.local_target() for _ in range(3)]
        self.enable(targets)
        tids = [target["target_id"] for target in targets]
        for stop in (backup.Cancelled(), local_fault()):
            with self.subTest(stop=type(stop).__name__):
                writer = self.writer()
                publish = writer.publish

                def interrupt(built, settings, endpoint):
                    if settings["target_id"] == tids[1]:
                        raise stop
                    return publish(built, settings, endpoint)

                with mock.patch.object(writer, "publish", interrupt), self.assertRaises(type(stop)) as error:
                    writer.run()
                self.assertEqual([(r["target_id"], r["state"]) for r in error.exception.fields["outcomes"]],
                                 list(zip(tids, ("current", "failed", "failed"))))

    def test_p70r_owner_reply_and_cli_print_outcomes_on_a_refusal(self):
        out = vars(backup.Outcome(new_id(), "current", "fixture-archive", new_id()))
        cancelled = backup.Cancelled()
        cancelled.fields["outcomes"] = [out]
        connection = mock.Mock()
        connection._backup_owner.return_value.archives.run.side_effect = cancelled
        with self.assertRaises(UpmsError) as wire:
            daemon.Connection.op_backup_run(connection, {})
        self.assertEqual(wire.exception.fields["outcomes"], [out])
        client = mock.Mock(hello=None)
        client.call.side_effect = UpmsError("recovery_log_unavailable", outcomes=[out])
        stdout, stderr = StringIO(), StringIO()
        with mock.patch.object(cli.config, "load", return_value=object()), \
                mock.patch.object(cli, "_client", return_value=nullcontext(client)), \
                mock.patch.object(cli, "disable_dumps"), redirect_stdout(stdout), redirect_stderr(stderr):
            self.assertEqual(cli.main(["--config", "fixture", "backup", "run"]), 1)
        self.assertEqual(json.loads(stdout.getvalue()), {"outcomes": [out]})
        self.assertEqual(stderr.getvalue(), "upms: recovery_log_unavailable\n")

    def test_p70_no_removal_after_a_newer_copy_was_seen_to_disappear(self):
        """F-B62-02, D4 §14.5 "re-establish presence and verified identity of each": the listing that decides on the older
        copy must show the newer one, after a publication and in the retry."""
        well = backup.Writer._reads_well
        for policy, keep in (("single", None), ("dated", 1)):
            for retry in (True, False):
                with self.subTest(policy=policy, retry=retry):
                    target, folder, older, newer = self.two_copies(policy, keep)
                    kept = []

                    def read_then_lose(writer, settings, place, pub, *args):
                        self.assertTrue(well(writer, settings, place, pub, *args))
                        kept.append(pub.copy["name"])
                        (folder / kept[0]).rename(folder.parent / "lost")
                        return True

                    with mock.patch.object(backup.Writer, "_reads_well", read_then_lose):
                        if retry:
                            self.assertTrue(self.writer().retry_retention([target["target_id"]]))
                        else:
                            out, = self.writer().run()
                            self.assertEqual((out.state, out.removed, out.retention_failure),
                                             ("current", [], "retention_verification_failed"))
                    self.assertEqual(len(kept), 1)
                    self.assertIn(older, os.listdir(folder))

    def test_p70_a_log_that_fails_while_the_newer_copy_is_read_stops_that_removal(self):
        """F-B62-02: the read of a copy can take long. The log is asked after it, at the first and the second removal."""
        damaged = {"error": "recovery_log_unavailable", "reason": "invalid_chain"}
        for removed_before in (0, 1):
            with self.subTest(removed_before=removed_before):
                target = self.local_target("dated", 1)
                self.enable([target])
                with mock.patch.object(backup.LocalTarget, "delete", side_effect=OSError):
                    older = [self.writer().run()[0].name for _ in range(2)]
                reads, well = [], backup.Writer._reads_well

                def reads_well(*args):
                    outcome = well(*args)
                    reads.append(outcome)
                    if len(reads) == removed_before + 1:
                        self.flip_log()
                    return outcome

                with mock.patch.object(backup.Writer, "_reads_well", reads_well):
                    out, = self.writer().run()
                self.assertEqual((out.state, out.removed, out.retention_failure), ("current", older[:removed_before], damaged))
                self.assertCountEqual(os.listdir(target["locator"]["path"]), [*older[removed_before:], out.name])
                self.flip_log()

    def test_p70_an_older_name_that_comes_back_unproved_is_not_removed(self):
        """F-B62-02: the ownership check saw no such name, the later listing does."""
        target, folder, older, newer = self.two_copies("single", None)
        (folder / older).rename(folder.parent / "away")
        well = backup.Writer._reads_well

        def put_back(*args):
            (folder / older).write_bytes(b"of another writer")
            return well(*args)

        with mock.patch.object(backup.Writer, "_reads_well", put_back):
            self.assertTrue(self.writer().retry_retention([target["target_id"]]))
        self.assertEqual((folder / older).read_bytes(), b"of another writer")

    def test_p70_the_first_failure_keeps_its_name_whatever_fails_while_it_is_recorded(self):
        """F-B62-03, D4 §14.2 "the first required step that is blocked". The next run records what is left."""
        target = self.local_target()
        self.enable([target])
        first = {"error": "archive_failed", "reason": "incomplete", "detail": "OSError"}
        for step, holder in (("require", "admission"), ("_reconcile_log", None), ("_reconcile_attempts", None),
                             ("_failed_attempt", None), ("_finish_staging", None)):
            for fault in (local_fault(), psycopg.OperationalError("fixture"), backup.InventoryFault("fixture"),
                          UpmsError("archive_failed", reason="disk_reserve")):
                with self.subTest(step=step, fault=type(fault).__name__):
                    writer = self.writer()
                    owner = getattr(writer, holder) if holder else writer

                    def build(**_):
                        stop.start()
                        raise OSError("fixture build")

                    stop = mock.patch.object(owner, step, side_effect=fault)
                    self.addCleanup(mock.patch.stopall)
                    with mock.patch.object(archive, "build", build), self.assertRaises(UpmsError) as caught:
                        writer.run()
                    stop.stop()
                    answer = caught.exception.to_dict()
                    recorded = answer.pop("outcomes", [])
                    self.assertEqual(answer, first)
                    if step in ("_reconcile_attempts", "_finish_staging"):
                        out, = recorded
                        self.assertEqual((out["state"], out["failure"]), ("failed", "incomplete"))
                    else:
                        self.assertFalse(recorded)
                    self.assertEqual([out.state for out in self.writer().run()], ["current"])
                    attempt, = [c for c in writer.copies() if c["archive_id"] == writer.active_run[0]]
                    self.assertEqual((attempt["state"], attempt["attempt"]), ("failed", "failed"))
                    self.assertEqual(list(writer._staged_paths()), [])

    def test_p70_a_target_that_failed_first_is_named_before_the_log_that_cannot_record_it(self):
        """F-B62-03: `verification_failed` is known when the log goes down."""
        target = self.local_target()
        self.enable([target])
        writer, record = self.writer(), backup.Writer.record

        def verify(*_):
            self.enterContext(mock.patch.object(backup.Writer, "record", side_effect=local_fault()))
            return False

        with mock.patch.object(backup.LocalTarget, "verify", verify), self.assertRaises(UpmsError) as caught:
            writer.run()
        self.assertEqual(caught.exception.to_dict(), {"error": "archive_failed", "reason": "verification_failed"})
        with mock.patch.object(backup.Writer, "record", record):
            self.assertEqual([out.state for out in self.writer().run()], ["current"])

    def test_p70_a_refusal_of_a_later_target_leaves_the_recorded_outcomes_beside_it(self):
        """D4 §14.5 step 4 reports both the publication and the failure subsequently recorded by cleanup."""
        targets = self.local_target(), self.local_target()
        self.enable([*targets])
        for fault, refusal in ((local_fault(), {"error": "recovery_log_unavailable"}),
                               (psycopg.OperationalError("fixture"),
                                {"error": "archive_failed", "reason": "incomplete", "detail": "OperationalError"})):
            with self.subTest(fault=type(fault).__name__):
                writer, publish, seen = self.writer(), backup.Writer.publish, []

                def second_is_blocked(self_, built, settings, target):
                    if seen:
                        raise fault
                    seen.append(publish(self_, built, settings, target))
                    return seen[0]

                with mock.patch.object(backup.Writer, "publish", second_is_blocked), self.assertRaises(UpmsError) as caught:
                    writer.run()
                answer = caught.exception.to_dict()
                outcome, failed = answer.pop("outcomes")
                self.assertEqual(answer, refusal)
                self.assertEqual((failed["target_id"], failed["state"]), (targets[1]["target_id"], "failed"))
                self.assertEqual((outcome["target_id"], outcome["state"], outcome["name"]),
                                 (targets[0]["target_id"], "current", writer.active_run[2]))
                json.dumps(outcome)
                self.assertIn(outcome["name"], os.listdir(targets[0]["locator"]["path"]))
                self.assertIn(outcome["name"], [c["name"] for c in writer.copies(targets[0]["target_id"]) if c["state"] == "current"])

    def test_p70_a_fault_after_the_record_leaves_the_publication_current(self):
        """F-B62-03: "current" is recorded. What fails after it stands beside it."""
        target = self.local_target()
        self.enable([target])
        for fault, beside in ((OSError("fixture"), "incomplete"), (psycopg.OperationalError("fixture"), "incomplete"),
                              (local_fault(), {"error": "recovery_log_unavailable"})):
            with self.subTest(fault=type(fault).__name__), \
                    mock.patch.object(backup.Writer, "remember_publication", side_effect=fault):
                out, = self.writer().run()
                self.assertEqual((out.state, out.retention_failure), ("current", beside))

    def test_p70_a_retention_without_the_key_service_names_it(self):
        """F-B62-03, D4 §15: no answer of the key service is no lack of a newer publication."""
        target, folder, older, newer = self.two_copies("single", None)
        with mock.patch.object(self.ops.committer, "open_result", side_effect=crypto.KmsUnavailable()):
            with self.assertRaises(UpmsError) as caught:
                self.writer().retry_retention([target["target_id"]])
            with self.writer()._conn() as conn:
                self.assertEqual(self.writer().proved(conn, self.writer().copies()), {})
        self.assertEqual(caught.exception.to_dict(), {"error": "payload_unavailable", "reason": "kms"})
        self.assertCountEqual(os.listdir(folder), [older, newer])

    def test_p70_a_run_does_not_ask_the_disk_how_long_its_log_is(self):
        """F-B62-03: the log knows it, so one failed question about the file is no failed build."""
        target = self.local_target()
        self.enable([target])
        size = os.path.getsize

        def no_metadata(path):
            if path == self.local_log.path:
                raise OSError(5, "raw diagnostic", "/raw/path")
            return size(path)

        with mock.patch.object(backup.os.path, "getsize", no_metadata):
            self.assertEqual([out.state for out in self.writer().run()], ["current"])
        self.assertEqual(self.log.size, size(self.local_log.path))

    def test_disappearing_copy_stops_protecting_without_a_rescan(self):
        target = self.local_target()
        self.enable([target])
        writer = self.writer()
        out = writer.run()[0]
        self.assertTrue(writer.protection(self.committer._connection())["targets"][0]["effective"])
        os.unlink(os.path.join(target["locator"]["path"], out.name))
        statement = writer.protection(self.committer._connection())
        entry = statement["targets"][0]
        self.assertFalse(entry["effective"])
        self.assertEqual(entry["last_verified_success"]["name"], out.name)

    def test_retries_existing_publications_after_failed_removal(self):
        for policy, keep in (("single", 1), ("dated", 3)):
            with self.subTest(policy=policy):
                target = self.local_target(policy, keep)
                self.enable([target])
                writer = self.writer()
                local = backup.open_target(target)
                earlier = [writer.run()[0].name for _ in range(keep)]
                with mock.patch.object(backup.LocalTarget, "delete", side_effect=OSError):
                    newer = writer.run()[0]
                self.assertEqual((newer.state, newer.retention_failure), ("current", "target_unavailable"))
                latest = Path(local.path, newer.name)
                saved = latest.read_bytes()
                latest.unlink()
                writer.retry_retention([local.target_id])
                self.assertCountEqual(local.names(), earlier)
                entry = writer.protection(self.committer._connection())["targets"][0]
                self.assertEqual(entry["retention_failure"], "retention_verification_failed")
                self.assertEqual([c["last_bad_look"][1] for c in entry["archive_checks"] if c["name"] == newer.name], ["missing"])
                latest.write_bytes(saved)
                writer.retry_retention([local.target_id])
                self.assertCountEqual(local.names(), [*earlier[1:], newer.name])
                row = next(c for c in writer.copies(local.target_id) if c["name"] == earlier[0])
                self.assertEqual(row["exit_basis"], "replaced" if keep == 1 else "verified_removal")

    def test_dated_legacy_names_wait_for_three_proved_successors(self):
        target = self.local_target("dated", 3)
        self.enable([target])
        writer = self.writer()
        local = backup.open_target(target)
        old = [writer.run()[0].name for _ in range(3)]
        self.sql("UPDATE canonical.result_record SET sealed = NULL WHERE operation='archive_copy' AND sealed IS NOT NULL"
                 " AND tenant_id = %s", (self.tenant,))
        new = []
        for _ in range(3):
            out = writer.run()[0]
            new.append(out.name)
            if len(new) < 3:
                self.assertEqual(out.retention_failure, "insufficient_newer_publications")
                self.assertCountEqual(local.names(), [*old, *new])
        self.assertCountEqual(local.names(), new)
        exits = {c["name"]: c["exit_basis"] for c in writer.copies(local.target_id) if c["name"] in old}
        self.assertEqual(exits, dict.fromkeys(old, "verified_removal"))

    def test_dated_successful_fifth_publication_rotates_the_older_name(self):
        target = self.local_target("dated", 3)
        self.enable([target])
        writer = self.writer()
        first, second, third, fourth = [writer.run()[0] for _ in range(4)]
        local = backup.open_target(target)
        self.assertCountEqual(local.names(), [second.name, third.name, fourth.name])
        fifth = writer.run()[0]
        self.assertEqual((fifth.state, fifth.removed), ("current", [second.name]))
        self.assertCountEqual(local.names(), [third.name, fourth.name, fifth.name])
        exits = {c["name"]: c["exit_basis"] for c in writer.copies(local.target_id)}
        self.assertEqual((exits[first.name], exits[second.name]), ("verified_removal", "verified_removal"))

    def test_two_distinct_exits_after_a_failed_single_removal(self):
        target = self.local_target()
        self.enable([target])
        writer = self.writer()
        a = writer.run()[0]
        with mock.patch.object(backup.LocalTarget, "delete", side_effect=OSError):
            b = writer.run()[0]
        c = writer.run()[0]
        self.assertCountEqual(c.removed, [a.name, b.name])
        self.assertEqual(backup.open_target(target).names(), [c.name])
        rows = {row["name"]: row["exit_basis"] for row in writer.copies(target["target_id"])}
        self.assertEqual(rows, {a.name: "replaced", b.name: "replaced", c.name: None})

    def test_replica_local_decision_does_not_publish_until_second_log_durability(self):
        target = self.local_target()
        self.enable([target])
        # The two fixture files exercise log durability independently of a live standby.
        self.sql("UPDATE canonical.backup_config SET replica_enabled=true WHERE tenant_id=%s", (self.tenant,))
        offsite = rl.FileLogCopy(os.path.join(self.dir("second-log"), "recovery"))
        original = self.log
        original.reconcile_offsite(offsite)

        def restore_log():
            original.reconcile_offsite(offsite)
            original.configure_offsite(None)
            self.ops.log = original

        self.addCleanup(restore_log)
        first = self.writer().run()[0]
        self.assertEqual(first.state, "current")

        def stop(point):
            if point == "log.after_local_append":
                last = original.entries()[-1].body
                if last["kind"] == "commit":
                    op = original.entry(last["decides"]).body
                    if op["kind"] == "archive_copy" and op["replayable_state"]["state"] == "current":
                        raise Crash(point)

        with mock.patch.object(original, "hook", stop), self.assertRaises(Crash):
            self.writer().run()
        self.assertTrue(original.pending)
        local = backup.open_target(target)
        self.assertEqual(len(local.names()), 2)
        writer = self.writer()
        entry = writer.protection(self.committer._connection())["targets"][0]
        self.assertEqual([c["name"] for c in entry["current"]], [first.name])
        self.assertEqual(entry["last_verified_success"]["name"], first.name)
        self.assertEqual(entry["last_attempt"]["outcome"], "unproved")
        self.ops.log = rl.RecoveryLog(original.key, original.local, offsite)
        writer.retry_retention([local.target_id])
        latest, = local.names()
        entry = writer.protection(self.committer._connection())["targets"][0]
        self.assertNotEqual(latest, first.name)
        self.assertEqual(entry["last_verified_success"]["name"], latest)

    def test_target_reserve_refusal_keeps_the_first_target_publication(self):
        targets = [self.local_target(), self.local_target()]
        self.enable(targets)
        writer = self.writer()
        previous = writer.run()[1]
        second = os.path.realpath(targets[1]["locator"]["path"])
        in_allocation = writer._inside_allocation
        admit = writer.admission.require
        admitting_second = False

        def locate(path):
            nonlocal admitting_second
            admitting_second = path == second
            return in_allocation(path)

        def admit_target(size):
            if admitting_second:
                raise UpmsError("archive_failed", reason="disk_reserve")
            return admit(size)

        with mock.patch.object(writer, "_inside_allocation", side_effect=locate), \
                mock.patch.object(writer.admission, "require", side_effect=admit_target):
            first, refused = writer.run()
        self.assertEqual((first.state, refused.state, refused.failure), ("current", "failed", "disk_reserve"))
        self.assertEqual(os.listdir(second), [previous.name])

    def test_write_failure_on_second_target_keeps_first_success(self):
        targets = [self.local_target(), self.local_target()]
        self.enable(targets)
        writer = self.writer()
        previous = writer.run()[1]
        real_put = backup.LocalTarget.put

        def put(target, source, name):
            if target.target_id == targets[1]["target_id"]:
                raise OSError("fixture write failure")
            return real_put(target, source, name)

        with mock.patch.object(backup.LocalTarget, "put", put):
            first, second = writer.run()
        self.assertEqual((first.state, second.state, second.failure), ("current", "failed", "target_unavailable"))
        self.assertIn(previous.name, os.listdir(targets[1]["locator"]["path"]))


class RemoteAmendment19(BackupCase):
    def test_two_remote_targets_keep_separate_outcomes_after_restart(self):
        settings = [{"target_id": new_id(), "class": "remote", "policy": "single",
                     "locator": {"remote": name, "path": "archive", "backend": backend}}
                    for name, backend in (("left", "drive"), ("right", "onedrive"))]
        self.enable(settings)
        cfg = Path(self.dir("conf"), "fixture.conf")
        archive._write_file(str(cfg), b"# Stub providers\n")
        dump = {t["locator"]["remote"]: {"type": t["locator"]["backend"]} for t in settings}
        files = {}
        bad = None

        def storage(target):
            return files.setdefault(target.target_id, {})

        def put(target, source, name):
            if target.target_id == bad:
                raise OSError("fixture write unavailable")
            storage(target)[name] = Path(source).read_bytes()

        def listing(target, **_):
            return [{"Name": name, "Size": len(blob), "ModTime": "2026-12-26T00:00:00Z",
                     "Hashes": {"sha256": hashlib.sha256(blob).hexdigest()}}
                    for name, blob in storage(target).items()]

        providers = dict(_listing=listing, put=put,
                         move=lambda t, a, b: storage(t).__setitem__(b, storage(t).pop(a)),
                         head=lambda t, name, size: storage(t)[name][:size],
                         _read_digest=lambda t, name, size: ("stream", hashlib.sha256(storage(t)[name]).hexdigest()),
                         delete=lambda t, name: storage(t).pop(name, None))
        with mock.patch.object(backup, "rclone_config_dump", return_value=dump), \
                mock.patch.multiple(backup.RcloneTarget, **providers):
            writer = self.writer(rclone_config=str(cfg))
            led, failed = [t["target_id"] for t in settings]
            previous, = writer.run(targets=[failed])
            bad = failed
            a, b = writer.run()
            self.assertEqual((a.state, b.state, b.failure), ("current", "failed", "target_unavailable"))
            self.assertEqual(set(files[failed]), {previous.name})
            self.assertEqual(set(files[led]), {a.name})
            self.ops.log = rl.RecoveryLog(self.log.key, self.log.local, None)
            self.addCleanup(setattr, self.ops, "log", self.log)
            restarted = self.writer(rclone_config=str(cfg))
            entries = {t["target_id"]: t for t in restarted.protection(self.committer._connection())["targets"]}
            self.assertEqual(entries[led]["last_verified_success"]["name"], a.name)
            self.assertTrue(entries[led]["verified_off_machine"])
            self.assertEqual(entries[failed]["last_verified_success"]["name"], previous.name)
            self.assertEqual(entries[failed]["last_attempt"]["failure"], "target_unavailable")
