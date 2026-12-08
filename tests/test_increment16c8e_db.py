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

from upms import authz, backup, credentials, delivery, history, reads, refsize, restore, restore_coverage, sessions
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

    def test_BK3_viii_library_retains_ahead_copied_log_without_proving_latestness(self):
        from upms.scope_controls import RestrictionTag

        kept = self.record(self.committer, self.store, "Synthetic pre-cut provenance witness.")
        path = self.archive_cls()
        cut_head = len(rl_frames(self.local_log.raw()))
        self.ops.handlers["restriction_tag"] = RestrictionTag()
        changed = self.ops.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                               args={"target": kept, "tag": "embargo"})
        self.assertEqual(changed.outcome, "committed")
        copied = self.local_log.raw()
        head = len(rl_frames(copied))
        self.assertGreater(head, cut_head)
        stage = self.restore(path, surviving=copied, in_place=False, acknowledge=False)
        self.assertEqual(stage["state"], "restore_unproven", "the ahead copied log proved latestness")
        self.assertEqual(self.q(stage["core"], "SELECT log_source,log_head FROM upms_meta.restore_state"),
                         [("surviving_copy", head)])
        self.assertEqual(self.q(stage["core"], "SELECT restriction_tags FROM canonical.record WHERE revision_id=%s",
                                (kept,)), [([],)], "copied restrictions applied before acknowledgment")
        warnings = []
        rid = stage["restore_id"]

        def confirm(line):
            warnings.append(line)
            return True

        out = restore.acknowledge_unproven(rid, core_conninfo=stage["core"], data_dir=stage["data"],
                                           confirm_warning=confirm, **self.entry(stage))
        self.assertEqual(out["proof"], "unproven_acknowledged")
        self.assertEqual(len(warnings), 1)
        self.assertEqual(self.q(stage["core"], "SELECT restriction_tags FROM canonical.record WHERE revision_id=%s",
                                (kept,)), [(["embargo"],)], "acknowledgment did not apply the copied restriction")
        (applied, gap), = self.q(stage["core"], "SELECT log_position_applied, gap_interval"
                                 " FROM canonical.restore_record WHERE restore_id=%s", (rid,))
        self.assertEqual(applied, head)
        self.assertIsNotNone(gap)
        with reads.read_snapshot(stage["core"]) as conn:
            lines = restore_coverage.gap_lines(conn, self.tenant)
        lower = gap.lower.astimezone(timezone.utc).isoformat()
        upper = gap.upper.astimezone(timezone.utc).isoformat()
        self.assertTrue(any(rid in line and lower in line and upper in line for line in lines),
                        "coverage did not report the acknowledged copy's gap")


def rl_frames(raw):
    from upms import recovery_log
    return recovery_log.read_frames(raw)[0]


