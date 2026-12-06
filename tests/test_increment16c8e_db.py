"""Increment 16c-8e: backup rows (BK-3, BK-4, BK-11, BK-6, BK-7, BK-2, BK-1) at the library boundary,
runnable without Unix sockets. Process and daemon cases live in their socket-gated fixtures."""
from __future__ import annotations

import json
import os
import shutil
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from upms import authz, backup, credentials, delivery, history, reads, refsize, restore, sessions
from upms.capture import capture_direct
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore

from . import test_backup, test_increment16c6b_db, test_increment16c8b_db, test_restore, test_restore_assembly
from .test_daemon import PG_BIN, UNIX


class UnprovenCoverage(test_restore.RestoreCase):
    record = test_increment16c6b_db.Recovery.record

    def restored_reader(self, out, committer=None, store=None):
        if committer is None:
            committer, _, _, _ = self.opened(out)
        if store is None:
            store = ObjectStore(restore.Places(out["data"]).objects)
            self.addCleanup(store.close)
        kms = committer.kms
        path = refsize.default_path(os.environ.get("UPMS_TOKENIZER_DIR", "/nonexistent"))
        if not os.path.isfile(path):
            self.skipTest("requires the pinned reference tokenizer")
        return delivery.Delivery(committer, refsize.ReferenceTokens(path)), store, credentials.server_key(kms)

    def test_BK3_unproven_interval_is_named_by_coverage_and_history_and_sessions_end(self):
        scope = self.ids["scope"]
        before = self.record(self.committer, self.store, "Synthetic record captured before the archive.")
        session = sessions.session_open(
            self.committer, owner=self.owner, transmitter=self.ids["services"]["mcp"], request_id=new_id(),
            integration_name="fixture", integration_build="1", binding="conservative").result["session_id"]
        cut = self.archive_cls()
        self.record(self.committer, self.store, "Synthetic record committed after the cut and lost.")
        out = self.restore(cut)                                   # the archive alone: machine loss
        self.assertEqual(out["first"]["state"], "restore_unproven")
        self.assertEqual(out["proof"], "unproven_acknowledged")
        rid = out["restore_id"]
        (proof, lower, upper), = self.q(out["core"], "SELECT proof, lower(gap_interval), upper(gap_interval)"
                                        " FROM canonical.restore_record WHERE restore_id = %s", (rid,))
        self.assertEqual(proof, "unproven_acknowledged")
        self.assertIsNotNone(lower)
        # Every earlier session is ended by the restore.
        self.assertEqual(self.q(out["core"], "SELECT ended_by_restore FROM canonical.session WHERE session_id = %s",
                                (session,)), [(rid,)])
        start = lower.astimezone(timezone.utc).isoformat()
        deliver, store, key = self.restored_reader(out)
        caller = authz.Caller(self.owner)
        logical, = self.q(out["core"], "SELECT logical_id FROM canonical.record WHERE revision_id = %s", (before,))[0]
        reads_ = {
            "get_history": lambda: history.get(deliver, store, key, caller=caller, connection_id=new_id(),
                                               process_id="1", args={"logical_id": logical, "detail": "index"},
                                               home_scope=scope, operation="get_history"),
            "expand": lambda: reads.expand(deliver, store, key, caller=caller, connection_id=new_id(),
                                           process_id="1", args={"revision": before}, home_scope=scope),
        }
        for operation, read in reads_.items():
            with self.subTest(operation=operation):
                answer = read()
                body, text = json.loads(answer.result), answer.content
                # expand states them in its coverage, get_history in its restore coverage.
                lines = (body["coverage"].get("restore", []) if operation == "expand"
                         else body.get("restore_coverage", []))
                named = [line for line in lines if rid in line]
                self.assertEqual(len(named), 1, lines)
                self.assertIn(start, named[0])
                if upper is None:
                    self.assertIn("gap end unknown", named[0])
                self.assertIn(named[0], text)

    def test_BK3_v_in_place_log_behind_the_replica_head_stays_unproven_through_begin(self):
        path = self.archive_cls()
        behind = self.local_log.raw()
        scope = self.ids["scope"]
        current = self.q(self.super_dsn, "SELECT max(revision_no) FROM canonical.permission_revision"
                                         " WHERE scope_id = %s", (scope,))[0][0]
        narrowed = self.ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                                args=test_restore.perm_args(scope, current, "r---"))
        self.assertEqual(narrowed.outcome, "committed")
        replica = self.local_log.raw()                   # the replica's log: ahead of the local one
        self.assertGreater(len(rl_frames(replica)), len(rl_frames(behind)))
        admin, core, data = self.fresh()
        log_path = os.path.join(self.dir("surviving"), "local.log")
        with open(log_path, "wb") as f:
            f.write(behind)
        out = restore.begin(self.validated(path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                            pg_bin=test_restore.PG_BIN, confirm=lambda info: True, credentials=self.places(),
                            surviving_log=log_path, surviving_log_in_place=True, replica_log=replica)
        self.assertEqual(out["state"], "restore_unproven")
        (proof, basis), = self.q(core, "SELECT r.proof, s.continuity_candidate FROM upms_meta.restore_state s"
                                       " LEFT JOIN canonical.restore_record r USING (restore_id)"
                                       " WHERE s.restore_id = %s", (out["restore_id"],))
        self.assertIsNone(proof)                         # nothing served, nothing recorded as proof
        self.assertTrue(basis["eligible"])
        self.assertGreater(basis["position"], len(rl_frames(behind)))


def rl_frames(raw):
    from upms import recovery_log
    return recovery_log.read_frames(raw)[0]


@unittest.skipUnless(UNIX and PG_BIN, "requires real daemon and PostgreSQL Unix sockets")
class CopiedLogCommand(test_restore_assembly.ProcessFixture, unittest.TestCase):
    """BK-3 (viii) through ``upms restore``: the command takes a local log as the live writer's log
    only with the live instance in place; a log copied into the local-log path never proves."""
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    archive_command = test_restore_assembly.ArchiveRestoreCommands.archive_command

    def test_BK3_viii_copied_log_never_proves_through_the_command_and_search_names_the_interval(self):
        args = {"query_text": "copiedlogfixture", "consequence_class": "explanation"}
        with self.client() as client:
            kept = self.capture(client, args["query_text"])
            source = self.backup(client)
            lost = self.capture(client, "copiedlogfixture committed after the cut")
        owner = credentials.read_credential(self.places().path("owner")).hex()
        self.stop()
        data, log = Path(self.product_cfg.data_dir), Path(self.product_cfg.local_log)
        preserved = self.root / "volume-log"
        preserved.write_bytes(log.read_bytes())         # independent volume backup, ahead of the archive
        copied = preserved.read_bytes()
        shutil.rmtree(data)
        log.parent.mkdir(parents=True)
        log.write_bytes(copied)
        refused = self.archive_command(source, "--reason", "fixture", input_text="yes\n" + owner + "\n")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("restore_incomplete step=cutover reason=live_instance_unreadable", refused.stderr)
        self.assertFalse(Path(self.product_cfg.pg_data).exists(), "a refused restore published an instance")
        self.assertEqual(log.read_bytes(), copied)
        shutil.rmtree(data)                             # the machine without its instance: archive alone
        self.assertTrue(preserved.read_bytes() == copied, "the volume log was lost with the instance")
        staged = self.result(self.archive_command(source, input_text="yes\n"))
        self.assertEqual(staged["state"], "restore_unproven")
        rid = staged["restore_id"]
        self.start()
        with self.client() as client:
            with self.assertRaises(UpmsError) as error:
                client.call("capture_direct", request_id=new_id(), text="closed fixture")
            self.assertEqual(error.exception.code, "restore_unproven")
            opened = client.call("restore_acknowledge", restore_id=rid, confirmed=True, **self.authorization())
            self.assertEqual(opened["proof"], "unproven_acknowledged")
        (proof, lower), = self.sql_target("SELECT proof, lower(gap_interval) FROM canonical.restore_record"
                                          " WHERE restore_id = %s", (rid,))
        self.assertEqual(proof, "unproven_acknowledged")
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.record WHERE revision_id = %s", (lost,)),
                         [(0,)], "the copied log's later commit was applied")
        start = lower.astimezone(timezone.utc).isoformat()
        with self.client() as client:
            result = test_restore_assembly.released(client, client.call("search", **args))
            lines = result.get("coverage", {}).get("restore", [])
            named = [line for line in lines if rid in line]
            self.assertEqual(len(named), 1)
            self.assertTrue(start in named[0], "search omitted the restore interval")
            self.assertFalse(lost in json.dumps(result), "search returned a post-cut record")
            # Scope provenance is independent of E1. A targeted read proves
            # the archived record survived even before an exact rebuild.
            archived = client.call("expand", revision=kept, detail="full")
            self.assertTrue(args["query_text"] in archived.get("content", ""), "the archived record was not readable")
            lines = test_restore_assembly.released(client, archived)["coverage"]["restore"]
            self.assertTrue(any(rid in line and start in line for line in lines), "expand omitted the restore interval")


