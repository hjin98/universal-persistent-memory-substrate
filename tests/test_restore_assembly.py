"""Increment 16a restore trajectories. Case names describe the branch exercised."""
from __future__ import annotations

import contextlib
import io
import json
from contextlib import closing, contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
import getpass
import os
from pathlib import Path
import re
import selectors
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
from time import monotonic, sleep
import unittest
from unittest.mock import Mock, patch
from dataclasses import replace
from types import SimpleNamespace

import psycopg
from psycopg.types.range import Range
import upms

from upms import archive, backup, backup_work, bootstrap, config, credentials, daemon, delivery, disable_marker
from upms import deletion, embedding, physical_restore, recovery_log, refsize, restore, restore_command
from upms import replica, upgrade_custody
from upms.capture import parse_payload_ref
from upms.cli import init
from upms.client import Client
from upms.crypto import KeyCache, KmsUnavailable, LocalKeyStore, ScopeKeyAbsent
from upms.errors import UpmsError, restore_diagnostic
from upms.ids import new_id
from upms.objectstore import ObjectStore

from .base import database_outage
from .test_daemon import PG_BIN, UNIX, make_config
from .test_increment10b import MODEL_DIR
from .test_replica import ReplicaDeletionFixture, Service
from . import test_restore


SOURCE = str(Path(upms.__file__).resolve().parents[1])

P64_WARNING = ("This backup may leave out cleaned notes. This check cannot tell whether any are kept elsewhere or "
               "whether all removals are known. No other backup was searched for cleaned notes or removals. "
               "You can cancel and start a separate "
               "restore with a file you choose. That restore checks its own history and may ask you to accept a gap. "
               "If a safety backup of the present instance is made, it reflects what that instance held and may "
               "contain the fault you are trying to escape.")