@unittest.skipUnless(UNIX and PG_BIN, "requires real daemon and PostgreSQL Unix sockets")
class CopiedLogCommand(test_restore_assembly.ProcessFixture, unittest.TestCase):
    """Separate cutover safety and archive-only command coverage from copied-log replay."""
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    archive_command = test_restore_assembly.ArchiveRestoreCommands.archive_command

    def test_BK3_log_only_data_directory_refuses_unsafe_cutover(self):
        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
            self.capture(client)
        owner = credentials.read_credential(self.places().path("owner")).hex()
        self.stop()
        data, log = Path(self.product_cfg.data_dir), Path(self.product_cfg.local_log)
        copied = log.read_bytes()
        shutil.rmtree(data)
        log.parent.mkdir(parents=True)
        log.write_bytes(copied)
        refused = self.archive_command(source, "--reason", "fixture", input_text="yes\n" + owner + "\n")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("restore_incomplete step=cutover reason=live_instance_unreadable", refused.stderr)
        self.assertFalse(Path(self.product_cfg.pg_data).exists(), "a refused restore published an instance")
        self.assertTrue(log.read_bytes() == copied, "refused cutover changed the copied log")

    def test_BK3_archive_only_command_reports_gap_after_acknowledgment(self):
        args = {"query_text": "archivedgapfixture", "consequence_class": "explanation"}
        with self.client() as client:
            kept = self.capture(client, args["query_text"])
            source = self.backup(client)
            lost = self.capture(client)
        self.stop()
        shutil.rmtree(self.product_cfg.data_dir)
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
                         [(0,)], "the archive-only restore applied a later commit")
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


    def test_BK4_contained_capture_after_bk3_acknowledgment_is_served_by_expand_and_search_states_no_absence(self):
        """Evidence 1.79 BK-4 witness 6 on BK-3's trajectory: archive A alone, no surviving log, the
        owner acknowledges the unproven restore; the owner's direct entry then captures in the contained
        scope, tagging is deferred (the spans stay und), and E0 (the canonical tables, D4 §9.2) serves
        the capture to the owner's direct entry. No index worker runs in this fixture, so search names
        E1 unbuilt and the restore interval and states no absence (T156)."""
        with self.client() as client:
            self.capture(client, "Synthetic record before the archive.")
            source = self.backup(client)
        self.stop()
        shutil.rmtree(self.product_cfg.data_dir)
        staged = self.result(self.archive_command(source, input_text="yes\n"))
        self.assertEqual(staged["state"], "restore_unproven")
        rid = staged["restore_id"]
        self.start()
        needle = "containedcapturefixture"
        with self.client() as client:
            opened = client.call("restore_acknowledge", restore_id=rid, confirmed=True, **self.authorization())
            self.assertEqual(opened["proof"], "unproven_acknowledged")
            reply = client.call("capture_direct", request_id=new_id(), text=f"Plain English text {needle} after restore.")
            self.assertEqual(reply["result"]["language_tags"], "deferred_contained", reply)
            revision = reply["result"]["revision_id"]
            self.assertEqual(self.sql_target("SELECT DISTINCT language FROM canonical.span WHERE revision_id = %s",
                                             (revision,)), [("und",)])
            self.assertTrue(self.sql_target("SELECT containment = %s FROM canonical.scope s JOIN canonical.record r"
                                            " ON r.home_scope = s.scope_id WHERE r.revision_id = %s",
                                            (rid, revision))[0][0], "the capture's scope is not contained")
            served = client.call("expand", revision=revision, detail="full")
            self.assertIn(f"Plain English text {needle} after restore.", served.get("content", ""), served)
            self.assertIn("[execution: exact;", served["content"])
            result = test_restore_assembly.released(client, client.call(
                "search", query_text=needle, consequence_class="explanation"))
            execution = result["coverage"]["execution"]
            self.assertIn(("E1", "e1_unbuilt"), {(s["part"], s["reason"]) for s in execution["skipped"]}, execution)
            self.assertEqual(execution["total"]["status"], "unknown", execution)
            self.assertIsNone(result["absence"], result)
            self.assertTrue(any(rid in line for line in result["coverage"]["restore"]), result)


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
        for index, (session, target, expected) in enumerate(cases):
            with self.subTest(case=index):
                self.assertEqual(self.expand(reader, authz.Caller(self.owner, session), target), expected)
        self.assertEqual(self.q(out["core"], "SELECT containment FROM canonical.scope WHERE scope_id = %s",
                                (self.ids["scope"],)), [(rid,)])

    def test_BK4_f_multi_review_opens_only_the_reviewed_personal_scope(self):
        primary = self.ids["scope"]
        kept = self.record(self.committer, self.store, "Synthetic primary-scope source.")
        staged = self.restore(self.archive_cls(), acknowledge=False)
        self.assertEqual(staged["state"], "restore_unproven")
        rid = staged["restore_id"]
        # F-MULTI permits two humans only in this dedicated restored database.
        # Preserve the product's deterministic tenant-owner ordering in the fixture.
        secondary, human = "z" * 26, new_id()
        self.assertLess(primary, secondary)
        import psycopg

        with psycopg.connect(staged["admin"], autocommit=True) as admin:
            admin.execute("DROP INDEX canonical.principal_one_human")
        fixture, _, _, _ = restore.instance(staged["core"], staged["data"], self.tenant, restoring=True)
        self.addCleanup(fixture.close)
        key = fixture.kms.create_scope_key()

        def provision(txn):
            txn.insert("principal", {"principal_id": human, "principal_kind": "human", "credential_hmac": bytes(32)})
            txn.insert("scope", {"scope_id": secondary, "scope_type": "personal", "owner": human,
                                 "config_revision": 1, "scope_key_ref": key})
            txn.insert("scope_key_version", {"scope_key_ref": key, "scope_id": secondary,
                                             "version": 1, "state": "live"})
            txn.insert("permission_revision", {"scope_id": secondary, "revision_no": 1,
                                               "entries": [{"who": "owner", "rights": "rwcm"},
                                                           {"who": "other", "rights": "----"}]})
            txn.insert("scope_config", {"scope_id": secondary, "revision_no": 1, "eligible_processors": [],
                                         "narrative_language": "en", "quota_bytes": 1 << 30,
                                         "default_session_grant": sessions_grant()})
            txn.insert("epoch", {"scope_id": secondary})

        fixture.internal(provision)
        fixture.close()
        result = restore.acknowledge_unproven(rid, core_conninfo=staged["core"], data_dir=staged["data"],
                                              confirm_warning=lambda _line: True, **self.entry(staged))
        self.assertEqual(result["proof"], "unproven_acknowledged")
        jobs, ops = self.restored_jobs(staged)
        reader = self.restored_reader(staged, jobs.committer, jobs.store)
        other = capture_direct(jobs.committer, jobs.store, principal=human, scope=secondary, request_id=new_id(),
                               text=b"Synthetic second-scope source.")
        self.assertEqual(other.outcome, "committed")

        def session(owner):
            return sessions.session_open(jobs.committer, owner=owner, transmitter=self.ids["services"]["mcp"],
                                         request_id=new_id(), integration_name="fixture", integration_build="1",
                                         binding="conservative").result["session_id"]

        containment = "SELECT containment FROM canonical.scope ORDER BY scope_id"
        self.assertTrue(self.q(staged["core"], containment) == [(rid,), (rid,)],
                        "acknowledgment did not contain both personal scopes")
        other_ref = other.result["revision_id"]
        stranger = authz.Caller(human, session(human))
        contained = ("scope_contained", {"restore_id": rid})
        self.assertTrue(self.expand(reader, stranger, kept) == ("not_found_or_unauthorized", {}),
                        "the other human learned the primary scope was contained")
        self.assertTrue(self.expand(reader, stranger, other_ref) == contained, "the second scope was not contained")
        items = restore.review_items(ops.committer._connection(), primary)
        reviewed = restore.review(ops, **self.entry(staged), scope_id=primary, restore_id=rid,
                                  eligible_processors=items["eligible_processors"], entries=items["permission_entries"],
                                  default_session_grant=items["default_session_grant"])
        self.assertEqual(reviewed.outcome, "committed")
        self.assertTrue(self.q(staged["core"], containment) == [(None,), (rid,)],
                        "review cleared containment outside the selected scope")
        self.assertEqual(self.expand(reader, authz.Caller(self.owner, session(self.owner)), kept), ("served", {}))
        self.assertTrue(self.expand(reader, stranger, other_ref) == contained,
                        "the unreviewed scope served after the other scope's review")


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