class ContainedVisibility(test_restore.RestoreCase):
    """BK-4: while a scope is contained, an agent session's unreadable target (a restriction tag, or a
    post-restore grant without ``read``) and an absent identity are refused alike; only a readable
    target names the containment."""
    record = test_increment16c6b_db.Recovery.record
    restored_jobs = test_increment16c6b_db.Recovery.restored_jobs
    restored_reader = UnprovenCoverage.restored_reader

    def expand(self, reader, caller, revision):
        deliver, store, key = reader
        try:
            reads.expand(deliver, store, key, caller=caller, connection_id=new_id(), process_id="1",
                         args={"revision": revision}, home_scope=self.ids["scope"])
        except UpmsError as error:
            return error.code, dict(error.fields)
        return "served", {}

    def test_BK4_tagged_and_grant_disabled_targets_are_refused_like_an_absent_identity(self):
        readable = self.record(self.committer, self.store, "Synthetic readable record in the contained scope.")
        tagged = self.record(self.committer, self.store, "Synthetic record the restored owner tags.")
        out = self.restore(self.archive_cls())
        rid = out["restore_id"]
        jobs, ops = self.restored_jobs(out)
        committer = jobs.committer
        self.assertEqual(ops.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                                 args={"target": tagged, "tag": "embargo"}).outcome, "committed")

        def opened():
            return sessions.session_open(committer, owner=self.owner, transmitter=self.ids["services"]["mcp"],
                                         request_id=new_id(), integration_name="fixture", integration_build="1",
                                         binding="conservative").result["session_id"]

        default, disabled = opened(), opened()
        grant = {**sessions_grant(), "read": False}
        granted = ops.run(principal=self.owner, request_id=new_id(), operation="session_grant",
                          transmitter=self.ids["services"]["cli"],
                          args={"session_id": disabled, "scope_id": self.ids["scope"], "expected_revision": 0,
                                "grant": grant})
        self.assertEqual(granted.outcome, "committed", granted.result)
        reader = self.restored_reader(out, committer, jobs.store)
        opaque = ("not_found_or_unauthorized", {})
        contained = ("scope_contained", {"restore_id": rid})
        cases = [
            (default, tagged, opaque), (default, new_id(), opaque), (default, readable, contained),
            (disabled, readable, opaque), (disabled, tagged, opaque), (disabled, new_id(), opaque),
            (None, readable, ("served", {})),                 # the owner's direct entry
        ]
        for session, target, expected in cases:
            with self.subTest(session=session and session[-4:], target=target[-4:]):
                self.assertEqual(self.expand(reader, authz.Caller(self.owner, session), target), expected)
        self.assertEqual(self.q(out["core"], "SELECT containment FROM canonical.scope WHERE scope_id = %s",
                                (self.ids["scope"],)), [(rid,)])