class RestoreLogic(unittest.TestCase):
    def test_p64_W42a_changed_archive_refusal_and_eof_precede_live_work(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            selected, another = Path(root, "chosen.upmsarc"), Path(root, "other.upmsarc")
            selected.write_text("A")
            another.write_text("B")
            cuts = {
                "A": {"archive_id": new_id(), "cut": 7, "cut_at": "2026-12-25T01:00:00+00:00",
                      "created_at": "2026-12-25T01:01:00+00:00"},
                "B": {"archive_id": new_id(), "cut": 12, "cut_at": "2026-12-25T02:00:00+00:00",
                      "created_at": "2026-12-25T02:01:00+00:00"},
            }
            seen = []

            def validate(name, kit, work, **_):
                self.assertEqual(Path(name), selected, "read of an archive other than the selection")
                pick = Path(name).read_text()
                seen.append(pick)
                return SimpleNamespace(manifest={**cuts[pick], "tenant_id": cfg.tenant})

            def switched(prompt):
                self.assertEqual(prompt, P64_WARNING + " Type yes to continue: ")
                if len(seen) == 1:
                    os.replace(another, selected)
                    return "yes"
                return "no"

            from contextlib import redirect_stdout

            args = ["--archive", str(selected), "--kit", str(Path(root, "kit"))]
            with (patch.object(restore_command, "_read_kit"),
                  patch.object(restore_command.archive, "validate", side_effect=validate),
                  patch.object(restore, "_archive_registry"),
                  patch.object(restore_command, "_restore_work") as live,
                  patch.object(restore_command, "_stage_archive") as load,
                  patch.object(restore_command, "_provision_pending") as replace_credentials,
                  patch.object(restore_command, "guard_archive") as safety):
                for answer, expected in ((switched, ["A", "B"]), (EOFError(), ["B"])):
                    with (patch("builtins.input", side_effect=answer), redirect_stdout(io.StringIO()) as output):
                        self.assertEqual(restore_command.main(cfg, args), 0)
                    self.assertEqual(seen, expected)
                    self.assertEqual([json.loads(line) for line in output.getvalue().splitlines()],
                                     [*(cuts[choice] for choice in expected), {"state": "not_confirmed"}])
                    seen.clear()
                for guarded in (live, load, replace_credentials, safety):
                    guarded.assert_not_called()
                self.assertEqual(restore_command._test_jobs(restore_command._test_root(Path(cfg.data_dir))), [])

    def test_BK3_v_viii_head_selection_checks_length_and_local_provenance(self):
        key = b"K" * 32
        with tempfile.TemporaryDirectory() as root:
            copy = recovery_log.FileLogCopy(os.path.join(root, "log"))
            log = recovery_log.RecoveryLog(key, copy, None)
            from .test_recovery_log import op

            log.append(op())
            early = copy.raw()
            log.append(op())
            latest = copy.raw()
        said = {raw: test_restore.owner_answer(key, raw) for raw in (early, latest)}
        candidate, basis = restore._select_head(key, archive_log=early, surviving=early, witness=said[early],
                                               replica_log=latest)
        self.assertFalse(candidate.proven)
        self.assertEqual(candidate.heads, {"archive": 1, "surviving": 1, "replica": 2})
        self.assertTrue(basis["eligible"])
        self.assertEqual(len(candidate.frames), 2)
        copy_only, _ = restore._select_head(key, archive_log=early, surviving=latest)
        self.assertFalse(copy_only.proven)
        live, _ = restore._select_head(key, archive_log=early, surviving=latest, witness=said[latest], replica_log=early)
        self.assertTrue(live.proven)
        replica_behind, basis = restore._select_head(key, archive_log=latest, replica_log=early)
        self.assertFalse(replica_behind.proven)
        self.assertFalse(basis["eligible"])
        self.assertEqual(len(replica_behind.frames), 2)

    def test_BK3_viii_only_the_authenticated_owners_yes_for_this_very_log_proves(self):
        from .test_recovery_log import op

        key = b"K" * 32
        with tempfile.TemporaryDirectory() as root:
            logs = []
            for name in ("mine", "other"):
                copy = recovery_log.FileLogCopy(os.path.join(root, name))
                log = recovery_log.RecoveryLog(key, copy, None)
                log.append(op(allocated_ids=[name]))
                early = copy.raw()
                log.append(op(allocated_ids=[name]))
                logs.append((early, copy.raw()))
        (early, latest), (_, other) = logs
        self.assertNotEqual(latest, other)
        answer = test_restore.owner_answer
        head = restore.log_head(restore._chain(key, latest, torn_tail_allowed=True))
        cases = {"no answer": None,
                 "nobody re-authenticated": answer(key, latest, owner=None),
                 **{f"the answer {said}": answer(key, latest, said) for said in ("no", "unknown", "invalid", "none")},
                 "a yes for an earlier head": answer(key, early),
                 "a yes for another log of that length": answer(key, other),
                 "a yes that names no head": restore._Answer("fixture-owner", {}, "yes"),
                 "an upgrade's evidence for an earlier head": restore._SourceHead(1, head["head_digest"]),
                 "an upgrade's evidence for another log": restore._SourceHead(2, "0" * 64)}
        for name, witness in cases.items():
            with self.subTest(name):
                proof, _ = restore._select_head(key, archive_log=early, surviving=latest, witness=witness)
                self.assertFalse(proof.proven)
                self.assertEqual((len(proof.frames), proof.source), (2, "surviving_copy"))
        for name, witness in {"owner": answer(key, latest),
                              "upgrade": restore._SourceHead(2, head["head_digest"])}.items():
            with self.subTest(proven=name):
                proof, _ = restore._select_head(key, archive_log=early, surviving=latest, witness=witness)
                self.assertTrue(proof.proven)

    def test_T13d_physical_metadata_rejects_bad_names_identity_and_naive_time(self):
        identity = new_id()
        item = {"id": identity, "cut": 1, "cut_at": "2026-11-20T00:00:00+00:00", "lsn": "0/A",
                "wal": ["000000010000000000000001"], "due": "2026-11-27T00:00:00+00:00"}
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "cut"
            path.write_text(json.dumps(item))
            self.assertEqual(physical_restore._read_cut(path, identity), item)
            staged_before_cut = item | {"due": "2026-11-26T23:59:58+00:00"}
            path.write_text(json.dumps(staged_before_cut))
            self.assertEqual(physical_restore._read_cut(path, identity), staged_before_cut)
            with_marker = item | {"wal_end": "0/40"}
            path.write_text(json.dumps(with_marker))
            self.assertEqual(physical_restore._read_cut(path, identity), with_marker)
            path.write_text(json.dumps(with_marker | {"wal_end": item["lsn"]}))
            with self.assertRaises(UpmsError):
                physical_restore._read_cut(path, identity)
            for field, invalid in (("wal", ["../other"]), ("id", new_id()), ("cut_at", "2026-11-20T00:00:00"),
                                   ("due", "2026-11-27T00:00:01+00:00")):
                with self.subTest(field=field):
                    path.write_text(json.dumps(item | {field: invalid}))
                    with self.assertRaises(UpmsError):
                        physical_restore._read_cut(path, identity)


    def test_restore_command_prints_failed_step_and_copy_without_raw_details(self):
        from contextlib import redirect_stderr
        from io import StringIO

        cfg = object()
        args = ["--fault-class", "corruption", "--from", "fixture"]
        injected = psycopg.errors.InsufficientPrivilege("fixture private SQL")
        cases = [
            (injected, "upms: restore_incomplete step=replay reason=backup_inventory sqlstate=42501"),
            (restore.DamagedLog("fixture private log", copy="archive"),
             "upms: recovery_log_unavailable copy=archive reason=invalid_chain"),
            (recovery_log.CopyUnavailable("fixture private endpoint"),
             "upms: recovery_log_unavailable copy=offsite reason=unreachable"),
            (KmsUnavailable(), "upms: restore_incomplete step=replay reason=backup_inventory cause=kms"),
            (OSError(5, "fixture private path"), "upms: restore_incomplete step=replay reason=backup_inventory cause=io_error"),
            (FileNotFoundError(2, "fixture private path"), "upms: restore_incomplete step=replay reason=backup_inventory"),
            (ScopeKeyAbsent("fixture private key"), "upms: payload_unavailable reason=key"),
        ]

        def fail(*_):
            with restore_command.checked("replay", "backup_inventory"):
                raise error

        for error, expected in cases:
            stderr = StringIO()
            with (self.subTest(expected=expected), patch.object(physical_restore, "run", fail),
                  patch.object(restore_command, "_restore_work", return_value=tempfile.TemporaryDirectory()),
                  redirect_stderr(stderr)):
                self.assertEqual(restore_command.main(cfg, args), 1)
            self.assertEqual(stderr.getvalue().strip(), expected)
        untrusted = UpmsError("recovery_log_unavailable", copy="fixture private endpoint", reason="unreachable")
        self.assertEqual(restore_diagnostic(untrusted), "recovery_log_unavailable")
        for fields, expected in (({"cause": "fixture private cause"}, "restore_incomplete step=replay reason=backup_inventory"),
                                 ({"cause": "kms"}, "restore_incomplete step=replay reason=backup_inventory cause=kms")):
            self.assertEqual(restore_diagnostic(UpmsError(
                "restore_incomplete", step="replay", reason="backup_inventory", **fields)), expected)
        for fields, expected in (({"cause": "key_store"}, " cause=key_store"), ({}, ""),
                                 ({"cause": "fixture private cause"}, "")):      # a restore that waits (W-68)
            self.assertEqual(restore_diagnostic(UpmsError("restore_incomplete", restore_id="a" * 26, **fields)),
                             "restore_incomplete restore_id=" + "a" * 26 + expected)
        self.assertEqual(restore_diagnostic(UpmsError("restore_incomplete", restore_id="fixture private id")),
                         "restore_incomplete")
        # What a refused start prints (F-B29-09).
        self.assertEqual(restore_diagnostic(KmsUnavailable()), "payload_unavailable reason=kms")
        for code, reasons in (("payload_unavailable", ("embedding_digest", "embedding_model")),
                              ("schema_unsupported", ("another_instance", "step_recorded_twice")),
                              ("plan_invalid", ("replica_unconfigured",))):
            for reason in reasons:
                self.assertEqual(restore_diagnostic(UpmsError(code, reason=reason)), f"{code} reason={reason}")
            self.assertEqual(restore_diagnostic(UpmsError(code, reason="fixture")), code)
        self.assertEqual(restore_diagnostic(UpmsError("payload_unavailable", reason="database")),
                         "payload_unavailable reason=database")
        for code in ("unauthenticated", "forbidden"):
            self.assertEqual(restore_diagnostic(UpmsError(code, cause="key")), code + " cause=key")
            self.assertEqual(restore_diagnostic(UpmsError(code, cause="fixture private cause")), code)

    def test_p42_the_owner_learns_why_an_instance_cannot_be_read_and_the_gate_tells_nobody(self):
        """D4 §§14.7, 15 (F-B33-08): a start without its log key, the load of a stopped instance, the owner's
        verification there and before a surviving log, and a physical cut without its secret. A key store that
        answers and has no server key is named too (F-GP42-02)."""
        away, none = Mock(side_effect=KmsUnavailable()), Mock(return_value=None)
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            with self.assertRaises(UpmsError) as refused:
                daemon.Instance(cfg, core_conninfo="", kms=Mock(get_secret=none))
            self.assertEqual(refused.exception.to_dict(), {"error": "unauthenticated", "cause": "key"})
            loaded = Mock(kms=Mock(get_secret=away))
            answers = {"restore_incomplete": "live_instance_unreadable", "forbidden": "reauthentication_required"}
            for name, instance, proof, code, cause in (
                    ("key store away at the load", KmsUnavailable(), "00", "restore_incomplete", "kms"),
                    ("log key missing", UpmsError("unauthenticated", cause="key"), "00", "restore_incomplete", "key"),
                    ("another refusal", UpmsError("fenced"), "00", "restore_incomplete", None),
                    ("key store away at the owner", [loaded], "00", "forbidden", "kms"),
                    ("server key missing", [Mock(kms=Mock(get_secret=none))], "00", "forbidden", "key"),
                    ("no credential", [Mock(kms=Mock(get_secret=Mock(return_value=b"k")))], "no hex", "forbidden", None)):
                with self.subTest(name), patch.object(daemon, "Instance", side_effect=instance), \
                        patch.object(daemon, "pg_running", return_value=True), self.assertRaises(UpmsError) as refused:
                    restore_command._guard_stopped(cfg, None, proof, None)
                self.assertEqual(refused.exception.to_dict(), {"error": code, "reason": answers[code],
                                                               **({"cause": cause} if cause else {})})

        for secret, cause in ((away, "kms"), (none, "key")):
            @contextmanager
            def replaced():
                yield None, credentials.server_key(Mock(get_secret=secret))

            with self.subTest(cause), patch.object(restore, "_chain"), patch.object(restore, "log_head"), \
                    self.assertRaises(UpmsError) as refused:
                restore._ask(b"", b"", None, restore.LiveOwner(b"", "fixture", replaced))
            self.assertEqual(refused.exception.fields, {"reason": "reauthentication_required", "cause": cause})
        with self.assertRaises(UpmsError) as refused:
            physical_restore._physical_cut(None, "", new_id(), Mock(get_secret=none), "")
        self.assertEqual(refused.exception.to_dict(), {"error": "payload_unavailable", "reason": "key"})
        for secret in (away, none):
            gate = credentials.Authenticator("", Mock(get_secret=secret))
            gate._ready.set()
            with self.assertRaises(UpmsError) as refused:
                gate.authenticate(b"credential")
            self.assertEqual(refused.exception.to_dict(), {"error": "unauthenticated"})

    def test_BK5_restore_start_sweeps_staging_and_keeps_retired_custody(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            stale = restore_command._published_name(cfg, new_id())
            stale.mkdir(mode=0o700)
            restore_command.backup_work.mark_directory(stale, "restore_stage")
            (stale / "pg").mkdir()
            retired_id = new_id()
            retired = restore_command._published_name(cfg, retired_id)
            retired.mkdir()
            (data / ".restore-retired").write_text("retain:" + retired_id)
            custody = restore_command.restore_custody(data)
            self.assertCountEqual([row["kind"] for row in custody], ["retained_instance", "restore_staging"])
            active = stale / "pg" / "postmaster.pid"
            active.write_text("unproved postmaster")
            with self.assertRaises(UpmsError), restore_command._restore_work(cfg, False):
                self.fail("restore interrupted a cluster lacking stop evidence")
            self.assertTrue(stale.exists())
            active.unlink()
            with restore_command._restore_work(cfg, False):
                self.assertFalse(stale.exists())
                self.assertTrue(retired.is_dir())
            self.assertEqual(restore_command.restore_custody(data),
                             [{"kind": "retained_instance", "state": "unknown_custody"}])

    def test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            for name in (daemon.LAUNCH_RECORD, daemon.LAUNCH_RECORD + ".tmp"):
                with self.subTest(record=name), patch.object(restore_command, "sweep_staging") as sweep:
                    record = data / name
                    record.write_text("pending")
                    try:
                        with self.assertRaises(UpmsError) as refused, restore_command._restore_work(cfg, False):
                            self.fail("ordinary replacement must not start")
                        self.assertEqual(refused.exception.code, "schema_unsupported")
                        self.assertEqual(refused.exception.fields["reason"], "maintenance")
                        sweep.assert_not_called()
                        self.assertEqual(record.read_text(), "pending")
                    finally:
                        record.unlink()

    def test_archive_test_restore_checks_maintenance_before_any_test_root_or_sweep(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            test_root = restore_command._test_root(data)
            journal = data / daemon.LAUNCH_RECORD
            custody = Path(upgrade_custody.path(cfg))
            records = journal, journal.with_name(journal.name + ".tmp"), custody, custody.with_name(custody.name + ".tmp")
            for record in records:
                with self.subTest(record=record.name):
                    record.write_text("pending")
                    with (self.assertRaises(UpmsError) as held,
                          restore_command._restore_work(cfg, True)):
                        self.fail("test restore started with pending maintenance")
                    self.assertEqual(held.exception.fields["reason"], "maintenance")
                    self.assertFalse(test_root.exists())
                    self.assertEqual(record.read_text(), "pending")
                    record.unlink()
            test_root.mkdir(mode=0o700)
            abandoned = test_root / "job-abandoned"
            abandoned.mkdir(mode=0o700)
            restore_command.backup_work.mark_directory(abandoned, "restore")
            journal.write_text("pending")
            with self.assertRaises(UpmsError), restore_command._restore_work(cfg, True):
                self.fail("test restore swept before admission")
            self.assertTrue(abandoned.exists())
            journal.unlink()
            sweep_test_jobs = restore_command._sweep_test_jobs

            def sweep_with_cutover(*args):
                with self.assertRaises(UpmsError) as busy, daemon.runtime_lock(cfg, suffix=".cutover"):
                    self.fail("test restore released cutover before its pre-run sweep")
                self.assertEqual(busy.exception.fields["reason"], "instance_running")
                return sweep_test_jobs(*args)

            with (patch.object(restore_command, "sweep_staging") as sweep,
                  patch.object(restore_command, "_sweep_test_jobs", side_effect=sweep_with_cutover),
                  patch.object(daemon, "pg_running", return_value=False),
                  restore_command._restore_work(cfg, True) as work):
                self.assertTrue(Path(work).is_dir())
                self.assertFalse(abandoned.exists())
                with daemon.runtime_lock(cfg, suffix=".cutover"):
                    self.assertTrue(Path(work).is_dir())
            self.assertFalse(Path(work).exists())
            sweep.assert_not_called()

    def test_direct_restore_job_refuses_maintenance_before_scratch_setup(self):
        from contextlib import redirect_stderr
        from io import StringIO

        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            record = data / daemon.LAUNCH_RECORD
            record.write_text("pending")
            stderr = StringIO()
            with (patch.object(daemon.config, "load", return_value=cfg),
                  patch.object(daemon, "disable_dumps"),
                  patch.object(restore_command, "_run_archive", return_value={"ok": True}) as load,
                  patch.object(restore_command, "_sweep_test_jobs") as sweep,
                  redirect_stderr(stderr)):
                self.assertEqual(daemon.main(["--config", "fixture", "--restore-job",
                                             "--test", "--archive", "fixture", "--kit", "fixture"]), 1)
                self.assertIn("maintenance", stderr.getvalue())
                self.assertFalse(restore_command._test_root(data).exists())
                sweep.assert_not_called()
                load.assert_not_called()

    @unittest.skipUnless(hasattr(os, "fork"), "requires a forked fixture restore")
    def test_killed_test_restore_retains_job_until_next_admitted_sweep(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            pid = os.fork()
            if pid == 0:
                try:
                    with restore_command._restore_work(cfg, True):
                        os.kill(os.getpid(), signal.SIGKILL)
                finally:
                    os._exit(2)
            _, result = os.waitpid(pid, 0)
            self.assertEqual(os.waitstatus_to_exitcode(result), -signal.SIGKILL)
            test_root = restore_command._test_root(data)
            job, = test_root.glob("job-*")
            record = data / daemon.LAUNCH_RECORD
            record.write_text("pending")
            with self.assertRaises(UpmsError) as held, restore_command._restore_work(cfg, True):
                self.fail("restart bypassed maintenance")
            self.assertEqual(held.exception.fields["reason"], "maintenance")
            self.assertTrue(job.is_dir())
            record.unlink()
            with restore_command._restore_work(cfg, True) as work:
                self.assertFalse(job.exists())
                self.assertTrue(Path(work).is_dir())
            self.assertEqual(list(test_root.glob("job-*")), [])

    def test_second_test_restore_refuses_busy_and_releases_cutover(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            Path(cfg.data_dir).mkdir()
            result = []
            finished = threading.Event()

            def second_restore():
                try:
                    with restore_command._restore_work(cfg, True):
                        result.append("entered")
                except UpmsError as error:
                    result.append(error.fields.get("reason"))
                finally:
                    finished.set()

            with restore_command._restore_work(cfg, True) as job:
                second = threading.Thread(target=second_restore)
                second.start()
                try:
                    self.assertTrue(finished.wait(3), "second test restore waited in the cutover window")
                    self.assertEqual(result, ["test_restore_running"])
                    with daemon.runtime_lock(cfg, suffix=".cutover"):
                        self.assertTrue(Path(job).is_dir())
                finally:
                    self.addCleanup(second.join, 5)

    def test_ordinary_exchange_refuses_a_source_version_stage(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            identity = new_id()
            stage = restore_command._scratch(str(restore_command._published_name(cfg, identity)), root, cfg)
            marker = Path(stage.data_dir, restore.SOURCE_STAGE_MARKER)
            marker.write_text(new_id())
            with self.assertRaises(UpmsError) as refused:
                restore_command._publish(stage, cfg, True, identity)
            self.assertEqual(refused.exception.fields["reason"], "maintenance")
            self.assertTrue(marker.is_file())
            self.assertFalse((data / ".restore-retired").exists())

    def test_BK11g_scratch_sweep_waits_for_lock_and_verifies_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            cfg = make_config(directory, "fixture")
            root = restore_command._test_root(Path(cfg.data_dir))
            held = [{"kind": "test_restore", "state": "unknown_custody"}]
            with restore_command._test_work(cfg) as work:
                self.assertEqual(restore_command.restore_custody(cfg.data_dir), held)
                restore_command.sweep_test_jobs(cfg)
                self.assertTrue(Path(work).is_dir())
            self.assertEqual(restore_command.restore_custody(cfg.data_dir), [])
            self.assertEqual(list(root.iterdir()), [root / "lock"])

            abandoned = root / "job-abandoned"
            abandoned.mkdir(mode=0o700)
            restore_command.backup_work.mark_directory(abandoned, "restore")
            with patch.object(restore_command.backup_work, "_unlink_tree"):
                with self.assertRaises(UpmsError) as error:
                    restore_command.sweep_test_jobs(cfg)
            self.assertEqual(error.exception.fields["reason"], "restore_staging_cleanup")
            self.assertEqual(restore_command.restore_custody(cfg.data_dir), held)
            restore_command.sweep_test_jobs(cfg)
            self.assertFalse(abandoned.exists())
            self.assertEqual(restore_command.restore_custody(cfg.data_dir), [])

    def test_physical_start_diagnostic_reports_recovery_check_without_log_text(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            cfg = SimpleNamespace(data_dir=root)
            log = Path(root) / "pg.log"
            cases = {
                "FATAL: recovery ended before configured recovery target was reached": "recovery_target_not_reached",
                'ERROR: could not open file "fixture/000000010000000000000001": No such file or directory':
                    "wal_segment_missing",
                "FATAL: requested timeline 18 is not a child of this server's history": "timeline_mismatch",
                "LOG: database system is shut down": "server_not_running",
                "LOG: database system is ready to accept read-only connections": "read_only_after_recovery",
                "STATEMENT: FATAL: recovery ended before configured recovery target was reached": "pg_start",
            }
            for line, reason in cases.items():
                with self.subTest(reason=reason):
                    log.write_text(line + "\nDETAIL: fixture private details\n")
                    self.assertEqual(restore_command._pg_start_check(cfg), reason)
            log.write_text("FATAL: recovery ended before configured recovery target was reached\n"
                           "LOG: database system is ready to accept connections\n")
            self.assertEqual(restore_command._pg_start_check(cfg), "pg_start")

    def test_physical_connection_failure_is_classified_separately_from_migration(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            stage = SimpleNamespace(data_dir=root, pg_data=root)
            (Path(root) / "pg.log").write_text(
                "FATAL: recovery ended before configured recovery target was reached\n")
            with (patch.object(psycopg, "connect", side_effect=psycopg.OperationalError("fixture private endpoint")),
                  self.assertRaises(UpmsError) as connection):
                physical_restore._connect_recovered(stage, "fixture")
            self.assertEqual(restore_diagnostic(connection.exception),
                             "restore_incomplete step=load reason=connection_refused "
                             "recovery=recovery_target_not_reached")

            (Path(root) / "pg.log").unlink()
            with (patch.object(psycopg, "connect", side_effect=psycopg.OperationalError("fixture private endpoint")),
                  self.assertRaises(UpmsError) as stopped):
                physical_restore._connect_recovered(stage, "fixture")
            self.assertEqual(restore_diagnostic(stopped.exception),
                             "restore_incomplete step=load reason=connection_refused recovery=server_not_running")

            conn = Mock()
            with patch.object(physical_restore.migrate, "migrate_connection") as migrate_connection:
                for state in ((True, True), (False, True)):
                    conn.execute.return_value.fetchone.return_value = state
                    with self.assertRaises(UpmsError) as read_only:
                        physical_restore._migrate_recovered(stage, conn)
                    self.assertEqual(restore_diagnostic(read_only.exception),
                                     "restore_incomplete step=load reason=read_only_after_recovery")
                    migrate_connection.assert_not_called()

                conn.execute.return_value.fetchone.return_value = (False, False)
                migrate_connection.side_effect = ValueError("fixture private migration detail")
                with self.assertRaises(UpmsError) as migration:
                    physical_restore._migrate_recovered(stage, conn)
                self.assertEqual(restore_diagnostic(migration.exception),
                                 "restore_incomplete step=load reason=migration_error")
                migrate_connection.assert_called_once_with(conn)

    def test_new_physical_cut_stops_before_the_archived_boundary_record(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            stage = SimpleNamespace(pg_data=root)
            for descriptor, inclusive in (({"lsn": "0/A"}, "on"), ({"lsn": "0/A", "wal_end": "0/40"}, "off")):
                with self.subTest(inclusive=inclusive):
                    options = physical_restore._physical_options(stage, descriptor, Path(root) / "wal", 1)
                    settings = (Path(root) / "postgresql.auto.conf").read_text()
                    self.assertIn("recovery_target_lsn = '0/A'", settings)
                    self.assertIn(f"recovery_target_inclusive = '{inclusive}'", settings)
                    self.assertIn("recovery_target_action = 'promote'", settings)
                    self.assertIn("-c hot_standby=off", options)
                    self.assertTrue((Path(root) / "recovery.signal").is_file())

    def test_physical_cut_waits_for_replay_before_opening_migration_connection(self):
        from types import SimpleNamespace

        class AtMigration(Exception):
            pass

        stage = SimpleNamespace(pg_bin="/fixture")
        admin = "fixture"
        phases = [subprocess.CompletedProcess([], 2, b""),
                  subprocess.CompletedProcess([], 0, b"t\n"),
                  subprocess.CompletedProcess([], 0, b"f\n")]
        with (patch.object(restore_command, "cluster", return_value=nullcontext(admin)),
              patch.object(daemon, "pg_running", return_value=True),
              patch.object(restore_command.subprocess, "run", side_effect=phases) as probe,
              patch.object(restore_command.time, "sleep"),
              patch.object(physical_restore, "_connect_recovered") as open_for_migration,
              patch.object(physical_restore, "_migrate_recovered", side_effect=AtMigration) as migrate):
            connection = object()

            def connect_after_replay(cfg, dsn):
                self.assertIs(cfg, stage)
                self.assertEqual(dsn, admin)
                self.assertEqual(probe.call_count, 3, "migration connected before confirmed WAL replay")
                return nullcontext(connection)

            open_for_migration.side_effect = connect_after_replay
            with self.assertRaises(AtMigration):
                physical_restore._finish(stage, None, None, None, None, None, {"cut": 1}, None, "", None)
            migrate.assert_called_once_with(stage, connection)
            for call in probe.call_args_list:
                self.assertEqual(call.args[0][-1], "SELECT pg_catalog.pg_is_in_recovery()")
                self.assertEqual(call.kwargs["stderr"], subprocess.DEVNULL)
                self.assertLessEqual(call.kwargs["timeout"], 2)

    def test_physical_replay_timeout_reports_the_paused_target(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            stage = SimpleNamespace(pg_bin="/fixture", data_dir=root)
            (Path(root) / "pg.log").write_text(
                "LOG: recovery has paused\nLOG: database system is ready to accept read-only connections\n")
            elapsed = 0.0

            def advance(delay):
                nonlocal elapsed
                elapsed += delay

            reading = subprocess.CompletedProcess([], 0, b"t\n")
            with (patch.object(daemon, "pg_running", return_value=True),
                  patch.object(restore_command.subprocess, "run", return_value=reading) as probe,
                  patch.object(restore_command.time, "monotonic", side_effect=lambda: elapsed),
                  patch.object(restore_command.time, "sleep", side_effect=advance),
                  self.assertRaises(UpmsError) as deadline):
                restore_command.wait_for_recovery(stage, "fixture", timeout=0.5)
            self.assertEqual(elapsed, 0.5)
            self.assertEqual(probe.call_count, 2)
            self.assertEqual(restore_diagnostic(deadline.exception),
                             "restore_incomplete step=load reason=recovery_wait_timeout recovery=recovery_target_paused")

    def test_physical_replay_exits_early_and_classifies_the_startup_failure(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            stage = SimpleNamespace(pg_bin="/fixture", data_dir=root)
            (Path(root) / "pg.log").write_text(
                "FATAL: recovery target timeline 18 does not exist\nDETAIL: fixture private details\n")
            refused = subprocess.CompletedProcess([], 2, b"")
            with (patch.object(daemon, "pg_running", side_effect=[True, False]) as running,
                  patch.object(restore_command.subprocess, "run", return_value=refused) as probe,
                  patch.object(restore_command.time, "sleep") as pause,
                  self.assertRaises(UpmsError) as stopped):
                restore_command.wait_for_recovery(stage, "fixture")
            self.assertEqual(running.call_count, 2)
            probe.assert_called_once()
            pause.assert_called_once()
            self.assertEqual(restore_diagnostic(stopped.exception),
                             "restore_incomplete step=load reason=server_not_running recovery=timeline_mismatch")

    def test_physical_base_verifier_reports_file_set_check_without_paths(self):
        from types import SimpleNamespace

        cfg = SimpleNamespace(pg_bin="/fixture")
        failure = subprocess.CompletedProcess(
            [], 1, stderr=b'"fixture private file" is present on disk but not in the manifest')
        with patch.object(subprocess, "run", return_value=failure), self.assertRaises(UpmsError) as failed:
            restore_command.pg(cfg, "pg_verifybackup", "--no-parse-wal", "/fixture/private/path")
        self.assertEqual(restore_diagnostic(failed.exception), "restore_incomplete step=load reason=pg_verify_file_set")

    def restored_server(self, replica, *, pending=None):
        from types import SimpleNamespace

        replica.active, replica.gate = True, "fixture"
        # A logic test without a database: the per-operation serving check (F-S16CM2-06, F-S16CM3-01,
        # covered by test_serving_exclusion_db) is stubbed and must run.
        serving = Mock()
        self.addCleanup(lambda: self.assertTrue(serving.called))
        server = daemon.Daemon(SimpleNamespace(restore_pending=pending, replica=replica,
                                              core_conninfo="fixture", cfg=SimpleNamespace(data_dir="/fixture", tenant="t"),
                                              delivery=None,
                                              start_block=UpmsError("recovery_log_unavailable"),
                                              require_serving=serving, fenced=threading.Event(),
                                              committer=SimpleNamespace(
                                                  barrier_request=contextlib.nullcontext, key_cache=KeyCache())))
        server._configured = True
        conn = daemon.Connection(server, None, transmitter_name="cli")
        conn._backup_owner = Mock(return_value=server.instance)
        conn._backup_reauthenticate = Mock(return_value=server.instance)
        return conn

    @staticmethod
    def answered(conn, op, **args):
        conn._home = "fixture"
        conn.daemon.instance.delivery = Mock()              # an acknowledgement has its entry (§13.1)
        with patch.dict(daemon.OPERATIONS, {op: (("cli",), lambda *_: "answered")}):
            return conn.handle({"id": 1, "op": op, "args": args})

    def test_W39_a_restored_instance_names_the_first_missing_part_of_its_secondary(self):
        """D4 §18 (Amendment 9 A9). A refusal reads the last observation and calls nobody."""
        from upms.replica import Core, SEEN_SECONDS, Seen

        log, there, secondary = "log_copy_unavailable", "replacement_standby_required", "secondary_kms_unavailable"
        core, now = Core(None, None, None), monotonic()
        mine, old = core.binding(), now - SEEN_SECONDS - 1
        for name, seen, reason in (
                ("everything out", (mine, now, False, False, False, False), log),
                ("no log copy", (mine, now, False, True, True, False), log),
                ("no standby", (mine, now, True, False, True, False), there),
                ("neither standby nor key service", (mine, now, True, False, False, False), there),
                ("no key service", (mine, now, True, True, False, False), secondary),
                ("no payload mirror", (mine, now, True, True, True, False), there),
                ("not looked yet", None, None),
                ("of another replacement", ("other", now, True, False, True, False), None),
                ("too old", (mine, old, True, False, True, False), None)):
            core.seen = seen and Seen(*seen)
            conn = self.restored_server(core)
            answer = {"id": 1, "error": "replica_unavailable", **({"reason": reason} if reason else {})}
            for op in ("search", "expand", "capture_direct", "correct", "delete_confirm", "backup_run"):
                with self.subTest(name, op=op):
                    self.assertEqual(self.answered(conn, op), answer)

    def test_W39_a_silent_or_behind_standby_is_unproved(self):
        from types import SimpleNamespace
        from upms.replica import Core

        head = (8, datetime(2026, 12, 27, tzinfo=timezone.utc))
        core = Core(SimpleNamespace(conninfo="host=fixture"), SimpleNamespace(path="fixture-log"), None)
        core.kms_ready = True
        log = Mock(frontier=(4, "fixture"))
        for replayed, log_ready, keys, mirror_ready, expected in (
                (None, True, True, False, "replacement_standby_required"),
                ((7, head[1]), True, False, False, "replacement_standby_required"),
                (head, True, False, False, "secondary_kms_unavailable"),
                ((7, head[1]), False, True, False, "log_copy_unavailable"),
                (head, False, False, False, "log_copy_unavailable"),
                (head, True, True, False, "replacement_standby_required"),
                (head, True, True, True, "replacement_standby_required")):
            conn = self.restored_server(core)
            with (self.subTest(replayed=replayed, log=log_ready, keys=keys, mirror=mirror_ready),
                  patch.object(core, "_replays", return_value=replayed) as standby,
                  patch.object(core, "_log_proved", return_value=log_ready)):
                core.observe(Mock(), "fixture", log, Mock(secondary_current=Mock(return_value=keys)),
                             head, mirror=mirror_ready)
                standby.assert_called_once()
                for op in ("expand", "capture_direct", "correct"):
                    self.assertEqual(self.answered(conn, op),
                                     {"id": 1, "error": "replica_unavailable", "reason": expected})

    def test_W39_an_agent_that_connects_behind_the_gate_is_told_the_reason(self):
        from upms import mcp

        for fields, told in (({"reason": "log_copy_unavailable"}, {"data": {"reason": "log_copy_unavailable"}}),
                             ({"request_id": "fixture"}, {}), ({}, {})):
            out = io.BytesIO()
            server = mcp.Server(None, out)
            with patch.object(server, "initialize", side_effect=UpmsError("replica_unavailable", **fields)):
                server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
            self.assertEqual(json.loads(out.getvalue())["error"],
                             {"code": -32000, "message": "replica_unavailable", **told})

    def test_W39_diagnostics_answer_and_an_unproven_restore_admits_no_switch(self):
        from upms.replica import Core

        core = Core(None, None, None)
        core.startup_pending = core.startup_replay = True
        conn = self.restored_server(core)
        for op in ("status", "hostcheck", "backup_status", "backup_inventory"):
            with self.subTest(op=op):
                self.assertEqual(self.answered(conn, op), {"id": 1, "result": "answered"})
        self.assertEqual(self.answered(conn, "backup_inventory", rescan=True),
                         {"id": 1, "error": "replica_unavailable"})
        self.assertEqual(self.answered(conn, "backup_config_set"), {"id": 1, "error": "release_unavailable"})
        conn = self.restored_server(core, pending="fixture")
        since, until = (datetime(2026, 1, day, tzinfo=timezone.utc) for day in (1, 2))
        with patch.object(daemon.reads, "read_snapshot") as snapshot:
            row = snapshot.return_value.__enter__.return_value.execute.return_value.fetchone
            row.return_value = "closed_unproven", Range(since, until)
            self.assertEqual(self.answered(conn, "backup_config_set"),
                             {"id": 1, "error": "restore_unproven", "restore_id": "fixture",
                              "interval": [since.isoformat(), until.isoformat()]})

    def test_p54l_an_ordinary_start_names_the_step_that_holds_it(self):
        """D4 §14.2 with Amendment 14 (D-226): the first required step that is blocked (F-B48-05). Only a gate that still
        stands after a restore answers for itself (Amendment 9 A9, F-B55-04)."""
        from upms.replica import Core

        log, kms = {"error": "recovery_log_unavailable"}, {"error": "payload_unavailable", "reason": "kms"}
        damaged = {**log, "reason": "invalid_chain"}        # what is proved keeps its reason (F-B59-03)
        away = {"error": "replica_unavailable"}
        payload, held = {"error": "payload_unavailable", "reason": "payload_io"}, "retry_replica"
        database = {"error": "payload_unavailable", "reason": "database"}       # Amendment 26 (D-237)
        gates = ((None, True), (None, False), ("fixture", True))
        for name, step, fault, expected in (
                ("the off-site copy", held, recovery_log.CopyUnavailable(), log),
                ("the local copy", held, recovery_log.CopyUnavailable(copy="local", reason="io_error"), log),
                ("a damaged log", held, recovery_log.LogError(reason="invalid_chain"), damaged),
                ("the key service of the replica", held, KmsUnavailable("replica"), kms),
                ("the standby", held, UpmsError("replica_unavailable"), away),
                ("the payload mirror of the replica", held, OSError(5, "fixture private path"), away),
                ("a payload", "recover_publishes", OSError(5, "fixture private path"), payload),
                ("the primary database", held, database_outage("fixture private SQL"), database),
                # No text names this refusal (F-B59-08): only that nothing is served, and that a later round goes on.
                ("an error of the program", held, psycopg.OperationalError("fixture private SQL"), None)):
            replica = Core(None, None, None)
            conn = self.restored_server(replica)
            replica.startup_replay = True
            inst = object.__new__(daemon.Instance)
            inst.__dict__.update(vars(conn.daemon.instance), _recover_payloads=True, repairs=daemon.capture.RepairList(),
                                 _replica_retry_lock=threading.Lock(), _record_mirror=Mock(), logged=Mock(),
                                 complete_key_destructions=Mock(), store=None)
            conn.daemon.instance = inst
            for replica.gate, replica.active in gates:
                # Behind a gate each round also looks at the parts. "fixture" names no database, so that this fails, too.
                with self.subTest(name, gate=replica.gate, active=replica.active), \
                        patch.object(daemon.lifecycle, "expire_stages"), \
                        patch.object(daemon.capture, "recover_publishes") as publishes:
                    (inst.logged.retry_replica if step == held else publishes).side_effect = fault
                    with self.assertRaises(UpmsError if expected is payload else type(fault)):
                        inst.retry_replica()
                    self.assertTrue(replica.startup_replay)
                    answer = self.answered(conn, "expand")
                    if replica.gated or expected is not None:
                        self.assertEqual(answer, {"id": 1, **(away if replica.gated else expected)})
                    else:
                        self.assertNotIn(answer["error"], (database["error"], log["error"]))
                    self.assertNotIn("result", answer)
            replica.gate, replica.startup_replay = None, False      # a copy that fails later gets no field either
            for later, told in ((recovery_log.CopyUnavailable(copy="local", reason="io_error"), log),
                                (recovery_log.LogError("fixture chain"), damaged),      # and the connection stays
                                (recovery_log.PositionConflict("fixture"), {**log, "reason": "log_conflict"})):
                with self.subTest(name, later=type(later).__name__), \
                        patch.dict(daemon.OPERATIONS, {"expand": (("cli",), Mock(side_effect=later))}):
                    self.assertEqual(conn.handle({"id": 1, "op": "expand", "args": {}}), {"id": 1, **told})
        for fault, rounds in ((recovery_log.LogError("fixture chain"), 2),
                              (recovery_log.PositionConflict("fixture"), 1)):
            with self.subTest(retry=type(fault).__name__):
                replica.startup_replay = False
                inst.retry_replica = Mock(side_effect=[fault, None])
                conn.daemon._stop = Mock(wait=Mock(side_effect=[False, False, True]))
                with patch.object(daemon.gateb_entry, "admit", contextlib.nullcontext):
                    conn.daemon._retry_replica()
                self.assertEqual(inst.retry_replica.call_count, rounds)
                self.assertTrue(replica.startup_replay)

    def test_p54x_the_fence_of_a_reissued_request_is_found_under_its_own_principal(self):
        """D4 §14.4: the reissued request is the old one's principal's, and the owner's for a deletion. The row of the
        old request says which it is while the log cannot be read (F-B59-05)."""
        committer = Mock(tenant_id="t", request_key=b"k" * 32)
        committer.open_result.return_value = {"old_position": 1, "reissue_request": "n"}
        for operation, asker in (("correction", "agent"), ("deletion_barrier", "owner")):
            ops = Mock(committer=committer)
            ops._reply_entry.return_value = None, (b"", "committed", "result", 1, 2)
            with self.subTest(operation), patch.object(restore, "connect") as connect:
                execute, child = connect.return_value.__enter__.return_value.execute, (b"", "committed", "result", 1, 2)
                execute.return_value.fetchone.side_effect = [("agent", operation), (*child, operation)]
                restore._reissued_fence(ops, 1, {"principal": "owner", "request_ref": "00"})
                self.assertEqual(execute.call_args_list[1].args[1][1], asker)       # the old request, then the reissued one
                call, = ops._reply_fence.call_args_list
                self.assertEqual(call.args[2], child)

    def test_restored_replica_distinguishes_the_log_endpoint_from_the_standby(self):
        """An outage that a handler meets later names no copy of its own accord (D4 §14.2, Amendment 14)."""
        from upms.replica import Core

        replica = Core(None, None, None)
        conn = self.restored_server(replica)
        frame = {"id": 1, "op": "delete_confirm"}
        self.assertEqual(conn.handle(frame)["error"], "replica_unavailable")
        replica.gate, replica.startup_replay = None, True   # refused before admission: nothing is pending
        self.assertEqual(conn.handle(frame), {"id": 1, "error": "recovery_log_unavailable"})
        replica.startup_replay = False
        conn.daemon.instance.delivery = Mock()
        allowed, _ = daemon.OPERATIONS["delete_confirm"]
        local_refusal = Mock(side_effect=UpmsError("recovery_log_unavailable"))
        with patch.dict(daemon.OPERATIONS, {"delete_confirm": (allowed, local_refusal)}):
            self.assertEqual(conn.handle(frame), {"id": 1, "error": "recovery_log_unavailable"})


class FileLogService:
    """The log copy as a file in this process, so that no Unix socket is needed. ``hold`` makes it answer nobody."""
    def __init__(self, root):
        self.path = os.path.join(root, "log", "secondary.log")
        os.makedirs(os.path.dirname(self.path))
        self.up, self.hold, self.calls = False, None, 0

    def start(self):
        self.up = True

    def stop(self):
        self.up = False
        if self.hold is not None:
            self.hold.set()

    def client(self):
        service = self

        class Copy(recovery_log.FileLogCopy):
            def asked(self):
                service.calls += 1
                if service.hold is not None:
                    service.hold.wait(recovery_log.COPY_DEADLINE)
                if not service.up:
                    raise recovery_log.CopyUnavailable

            def frames(self):
                self.asked()
                return super().frames()

            def sync(self):
                self.asked()
                super().sync()

            def append(self, position, framed):
                self.asked()
                super().append(position, framed)

        return Copy(self.path)


class RestoredGate(ReplicaDeletionFixture):
    """W-39 on a real primary, standby, mirror and key store. The restore itself is only recorded: its record and
    its row of the restore's state are what a restore leaves behind."""
    service_class = FileLogService
    LOG, STANDBY, KEYS = "log_copy_unavailable", "replacement_standby_required", "secondary_kms_unavailable"

    def setUp(self):
        super().setUp()
        self.enable()
        self.revision = self.capture()["result"]["result"]["revision_id"]
        self.restore = self.record_restore()
        self.wait_standby()

    def record_restore(self):
        rid = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": rid, "fault_class": "node_loss", "log_position_applied": self.inst.logged.log.head,
            "missing_references": [], "proof": "proven"}))
        self.sql("INSERT INTO upms_meta.restore_state (restore_id, tenant_id, state, proof, fault_class)"
                 " VALUES (%s, %s, 'open', 'proven', 'node_loss') RETURNING 1", (rid, self.tenant))
        return rid

    def sql(self, query, args=()):
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            return conn.execute(query, args).fetchall()

    def proved(self):
        return self.sql("SELECT proved_secondary FROM upms_meta.restore_state WHERE restore_id = %s",
                        (self.restore,))[0][0]

    def retry(self):
        """One round of the retry thread, which goes on after a dependency that is out."""
        with contextlib.suppress(recovery_log.CopyUnavailable, UpmsError, OSError, psycopg.Error):
            self.inst.retry_replica()

    def operations(self):
        return {"expand": {"revision": self.revision, "detail": "full"},
                "capture_direct": {"request_id": new_id(), "text": "Synthetic durability fixture."},
                "correct": {"request_id": new_id(), "target_revision": self.revision, "replacement": "Synthetic edit."}}

    def assert_refused(self, reason):
        for op, args in self.operations().items():
            with self.subTest(op, reason=reason):
                self.assertEqual(self.call(op, **args), {"id": 1, "error": "replica_unavailable", "reason": reason})
        self.assertIsNone(self.proved())

    def assert_served(self):
        for op, args in self.operations().items():
            with self.subTest(op):
                frame = self.call(op, **args)
                self.assertIsNone(self.error_of(frame))
                if op == "correct":
                    self.revision = json.loads(frame["result"]["envelope"])["result"]["revision_id"]

    @staticmethod
    def error_of(frame):
        """The error of an answer, which a change gives in its envelope."""
        if "error" in frame:
            return frame
        envelope = frame["result"].get("envelope")
        return json.loads(envelope).get("error") if envelope else None

    def test_W39_the_whole_secondary_is_proved_before_anything_is_served_and_a_restart_keeps_the_proof(self):
        """D4 §18 (A9), §14.2, §14.3."""
        self.halt_standby()
        self.start_instance()
        self.assert_refused(self.STANDBY)
        self.service.stop()                                 # the copy goes while the standby is still behind
        self.resume_standby()
        self.retry()
        self.assert_refused(self.LOG)
        self.start_instance()                               # a restart before the proof, with only the copy out
        self.assert_refused(self.LOG)
        for op in ("status", "hostcheck", "backup_status", "backup_inventory"):
            with self.subTest(op=op):
                self.assertIn("result", self.call(op))
        self.assertEqual(self.call("backup_inventory", rescan=True),
                         {"id": 1, "error": "replica_unavailable", "reason": self.LOG})
        self.assertIsNone(self.proved())
        with patch.object(self.kms, "secondary_current", return_value=False):
            self.retry()
            self.assert_refused(self.LOG)
            self.service.start()                            # only the copy comes back
            self.retry()
            self.assert_refused(self.KEYS)
        self.retry()
        self.assertEqual(self.proved(), self.inst.replica.binding())
        self.assert_served()

        self.service.stop()                                 # only the copy, after the proof (§14.2)
        self.assertIsNone(self.error_of(self.call("expand", revision=self.revision, detail="full")))
        self.assertIsNone(self.error_of(self.capture()))
        change = {"request_id": new_id(), "target_revision": self.revision, "replacement": "Another edit."}
        refused = self.error_of(self.call("correct", **change)) or {}
        self.assertEqual({key: refused.get(key) for key in ("error", "pending", "request_id")},
                         {"error": "recovery_log_unavailable", "pending": True, "request_id": change["request_id"]})
        log = self.inst.logged.log
        head, held = log.head, [entry.framed for entry in log.entries()]
        # The parts of a long correction wait for the copy, so nothing of this one is logged (W-39, Amendment 14).
        with patch.object(recovery_log, "INLINE_OPERATION_BYTES", 1):
            refused = self.error_of(self.call("correct", **{**change, "request_id": new_id()})) or {}
        self.assertEqual((refused.get("error"), refused.keys() & {"pending", "request_id"}),
                         ("recovery_log_unavailable", set()))
        self.assertEqual((log.head, [entry.framed for entry in log.entries()]), (head, held))
        for lost, held in ((None, {"error": "recovery_log_unavailable"}),
                           (self.second_kms, {"error": "payload_unavailable", "reason": "kms"})):
            with patch.object(lost, "available", False) if lost else nullcontext():
                self.start_instance()                       # §14.2's start waits for this part, not for a new secondary
                self.assertFalse(self.inst.replica.gated)   # F-B55-04
                self.assertEqual(self.inst.start_block.to_dict(), held)
                self.assertEqual(self.call("expand", revision=self.revision), {"id": 1, **held})
            self.service.start()
        self.retry()
        self.assertIn("result", self.call("expand", revision=self.revision, detail="full"))

    def test_W39_a_proof_is_void_when_anything_changes_before_the_refusals_end(self):
        self.halt_standby()
        self.start_instance()
        self.resume_standby()
        core = self.inst.replica
        observe, conninfo, copied = core.observe, core.standby.conninfo, core.log_copy.path

        def outage():
            self.inst.logged.log.on_copy_failure()

        def outage_before_the_clock_went_back():
            outage()
            when, seen = self.inst._mirror_history.pop()
            self.inst._mirror_history.append((when + timedelta(hours=1), seen))

        def outage_that_a_status_call_reports_late():
            """It saw the outage while this check ran, and before the last entry of the history."""
            now = datetime.now(timezone.utc)
            self.inst._mirror_history.append((now, None))
            self.inst._record_mirror(failed_check=(daemon.mirror.generation(self.inst.committer),
                                                   now - timedelta(seconds=1)))

        def another_mirror():
            core.mirror_epoch += 1

        def another_standby():
            core.standby.conninfo = conninfo + " port=1"

        def another_log_copy():
            core.log_copy.path = copied + "-2"

        def later_commit():
            self.sql("UPDATE upms_meta.tenant SET last_position = last_position + 1, last_committed_at ="
                     " clock_timestamp() WHERE tenant_id = %s RETURNING 1", (self.tenant,))

        for change in (outage, outage_before_the_clock_went_back, outage_that_a_status_call_reports_late,
                       another_mirror, another_standby, another_log_copy, later_commit):
            def then(*args, mirror=False):
                seen = observe(*args, mirror=mirror)
                if mirror:
                    self.assertTrue(all(seen[2:]), seen)    # the control: this round proved every part
                    change()
                return seen

            with self.subTest(change.__name__), patch.object(core, "observe", side_effect=then) as looked:
                self.wait_for_head()
                self.retry()
                self.assertEqual(looked.call_count, 2)
                core.standby.conninfo, core.log_copy.path = conninfo, copied
                self.assertTrue(core.gated)
                self.assertIsNone(self.proved())
                self.assertEqual(self.call("expand", revision=self.revision)["error"], "replica_unavailable")
        self.wait_for_head()
        self.retry()
        self.assert_served()

    def test_W39_an_outage_after_the_last_look_is_noted_only_when_the_refusals_have_ended(self):
        """D4 §18 (A9): "from then on an outage of the log copy follows §14.2". No outage is noted between the two."""
        self.halt_standby()
        self.start_instance()
        self.resume_standby()
        self.wait_for_head()
        record, noted = self.inst._record_mirror, []

        def note():
            record()
            noted.append((self.inst.replica.gated, self.proved()))

        def looked(seen=None, **options):
            accepted = record(seen, **options)
            if seen and seen[-1]:
                self.assertTrue(accepted)                   # the control: this look would end the refusals
                threads.append(threading.Thread(target=note))
                threads[-1].start()
                threads[-1].join(1)
            return accepted

        threads = []
        with patch.object(self.inst, "_record_mirror", side_effect=looked):
            self.inst.retry_replica()
        threads[0].join(30)
        self.assertEqual(noted, [(False, self.inst.replica.binding())])

    def test_W39_the_newest_restore_is_the_last_one_committed_whatever_the_clock_said(self):
        self.start_instance()
        self.assertIsNotNone(self.proved())
        self.restore = self.record_restore()
        self.sql("UPDATE upms_meta.restore_state SET started_at = started_at - interval '1 hour'"
                 " WHERE restore_id = %s RETURNING 1", (self.restore,))
        self.halt_standby()
        self.start_instance()
        self.assert_refused(self.STANDBY)
        self.sql("DELETE FROM upms_meta.restore_state WHERE tenant_id <> %s RETURNING 1", (self.tenant,))   # other tests'
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            self.assertEqual(tuple(credentials.load_completed_restore(conn)), (self.restore, "open"))
        # Without a configured replacement, the start takes the log copy that the newest restore names.
        bare = daemon.Instance(self.cfg, core_conninfo=self.core_dsn, kms=self.kms, sizer=refsize.StandInTokens())
        self.close_instance()
        with patch.object(daemon.recovery, "restore_remote", side_effect=UpmsError("unsupported_in_slice")) as asked:
            with self.assertRaises(UpmsError):
                bare.start()
        bare.close()
        self.assertEqual(asked.call_args.args[2], self.restore)
        # A restore that is not complete has no record yet, and is the newest.
        waiting = new_id()
        self.addCleanup(self.sql, "DELETE FROM upms_meta.restore_state WHERE restore_id = %s RETURNING 1", (waiting,))
        self.sql("INSERT INTO upms_meta.restore_state (restore_id, tenant_id, state, started_at)"
                 " VALUES (%s, %s, 'loading', now() - interval '2 hours') RETURNING 1", (waiting, self.tenant))
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            self.assertEqual(tuple(credentials.load_completed_restore(conn)), (waiting, "loading"))
            self.assertEqual(restore.status(conn, self.tenant).get("restore_incomplete"),
                             {"restore_id": waiting, "state": "loading"})

    def test_W39_a_send_of_an_ended_process_does_not_end_the_start_while_the_mirror_fails(self):
        """D4 §18 (A9): the instance starts, and refuses until its secondary is ready."""
        right = self.call("expand", revision=self.revision, detail="full")["result"]["right_id"]
        self.assertIn("result", self.call("begin_send", right_id=right))
        state = "SELECT state FROM canonical.release_right WHERE right_id = %s"
        with patch.object(daemon.release.process, "exited", return_value=True):
            with patch.object(self.mirror, "check_available", side_effect=OSError("fixture mirror")):
                try:
                    self.start_instance()
                except UpmsError as error:
                    self.fail(f"a send that could not be settled ended the start: {error.code}")
                self.assert_refused(self.STANDBY)
                self.assertEqual(self.sql(state, (right,)), [("sending",)])     # it still holds up a barrier
            self.start_instance()
        self.assertEqual(self.sql(state, (right,)), [("aborted",)])
        self.assert_served()

    def test_W39_a_mirror_that_fails_during_the_start_leaves_the_refusals_in_place(self):
        """D4 §18 (A9), §14.3: the round that the start makes can fail in the mirror, as any later one."""
        look, check, gone = daemon.mirror.current, self.mirror.check_available, []

        def then_gone(*args):
            seen = look(*args)
            self.assertTrue(seen)                           # the control: only what follows the look fails
            gone.append(1)
            return seen

        def available(*unit):
            if gone:
                raise OSError("fixture mirror")
            check(*unit)

        with patch.object(daemon.mirror, "current", then_gone), \
                patch.object(self.mirror, "check_available", available):
            try:
                self.start_instance()
            except OSError:
                self.fail("a mirror that failed ended the start")
            self.assertTrue(gone)
            self.assert_refused(self.STANDBY)
            self.assertIn("result", self.call("status"))
        self.retry()
        self.assertEqual(self.proved(), self.inst.replica.binding())
        self.assert_served()

    def test_p54x_a_payload_that_fails_in_the_first_step_leaves_the_start_to_a_later_round(self):
        """D4 §18 (A9), F-B59-01: before the proof the refusals stay in place, after it the step has its own name."""
        for gated in (True, False):
            with self.subTest(gated=gated):
                with patch.object(daemon.capture, "recover_publishes", side_effect=OSError(5, "fixture payload")) as step:
                    self.start_instance()
                    step.assert_called()
                    self.assertEqual(self.inst.replica.gated, gated)
                    for op, args in (("status", {}), ("hostcheck", {}), ("backup_status", {}), ("backup_inventory", {})):
                        self.assertIn("result", self.call(op, **args))
                    entries = ("SELECT entry_kind FROM canonical.release WHERE tenant_id = %s"
                               " AND operation = 'expand' ORDER BY commit_position")
                    accounted = self.sql(entries, (self.tenant,))
                    answer = self.call("expand", **self.operations()["expand"])
                    self.assertEqual(answer["id"], 1)
                    if gated:
                        self.assertEqual(answer["error"], "replica_unavailable")
                    else:
                        self.assertEqual(answer, {"id": 1, "error": "payload_unavailable", "reason": "payload_io"})
                    self.assertEqual(self.sql(entries, (self.tenant,)), accounted)
                    with self.assertRaises(UpmsError):      # the step is still due, and every round begins with it
                        self.inst.retry_replica()
                    self.assertEqual(self.proved() is None, gated)
                self.retry()
                self.assertEqual(self.proved(), self.inst.replica.binding())
                self.assert_served()
        with patch.object(recovery_log.RecoveryLog, "flush_pending", side_effect=recovery_log.LogError("fixture chain")), \
                self.assertRaises(UpmsError) as damaged:        # damage stops the start, with its name (F-B59-03)
            self.start_instance()
        self.assertEqual(damaged.exception.to_dict(), {"error": "recovery_log_unavailable", "reason": "invalid_chain"})

    def wait_for_head(self):
        with psycopg.connect(self.core_dsn, autocommit=True) as primary, self.inst.replica.standby.connect() as second:
            self.inst.replica.standby.confirm(second, primary, self.tenant)

    def test_W39_a_disable_or_another_replacement_decides_whether_the_refusals_return(self):
        self.start_instance()                               # everything is there: proved at the start
        self.assertIsNotNone(self.proved())
        kept = self.second_kms
        self.second_kms = LocalKeyStore(kept._path + ".other")
        self.addCleanup(Path(self.second_kms._path).unlink, missing_ok=True)
        self.halt_standby()
        self.start_instance()                               # another replacement needs its own proof
        self.assertTrue(self.inst.replica.gated)
        self.assertEqual(self.call("expand", revision=self.revision),
                         {"id": 1, "error": "replica_unavailable", "reason": self.STANDBY})
        self.assertIn("result", self.set_replica(False))    # the switch is its own evidence (§14.5)
        self.assert_served()
        self.start_instance()
        self.assert_served()
        self.resume_standby()
        self.enable()
        self.halt_standby()
        self.start_instance()
        self.assertFalse(self.inst.replica.gated)
        self.resume_standby()
        self.restore = self.record_restore()                # a later restore starts again
        self.halt_standby()
        self.start_instance()
        self.assert_refused(self.STANDBY)

    def test_W39_a_refusal_waits_for_no_remote_part(self):
        self.halt_standby()
        self.start_instance()
        with closing(socket.create_server(("127.0.0.1", 0))) as silent:       # accepts, and never answers
            self.inst.replica.standby.conninfo = "host=127.0.0.1 port=%d dbname=fixture user=fixture" % (
                silent.getsockname()[1])
            self.service.hold = threading.Event()
            round_ = threading.Thread(target=self.retry)
            round_.start()
            try:
                self.assertTrue(round_.is_alive())
                # Nothing is known of this new replacement yet, so no part is named.
                self.assert_quick({"id": 1, "error": "replica_unavailable"})
                self.assertTrue(round_.is_alive())
            finally:
                self.service.stop()
                round_.join(30)
            self.assertFalse(round_.is_alive())
            calls = self.service.calls
            self.assert_quick({"id": 1, "error": "replica_unavailable", "reason": self.LOG})
            self.assertEqual(self.service.calls, calls)
            with patch.object(replica, "SEEN_SECONDS", 0):
                self.assert_quick({"id": 1, "error": "replica_unavailable"})

    def assert_quick(self, answer):
        for op, args in self.operations().items():
            began = monotonic()
            self.assertEqual(self.call(op, **args), answer)
            self.assertLess(monotonic() - began, 1)

    def test_W39_the_agent_and_the_capture_adapter_get_the_reason_with_its_entry_or_a_bare_failure(self):
        """D4 §13.1, §18 (A9)."""
        session = self.mcp_session().session_id
        self.halt_standby()
        self.start_instance()
        self.inst.cfg = replace(self.inst.cfg, capture_adapter_principal=self.ids["services"]["capture"])
        self.secrets["capture"] = credentials.read_credential(self.inst.places.path("capture")).hex()
        self.service.stop()
        self.resume_standby()
        self.wait_for_head()
        self.retry()
        agent, adapter = self.connection("mcp"), self.connection("capture")
        opened = self.call("session_open", conn=agent, request_id=new_id(), integration={"name": "codex", "build": "x"})
        self.assertEqual(opened, {"id": 1, "error": "replica_unavailable", "reason": self.LOG})
        self.assertIsNone(agent.session_id)
        agent.session_id = session                          # as if it had been opened before
        refusal = {"error": "replica_unavailable", "reason": self.LOG}
        text = "Synthetic durability fixture."
        calls = {"search": {"query_text": "durability"}, "save_note": {"request_id": new_id(), "text": text},
                 "save_checkpoint": {"request_id": new_id(), "objective": text},
                 "add_rendering": {"request_id": new_id(), "of_revision": self.revision}}
        turn = {"request_id": new_id(), "session_id": session, "role": "user", "text": text}
        effects = ("SELECT (SELECT count(*) FROM canonical.record WHERE tenant_id = %(t)s"
                   "  AND revision_id NOT IN (SELECT release_id FROM canonical.release)),"
                   " (SELECT count(*) FROM canonical.idempotency WHERE tenant_id = %(t)s),"
                   " (SELECT count(*) FROM canonical.session WHERE tenant_id = %(t)s)")
        entries = "SELECT operation, entry_kind FROM canonical.release WHERE tenant_id = %(t)s ORDER BY commit_position"
        before, accounted = (self.sql(query, {"t": self.tenant}) for query in (effects, entries))
        head = self.inst.logged.log.head
        for op, args in calls.items():
            with self.subTest(op):
                envelope = json.loads(self.call(op, conn=agent, **args)["result"]["envelope"])
                self.assertEqual(envelope["error"], refusal)
        self.assertEqual(self.call("capture_turn", conn=adapter, **turn), {"id": 1, **refusal})
        self.assertEqual(self.sql(entries, {"t": self.tenant})[len(accounted):],
                         [(op, "size_only") for op in (*calls, "capture_turn")])
        wrong = [({"text": 1}, "text"), ({"role": "nobody"}, "turn_role"), ({"marks": [[0, 1, "R"]]}, "turn_role"),
                 ({"declarations": []}, "declaration_speaker"), ({"source_message_id": ""}, "source_message_id"),
                 ({"frame": {"other": "x"}}, "context_frame"), ({"role": "agent", "marks": 1}, "input_mode_marks")]

        def assert_checked_first(accounting):
            """An attributable input refusal can be disclosed only once the entry stands."""
            for fields, reason in wrong:
                with self.subTest(accounting=accounting, fields=fields):
                    expected = ({"error": "capture_rejected", "reason": reason} if accounting else
                                {"error": "release_unavailable"})
                    self.assertEqual(self.call("capture_turn", conn=adapter, **{**turn, **fields}), {"id": 1, **expected})
            for fields, error in (({"session_id": "x"}, {"error": "not_found_or_unauthorized"}),
                                  ({"other": 1}, {"error": "plan_invalid", "reason": "argument"})):
                with self.subTest(accounting=accounting, fields=fields):
                    if "other" in fields and not accounting:
                        error = {"error": "release_unavailable"}
                    self.assertEqual(self.call("capture_turn", conn=adapter, **{**turn, **fields}), {"id": 1, **error})
            with patch.object(self.inst, "cfg", replace(self.inst.cfg, capture_adapter_principal=new_id())):
                self.assertEqual(self.call("capture_turn", conn=adapter, **turn),
                                 {"id": 1, "error": "forbidden", "reason": "capture_adapter"})

        assert_checked_first(True)
        input_refusals = len(wrong) + 1
        # §18 (A9) names every read and every capture. One for a session that the restore ended has its entry
        # there; an agent without a session has none to account to, as with `initialize` (I-78).
        self.sql("UPDATE canonical.session SET ended_by_restore = %s WHERE session_id = %s RETURNING 1",
                 (self.restore, session))
        self.assertEqual(self.call("capture_turn", conn=adapter, **{**turn, "request_id": new_id()}), {"id": 1, **refusal})
        self.sql("UPDATE canonical.session SET ended_by_restore = NULL WHERE session_id = %s RETURNING 1", (session,))
        self.assertEqual(self.call("search", conn=self.connection("mcp"), query_text="durability"), {"id": 1, **refusal})
        self.assertEqual(len(self.sql(entries, {"t": self.tenant})), len(accounted) + len(calls) + 2 + input_refusals)

        self.halt_standby()                                 # now the entry itself cannot commit
        seen = self.inst.replica.current()                  # first as long as no round has seen it
        self.assertTrue(seen.standby and seen.keys)
        self.assertEqual(self.call("capture_turn", conn=adapter, **turn), {"id": 1, "error": "release_unavailable"})
        self.retry()
        assert_checked_first(False)
        for op, args in calls.items():
            with self.subTest(op, accounting="blocked"):
                self.assertEqual(self.call(op, conn=agent, **args), {"id": 1, "error": "release_unavailable"})
        self.assertEqual(self.call("capture_turn", conn=adapter, **turn), {"id": 1, "error": "release_unavailable"})
        self.assertEqual(len(self.sql(entries, {"t": self.tenant})), len(accounted) + len(calls) + 2 + input_refusals)
        self.assertEqual((self.sql(effects, {"t": self.tenant}), self.inst.logged.log.head), (before, head))


class ProcessFixture:
    """The process is started once per phase. Readiness comes from upmsd's own notification."""
    daemon_program = "-m", "upms.daemon"

    def child_env(self):
        # The fixture site also runs the S-9 write tap when armed.
        path = os.pathsep.join((os.environ["UPMS_FIXTURE_SITE"], SOURCE))
        return {**os.environ, "PYTHONPATH": path, "UPMS_TEST_SIZER": "stand-in", "PYTHONDONTWRITEBYTECODE": "1"}

    @contextmanager
    def index_worker(self, *options, failpoint=None, stderr=subprocess.PIPE):
        """`upms-worker`, held at the failpoint when one is named. It is killed at the end if it still runs."""
        env = {**self.child_env(), **({"UPMS_TEST_FAILPOINTS": failpoint + "=hold"} if failpoint else {})}
        process = subprocess.Popen([sys.executable, "-m", "upms.worker", "--config", str(self.path), *options],
                                   stdout=subprocess.DEVNULL, stderr=stderr, env=env, bufsize=0)
        try:
            yield process
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(20)
            if process.stderr is not None:
                process.stderr.close()

    def start(self, *, serving=False):
        """``upmsd``, until it serves. A restore that still waits is as good, unless ``serving``."""
        self.proc = subprocess.Popen([sys.executable, *self.daemon_program, "--config", str(self.path)],
                                     stderr=subprocess.PIPE, env=self.child_env(), bufsize=0, start_new_session=True)
        self.await_line(self.proc, (b"upmsd: serving",) if serving else (b"upmsd: serving", b"upmsd: restore_waiting"))

    @staticmethod
    def safe_diagnostic(line):
        if re.fullmatch(rb"upmsd: (?:startup_refused code|(?:internal_error|startup_error) kind)=[A-Za-z_]+"
                        rb"(?: (?:step|reason|copy)=[a-z_]+| site=[A-Za-z_.]+:[0-9]+)*\n", line):
            return line.decode("ascii").strip()
        return None

    def await_line(self, process, expected):
        # Patience, not a requirement: a restore needs 25 to 28 s to its last checkpoint on a busy host.
        deadline = monotonic() + 120
        diagnostic = None
        with selectors.DefaultSelector() as ready:
            ready.register(process.stderr, selectors.EVENT_READ)
            while (remaining := deadline - monotonic()) > 0 and ready.select(remaining):
                line = process.stderr.readline()
                if any(value in line for value in expected):
                    return line
                if not line:
                    break
                diagnostic = self.safe_diagnostic(line) or diagnostic
        self.fail(f"restore process did not reach its observed checkpoint "
                  f"(exit={process.poll()}, {diagnostic or 'no startup diagnostic'})")

    def stop(self):
        proc = getattr(self, "proc", None)
        if proc is not None:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(30)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(10)
            proc.stderr.close()
            self.proc = None
        if daemon.pg_running(self.product_cfg):
            daemon.pg_stop(self.product_cfg)

    def front(self, *args, input_text="", failpoint=None):
        env = self.child_env()
        if failpoint is not None:
            env["UPMS_TEST_FAILPOINTS"] = failpoint + "=fail"
        return subprocess.run([sys.executable, "-m", "upms.cli", "--config", str(self.path), *args],
                              input=input_text, capture_output=True, text=True, env=env,
                              timeout=240, start_new_session=True)

    def owner_at_a_terminal(self, *args, question, answer, before_answer, confirmation_first=False):
        """The command with a terminal for its input and its errors. The owner types the credential when asked, and
        the answer after `before_answer` was called with everything that stood on the screen before the question.
        Returns the exit status, and what the command wrote to its error stream after the credential."""
        master, terminal = os.openpty()
        process = None
        try:
            process = subprocess.Popen([sys.executable, "-m", "upms.cli", "--config", str(self.path), *args],
                                       stdin=terminal, stdout=subprocess.PIPE, stderr=terminal, env=self.child_env(),
                                       bufsize=0, start_new_session=True)

            def read_until(fd, expected):
                seen, deadline = b"", monotonic() + 60
                with selectors.DefaultSelector() as ready:
                    ready.register(fd, selectors.EVENT_READ)
                    while expected not in seen:
                        if not ready.select(max(0, deadline - monotonic())):
                            self.fail(f"the command did not ask for {expected!r} (exit={process.poll()})")
                        piece = os.read(fd, 4096)
                        if not piece:
                            self.fail("the command ended before it asked")
                        seen += piece
                return seen.decode()

            def confirm():
                before_answer(read_until(process.stdout.fileno(), question.encode()).partition(question)[0])
                os.write(master, answer.encode() + b"\n")

            if confirmation_first:
                confirm()
            read_until(master, b"Owner credential: ")
            os.write(master, credentials.read_credential(self.places().path("owner")).hex().encode() + b"\n")
            if not confirmation_first:
                confirm()
            process.stdout.read()
            status, errors = process.wait(60), b""
            with selectors.DefaultSelector() as ready:
                ready.register(master, selectors.EVENT_READ)
                while ready.select(0):
                    errors += os.read(master, 4096)
            return status, errors.decode()
        finally:
            if process is not None:
                if process.poll() is None:
                    process.kill()
                    process.wait(10)
                process.stdout.close()
            os.close(terminal)
            os.close(master)

    def places(self):
        return credentials.CredentialPlaces(self.product_cfg.owner_dir, self.product_cfg.service_dir)

    @contextmanager
    def client(self, service="cli"):
        try:
            with Client.from_places(self.product_cfg.socket, self.places(), service) as client:
                yield client
        except ConnectionError:
            # The daemon reports the exception before closing the socket. Read any
            # ready diagnostics without waiting on the still-running process.
            diagnostic = None
            with selectors.DefaultSelector() as ready:
                ready.register(self.proc.stderr, selectors.EVENT_READ)
                while ready.select(0):
                    line = self.proc.stderr.readline()
                    if not line:
                        break
                    diagnostic = self.safe_diagnostic(line) or diagnostic
            if diagnostic:
                self.fail(diagnostic)
            raise

    def authorization(self):
        return {"credential": credentials.read_credential(self.places().path("owner")).hex(), "reason": "fixture"}

    def sql_target(self, query, args=()):
        with psycopg.connect(self.product_cfg.core_conninfo(), autocommit=True) as conn:
            return conn.execute(query, args).fetchall()

    def logical_id(self, revision):
        row, = self.sql_target("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))
        return row[0]

    def result(self, output):
        self.assertEqual(output.returncode, 0, output.stderr)
        # Interactive prompts share stdout; the operation's final response is the last JSON object.
        return json.loads(output.stdout.splitlines()[-1].split(": ", 1)[-1]
                          if not output.stdout.splitlines()[-1].startswith("{") else output.stdout.splitlines()[-1])


def released(client, reply):
    right = reply.get("right_id")
    if right is None:
        envelope = json.loads(reply["envelope"])
        return envelope["error"] or envelope["result"]
    client.call("begin_send", right_id=right)
    client.call("end_send", right_id=right)
    return json.loads(reply["result"])


def loss_is_named(case, client, revision, identity, start):
    """BK-3 with Amendment 1 of D4 0.86: §14.4 step 4's sentence for the unproven interval on a coverage-producing
    read and on a separate "as held then" read, first and after another request, and not on a record made later."""
    sentence = (f"records committed after {datetime.fromisoformat(start).astimezone(timezone.utc).isoformat()} may be"
                f" missing, including deletions, restrictive controls and objections (restore {identity})")

    def lines(target):
        logical, = case.sql_target("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (target,))[0]
        for op, args in (("expand", {"revision": target}), ("get_history", {"logical_id": logical})):
            reply = client.call(op, **args)
            body = released(client, reply)
            found = body["coverage"].get("restore", []) if op == "expand" else body.get("restore_coverage", [])
            case.assertEqual([line for line in reply["content"].split("\n") if "may be missing" in line], found, op)
            yield found

    case.assertEqual(list(lines(revision)), [[sentence]] * 2)
    later = client.call("capture_direct", request_id=new_id(), text="Synthetic capture after the restore.")
    case.assertEqual(list(lines(revision)), [[sentence]] * 2)
    case.assertEqual(list(lines(later["result"]["revision_id"])), [[], []])
    return sentence


@unittest.skipUnless(UNIX and PG_BIN, "needs the real daemon and local PostgreSQL sockets")
class ArchiveRestoreCommands(ProcessFixture, unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory(prefix="uar-")
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.path = init(data_dir=str(self.root / "d"), config_dir=str(self.root / "c"),
                         runtime_dir=str(self.root / "r"), pg_bin=PG_BIN, quota_bytes=1 << 30,
                         allocation_bytes=4 << 30)
        self.product_cfg = config.load(self.path)
        self.addCleanup(self.stop)
        self.start()
        self.target = self.root / "archive"
        self.target.mkdir()
        self.tid = new_id()
        with self.client() as client:
            auth = self.authorization()
            offer = client.call("backup_kit", **auth)["kit"]
            kit = archive.Kit.parse(offer)
            client.call("backup_config_set", **auth, expected_revision=0, request_id=new_id(),
                        targets=[{"target_id": self.tid, "class": "local", "policy": "dated",
                                  "locator": {"path": str(self.target)}}], confirmation=backup.confirmation_code(kit))
        self.kit_file = self.root / "kit"
        archive._write_file(str(self.kit_file), kit.dumps().encode())

    def capture(self, client, text="Synthetic restore fixture."):
        return client.call("capture_direct", request_id=new_id(), text=text)["result"]["revision_id"]

    def backup(self, client):
        result = client.call("backup_run")["outcomes"]
        self.assertEqual([row["state"] for row in result], ["current"])
        return self.target / result[0]["name"]

    def undecided_archive(self, positions):
        """An archive of the running instance whose cut leaves these entries of the log without a decision."""
        cfg = self.product_cfg
        kms = LocalKeyStore(cfg.key_store, create=False)
        key = kms.get_secret(restore.LOG_KEY_SECRET)
        staging = Path(cfg.data_dir) / "archive-staging"
        staging.mkdir(mode=0o700, exist_ok=True)
        # The running instance removes work folders that no producer holds.
        with backup_work.producer(cfg.data_dir), closing(ObjectStore(cfg.objects)) as store:
            built = archive.build(
                conninfo=cfg.core_conninfo(), tenant_id=cfg.tenant, instance=cfg.tenant, store=store, kms=kms,
                log_key=key,
                log=recovery_log.RecoveryLog(key, recovery_log.FileLogCopy.open_local(cfg.local_log), None),
                recovery_public_key=archive.Kit.parse(self.kit_file.read_text()).recovery_recipient,
                staging_root=str(staging), pg_bin=cfg.pg_bin,
                admission=archive.Admission(cfg.data_dir, cfg.allocation_bytes), prefix_deadline_s=0)
            self.assertEqual(built.closure, {"closure": "undecided", "positions": positions})
            source = self.root / built.name
            shutil.copyfile(built.path, source)
        return source

    def preview(self, client, revision):
        fields = {"request_id": new_id(), "targets": [revision]}
        for _ in range(32):
            page = released(client, client.call("delete_preview", **fields))
            if "confirmation_token" in page:
                return page["confirmation_token"]
            fields["continuation_token"] = page["continuation_token"]
        self.fail("deletion preview did not complete")

    def unresolved_copies(self, client, deletion_id):
        fields, identities = {"deletion_id": deletion_id}, []
        for _ in range(32):
            page = released(client, client.call("deletion_status", **fields))
            identities.extend(page["unresolved_copies"])
            if page["continuation_token"] is None:
                return identities
            fields["continuation_token"] = page["continuation_token"]
        self.fail("deletion status did not complete")

    def archive_command(self, source, *extra, input_text="", failpoint=None):
        return self.front("restore", *extra, "--archive", str(source), "--kit", str(self.kit_file),
                          input_text=input_text, failpoint=failpoint)

    def test_BK1_BK11e_T156_live_archive_is_first_and_new_credentials_gate_reading(self):
        with self.client() as client:
            revision = self.capture(client)
            logical = self.logical_id(revision)
            history = released(client, client.call("get_history", logical_id=logical, detail="index"))
            self.assertIn("snapshot", history)
            token = history["snapshot"]
            confirmed = released(client, client.call("get_history", logical_id=logical, detail="index",
                                                       min_position=token))
            self.assertEqual(confirmed["logical_id"], logical)
            source = self.backup(client)
            self.capture(client, "Post-cut synthetic fixture.")
        old = {p: credentials.read_credential(self.places().path(p)) for p in self.places().places()}
        denied = self.archive_command(source, "--reason", "fixture", input_text="yes\n" + "00" * 32 + "\n")
        self.assertNotEqual(denied.returncode, 0)
        with self.client() as client:
            self.assertIn("configured", client.call("ping"))
        self.assertFalse((Path(self.product_cfg.owner_dir) / "restore-archives").exists())
        restored = self.result(self.archive_command(source, "--reason", "fixture",
                                                    input_text="yes\n" + old["owner"].hex() + "\nyes\n"))
        self.assertEqual(restored["state"], "replaying")
        local_archive = Path(self.product_cfg.owner_dir) / "restore-archives" / restored["local_archive"]["name"]
        self.assertTrue(local_archive.is_file())
        self.stop()
        self.start()
        with self.assertRaises(UpmsError) as error:
            with Client(self.product_cfg.socket, old["owner"], old["cli"]):
                pass
        self.assertEqual(error.exception.code, "unauthenticated")
        self.assertTrue(all(old[p] != credentials.read_credential(self.places().path(p)) for p in old))
        with self.client("mcp") as client:
            client.call("session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
            page = released(client, client.call("expand", revision=revision, detail="full"))
            self.assertEqual(page["coverage"]["execution"]["tiers"]["E0"], "available")
            self.assertEqual(page["coverage"]["execution"]["tiers"]["E1"], "unavailable")
            self.assertEqual(page["coverage"]["execution"]["tiers"]["A"], "unavailable")
            self.assertTrue(page["coverage"]["restore"])
        with self.client() as client:
            status = client.call("status")
            self.assertIn("credentials replaced", status["restore_lines"][-1])
            stale = released(client, client.call("get_history", logical_id=logical, detail="index",
                                                 min_position=token))
            self.assertEqual(stale["error"], "position_unsatisfied")
            history = released(client, client.call("get_history", logical_id=logical, detail="index"))
            self.assertTrue(history["restore_coverage"])
        self.assertEqual(self.sql_target("SELECT fault_class, proof FROM canonical.restore_record"),
                         [("corruption", "proven")])

    def test_p81_a_restore_from_a_folder_goes_on_with_its_newest_archive(self):
        """D4 §14.5, Discovery (F-CC-04): one confirmation, and then the ordinary restore of the archive found."""
        with self.client() as client:
            self.capture(client)
            self.backup(client)
            late = self.capture(client, "Only the newer archive has this.")
            newest = self.backup(client)
        old = credentials.read_credential(self.places().path("owner")).hex()
        output = self.archive_command(self.target, "--reason", "fixture", input_text="yes\n" + old + "\nyes\n")
        self.assertEqual(self.result(output)["state"], "replaying")
        found, offered = (json.loads(line) for line in output.stdout.splitlines()[:2])
        self.assertEqual(found, {"archive": str(newest), "rejected": {}})
        self.assertIn("cut", offered)
        self.stop()
        self.start()
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.event WHERE revision_id = %s", (late,)), [(1,)])

    def test_BK1_BK11e_stopped_instance_requires_live_owner_and_verified_archive(self):
        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
            post_cut = self.capture(client)
        (post_position,), = self.sql_target("SELECT commit_position FROM canonical.record WHERE revision_id = %s",
                                            (post_cut,))
        old = self.authorization()["credential"]
        guard_root = Path(self.product_cfg.owner_dir) / "restore-archives"
        self.stop()
        args = ("--fault-class", "corruption", "--reason", "fixture")
        denied = self.archive_command(source, *args, input_text="yes\n" + "00" * 32 + "\n")
        self.assertNotEqual(denied.returncode, 0)
        self.assertIn("forbidden", denied.stderr)
        self.assertFalse(guard_root.exists())
        self.assertFalse(daemon.pg_running(self.product_cfg))

        # An unreadable cluster cannot verify the credential or produce its guard archive.
        pg_data = Path(self.product_cfg.pg_data)
        held = self.root / "held-pg"
        pg_data.rename(held)
        try:
            corrupt = self.archive_command(source, *args, input_text="yes\n" + old + "\nyes\n")
            self.assertNotEqual(corrupt.returncode, 0)
            self.assertIn("reason=live_instance_unreadable", corrupt.stderr)
            self.assertFalse(guard_root.exists())
            self.assertTrue(Path(self.product_cfg.key_store).is_file())
        finally:
            held.rename(pg_data)
        restored = self.result(self.archive_command(source, *args, input_text="yes\n" + old + "\nyes\n"))
        guarded = guard_root / restored["local_archive"]["name"]
        self.assertGreaterEqual(restored["local_archive"]["cut"], post_position)
        self.assertTrue(guarded.is_file())
        self.assertTrue(self.result(self.archive_command(guarded, "test"))["ok"])
        self.start()
        self.assertEqual(self.sql_target("SELECT 1 FROM canonical.record WHERE revision_id = %s", (post_cut,)), [])

    def test_BK5_BK1_crashed_staging_is_custody_until_startup_sweeps_it(self):
        with self.client() as client:
            revision = self.capture(client)
            source = self.backup(client)
            receipt = released(client, client.call("delete_confirm", request_id=new_id(),
                                                  confirmation_token=self.preview(client, revision)))
        self.assertIn("deletion_id", receipt)
        proof = self.authorization()["credential"]
        self.stop()
        command = [sys.executable, "-m", "upms.daemon", "--config", str(self.path), "--restore-job",
                   "--archive", str(source), "--kit", str(self.kit_file), "--reason", "fixture"]
        env = {**self.child_env(), "UPMS_TEST_FAILPOINTS": "restore.before_exchange=hold"}
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE, env=env, bufsize=0, start_new_session=True) as job:
            try:
                job.stdin.write(("yes\n" + proof + "\nyes\n").encode())
                job.stdin.close()
                self.await_line(job, (b"failpoint name=restore.before_exchange",))
            finally:
                if job.poll() is None:
                    job.kill()
                job.wait(10)
        data = Path(self.product_cfg.data_dir)
        self.assertTrue(restore_command._staging_dirs(data))
        offer_root = restore_command._test_root(data)
        self.assertTrue(restore_command._test_jobs(offer_root))
        self.addCleanup(restore_command.sweep_staging, self.product_cfg)
        self.assertTrue(restore_command.restore_custody(data))
        self.start()
        self.assertEqual(restore_command._staging_dirs(data), [])
        self.assertEqual(restore_command._test_jobs(offer_root), [])
        with self.client() as client:
            self.assertNotIn("restore_custody", client.call("status")["protection"])

    def test_BK5_BK11g_crashed_test_restore_holds_deletion_until_swept(self):
        from upms.capture import parse_payload_ref
        from upms.objectstore import ObjectStore
        from upms.refsize import StandInTokens

        # Run the serving instance without timer threads so the archive and
        # purge scheduler steps can be driven at exact fixture boundaries.
        self.stop()
        self.addCleanup(restore_command.sweep_test_jobs, self.product_cfg)
        daemon.pg_start(self.product_cfg)
        instance = daemon.Instance(self.product_cfg, sizer=StandInTokens())
        server = daemon.Daemon(instance)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        try:
            instance.start()
            instance.committer.disk.refresh()
            server.bind()
            with patch.object(server, "start_workers", server.recheck_configuration):
                thread.start()
                with Client.from_places(self.product_cfg.socket, self.places(), "cli") as client:
                    revision = self.capture(client)
                    # A readable survivor keeps this explicit deletion off the bulk schedule.
                    self.capture(client, "Synthetic survivor fixture.")
                    (payload,), = self.sql_target("SELECT payload_ref FROM canonical.event WHERE revision_id = %s",
                                                  (revision,))
                    source = self.backup(client)
                    env = {**self.child_env(), "UPMS_TEST_FAILPOINTS": "restore.after_load=hold"}
                    # Use the launcher’s short spelling of the same fixture path for the PG socket.
                    program = """\
from pathlib import Path
import os, runpy, tempfile
original = tempfile.TemporaryDirectory
def temporary_directory(*args, **kwargs):
    if kwargs.get("prefix") == "ur-" and kwargs.get("dir"):
        temp = Path(os.environ["TMPDIR"])
        kwargs["dir"] = temp / Path(kwargs["dir"]).relative_to(temp.resolve())
    return original(*args, **kwargs)
tempfile.TemporaryDirectory = temporary_directory
runpy.run_module("upms.daemon", run_name="__main__")
"""
                    command = [sys.executable, "-c", program, "--config", str(self.path),
                               "--restore-job", "--test", "--archive", str(source), "--kit", str(self.kit_file)]
                    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                          stderr=subprocess.PIPE, env=env, bufsize=0, start_new_session=True) as job:
                        try:
                            self.await_line(job, (b"failpoint name=restore.after_load",))
                            root = restore_command._test_root(Path(self.product_cfg.data_dir))
                            scratch, = root.glob("job-*/data")
                            self.assertTrue((scratch / "keys" / "kms.json").is_file())
                            with closing(ObjectStore(str(scratch / "objects"))) as objects:
                                self.assertTrue(objects.exists(parse_payload_ref(payload)[0]))

                            receipt = released(client, client.call("delete_confirm", request_id=new_id(),
                                                                  confirmation_token=self.preview(client, revision)))
                            self.assertEqual(receipt["status"], "serving_blocked")
                            identity = receipt["deletion_id"]
                            # Remove verified ordinary archives to isolate the scratch hold.
                            writer = instance.archives.writer()
                            target = backup.LocalTarget(self.tid, str(self.target))
                            for copy in writer.copies(self.tid):
                                target.delete(copy["name"])
                                self.assertNotIn(copy["name"], target.names())
                                writer._transition(copy, "removed", may_exist=False, claimed=[],
                                                   exit_basis="verified_removal")
                            for _ in range(8):
                                instance.purge.tick()
                            page = released(client, client.call("deletion_status", deletion_id=identity))
                            self.assertEqual(page["recorded_state"], "purged_live")
                            self.assertEqual(page["reason"], "backup_work_busy")
                            self.assertTrue(page["copies_may_exist"])
                            self.assertTrue(scratch.is_dir())
                        finally:
                            if job.poll() is None:
                                os.killpg(job.pid, signal.SIGKILL)
                            job.wait(15)

                    self.assertTrue(scratch.is_dir())
                    deadline = monotonic() + 10
                    while True:
                        instance.purge.tick()
                        page = released(client, client.call("deletion_status", deletion_id=identity))
                        if page["recorded_state"] != "purged_live" or monotonic() >= deadline:
                            break
                        sleep(0.05)
                    self.assertEqual(page["recorded_state"], "managed_complete", page.get("reason"))
                    self.assertFalse(scratch.parent.exists())
                    self.assertFalse(page["copies_may_exist"])
        finally:
            server.shutdown()
            if thread.ident is not None:
                thread.join(10)
            instance.close()
            instance.store.close()
            daemon.pg_stop(self.product_cfg)

    def test_BK11g_test_restore_loads_keys_replays_and_preserves_live_secrets(self):
        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
        before = {p: Path(self.places().path(p)).read_bytes() for p in self.places().places()}
        root = Path(self.product_cfg.data_dir).with_name(".d.restore-tests")

        def stop_scratch():
            for orphan in root.glob("job-*/data"):
                daemon.pg_stop(replace(self.product_cfg, data_dir=str(orphan)))

        self.addCleanup(stop_scratch)
        env = {**self.child_env(), "UPMS_TEST_FAILPOINTS": "restore.mid_load=hold"}
        job = subprocess.Popen([sys.executable, "-m", "upms.cli", "--config", str(self.path), "restore", "test",
                                "--archive", str(source), "--kit", str(self.kit_file)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               env=env, bufsize=0, start_new_session=True)
        try:
            self.await_line(job, (b"name=restore.mid_load",))
            scratch, = list(root.glob("job-*/data"))
            self.assertTrue((scratch / "keys" / "kms.json").is_file())
            self.assertEqual(len(list((scratch / "restore-owner").glob("*.pending-*"))), 1)
            self.assertTrue(all(before[p] == Path(self.places().path(p)).read_bytes() for p in before))
            self.assertFalse(any(path
                                 for directory in (self.places().owner_dir, self.places().service_dir)
                                 for path in Path(directory).glob("*.pending-*")))
            with self.client() as client:
                self.assertTrue(client.call("ping")["configured"])
            # A second process starts and tries to sweep while the restore job
            # is still stopped at its failpoint with the scratch lock held.
            self.stop()
            self.start()
            self.assertTrue((scratch / "keys" / "kms.json").is_file())
            self.assertIsNone(job.poll())
            with self.client() as client:
                self.assertEqual(client.call("status")["protection"]["restore_custody"],
                                 [{"kind": "test_restore", "state": "unknown_custody"}])
        finally:
            if job.poll() is None:
                os.killpg(job.pid, signal.SIGKILL)
            job.wait(15)
            job.stderr.close()
        scratch = self.archive_command(source, "test")
        self.assertNotIn(P64_WARNING, scratch.stdout)
        report = self.result(scratch)
        self.assertTrue(report["ok"])
        self.assertGreater(report["replay"]["applied"], 0)
        self.assertNotIn("replacements_not_recovered", report["replay"])
        self.assertTrue(all(before[p] == Path(self.places().path(p)).read_bytes() for p in before))
        with self.client() as client:
            self.assertTrue(client.call("ping")["configured"])
        self.assertEqual([item.name for item in root.iterdir()], ["lock"])
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.unresolved_copy"), [(0,)])

    def test_BK5_I155_returning_copy_must_authenticate_before_current(self):
        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
            original = self.root / "away"
            self.target.rename(original)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "unreachable")
            self.target.mkdir()
            data = bytearray((original / source.name).read_bytes())
            data[len(data) // 2] ^= 1
            source.write_bytes(data)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "unreachable")
            os.replace(original / source.name, source)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "current")

    @unittest.skipUnless(shutil.which("rclone"), "needs F-REMOTE's local rclone backend")
    def test_BK5_BK1_verified_remote_return_and_remote_scratch_read(self):
        conf = Path(self.product_cfg.owner_dir) / "backup" / "rclone.conf"
        archive._write_file(str(conf), b"[fixture]\ntype = local\n")
        remote = self.root / "remote"
        remote.mkdir()
        identity = new_id()
        with self.client() as client:
            self.capture(client)
            client.call("backup_config_set", **self.authorization(), request_id=new_id(),
                        targets=[{"target_id": identity, "class": "remote", "policy": "dated",
                                  "locator": {"remote": "fixture", "path": str(remote), "backend": "local"}}])
            published, = client.call("backup_run", target=identity)["outcomes"]
            self.assertEqual(published["state"], "current")
            away = remote.with_name("away")
            remote.rename(away)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "unreachable")
            away.rename(remote)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "current")
        _, stale = backup._snapshot_config(str(conf), self.product_cfg.tenant + "-restore")
        self.assertTrue(Path(stale).is_dir())
        published_input = remote / published["name"]
        input_digest = backup._sha256(published_input)
        report = self.result(self.archive_command(f"fixture:{published_input}", "test"))
        self.assertTrue(report["ok"])
        self.assertEqual(backup._sha256(published_input), input_digest)
        self.assertFalse(Path(stale).exists())

    def test_BK5_I154_only_pre_restore_units_and_keys_have_restore_holds(self):
        with self.client() as client:
            previous = self.capture(client)
            source = self.backup(client)
        output = self.archive_command(source, "--reason", "fixture",
                                      input_text="yes\n" + self.authorization()["credential"] + "\nyes\n")
        rid = self.result(output)["restore_id"]
        self.stop()
        self.start()
        deletions = {}
        with self.client() as client:
            new = self.capture(client)
            # Simulate lost-host clock skew in both directions without changing commit order.
            with psycopg.connect(self.product_cfg.super_conninfo(getpass.getuser()), autocommit=True) as admin:
                for revision, hours in ((previous, 24), (new, -24)):
                    admin.execute("UPDATE canonical.record SET committed_at = committed_at + %s * interval '1 hour'"
                                  " WHERE revision_id = %s", (hours, revision))
                    admin.execute("UPDATE canonical.key_inventory SET committed_at = committed_at + %s * interval '1 hour'"
                                  " WHERE subject_ref = %s AND key_kind = 'unit_data'", (hours, revision))
            for revision, expected in ((previous, [rid]), (new, [])):
                receipt = released(client, client.call("delete_confirm", request_id=new_id(),
                                                      confirmation_token=self.preview(client, revision)))
                self.assertEqual(self.unresolved_copies(client, receipt["deletion_id"]), expected)
                deletions[revision] = receipt["deletion_id"]
        from upms import keys

        with psycopg.connect(self.product_cfg.core_conninfo(), autocommit=True) as conn:
            for revision, expected in ((previous, True), (new, False)):
                key, version = conn.execute("SELECT key_id, key_version FROM canonical.key_inventory"
                                            " WHERE subject_ref = %s AND key_kind = 'unit_data'", (revision,)).fetchone()
                copies = keys.inventory_copies(conn, self.product_cfg.tenant, key, version)
                self.assertEqual(any(c["kind"] == "unresolved_copy" and c["restore_id"] == rid for c in copies),
                                 expected)
        name = archive.archive_name(self.product_cfg.tenant, datetime.now(timezone.utc), archive.new_archive_id())
        shutil.copyfile(source, self.target / name)  # an inventory-lost name has no verified provenance
        with self.client() as client:
            response = client.call("backup_reconcile", **self.authorization(), restore_id=rid, targets=[self.tid])
            self.assertEqual(response["state"], "reconciled")
            for revision, expected in ((previous, True), (new, False)):
                fields, copies = {"deletion_id": deletions[revision]}, []
                for _ in range(32):
                    page = released(client, client.call("deletion_status", **fields))
                    copies.extend(page["backups"])
                    if page["continuation_token"] is None:
                        break
                    fields["continuation_token"] = page["continuation_token"]
                else:
                    self.fail("deletion status did not complete")
                self.assertEqual(any(c["kind"] == "archive_residual" and c.get("name") == name for c in copies), expected)

    def test_RL1l_committed_confirmation_retry_matches_old_digest_and_returns_receipt(self):
        with self.client() as client:
            victim = self.capture(client)
            source = self.backup(client)
            token = self.preview(client, victim)
            request = new_id()
            original = released(client, client.call("delete_confirm", request_id=request, confirmation_token=token))
        output = self.archive_command(source, "--reason", "fixture",
                                      input_text="yes\n" + self.authorization()["credential"] + "\nyes\n")
        rid = self.result(output)["restore_id"]
        self.stop()
        self.start()
        with self.client() as client:
            retry = released(client, client.call("delete_confirm", request_id=request, confirmation_token=token))
            self.assertEqual(retry["result_missing_since_restore"], rid)
            self.assertIn(original["deletion_id"], retry["created"])
            other = released(client, client.call("delete_confirm", request_id=request, confirmation_token="wrong"))
            self.assertEqual(other["error"], "idempotency_conflict")
            fresh = released(client, client.call("delete_confirm", request_id=new_id(), confirmation_token=token))
            self.assertEqual(fresh["error"], "position_unsatisfied")
        self.assertEqual(self.sql_target("SELECT deletion_id FROM canonical.deletion"), [(original["deletion_id"],)])

    def test_T04_old_backup_with_retained_revision_preserves_only_exact_retained_bytes(self):
        with self.client() as client:
            original = self.capture(client, "Aésecret🙂Z")
            result = released(client, client.call("redact", request_id=new_id(), event_revision=original,
                                                  remove_spans=[{"byte_start": 3, "byte_end": 9}]))
            replacement = result["revision_id"]
            source = self.backup(client)
            self.capture(client)
        old = self.authorization()["credential"]
        self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + old + "\nyes\n"))
        self.stop()
        self.start()
        with self.client("mcp") as client:
            client.call("session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
            missing = released(client, client.call("expand", revision=original, detail="full"))
            self.assertEqual(missing["error"], "not_found_or_unauthorized")
            reply = client.call("expand", revision=replacement, detail="full")
            self.assertIn("Aé🙂Z", reply["content"])
            self.assertNotIn("secret", reply["content"])
            released(client, reply)


    def test_BK1_X12_proven_pre_redaction_cut_purges_original_and_labels_missing_replacement(self):
        from upms.objectstore import ObjectStore
        from upms.reads import parse_payload_ref

        with self.client() as client:
            original = self.capture(client, "Aésecret🙂Z")
            logical = self.logical_id(original)
            (payload,), = self.sql_target("SELECT payload_ref FROM canonical.event WHERE revision_id = %s",
                                          (original,))
            source = self.backup(client)
            redaction = released(client, client.call("redact", request_id=new_id(), event_revision=original,
                                                     remove_spans=[{"byte_start": 3, "byte_end": 9}]))
            replacement, control = redaction["revision_id"], redaction["control_id"]
            later = self.backup(client)
        (position,), = self.sql_target("SELECT log_position FROM canonical.idempotency WHERE operation = 'redaction'")
        kit = archive.Kit.parse(self.kit_file.read_text())

        def expect_offer(output, verified):
            self.assertEqual(output.stdout.count(P64_WARNING), 1)
            offer = {k: verified.manifest[k] for k in ("archive_id", "cut", "cut_at", "created_at")}
            self.assertEqual(json.loads(output.stdout.splitlines()[0]), offer)

        with tempfile.TemporaryDirectory(dir=self.root) as work:
            donor = archive.validate(str(later), kit, os.path.join(work, "later"), pg_bin=PG_BIN)
            self.assertIn(f"payloads/{replacement}", donor.manifest["parts"])
            declined = self.archive_command(later)
            expect_offer(declined, donor)
            self.assertEqual(self.result(declined), {"state": "not_confirmed"})
            selected = archive.validate(str(source), kit, os.path.join(work, "selected"), pg_bin=PG_BIN)
        proof = self.authorization()["credential"]
        command = self.archive_command(source, "--reason", "fixture", input_text="yes\n" + proof + "\nyes\n")
        expect_offer(command, selected)
        staged = self.result(command)
        self.assertNotIn("replacements_not_recovered", staged)
        self.assertNotIn(replacement, command.stdout)
        self.stop()
        # Stop before the daemon can begin serving or run the background purge.
        with patch.dict(os.environ, {"UPMS_TEST_FAILPOINTS": "restore.after_purge=hold"}):
            self.proc = subprocess.Popen([sys.executable, "-m", "upms.daemon", "--config", str(self.path)],
                                         stderr=subprocess.PIPE, env=self.child_env(), bufsize=0,
                                         start_new_session=True)
            self.await_line(self.proc, (b"failpoint name=restore.after_purge",))
            objects = ObjectStore(self.product_cfg.objects)
            try:
                self.assertFalse(objects.exists(parse_payload_ref(payload)[0]))
            finally:
                objects.close()
                self.proc.kill()
                self.proc.wait(10)
        self.stop()
        self.start()
        with self.client("mcp") as client:
            client.call("session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
            missing = released(client, client.call("expand", revision=original, detail="full"))
            self.assertEqual(missing["error"], "not_found_or_unauthorized")
        rid = staged["restore_id"]
        gap = {"position": position, "ref": replacement, "control": control}
        self.assertEqual(self.sql_target("SELECT 1 FROM canonical.record WHERE revision_id = %s", (replacement,)), [],
                         "the unselected archive supplied the replacement")
        self.assertEqual(self.sql_target("SELECT proof, missing_references, replacements_not_recovered"
                                         " FROM canonical.restore_record WHERE restore_id = %s", (rid,)),
                         [("proven", [], [gap])])
        deadline = monotonic() + 40
        while self.sql_target("SELECT purged_position IS NULL FROM canonical.deletion WHERE deletion_id = %s",
                              (control,)) == [(True,)]:
            self.assertLess(monotonic(), deadline, "redaction purge bookkeeping did not settle")
            sleep(0.1)

        def view(client):
            fields = {"logical_id": logical, "detail": "index"}
            pages, statuses, texts = [], [], []
            for _ in range(32):
                reply = client.call("get_history", **fields)
                page = released(client, reply)
                self.assertIn("revisions", page)
                pages.append({key: value for key, value in page.items()
                              if key not in ("snapshot", "release_record_ref", "continuation_token")})
                texts.append(reply["content"])
                envelope = json.loads(reply["envelope"])
                statuses.append(envelope["status"])
                if not envelope["next_calls"]:
                    return pages, statuses, texts
                fields = envelope["next_calls"][0]["args"]
            self.fail("history did not complete")

        def labels(pages):
            return [control.get("replacement") for page in pages for row in page["revisions"]
                    for control in row["controls"]]

        def record(client, *, lost=(), unchecked=()):
            from psycopg.types.json import Jsonb

            self.sql_target("UPDATE canonical.restore_record SET missing_references = %s,"
                            " replacements_not_recovered = %s WHERE restore_id = %s RETURNING restore_id",
                            (Jsonb(list(lost)), Jsonb(list(unchecked)), rid))
            status = client.call("status")
            return view(client), {name: value for name, value in status.items() if name.startswith("restore_")}

        with self.client() as client:
            self.assertIn(f"cleaned text not recovered at restore {rid}", labels(view(client)[0]))
            absent = record(client)
            hidden = dict(gap, restriction_tags=["fixture-denies-unknown-tag"])
            self.assertEqual(record(client, unchecked=[hidden]), absent)
            self.assertEqual(record(client, lost=[hidden]), absent)
            # A typed loss record exercises projection only. This fixture does not prove
            # that every copy was lost, and is not evidence for the loss classifier.
            shown, status = record(client, lost=[gap])
            self.assertIn(f"cleaned text missing since restore {rid}", labels(shown[0]))
            self.assertEqual(status, absent[1])


class ServedProcess(ProcessFixture):
    """A running upmsd whose scope admits the language and embedding processors."""
    capture, preview = ArchiveRestoreCommands.capture, ArchiveRestoreCommands.preview
    armed = None

    def setUp(self):
        ArchiveRestoreCommands.setUp(self)
        self.stop()
        path = Path(self.path)
        path.write_text(f"embedding_model_dir = {json.dumps(MODEL_DIR)}\n" + path.read_text())
        self.product_cfg = config.load(self.path)
        self.start()
        with self.client() as owner:
            applied = owner.call("config_apply", request_id=new_id(), digest=self.product_cfg.digest)
            self.assertEqual(applied["outcome"], "committed")
            (scope, version, quota, grant), = self.sql_target(
                "SELECT scope_id,revision_no,quota_bytes,default_session_grant FROM canonical.scope_config"
                " ORDER BY revision_no DESC LIMIT 1")
            update = owner.call("set_scope_config", request_id=new_id(), scope_id=scope,
                                expected_revision=version, quota_bytes=quota, default_session_grant=grant,
                                eligible_processors=["upms.lang", embedding.PROCESSOR])
            self.assertEqual(update["outcome"], "committed")

    def child_env(self):
        env = super().child_env()
        if self.armed is not None:
            env["UPMS_TEST_FAILPOINTS"] = f"{self.armed}=hold"
        return env

    def restart(self, armed):
        self.stop()
        self.armed = armed
        self.start()

    def worker(self, scope, tier="A", *, observe="", trace=None):
        program = """
import sys
from upms import config, credentials, embedding, objectstore
from upms.client import IndexClient
from upms.process import disable_dumps
from upms.worker import Worker
disable_dumps()
settings = config.load(sys.argv[1])
places = credentials.CredentialPlaces(settings.owner_dir, settings.service_dir)
store = objectstore.ObjectStore(settings.objects)
try:
    with IndexClient(settings.socket, places) as client:
        segment = Worker(settings.tenant, settings.worker_conninfo(), store, client,
                         admit_staging=True, model=embedding.LocalModel(settings.embedding_model_dir)
                         ).build(sys.argv[2], "append", tier=sys.argv[3])
        if segment is None:
            raise SystemExit(1)
finally:
    store.close()
"""
        if observe:
            program = program.replace("disable_dumps()\n", "disable_dumps()\n" + observe)
        return subprocess.Popen([sys.executable, "-c", program, str(self.path), scope, tier, str(trace)],
                                env=self.child_env(), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


@unittest.skipUnless(UNIX and PG_BIN, "needs separate local log, standby, and daemon endpoints")
class ReplicaRecoveryCommands(ProcessFixture, ReplicaDeletionFixture):
    def setUp(self):
        super().setUp()
        self.path = Path(self.root) / "restore.toml"
        settings = self.cfg.settings()
        raw = config.render(tenant=settings["tenant"], data_dir=settings["data_dir"],
                            socket=settings["socket"], pg_socket_dir=settings["pg_socket_dir"],
                            pg_bin=settings["pg_bin"], database=self.dbname, owner_dir=settings["owner_dir"],
                            service_dir=settings["service_dir"], binding=self.cfg.binding, allocation_bytes=4 << 30)
        self.path.write_bytes(raw)
        self.product_cfg = config.parse(raw)
        applied = config.apply(self.inst.committer, self.product_cfg, owner=self.ids["owner"],
                               transmitter=self.ids["services"]["cli"], request_id=new_id())
        self.assertEqual(applied.outcome, "committed")
        self.cfg = self.product_cfg
        self.addCleanup(self.stop)

    def make_archive(self):
        target = Path(self.root) / "source-archives"
        target.mkdir()
        identity = new_id()
        auth = self.authorization()
        kit = archive.Kit.parse(self.call("backup_kit", **auth)["result"]["kit"])
        expected = self.call("backup_status")["result"]["configuration"]["revision_no"]
        change = self.call("backup_config_set", **auth, expected_revision=expected, request_id=new_id(),
                           targets=[{"target_id": identity, "class": "local", "policy": "dated",
                                     "locator": {"path": str(target)}}], confirmation=backup.confirmation_code(kit))
        self.assertIn("result", change)
        result = self.call("backup_run")["result"]["outcomes"]
        self.assertEqual([row["state"] for row in result], ["current"])
        kit_file = Path(self.root) / "kit"
        archive._write_file(str(kit_file), kit.dumps().encode())
        return target / result[0]["name"], kit_file

    def lose_primary(self, *, lose_local):
        self.close_instance()
        self.primary.halt()
        if lose_local:
            shutil.rmtree(self.cfg.data_dir)

    def stage_archive(self, source, kit, *, endpoint=None):
        output = self.front("restore", "--archive", str(source), "--kit", str(kit),
                            "--replica-log", endpoint or self.service.endpoint, input_text="yes\n")
        result = self.result(output)
        self.assertEqual(result["state"], "restore_unproven")
        self.start()
        return result["restore_id"]

    def attest(self, client, rid, answer):
        offer = client.call("status")["continuity_candidate"]
        self.assertIn("mistaken attestation", offer["warning"])
        return client.call("restore_attest_continuity", **self.authorization(),
                           candidate_digest=offer["candidate_digest"], restore_id=rid, answer=answer)

    def narrow(self, expected, quota, request=None):
        scope = self.ids["scope"]
        return {"scope_id": scope, "request_id": request or new_id(), "expected_revision": expected,
                "eligible_processors": [], "quota_bytes": quota,
                "default_session_grant": {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}}

    def disable_restored_replica(self, client):
        client.call("backup_config_set", **self.authorization(), replica_enabled=False, request_id=new_id())
        self.assertFalse(client.call("backup_status")["configuration"]["replica_enabled"])


class ReplicaArchiveContinuityBase(ReplicaRecoveryCommands):
    # Each test loses the class's primary cluster, so each runs in its own class.
    def inst_kms(self):
        from upms.crypto import LocalKeyStore
        return LocalKeyStore(self.product_cfg.key_store, create=False)


class ReplicaArchiveContinuity(ReplicaArchiveContinuityBase):
    def test_BK3_iii_owner_attestation_is_durable_before_serve_and_replays(self):
        self.enable()
        retained = self.capture()["result"]["result"]["revision_id"]
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (retained,))
        source, kit = self.make_archive()
        lost = self.capture()["result"]["result"]["revision_id"]
        lost_at, = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id = %s", (lost,))
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            with self.assertRaises(UpmsError) as error:
                client.call("capture_direct", request_id=new_id(), text="closed fixture")
            self.assertEqual(error.exception.code, "restore_unproven")
            candidate = client.call("status")["continuity_candidate"]
            with self.assertRaises(UpmsError) as error:
                client.call("restore_attest_continuity", credential="00" * 32, reason="fixture", restore_id=rid,
                            candidate_digest=candidate["candidate_digest"], answer="yes")
            self.assertEqual(error.exception.code, "forbidden")
            opened = self.attest(client, rid, "yes")
            self.assertEqual(opened["proof"], "proven")
            gap = client.call("status")["restore_coverage"]
            self.assertEqual(len(gap), 1)
            self.assertIn(rid, gap[0])
            self.assertTrue(gap[0].startswith("records committed after "), gap)
            self.assertTrue(gap[0].endswith(f" may be missing; gap end unknown (restore {rid})"), gap)
            key = self.inst_kms().get_secret(restore.LOG_KEY_SECRET)
            local = Path(self.product_cfg.local_log).read_bytes()
            self.assertTrue(local == b"".join(self.service.server.copy.frames()))
            entries = restore._chain(key, local, torn_tail_allowed=False)
            restore_owned = [e for e in entries if e.body.get("replayable_state", {}).get("restore_id") == rid]
            self.assertEqual([e.body["kind"] for e in restore_owned], ["attestation", "restore"])
            self.assertTrue(all(any(d.body.get("decides") == e.position and d.body["kind"] == "commit"
                                    for d in entries) for e in restore_owned))
            self.disable_restored_replica(client)
            history = released(client, client.call("get_history", logical_id=logical[0], detail="index"))
            self.assertEqual(history["restore_coverage"], gap)
            view = released(client, client.call("get_overview", level="L1"))
            self.assertEqual(view["restore_coverage"], gap)
        with self.client("mcp") as client:
            client.call("session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
            page = released(client, client.call("expand", revision=retained, detail="full"))
            self.assertEqual(page["coverage"]["restore"], gap)
            absent = released(client, client.call("expand", revision=lost))
            self.assertEqual(absent["error"], "not_found_or_unauthorized")
        (interval,), = self.sql_target("SELECT gap_interval FROM canonical.restore_record WHERE restore_id = %s", (rid,))
        self.assertLess(interval.lower, lost_at[0])
        self.assertIsNone(interval.upper)
        self.assertEqual(self.sql_target("SELECT basis->>'attestation', basis->'markers' FROM canonical.restore_continuity"
                                         " WHERE restore_id = %s", (rid,)), [("yes", [])])
        frames = Path(self.product_cfg.local_log).read_bytes()
        kms = self.inst_kms()
        chain = restore._chain(kms.get_secret(restore.LOG_KEY_SECRET), frames, torn_tail_allowed=False)
        attempts = [e.body for e in chain if e.body["kind"] == "attestation"
                    and e.body["replayable_state"]["kind"] == "attest_continuity"]
        self.assertEqual([a["replayable_state"]["restore_id"] for a in attempts], [rid])
        self.assertEqual(attempts[0]["replayable_state"]["basis"]["position"], candidate["position"])
        self.assertNotIn("credential", json.dumps(attempts))
        self.result(self.front("restore", "--archive", str(source), "--kit", str(kit), "--reason", "fixture",
                               input_text="yes\n" + self.authorization()["credential"] + "\nyes\n"))
        self.stop()
        self.start()
        with self.client() as client:
            self.assertEqual(client.call("backup_status")["mode"], "archive")
        self.assertEqual(self.sql_target("SELECT basis->>'attestation' FROM canonical.restore_continuity"
                                         " WHERE restore_id = %s", (rid,)), [("yes",)])


class ReplicaArchiveContinuityLostAck(ReplicaArchiveContinuityBase):
    def test_BK3_iii_offsite_lost_acknowledgments_leave_restore_closed_and_retryable(self):
        self.enable()
        source, kit = self.make_archive()
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        starting_head = len(self.service.server.copy.frames())
        interrupted = []

        def lose_decision_ack():
            position = len(self.service.server.copy.frames()) - starting_head
            if position in (2, 4):
                interrupted.append(position)
                raise OSError

        self.service.after_append = lose_decision_ack
        try:
            with self.client() as client:
                offer = client.call("status")["continuity_candidate"]
                arguments = {**self.authorization(), "restore_id": rid, "answer": "yes",
                             "candidate_digest": offer["candidate_digest"]}
                # The second reply is lost after step 2: the acknowledgement no longer waits (Amendment 17, §18).
                for expected, code in ((2, "restore_unproven"), (4, "restore_incomplete")):
                    with self.assertRaises(UpmsError) as refused:
                        client.call("restore_attest_continuity", **arguments)
                    self.assertEqual(refused.exception.code, "recovery_log_unavailable")
                    request = f"continuity:{rid}:{offer['candidate_digest']}" if expected == 2 else f"restore:{rid}"
                    self.assertEqual(refused.exception.fields, {"pending": True, "request_id": request})
                    self.assertEqual(interrupted[-1], expected)
                    with self.assertRaises(UpmsError) as closed:
                        client.call("capture_direct", request_id=new_id(), text="closed fixture")
                    self.assertEqual((closed.exception.code, closed.exception.fields["restore_id"]), (code, rid))
            # The CLI's attest-continuity requires an interactive terminal for
            # re-authentication; retry the same request through the owner connection.
            with self.client() as client:
                retried = client.call("restore_attest_continuity", **arguments)
            self.assertEqual(retried["proof"], "proven")
            self.assertEqual(interrupted, [2, 4])
        finally:
            self.service.after_append = lambda: None


class ReplicaArchiveContinuityRefresh(ReplicaArchiveContinuityBase):
    def test_BK3_ii_new_marker_invalidates_the_offered_candidate_before_commit(self):
        self.enable()
        source, kit = self.make_archive()
        signing = self.kms.get_secret(archive.SIGNING_SECRET)
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            candidate = client.call("status")["continuity_candidate"]
            self.assertTrue(candidate["eligible"])
            name, raw = disable_marker.encode(self.tenant, candidate["position"],
                                              datetime.now(timezone.utc).isoformat(), signing)
            archive._write_file(str(source.parent / name), raw)
            with self.assertRaises(UpmsError) as refused:
                client.call("restore_attest_continuity", **self.authorization(), restore_id=rid, answer="yes",
                            candidate_digest=candidate["candidate_digest"])
            self.assertEqual(refused.exception.code, "revision_conflict")
            status = client.call("status")
            self.assertEqual(status["restore_unproven"]["restore_id"], rid)
            self.assertFalse(status["continuity_candidate"]["eligible"])
            self.assertNotEqual(status["continuity_candidate"]["candidate_digest"], candidate["candidate_digest"])
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.restore_continuity"), [(0,)])


class ReplicaArchiveStale(ReplicaRecoveryCommands):
    def test_BK3_ii_vi_marker_blocks_affirmation_and_vii_unknown_stays_closed(self):
        self.enable()
        held_record = self.capture()["result"]["result"]["revision_id"]
        source, kit = self.make_archive()
        self.assertIn("result", self.set_replica(False))
        self.inst.archives.publish_disable_markers()
        self.assertTrue(any(disable_marker.name_matches(p.name, self.tenant) for p in source.parent.iterdir()))
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            candidate = client.call("status")["continuity_candidate"]
            self.assertTrue(candidate["markers"])
            self.assertFalse(candidate["eligible"])
            self.assertEqual(self.attest(client, rid, "yes")["state"], "restore_unproven")
            self.assertEqual(client.call("status")["restore_unproven"]["restore_id"], rid)
        self.assertEqual(self.sql_target("SELECT basis->>'attestation' FROM canonical.restore_continuity"
                                         " WHERE restore_id = %s", (rid,)), [("yes",)])
        self.stop()
        held = source.parent.with_name("unreachable-target")
        source.parent.rename(held)
        shutil.rmtree(self.product_cfg.data_dir)
        rid = self.stage_archive(held / source.name, kit)
        with self.client() as client:
            candidate = client.call("status")["continuity_candidate"]
            self.assertTrue(candidate["unreachable"])
            self.assertEqual(self.attest(client, rid, "unknown")["state"], "restore_unproven")
            closed = client.call("status")["restore_unproven"]
            self.assertEqual(closed["restore_id"], rid)
            opened = client.call("restore_acknowledge", **self.authorization(), restore_id=rid, confirmed=True)
            self.assertEqual(opened["proof"], "unproven_acknowledged")
            # The restored settings still name the lost replica: no read before the owner takes it away (§14.3).
            client.call("backup_config_set", **self.authorization(), replica_enabled=False, request_id=new_id())
            loss_is_named(self, client, held_record, rid, closed["interval"][0])
        self.assertEqual(self.sql_target("SELECT basis->>'attestation' FROM canonical.restore_continuity"
                                         " WHERE restore_id = %s", (rid,)), [("unknown",)])


class PhysicalCutOverTheLog(ReplicaRecoveryCommands):
    """One test for each subclass: it halts the primary and leaves the pair of clusters used."""
    archive_wal = True

    def restored_over_the_log(self, typed, *options):
        """A physical cut restored over the instance's own log, with ``typed`` at the prompts."""
        self.enable()
        self.capture()
        repository = self.physical_repository()
        self.finish_physical_cut(repository)
        source, = [p for p in repository.root.iterdir() if p.is_dir()]
        self.lose_primary(lose_local=False)
        return self.front("restore", "--fault-class", "corruption", "--from", str(repository.root), "--physical-id",
                          source.name, "--kms", self.second_kms._path, *options, input_text=typed)

    def withheld(self, answer, recorded):
        report = self.result(self.restored_over_the_log(self.authorization()["credential"] + answer))
        self.assertEqual(report["state"], "restore_unproven")
        self.start()
        self.assertEqual(self.sql_target("SELECT state, log_source, continuity_candidate->'local_log'->>'answer'"
                                         " FROM upms_meta.restore_state WHERE restore_id = %s", (report["restore_id"],)),
                         [("closed_unproven", "surviving_copy", recorded)])


@unittest.skipUnless(UNIX and PG_BIN, "needs a PostgreSQL physical recovery cut")
class PhysicalCutRefusesWrongCredential(PhysicalCutOverTheLog):
    def test_BK3_physical_cut_refuses_a_wrong_credential_before_it_shows_the_log(self):
        refused = self.restored_over_the_log("00" * 32 + "\nyes\n")
        self.assertNotEqual(refused.returncode, 0)
        # The command prints the code alone for a refusal that is no recovery error (errors.restore_diagnostic).
        self.assertEqual(refused.stderr.splitlines()[-1], "upms: forbidden")
        self.assertNotIn("surviving_local_log", refused.stdout)
        self.assertIsNone(restore_command._retired(Path(self.product_cfg.data_dir)), "a refused restore replaced the instance")


@unittest.skipUnless(UNIX and PG_BIN, "needs a PostgreSQL physical recovery cut")
class PhysicalCutUnknown(PhysicalCutOverTheLog):
    def test_BK3_physical_cut_with_unknown_takes_no_proof_from_the_log(self):
        self.withheld("\nunknown\n", "unknown")


@unittest.skipUnless(UNIX and PG_BIN, "needs a PostgreSQL physical recovery cut")
class PhysicalCutNo(PhysicalCutOverTheLog):
    def test_BK3_physical_cut_with_no_takes_no_proof_from_the_log(self):
        self.withheld("\nno\n", "no")


@unittest.skipUnless(UNIX and PG_BIN, "needs a PostgreSQL physical recovery cut")
class PhysicalCutNoAnswer(PhysicalCutOverTheLog):
    def test_BK3_physical_cut_without_an_answer_takes_no_proof_from_the_log(self):
        self.withheld("\n", "none")


@unittest.skipUnless(UNIX and PG_BIN, "needs a PostgreSQL physical recovery cut")
class PhysicalCutYes(PhysicalCutOverTheLog):
    def test_BK3_physical_cut_takes_the_surviving_log_on_the_owners_yes(self):
        # The instance has a replica: without its log the replay waits, and nothing is recorded as proven.
        report = self.result(self.restored_over_the_log(
            self.authorization()["credential"] + "\nyes\n", "--replica-log", self.service.endpoint))
        self.assertEqual(report["state"], "replaying")
        self.start(serving=True)
        with self.client() as client:
            self.assertNotIn("restore_unproven", client.call("status"))
        self.assertEqual(self.sql_target("SELECT proof, log_source, continuity_candidate->'local_log'->>'answer'"
                                         " FROM upms_meta.restore_state WHERE restore_id = %s", (report["restore_id"],)),
                         [("proven", "surviving_in_place", "yes")])
        self.assertEqual(self.sql_target("SELECT restore_id, proof, continuity->'local_log'->>'answer'"
                                         " FROM canonical.restore_record"), [(report["restore_id"], "proven", "yes")])


@unittest.skipUnless(UNIX and PG_BIN, "needs a PostgreSQL physical recovery cut")
class PhysicalCorruptionCut(ReplicaRecoveryCommands):
    archive_wal = True

    def test_T13d_g_X18_earlier_physical_cut_uses_keys_and_contains_missing_outcome(self):
        self.enable()
        captured = self.capture()["result"]["result"]["revision_id"]
        original = self.capture()["result"]["result"]["revision_id"]
        self.assertIn("result", self.call("scope_key_rotate", scope=self.ids["scope"]))
        repository = self.physical_repository(archived=True)
        run, late = subprocess.run, {}

        def base_backup(command, **options):
            """Two captures after the base backup and before the cut, in two segments: only the archived log has them."""
            done = run(command, **options)
            if os.path.basename(command[0]) == "pg_basebackup":
                for _ in range(2):
                    self.sql("SELECT pg_switch_wal()")
                    marker = f"Synthetic post-base capture number {len(late)}."
                    answer = self.call("capture_direct", request_id=new_id(), text=marker)
                    late[answer["result"]["result"]["revision_id"]] = marker
            return done

        with patch.object(subprocess, "run", base_backup):
            self.finish_physical_cut(repository)
        self.assertEqual(len(late), 2)
        source, = [p for p in repository.root.iterdir() if p.is_dir()]
        redaction = self.call("redact", request_id=new_id(), event_revision=original,
                              remove_spans=[{"byte_start": 0, "byte_end": 10}])["result"]
        receipt = json.loads(redaction["envelope"])
        self.assertIsNone(receipt["error"])
        edited = receipt["result"]
        position, = self.sql("SELECT log_position FROM canonical.idempotency WHERE operation = 'redaction'")[0]
        gap = {"position": position, "ref": edited["revision_id"], "control": edited["control_id"]}
        first = self.narrow(1, 1 << 24)
        second = self.narrow(2, 1 << 23)
        self.assertEqual(self.call("set_scope_config", **first)["result"]["outcome"], "committed")
        fault = delivery.Failpoints({"replica.before_decision": "fail"})
        self.inst.replica.hook = fault.hit
        with self.assertRaises(delivery._Injected):
            self.call("set_scope_config", **second)
        self.assertEqual(fault.fired, ["replica.before_decision"])
        pending = self.inst.logged.log.head
        self.assertNotIn(pending, self.inst.logged.log.resolved())
        prior_secrets = self.authorization()
        self.lose_primary(lose_local=False)
        # A real instance has its database inside its data directory, and the restore reads the statement there.
        shutil.move(self.primary.data, self.product_cfg.pg_data)
        old_key_store = Path(self.product_cfg.key_store).read_bytes()
        args = ("restore", "--fault-class", "corruption", "--from", str(repository.root), "--physical-id",
                source.name, "--kms", self.second_kms._path, "--replica-log", self.service.endpoint)
        output = self.front(*args, input_text=self.authorization()["credential"] + "\nyes\n")
        self.assertNotIn(P64_WARNING, output.stdout)
        report = self.result(output)
        # Core §12.7: the statement of the instance that is replaced stands before the question about its log.
        shown, asked = (output.stdout.index(name) for name in ('{"protection": ', '{"surviving_local_log": '))
        self.assertLess(shown, asked)
        statement, _ = json.JSONDecoder().raw_decode(output.stdout[shown:])
        self.assertTrue(statement["protection"]["configured_replica"])
        self.assertNotIn("could not be read", output.stderr)
        retained, = restore_command._staging_dirs(Path(self.product_cfg.data_dir))
        self.assertTrue((retained / "keys" / "kms.json").read_bytes() == old_key_store)
        refused = self.front(*args)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("reason=retained_replacement", refused.stderr)
        self.assertFalse(report["credentials_replaced"])
        self.start()
        with self.client() as client:
            status = client.call("status")
            warning, = status["restore_coverage"]
            self.assertIn("may be missing; gap end unknown", warning)
            self.assertEqual(status["protection"]["restore_custody"],
                             [{"kind": "retained_instance", "state": "unknown_custody"}])
            self.assertEqual(status["restore_unresolved"][0]["position"], pending)
            self.assertTrue(client.call("backup_status")["configuration"]["replica_enabled"])
            copies = client.call("backup_inventory")["replica_copies"]
            self.assertTrue(any(c["kind"] == "payload_snapshot" and c["state"] == "current" for c in copies))
        self.assertTrue(self.authorization() == prior_secrets)
        row, = self.sql_target("SELECT gap_interval, fault_class, backup_position, log_position_applied,"
                               " unresolved_entries FROM canonical.restore_record")
        self.assertEqual(row[1], "corruption")
        self.assertIsNone(row[0].upper)
        self.assertGreater(row[2], 0)
        self.assertGreaterEqual(row[3], pending)
        self.assertEqual(row[4], [pending])
        self.assertEqual(self.sql_target("SELECT missing_references, replacements_not_recovered"
                                         " FROM canonical.restore_record"), [([], [gap])])
        self.assertEqual(self.sql_target("SELECT revision_id FROM canonical.record WHERE revision_id = %s",
                                         (gap["ref"],)), [])
        self.assertEqual(self.sql_target("SELECT max(revision_no), min(quota_bytes)"
                                         " FROM canonical.scope_config WHERE scope_id = %s", (self.ids["scope"],)),
                         [(2, 1 << 24)])
        with closing(ObjectStore(self.product_cfg.objects)) as store:
            for revision in (captured, *late):
                (ref,), = self.sql_target("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (revision,))
                unit, digest, _ = parse_payload_ref(ref)
                sealed = store.get(unit, digest)
                self.assertTrue(sealed)
                if revision in late:
                    from upms import crypto

                    cfg = self.product_cfg
                    keys = LocalKeyStore(cfg.key_store, create=False)
                    (key_id, version, wrapped, scope_key), = self.sql_target(
                        "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                        " WHERE subject_ref = %s AND key_kind = 'unit_data'", (unit,))
                    key = keys.unwrap(scope_key, bytes(wrapped), crypto.wrap_context(cfg.tenant, key_id, version, unit))
                    self.assertEqual(crypto.open_sealed(key, cfg.tenant, unit, "payload", sealed),
                                     late[revision].encode())


class RetainedPhysicalRestore(ReplicaRecoveryCommands):
    archive_wal = True

    def test_r2_linked_parent_preserves_a_previously_restored_instance(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        (payload,), = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (revision,))
        repository = self.physical_repository(archived=True)
        self.finish_physical_cut(repository)
        bundle, = [p for p in repository.root.iterdir() if p.is_dir()]
        proof = self.authorization()["credential"]
        self.lose_primary(lose_local=False)
        data = Path(self.product_cfg.data_dir).resolve()
        predecessor = data.with_name("original-fixture-data")
        data.rename(predecessor)
        args = ("restore", "--fault-class", "corruption", "--from", str(repository.root),
                "--physical-id", bundle.name, "--kms", self.second_kms._path,
                "--replica-log", self.service.endpoint)
        self.result(self.front(*args, "--credentials-from", str(predecessor / "credentials"),
                               input_text=proof + "\nyes\n"))
        self.assertFalse((data / ".restore-retired").exists())
        self.assertTrue(os.getxattr(data, "user.upms.backup-work"))
        (data / "retained-content").write_bytes(b"synthetic content of the first restore")

        alias = data.parent / "linked-parent"
        alias.symlink_to(data.parent, target_is_directory=True)
        raw = self.path.read_bytes()
        self.path.write_bytes(raw.replace(os.fsencode(self.product_cfg.data_dir), os.fsencode(alias / data.name)))
        self.product_cfg = config.load(self.path)
        self.result(self.front(*args, input_text=proof + "\nyes\n"))
        retained, = restore_command._staging_dirs(data)
        self.assertEqual((retained / "retained-content").read_bytes(), b"synthetic content of the first restore")
        from upms.capture import parse_payload_ref
        from upms.objectstore import ObjectStore

        with closing(ObjectStore(str(retained / "objects"))) as store:
            self.assertTrue(store.exists(parse_payload_ref(payload)[0]))
        self.assertFalse((data / "retained-content").exists())


class PromotedNodeLoss(ReplicaRecoveryCommands):
    def test_T13g_X18_promoted_cut_keeps_credentials_and_recovers_commit_by_outcome(self):
        self._promoted("node_loss")

    def _promoted(self, fault):
        self.enable()
        self.assertIn("result", self.capture())
        scope = self.ids["scope"]
        self.assertIn("result", self.call("scope_key_rotate", scope=scope))
        self.assertEqual(self.call("set_scope_config", **self.narrow(1, 1 << 25))["result"]["outcome"], "committed")
        fail = delivery.Failpoints({"replica.before_decision": "fail"})
        self.inst.replica.hook = fail.hit
        with self.assertRaises(delivery._Injected):
            self.call("set_scope_config", **self.narrow(2, 1 << 24))
        pending = self.inst.logged.log.head
        self.wait_standby()
        self.secondary.halt()
        self.lose_primary(lose_local=True)
        self.result(self.front("restore", "--fault-class", fault, "--from", self.secondary.data,
                               "--kms", self.second_kms._path, "--mirror", self.mirror.root,
                               "--replica-log", self.service.endpoint))
        self.start()
        with self.client() as client:
            rid = client.call("status")["restore_unproven"]["restore_id"]
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            warnings = client.call("status")["restore_coverage"]
            if fault == "site_loss":
                warning, = warnings
                self.assertIn("may be missing; gap end unknown", warning)
            else:
                self.assertEqual(warnings, [])
            self.disable_restored_replica(client)
        self.assertEqual(self.sql_target("SELECT fault_class, unresolved_entries FROM canonical.restore_record"),
                         [(fault, [])])
        self.assertEqual(self.sql_target("SELECT max(revision_no), min(quota_bytes) FROM canonical.scope_config"
                                         " WHERE scope_id = %s", (scope,)), [(3, 1 << 24)])
        self.assertEqual(self.sql_target("SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                         (pending,)), [("committed",)])


class PromotedSiteLoss(ReplicaRecoveryCommands):
    def test_X18_site_loss_promotes_survivor_and_replays_before_open(self):
        PromotedNodeLoss._promoted(self, "site_loss")


class PhysicalAppendWindow(ReplicaRecoveryCommands):
    archive_wal = True
    session_binding = "per_session"

    def test_T13f_cut_between_replica_append_and_commit_replays_acknowledged_deletion(self):
        self.enable()
        victim = self.capture()["result"]["result"]["revision_id"]
        survivor = self.capture()["result"]["result"]["revision_id"]
        corrected = self.capture()["result"]["result"]["revision_id"]
        tagged = self.capture()["result"]["result"]["revision_id"]
        scope = self.ids["scope"]
        permission = {"scope_id": scope, "expected_revision": 1,
                      "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}]}
        self.assertEqual(self.call("set_permissions", request_id=new_id(), **permission)["result"]["outcome"],
                         "committed")
        sessions = {}
        integration = {"name": "fixture", "build": "1"}
        for name in ("narrowed", "default"):
            outcome = self.call("session_open", conn=self.connection("mcp"), request_id=new_id(),
                                session_key=name, integration=integration)
            sessions[name] = outcome["result"]["result"]["session_id"]
        session_ids = list(sessions.values())
        self.assertEqual(len(set(session_ids)), 2)
        session_state = ("SELECT session_id, commit_position,"
                         " session_key_hmac IS NOT NULL AND ended_by_restore IS NULL"
                         " FROM canonical.session WHERE session_id = ANY(%s)")
        source_sessions = self.sql(session_state, (session_ids,))
        self.assertEqual({sid: open_and_keyed for sid, _, open_and_keyed in source_sessions},
                         {sid: True for sid in session_ids})
        for _ in range(24):
            self.assertIn("result", self.capture())
        preview = self.deletion_preview(victim)
        repository = self.physical_repository()
        entered, release = threading.Event(), threading.Event()
        errors, deletion = [], []

        def hook(point):
            if point == "replica.before_canonical":
                entered.set()
                if not release.wait(30):
                    raise TimeoutError("deletion cut fixture")

        def confirm():
            try:
                deletion.append(self.confirm_preview(preview))
            except BaseException as error:
                errors.append(error)

        self.inst.replica.hook = hook
        thread = threading.Thread(target=confirm)
        thread.start()
        try:
            self.assertTrue(entered.wait(15))
            position = self.inst.logged.log.head
            self.assertGreater(self.sql("SELECT last_position FROM upms_meta.tenant")[0][0], position + 16)
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                      (victim,)), [(0,)])
            self.assertEqual(len(self.inst.replica.log_copy.frames()), position)
            self.finish_physical_cut(repository)
            cut, = [p for p in repository.root.iterdir() if p.is_dir()]
        finally:
            release.set()
            thread.join(35)
        self.assertFalse(thread.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(len(deletion), 1)
        (backup_position,), = self.sql(
            "SELECT upper(covered_positions) - 1 FROM canonical.backup_inventory"
            " WHERE tenant_id = %s AND kind = 'base' AND location = %s AND state = 'current'",
            (self.tenant, f"{cut.name}/base.age"))
        for _, opened_at, _ in source_sessions:
            self.assertLessEqual(opened_at, backup_position)
        self.inst.replica.hook = lambda _: None
        permission["expected_revision"] = 2
        permission["entries"][1]["rights"] = "----"
        self.assertEqual(self.call("set_permissions", request_id=new_id(), **permission)["result"]["outcome"],
                         "committed")
        narrower = {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}
        self.assertEqual(self.call("set_session_grant", request_id=new_id(), session_id=sessions["narrowed"],
                                   expected_revision=0, grant=narrower)["result"]["outcome"], "committed")
        configuration = self.narrow(1, 1 << 28)
        configuration["default_session_grant"] = bootstrap.DEFAULT_SESSION_GRANT
        self.assertEqual(self.call("set_scope_config", **configuration)["result"]["outcome"], "committed")
        yes = self.call("restriction_tag_question", target=tagged, tag="fixture")["result"]["confirmation_token"]
        self.assertEqual(self.call("add_restriction_tag", request_id=new_id(), target=tagged,
                                   tag="fixture", confirmation_token=yes)["result"]["outcome"], "committed")
        applied = self.send("correct", request_id=new_id(), target_revision=corrected, replacement="New synthetic text.")
        replacement = json.loads(applied["envelope"])["result"]["revision_id"]
        payload, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (victim,))[0]
        from upms.capture import parse_payload_ref

        unit, _, _ = parse_payload_ref(payload)
        self.lose_primary(lose_local=False)
        report = self.result(self.front("restore", "--fault-class", "corruption", "--from", str(repository.root),
                                       "--physical-id", cut.name, "--kms", self.second_kms._path,
                                       "--replica-log", self.service.endpoint,
                                       input_text=self.authorization()["credential"] + "\nyes\n"))
        self.assertIs(report["credentials_replaced"], False)
        self.start()
        self.assertCountEqual(self.sql_target(session_state, (session_ids,)), source_sessions)
        self.assertEqual(self.sql_target("SELECT request_id FROM canonical.tombstone"
                                         " WHERE logical_or_revision_id = %s", (victim,)), [(deletion[0],)])
        self.assertEqual(self.sql_target("SELECT eligible_processors, quota_bytes FROM canonical.scope_config"
                                         " WHERE scope_id = %s AND revision_no = 2", (scope,)), [([], 1 << 28)])
        self.assertEqual(self.sql_target("SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                                         " AND revision_no = 3", (scope,)), [(permission["entries"][::-1],)])
        self.assertEqual(self.sql_target("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s",
                                         (tagged,)), [(["fixture"],)])
        from upms.objectstore import ObjectStore

        objects = ObjectStore(self.product_cfg.objects)
        try:
            self.assertFalse(objects.exists(unit))
        finally:
            objects.close()
        with self.client() as client:
            self.disable_restored_replica(client)
            history = released(client, client.call("get_history", logical_id=self.logical_id(survivor),
                                                   detail="index"))
            self.assertTrue(history["restore_coverage"])
            changed = released(client, client.call("get_history", logical_id=self.logical_id(corrected),
                                                   detail="index"))
            self.assertTrue(any("replacement missing since restore" in c.get("replacement", "")
                                for r in changed["revisions"] for c in r["controls"]))
            missing, = self.sql_target("SELECT missing_references FROM canonical.restore_record")
            self.assertIn(replacement, [item["ref"] for item in missing[0]])
        for name, session in sessions.items():
            with self.client("mcp") as client:
                resumed = client.call("session_open", request_id=new_id(), integration=integration, session_key=name)
                self.assertEqual(resumed["result"]["session_id"], session)
                self.assertTrue(resumed["result"]["resumed"])
                reply = released(client, client.call("expand", revision=survivor))
                if name == "narrowed":
                    self.assertEqual(reply["error"], "not_found_or_unauthorized")
                else:
                    self.assertEqual(reply["items"][0]["revision_ref"], survivor)
                    reply = released(client, client.call("expand", revision=victim))
                    self.assertEqual(reply["error"], "not_found_or_unauthorized")


class TerminalRestoreFixture(ReplicaRecoveryCommands):
    def precondition_failure(self):
        self.enable()
        self.assertIn("result", self.capture())
        args = {"request_id": new_id(), "targets": {"plan": {"scope": self.ids["scope"]}}}
        for _ in range(32):
            preview = json.loads(self.send("delete_preview", **args)["result"])
            if "confirmation_token" in preview:
                break
            args["continuation_token"] = preview["continuation_token"]
        else:
            self.fail("deletion plan preview did not complete")
        points = []

        def hook(name):
            if name == "replica.before_canonical":
                points.append(name)
                # This save passed its check before the deletion came; a later one would wait for it (D-221).
                with patch.object(self.inst.committer, "barrier_pending", return_value=False):
                    self.assertIn("result", self.capture())
            if name == "replica.before_decision":
                points.append(name)
                raise delivery._Injected(name)

        self.inst.replica.hook = hook
        fields = {"request_id": new_id(), "confirmation_token": preview["confirmation_token"]}
        with self.assertRaises(delivery._Injected):
            self.call("delete_confirm", **fields)
        self.assertEqual(points, ["replica.before_canonical", "replica.before_decision"])
        pending = self.inst.logged.log.head
        self.assertNotIn(pending, self.inst.logged.log.resolved())
        self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                  (pending,)), [("void",)])
        return pending, fields

    def terminal_result(self, client, pending, fields):
        self.assertEqual(self.sql_target("SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                         (pending,)), [("void",)])
        reply = client.call("delete_confirm", **fields)
        self.assertEqual(json.loads(reply["envelope"])["error"]["error"], "preview_changed")
        preview = released(client, reply)
        self.assertIn("confirmation_token", preview)
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.deletion"), [(0,)])
        from upms.crypto import LocalKeyStore

        kms = LocalKeyStore(self.product_cfg.key_store, create=False)
        frames = Path(self.product_cfg.local_log).read_bytes()
        decisions = [entry.body for entry in restore._chain(kms.get_secret(restore.LOG_KEY_SECRET), frames,
                                                          torn_tail_allowed=False)
                     if entry.body.get("decides") == pending]
        self.assertEqual([(d["kind"], d["reason_class"]) for d in decisions], [("void", "preview_changed")])


class TerminalPromotion(TerminalRestoreFixture):
    def test_RL1m_promotion_recovers_durable_void_before_serving(self):
        pending, fields = self.precondition_failure()
        self.wait_standby()
        self.secondary.halt()
        self.lose_primary(lose_local=True)
        self.result(self.front("restore", "--fault-class", "node_loss", "--from", self.secondary.data,
                               "--kms", self.second_kms._path, "--mirror", self.mirror.root,
                               "--replica-log", self.service.endpoint))
        self.start()
        with self.client() as client:
            rid = client.call("status")["restore_unproven"]["restore_id"]
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            status = client.call("backup_status")
            self.assertTrue(status["configuration"]["replica_enabled"])
            self.assertEqual(status["replica_core"], "resynchronizing")
            memory = {"search": {"query_text": "durability"}, "delete_confirm": fields,
                      "capture_direct": {"request_id": new_id(), "text": "Synthetic durability fixture."}}

            def refused(reason):
                """D4 §18 (W-39): a read, a capture and a change, and what still answers. A refusal tells what the
                last round of the retry thread saw, so a part that has just gone is named after the next one."""
                until = monotonic() + 30
                while monotonic() < until:
                    with self.assertRaises(UpmsError) as seen:
                        client.call("search", **memory["search"])
                    if seen.exception.fields.get("reason") == reason:
                        break
                    sleep(0.2)
                for op, args in memory.items():
                    with self.subTest(op, reason=reason), self.assertRaises(UpmsError) as blocked:
                        client.call(op, **args)
                    self.assertEqual((blocked.exception.code, blocked.exception.fields),
                                     ("replica_unavailable", {"reason": reason}))
                for op in ("status", "hostcheck", "backup_status", "backup_inventory"):
                    client.call(op)

            refused("replacement_standby_required")
            self.service.stop()
            refused("log_copy_unavailable")
            self.disable_restored_replica(client)
            self.terminal_result(client, pending, fields)
            self.assertEqual(client.call("capture_direct", **memory["capture_direct"])["outcome"], "committed")
            self.assertIsNone(json.loads(client.call("search", **memory["search"])["envelope"])["error"])


class TerminalReplacement(ReplicaRecoveryCommands):
    """W-39's repair on a real restore: a new standby, the log copy at its socket, and the program itself."""

    def replacement_standby(self):
        from types import SimpleNamespace

        from psycopg.conninfo import make_conninfo

        from .pgcluster import Cluster

        cfg = self.product_cfg
        with open(os.path.join(cfg.pg_data, "pg_hba.conf"), "a") as hba:
            hba.write("local replication upms_backup peer map=upms\n")
        with open(os.path.join(cfg.pg_data, "postgresql.auto.conf"), "a") as settings:
            settings.write(f"synchronous_standby_names = '{replica.STANDBY_SETTING}'\n")
        daemon.pg_start(cfg, extra_options="-c synchronous_commit=local")        # as the fixture's own primary
        standby = Cluster()
        self.addCleanup(standby.stop)
        return standby.start(upstream=SimpleNamespace(conninfo=lambda user: make_conninfo(
            host=cfg.pg_socket_dir, dbname="postgres", user=user)))

    def test_W39_a_restored_instance_serves_once_its_replacement_is_proved(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        self.wait_standby()
        self.secondary.halt()
        self.lose_primary(lose_local=True)
        self.result(self.front("restore", "--fault-class", "node_loss", "--from", self.secondary.data,
                               "--kms", self.second_kms._path, "--mirror", self.mirror.root,
                               "--replica-log", self.service.endpoint))
        proof = "SELECT proved_secondary FROM upms_meta.restore_state WHERE restore_id = %s"
        self.start()
        with self.client() as client:
            rid = client.call("status")["restore_unproven"]["restore_id"]
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            with self.assertRaises(UpmsError) as blocked:
                client.call("search", query_text="durability")
            self.assertEqual(blocked.exception.code, "replica_unavailable")
        self.assertEqual(self.sql_target(proof, (rid,)), [(None,)])
        self.stop()
        standby = self.replacement_standby()
        self.daemon_program = (*self.daemon_program, "--test-replica", standby.sock, self.service.endpoint,
                               self.second_kms._path, "--test-replica-mirror", self.mirror.root)
        self.start(serving=True)

        def served(client, op, **args):
            until = monotonic() + 60                        # the round of the start, or one of the next
            while True:
                try:
                    return client.call(op, **args)
                except UpmsError as error:
                    if error.code != "replica_unavailable" or monotonic() > until:
                        raise
                    sleep(0.2)

        with self.client() as client:
            self.assertIsNone(json.loads(served(client, "search", query_text="durability")["envelope"])["error"])
            self.assertNotIn((None,), self.sql_target(proof, (rid,)))
            saved = client.call("capture_direct", request_id=new_id(), text="Synthetic durability fixture.")
            self.assertEqual(saved["outcome"], "committed")
            change = {"target_revision": revision, "replacement": "Synthetic edit."}
            changed = released(client, client.call("correct", request_id=new_id(), **change))
            self.assertIn("revision_id", changed)
            self.service.stop()                             # only the log copy goes (§14.3)
            self.assertIsNone(json.loads(client.call("search", query_text="durability")["envelope"])["error"])
            request = new_id()
            change["target_revision"] = changed["revision_id"]
            late = released(client, client.call("correct", request_id=request, **change))
            self.assertEqual({key: late.get(key) for key in ("error", "pending", "request_id")},
                             {"error": "recovery_log_unavailable", "pending": True, "request_id": request})


class TerminalPhysical(TerminalRestoreFixture):
    archive_wal = True

    def test_RL1m_physical_cut_holds_void_row_and_returns_original_preview(self):
        pending, fields = self.precondition_failure()
        repository = self.physical_repository()
        self.finish_physical_cut(repository)
        cut, = [p for p in repository.root.iterdir() if p.is_dir()]
        self.lose_primary(lose_local=False)
        self.result(self.front("restore", "--fault-class", "corruption", "--from", str(repository.root),
                               "--physical-id", cut.name, "--kms", self.second_kms._path,
                               "--replica-log", self.service.endpoint,
                               input_text=self.authorization()["credential"] + "\nyes\n"))
        self.start()
        with self.client() as client:
            self.disable_restored_replica(client)
            self.terminal_result(client, pending, fields)


class VoidedHistoricalCut(TerminalRestoreFixture):
    def test_RL1k_l_voided_deletion_and_correction_never_apply_to_earlier_archive(self):
        self.enable()
        correction_target = self.capture()["result"]["result"]["revision_id"]
        logical = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (correction_target,))[0][0]
        source, kit = self.make_archive()
        pending, fields = self.precondition_failure()
        self.inst.replica.hook = lambda _: None
        decisions = self.inst.logged.resolve_unresolved()
        self.assertIn((pending, "void"), decisions)
        before = self.send("delete_confirm", **fields)
        self.assertEqual(json.loads(before["envelope"])["error"]["error"], "preview_changed")
        self.assertIn("confirmation_token", json.loads(before["result"]))

        new_revision = new_id()
        request = {"request_id": new_id(), "target_revision": correction_target, "replacement": "Synthetic edit."}

        def competing_revision(point):
            if point == "replica.before_canonical":
                def write(txn):
                    txn.insert("record", {"revision_id": new_revision, "logical_id": logical,
                                          "schema_version": 1, "kind": "event", "source_classes": ["R"],
                                          "home_scope": self.ids["scope"], "owner": self.ids["owner"],
                                          "prior_revision": correction_target})
                self.inst.committer.internal(write)
        self.inst.replica.hook = competing_revision
        original = self.send("correct", **request)
        self.assertEqual(json.loads(original["envelope"])["error"]["error"], "revision_conflict")
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            self.assertTrue(client.call("backup_status")["configuration"]["replica_enabled"])
            with self.assertRaises(UpmsError) as blocked:
                client.call("delete_confirm", **fields)
            self.assertEqual(blocked.exception.code, "replica_unavailable")
            self.assertEqual(blocked.exception.fields["reason"], "replacement_standby_required")
            self.disable_restored_replica(client)
            self.assertEqual(client.call("backup_status")["mode"], "archive")
            retry = released(client, client.call("delete_confirm", **fields))
            self.assertEqual(retry["error"], "preview_changed")
            self.assertEqual(retry["result_missing_since_restore"], rid)
            correction = released(client, client.call("correct", **request))
            self.assertEqual(correction["error"], "revision_conflict")
            self.assertEqual(correction["result_missing_since_restore"], rid)
            self.assertEqual(correction["identities"]["current_revision"], new_revision)
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.deletion"), [(0,)])
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.control WHERE control_kind = 'correction'"),
                         [(0,)])
        self.assertEqual(self.sql_target("SELECT revision_id FROM canonical.record WHERE logical_id = %s",
                                         (logical,)), [(correction_target,)])


class PreviewReferenceRestoreBase(ReplicaArchiveContinuityBase):
    session_binding = "per_session"
    task = '"' * 29 + "x"

    def setUp(self):
        self.tokenizer_path = refsize.default_path(os.environ.get("UPMS_TOKENIZER_DIR", "/nonexistent"))
        if not os.path.isfile(self.tokenizer_path):
            self.skipTest("requires the pinned reference tokenizer")
        super().setUp()
        self.inst.delivery.sizer = refsize.ReferenceTokens(self.tokenizer_path)
        self.assertEqual(self.inst.delivery.sizer.count(json.dumps(self.task)), 32)

    def child_env(self):
        env = super().child_env()
        env.pop("UPMS_TEST_SIZER", None)
        return env

    def start(self):
        tokenizer = Path(refsize.default_path(self.product_cfg.data_dir))
        tokenizer.parent.mkdir(exist_ok=True)
        shutil.copyfile(self.tokenizer_path, tokenizer)
        super().start()


class PreviewReferenceRestore(PreviewReferenceRestoreBase):
    """Q3-9(j1–j3) through archive restore, credential rotation and a surviving log."""

    def test_RF1_j_proven_restore_releases_surviving_preview_and_refuses_missing(self):
        self.enable()
        task = self.task
        session_args = {"session_key": "preview-fixture", "integration": {"name": "fixture", "build": "1"}}
        agent = self.connection("mcp")
        opened = self.call("session_open", conn=agent, request_id=new_id(), **session_args)["result"]
        session = opened["result"]["session_id"]

        def note():
            return json.loads(self.send("save_note", conn=agent, request_id=new_id(),
                                       declarations=[{"kind": "none"}], text="Synthetic preview fixture.")["envelope"]
                              )["result"]["revision_id"]

        targets = [note() for _ in range(20)]
        note()
        before = self.send("delete_preview", conn=agent, request_id=new_id(), targets=targets,
                           task_ref=task, max_content=650)
        first = json.loads(before["result"])
        self.assertIn("continuation_token", first)
        old_owner = credentials.read_credential(self.places().path("owner"))
        old_service = credentials.read_credential(self.places().path("mcp"))
        source, kit = self.make_archive()
        original = self.send("delete_preview", conn=agent, request_id=new_id(),
                             targets={"plan": {"scope": self.ids["scope"]}}, task_ref=task)
        token = json.loads(original["result"])["confirmation_token"]

        def change_after_prepare(point):
            if point == "replica.before_canonical":
                # This note passed its check before the deletion came; a later one would wait for it (D-221).
                with patch.object(self.inst.committer, "barrier_pending", return_value=False):
                    note()

        self.inst.replica.hook = change_after_prepare
        fresh = self.send("delete_confirm", conn=agent, request_id=new_id(), confirmation_token=token,
                          task_ref=task)
        self.inst.replica.hook = lambda _: None
        self.assertEqual(json.loads(fresh["envelope"])["error"], {"error": "preview_changed"})
        missing_ref = json.loads(fresh["result"])["result_id"]
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            self.disable_restored_replica(client)

        self.assertFalse(credentials.read_credential(self.places().path("owner")) == old_owner)
        self.assertFalse(credentials.read_credential(self.places().path("mcp")) == old_service)
        with self.assertRaises(UpmsError) as error:
            with Client(self.product_cfg.socket, old_owner, old_service):
                self.fail("old credentials authenticated")
        self.assertEqual(error.exception.code, "unauthenticated")
        self.assertEqual(self.sql_target("SELECT missing_since_restore FROM canonical.result_record WHERE result_id = %s",
                                         (missing_ref,)), [(rid,)])
        self.assertEqual(self.sql_target("SELECT session_key_hmac IS NOT NULL AND ended_by_restore IS NULL"
                                         " FROM canonical.session WHERE session_id = %s", (session,)), [(True,)])
        with self.client("mcp") as client:
            resumed = client.call("session_open", request_id=new_id(), **session_args)["result"]
            self.assertTrue(resumed["resumed"])
            self.assertTrue(resumed["session_id"] == session)
            missing = released(client, client.call("delete_preview", preview_ref=missing_ref, task_ref=task))
            self.assertEqual(missing, {"error": "not_found_or_unauthorized"})
            fields = {"preview_ref": first["result_id"], "task_ref": task, "max_content": 650}
            seen = []
            for n in range(20):
                page = released(client, client.call("delete_preview", **fields))
                self.assertEqual(page.get("status"), "preview")
                seen.extend(row["revision_id"] for row in page["items"])
                if "continuation_token" not in page:
                    self.assertGreater(n, 0)
                    self.assertIn("confirmation_token", page)
                    break
                self.assertNotIn("confirmation_token", page)
                fields["continuation_token"] = page["continuation_token"]
            else:
                self.fail("restored preview did not complete")
            self.assertTrue(seen == sorted(targets))


class PreviewReferenceContained(PreviewReferenceRestoreBase):
    """Q3-9(j4) after acknowledging an unproven restore and before scope review."""

    def test_RF1_j_unproven_restore_refuses_before_scope_review(self):
        self.enable()
        who = self.connection("mcp")
        session_args = {"session_key": "contained-preview", "integration": {"name": "fixture", "build": "1"}}
        session = self.call("session_open", conn=who, request_id=new_id(), **session_args)["result"]["result"]
        note = self.send("save_note", conn=who, request_id=new_id(),
                         declarations=[{"kind": "none"}], text="Synthetic preview fixture.")
        target = json.loads(note["envelope"])["result"]["revision_id"]
        task = self.task
        preview = json.loads(self.send("delete_preview", conn=who, request_id=new_id(),
                                      targets=[target], task_ref=task)["result"])
        source, kit = self.make_archive()
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            opened = client.call("restore_acknowledge", **self.authorization(), restore_id=rid, confirmed=True)
            self.assertEqual(opened["proof"], "unproven_acknowledged")
            self.disable_restored_replica(client)
        with self.client("mcp") as client:
            current = client.call("session_open", request_id=new_id(), **session_args)["result"]
            self.assertFalse(current.get("resumed", False))
            self.assertTrue(current["session_id"] != session["session_id"])
            for ref in (preview["result_id"], new_id()):
                refused = released(client, client.call("delete_preview", preview_ref=ref, task_ref=task))
                self.assertEqual(refused, {"error": "not_found_or_unauthorized"})
            refused = released(client, client.call("delete_preview", targets=[target],
                                                   request_id=new_id(), task_ref=task))
            self.assertEqual(refused, {"error": "scope_contained", "restore_id": rid})


class UnresolvedRestoreWithoutStandby(ReplicaRecoveryCommands):
    def test_RL1_the_owner_can_switch_the_lost_replica_off_while_an_entry_is_unresolved(self):
        """D4 §§14.4–14.5: only the owner can settle the entry after restoring continuity."""
        from upms.crypto import LocalKeyStore

        def check_pending(enabled):
            self.assertEqual(client.call("backup_status")["configuration"]["replica_enabled"], enabled)
            self.assertEqual(self.sql_target("SELECT unresolved_entries FROM canonical.restore_record"), [([position],)])
            key = LocalKeyStore(self.product_cfg.key_store).get_secret(restore.LOG_KEY_SECRET)
            entries = restore._chain(key, Path(self.product_cfg.local_log).read_bytes(), torn_tail_allowed=False)
            self.assertFalse(any(entry.body.get("decides") == position for entry in entries))

        self.enable()
        source, kit = self.make_archive()
        self.inst.replica.hook = delivery.Failpoints({"replica.before_canonical": "fail"}).hit
        with self.assertRaises(delivery._Injected):
            self.call("set_scope_config", **self.narrow(1, 1 << 25))
        position = self.inst.logged.log.head
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            check_pending(True)
            with self.assertRaises(UpmsError) as blocked:
                client.call("restore_resolve", position=position, choice="set_aside", request_id=new_id(),
                            **self.authorization())
            # D4 §18 names the code. The reason is this program's own word, which no text fixes: it tells
            # a missing standby from an outage.
            self.assertEqual((blocked.exception.code, blocked.exception.fields),
                             ("replica_unavailable", {"reason": "replacement_standby_required"}))
            check_pending(True)
            try:
                self.disable_restored_replica(client)
            except UpmsError as error:
                self.fail(f"the switch was refused: {error.code}")
            check_pending(False)
            resolved = client.call("restore_resolve", position=position, choice="set_aside", request_id=new_id(),
                                   **self.authorization())
            self.assertEqual(resolved["resolution"]["outcome"], "committed")


class RestoreVersusRestart(ReplicaRecoveryCommands):
    def test_RL1n_restore_contains_undecided_entries_that_normal_restart_resolves(self):
        self.enable()
        self.assertIn("result", self.capture())
        source, kit = self.make_archive()
        fail = delivery.Failpoints({"replica.before_canonical": "fail"})
        self.inst.replica.hook = fail.hit
        requests = [self.narrow(1, 1 << 25), self.narrow(1, 1 << 24)]
        positions = []
        for request in requests:
            with self.assertRaises(delivery._Injected):
                self.call("set_scope_config", **request)
            positions.append(self.inst.logged.log.head)
        self.assertEqual(len(fail.fired), 2)
        self.assertEqual(self.inst.logged.log.local.frames(), self.inst.replica.log_copy.frames())
        # Both trajectories start from the same authenticated log prefix, with independent
        # log-copy services so the restoration cannot write to the ordinary restart's copy.
        original = Path(self.cfg.data_dir)
        intact_data = Path(self.root) / "intact-data"
        shutil.copytree(original, intact_data)
        places = self.places()
        intact_secrets = {name: credentials.read_credential(places.path(name)) for name in places.places()}
        service_root = Path(self.root) / "restore-copy"
        service_root.mkdir(mode=0o700)
        surviving_copy = Service(str(service_root))
        self.addCleanup(surviving_copy.stop)
        surviving_copy.start()
        surviving_copy.server.copy.replace_from(1, self.service.server.copy.frames())

        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit, endpoint=surviving_copy.endpoint)
        with self.client() as client:
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
        self.assertEqual(self.sql_target("SELECT unresolved_entries FROM canonical.restore_record"), [(positions,)])
        from upms.crypto import LocalKeyStore

        key = LocalKeyStore(self.product_cfg.key_store).get_secret(restore.LOG_KEY_SECRET)
        entries = restore._chain(key, Path(self.product_cfg.local_log).read_bytes(), torn_tail_allowed=False)
        self.assertFalse(any(entry.body.get("decides") in positions for entry in entries))

        self.stop()
        shutil.rmtree(original)
        intact_data.rename(original)
        for name, value in intact_secrets.items():
            path = places.path(name)
            os.unlink(path)
            credentials._write_secret(path, value)
        self.primary.resume()
        self.start_instance()
        outcomes = self.inst.logged.log.resolved()
        self.assertEqual([outcomes[p].body["kind"] for p in positions], ["commit", "void"])
        self.assertEqual(outcomes[positions[-1]].body["reason_class"], "revision_changed")
        self.assertEqual(self.call("set_scope_config", **requests[-1])["result"]["outcome"], "void")