@unittest.skipUnless(UNIX and PG_BIN and shutil.which("rclone"), "requires daemon, PostgreSQL and offline rclone")
class RemoteProtectionConsumers(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture

    def _start_remote_consumer_fixture(self, remote):
        import subprocess
        import sys

        child = """
import sys
from datetime import datetime, timezone
from pathlib import Path
from upms import backup, backup_worker, daemon, overview
from tests.test_backup import off_machine_stand_in

root = Path(sys.argv[2])
clock = root / 'protection-now'
first = True
native_put = backup_worker.Remote.put

def corrupt_first(self, src, name):
    global first
    native_put(self, src, name)
    again = root / 'corrupt-next'
    if first or again.is_file():
        first = False
        again.unlink(missing_ok=True)
        with (Path(sys.argv[3]) / name).open('r+b') as archive:
            original = archive.read(1)
            archive.seek(0)
            archive.write(bytes([original[0] ^ 1]))

class FixtureDateTime(datetime):
    @classmethod
    def now(cls, tz=None):
        if clock.is_file():
            value = datetime.fromisoformat(clock.read_text())
            return value.astimezone(tz) if tz is not None else value.astimezone().replace(tzinfo=None)
        return datetime.now(tz)

backup._now = lambda: FixtureDateTime.now(timezone.utc)
overview.datetime = FixtureDateTime
backup_worker.Remote.put = corrupt_first
daemon.Daemon._maintenance = lambda self: None
with off_machine_stand_in():
    raise SystemExit(daemon.main(['--config', sys.argv[1]]))
"""
        env = self.child_env()
        env.pop("UPMS_TEST_SIZER", None)
        self.proc = subprocess.Popen([sys.executable, "-c", child, str(self.path), str(self.root), str(remote)],
                                     stderr=subprocess.PIPE, env=env, bufsize=0, start_new_session=True)
        self.await_line(self.proc, (b"upmsd: serving",))

    def test_BK6_remote_failure_and_staleness_reach_cli_status_and_budgeted_l0(self):
        from upms import archive

        tokenizer = refsize.default_path(os.environ.get("UPMS_TOKENIZER_DIR", "/nonexistent"))
        if not os.path.isfile(tokenizer):
            self.skipTest("requires the pinned reference tokenizer for L0 accounting")
        sizer = refsize.ReferenceTokens(tokenizer)
        installed = Path(refsize.default_path(self.product_cfg.data_dir))
        installed.parent.mkdir(exist_ok=True)
        shutil.copyfile(tokenizer, installed)
        remote = self.root / "offline-provider"
        remote.mkdir()
        private = Path(self.product_cfg.owner_dir) / "backup" / "rclone.conf"
        archive._write_file(str(private), b"[fixture]\ntype = local\n")
        target = new_id()
        # End without a shutdown archive before binding the controlled target.
        self.proc.kill()
        self.proc.wait(30)
        self.stop()
        self._start_remote_consumer_fixture(remote)

        def set_clock(at):
            path = self.root / "protection-now"
            pending = path.with_suffix(".new")
            pending.write_text(at.isoformat())
            pending.replace(path)

        def witnesses(client, known, warnings, line):
            status = self.result(self.front("status"))["protection"]
            self.assertEqual(status["warnings"], warnings, "upms status dropped or misclassified a backup warning")
            self.assertEqual(status["l0_line"], line)
            budget = 1200
            fields = {"level": "L0", "detail": "index", "max_content": budget}
            actual = []
            for _ in range(32):
                reply = client.call("get_overview", **fields)
                envelope = json.loads(reply["envelope"])
                self.assertIsNone(envelope["error"], "the backup warning blocked L0")
                body = test_restore_assembly.released(client, reply)
                size = sizer.count(reply["result"] or "") + sizer.count(reply["content"] or "")
                self.assertLessEqual(size, budget, "the warning page exceeded its L0 budget")
                self.assertEqual(size, envelope["sizes"]["content_ref"])
                self.assertTrue(isinstance(body, dict) and "lines" in body, "L0 content did not fit its budget")
                for item in body["lines"]:
                    if item.get("kind") == "backup_warning":
                        actual.append(item["status"])
                        self.assertTrue(item["status"] in reply["content"], "warning missing from rendered L0")
                if body["continuation_token"] is None:
                    break
                fields["continuation_token"] = body["continuation_token"]
            else:
                self.fail("L0 paging failed to finish")
            self.assertEqual(actual, [line] if line else [], "L0 did not carry exactly the expected warning line")
            expanded = client.call("expand", revision=known, detail="full")
            self.assertTrue("Synthetic known backup witness." in (expanded["content"] or ""), "warning blocked a read")
            test_restore_assembly.released(client, expanded)
            # A capture under the same status is acknowledged and readable, and leaves the warnings
            # as they were (BK-6; F-S16CM-06).
            text = f"Synthetic capture under backup status {new_id()}."
            written = client.call("expand", revision=self.capture(client, text), detail="full")
            self.assertTrue(text in (written["content"] or ""), "the backup status blocked a capture")
            test_restore_assembly.released(client, written)
            self.assertEqual(self.result(self.front("status"))["protection"]["warnings"], warnings,
                             "a capture changed the backup warnings")
            return status

        with self.client() as client:
            revision = client.call("backup_status")["configuration"]["revision_no"]
            target_config = {"target_id": target, "class": "remote", "policy": "dated",
                             "locator": {"remote": "fixture", "path": str(remote), "backend": "local"}}
            client.call("backup_config_set", **self.authorization(), request_id=new_id(),
                        expected_revision=revision, targets=[target_config])
            known = self.capture(client, "Synthetic known backup witness.")
            [first] = client.call("backup_run", target=target)["outcomes"]
            self.assertEqual((first["state"], first["failure"]), ("failed", "verification_failed"))
            failed = witnesses(client, known, ["no_verified_off_machine_copy", "last_attempt_failed"],
                               "Backup: no verified off-machine copy; last archive attempt failed; see upms backup status")
            self.assertIsNone(failed["newest_verified_off_machine"])
            self.assertTrue(failed["targets"][0]["configured"])
            self.assertFalse(failed["targets"][0]["effective"])
            [good] = client.call("backup_run", target=target)["outcomes"]
            self.assertEqual(good["state"], "current")
            healthy = witnesses(client, known, [], None)
            # A failure after a verified success (F-S16CM2-05): only the attempt warning shows, the
            # verified copy stays newest and effective, and reads and captures still work.
            (self.root / "corrupt-next").touch()
            [after] = client.call("backup_run", target=target)["outcomes"]
            self.assertEqual((after["state"], after["failure"]), ("failed", "verification_failed"))
            later = witnesses(client, known, ["last_attempt_failed"],
                              "Backup: last archive attempt failed; see upms backup status")
            self.assertEqual(later["newest_verified_off_machine"], healthy["newest_verified_off_machine"])
            self.assertTrue(later["targets"][0]["effective"] and later["targets"][0]["verified_off_machine"])
            [good] = client.call("backup_run", target=target)["outcomes"]
            self.assertEqual(good["state"], "current")
            healthy = witnesses(client, known, [], None)
            cut = datetime.fromisoformat(healthy["newest_verified_off_machine"]["cut_at"])
            boundary = cut + timedelta(hours=2 * healthy["targets"][0]["period_hours"])
            set_clock(boundary)
            witnesses(client, known, [], None)
            set_clock(boundary + timedelta(seconds=1))
            stale = witnesses(client, known, ["newest_off_machine_copy_too_old"],
                              "Backup: newest off-machine copy is old; see upms backup status")
            self.assertTrue(stale["targets"][0]["verified_off_machine"] and stale["targets"][0]["effective"])