def sessions_grant():
    from upms import bootstrap
    return dict(bootstrap.DEFAULT_SESSION_GRANT)


class UnresolvedReview(test_restore.RestoreCase):
    """BK-4 with BK-10: the restore review of a ``restore_unresolved`` scope clears its §14.6
    containment only; the scope stays contained by §14.4's rule until the entry is dispositioned."""

    def test_BK4_review_leaves_a_restore_unresolved_scope_contained(self):
        scope = self.ids["scope"]
        path = self.archive_cls()
        current = self.q(self.super_dsn, "SELECT max(revision_no) FROM canonical.permission_revision"
                                         " WHERE scope_id = %s", (scope,))[0][0]
        with mock.patch.object(self.committer, "commit_bound", side_effect=test_restore.Crash("before_commit")):
            with self.assertRaises(test_restore.Crash):
                self.ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                             args=test_restore.perm_args(scope, current, "r---"))
        pending = self.log.head
        out = self.restore(path, surviving=self.local_log.raw(), in_place=False)   # a copy: unproven
        self.assertEqual(out["first"]["state"], "restore_unproven")
        self.assertEqual(out["unresolved_entries"], [pending])
        rid = out["restore_id"]
        _, ops = self.restored_jobs(out)
        items = restore.review_items(ops.committer._connection(), scope)
        reviewed = restore.review(ops, **self.entry(out), scope_id=scope, restore_id=rid,
                                  eligible_processors=items["eligible_processors"],
                                  entries=items["permission_entries"],
                                  default_session_grant=items["default_session_grant"])
        self.assertEqual(reviewed.outcome, "committed", reviewed.result)
        self.assertEqual(self.q(out["core"], "SELECT containment FROM canonical.scope WHERE scope_id = %s",
                                (scope,)), [(None,)])
        self.assertEqual(ops.contained, {scope: pending})
        with self.assertRaises(UpmsError) as error:
            ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                    args=test_restore.perm_args(scope, current + 1, "r---"))
        self.assertEqual(error.exception.code, "restore_unresolved")

    restored_jobs = test_increment16c6b_db.Recovery.restored_jobs


@unittest.skipUnless(UNIX and PG_BIN, "requires real daemon and PostgreSQL Unix sockets")
class RenameStopCommand(test_restore_assembly.ProcessFixture, unittest.TestCase):
    """BK-11 (d) on the archive CLI's path: ``upms restore`` leaves pending credentials and the
    restored daemon's start-up renames them, owner first. The real daemon is killed between the owner's
    rename and the services' (its actual mid-rename stop); the next start-up completes them."""
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    archive_command = test_restore_assembly.ArchiveRestoreCommands.archive_command
    _fixture_credentials = test_increment16c8b_db.ArchiveCases._fixture_credentials
    _credential_gate = test_increment16c8b_db.ArchiveCases._credential_gate
    _search_position = test_increment16c8b_db.ArchiveCases._search_position
    _launch_restore_fixture = test_increment16c8b_db.ArchiveCases._launch_restore_fixture

    def _start_with_environment_probe(self):
        import subprocess
        import sys

        child = """
import os
import sys
from upms import credentials, daemon
from tests.test_credentials import encodings

serve = daemon.Daemon.serve_forever
def checked(self):
    places = self.instance.places
    secrets = [credentials.server_key(self.instance.kms)]
    for place in places.places():
        try:
            secrets.append(credentials.read_credential(places.path(place)))
        except FileNotFoundError:
            # The parent independently verifies the completed rename set.
            pass
    leaked = any(marker in item for secret in secrets for marker in encodings(secret)
                 for pair in os.environb.items() for item in pair)
    marker = 'fixture daemon environment leak' if leaked else 'fixture daemon environment clean'
    print(marker, file=sys.stderr, flush=True)
    return serve(self)

daemon.Daemon.serve_forever = checked
raise SystemExit(daemon.main(['--config', sys.argv[1]]))
"""
        self.proc = subprocess.Popen([sys.executable, "-c", child, str(self.path)], stderr=subprocess.PIPE,
                                     env=self.child_env(), bufsize=0, start_new_session=True)
        line = self.await_line(self.proc, (b"fixture daemon environment",))
        self.assertEqual(line.strip(), b"fixture daemon environment clean", "daemon runtime environment leaked a key")
        self.await_line(self.proc, (b"upmsd: restore_waiting",))

    def test_BK11d_daemon_killed_mid_rename_completes_on_next_start_and_custody_scan_is_clean(self):
        from .test_credentials import encodings

        args = {"query_text": "renamestopfixture", "consequence_class": "explanation"}
        with self.client() as client:
            self.capture(client, args["query_text"])
            source = self.backup(client)
        earlier = self._fixture_credentials()
        token = self._search_position(args)
        self.stop()
        shutil.rmtree(self.product_cfg.data_dir)
        staged_output = self.archive_command(source, input_text="yes\n")
        rid = self.result(staged_output)["restore_id"]
        places = self.places()
        services = places.places()[1:]
        self.proc = self._launch_restore_fixture("restore.hold_startup_rename")
        self.await_line(self.proc, (b"name=restore.hold_startup_rename",))
        owner_two = credentials.read_credential(places.path("owner"))
        self.assertNotEqual(owner_two, earlier["owner"])
        for name in services:
            self.assertTrue(Path(credentials.pending_name(places.path(name), rid)).is_file(), name)
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.restore_record"), [(0,)])
        self.proc.kill()                                  # the actual stop, mid-rename
        self.proc.wait(30)
        self.proc.stdin.close()
        self.stop()
        self.assertEqual(credentials.read_credential(places.path("owner")), owner_two)
        self._start_with_environment_probe()
        for name in services:
            self.assertFalse(Path(credentials.pending_name(places.path(name), rid)).exists(), name)
        self.assertEqual(credentials.read_credential(places.path("owner")), owner_two,
                         "the second start-up renamed the owner's credential again")
        with self.client() as client:
            self.assertEqual(client.call("restore_acknowledge", restore_id=rid, confirmed=True,
                                         **self.authorization())["proof"], "unproven_acknowledged")
        current = self._fixture_credentials()
        self._credential_gate(current, retired=[earlier])
        self._search_position(args, [token])
        from upms import crypto
        server_key = credentials.server_key(crypto.LocalKeyStore(self.product_cfg.key_store, create=False))
        needles = [e for secret in [*current.values(), server_key] for e in encodings(secret)]
        for label, data in (("restore stdout", staged_output.stdout.encode()),
                            ("restore stderr", staged_output.stderr.encode())):
            self.assertFalse(any(n in data for n in needles), label)
        self.stop()


@unittest.skipUnless(shutil.which("rclone"), "needs F-REMOTE's local rclone backend")
class RemoteProtection(test_backup.BackupCase):
    """BK-6 on F-REMOTE (rclone's local backend standing in off the machine, as ``test_backup.Remote``
    does): the first upload failing verification, then verified, then stale. The statement and its L0
    line come from ``backup.protection``, which ``upms status`` and the L0 hub relay."""
    remote_target = test_backup.Remote.remote_target

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.rclone_dir = cls.tmp
        cls.rclone_conf = os.path.join(cls.tmp, "rclone.conf")
        fd = os.open(cls.rclone_conf, os.O_WRONLY | os.O_CREAT, 0o600)
        os.write(fd, b"[fremote]\ntype = local\n")
        os.close(fd)

    def statement(self, now=None):
        return backup.protection(self.committer._connection(), self.tenant, now)

    @test_backup.off_machine_stand_in()
    def test_BK6_first_failed_verification_then_verified_then_stale_off_machine_copy(self):
        t = self.remote_target()
        self.enable([t])
        real_put = backup.RcloneTarget.put

        def corrupted(self_, src, name):
            real_put(self_, src, name)
            with open(os.path.join(t["locator"]["path"], name), "r+b") as f:
                f.seek(100)
                f.write(b"\x00\x01")

        with mock.patch.object(backup.RcloneTarget, "put", corrupted):
            first = self.writer(rclone_config=self.rclone_conf).run()[0]
        self.assertEqual((first.state, first.failure), ("failed", "verification_failed"))
        p = self.statement()
        self.assertEqual(p["warnings"], ["no_verified_off_machine_copy", "last_attempt_failed"])
        self.assertEqual(p["l0_line"], "Backup: no verified off-machine copy; last archive attempt failed;"
                                       " see upms backup status")
        self.assertIsNone(p["newest_verified_off_machine"])
        # The warning never blocks a capture.
        kept = capture_direct(self.committer, self.store, principal=self.owner, scope=self.ids["scope"],
                              request_id=new_id(), text=b"Synthetic capture under a backup warning.")
        self.assertEqual(kept.outcome, "committed")
        good = self.writer(rclone_config=self.rclone_conf).run()[0]
        self.assertEqual(good.state, "current")
        now = datetime.now(timezone.utc)
        p = self.statement(now)
        self.assertEqual((p["warnings"], p["l0_line"]), ([], None))
        self.assertEqual(p["newest_verified_off_machine"]["name"], good.name)
        entry = next(x for x in p["targets"] if x["target_id"] == t["target_id"])
        self.assertTrue(entry["verified_off_machine"] and entry["effective"])
        self.assertEqual(self.statement(now + timedelta(days=2) - timedelta(hours=1))["warnings"], [])
        stale = self.statement(now + timedelta(days=2, hours=1))
        self.assertEqual(stale["warnings"], ["newest_off_machine_copy_too_old"])
        self.assertEqual(stale["l0_line"], "Backup: newest off-machine copy is old; see upms backup status")


class FullAllocation(test_backup.BackupCase):
    """BK-2: the allocation filled to its reserve by the instance's own data, then an archive."""

    def inventory(self):
        return self.sql("SELECT backup_id, name, state, commit_position FROM canonical.backup_inventory"
                        " ORDER BY backup_id")

    def test_BK2_allocation_filled_to_the_reserve_refuses_the_archive_and_changes_nothing(self):
        from upms import archive

        t = self.local_target()
        self.enable([t])
        allocation = 4 * archive.GIB                       # reserve: max(2 GiB, 20 %) = 2 GiB
        first = self.writer(allocation_bytes=allocation).run()[0]
        self.assertEqual(first.state, "current")           # positive control: room below the reserve
        filler = os.path.join(self.tmp, "filler")
        with open(filler, "wb") as f:                      # sparse: counted by size, as the data directory is
            f.truncate(allocation - archive.reserve_for(allocation) - archive.tree_size(self.tmp))
        self.addCleanup(os.unlink, filler)
        self.assertLessEqual(allocation - archive.tree_size(self.tmp) - archive.reserve_for(allocation), 0)
        before, head = self.inventory(), self.log.head
        with self.assertRaises(UpmsError) as error:
            self.writer(allocation_bytes=allocation).run()
        self.assertEqual((error.exception.code, error.exception.fields.get("reason")),
                         ("archive_failed", "disk_reserve"))
        self.assertEqual(self.inventory(), before)
        self.assertEqual(self.log.head, head)
        self.assertEqual(os.listdir(self.staging), [])
        self.assertEqual(dict(self.state_of(t["target_id"])), {first.name: "current"})
        self.assertEqual(sorted(os.listdir(t["locator"]["path"])), [first.name])
