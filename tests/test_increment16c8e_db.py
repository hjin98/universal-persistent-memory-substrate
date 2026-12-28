"""Increment 16c-8e: backup rows (BK-3, BK-4, BK-11, BK-6, BK-7, BK-2, BK-1) at the library boundary,
runnable without Unix sockets. Process and daemon cases live in their socket-gated fixtures."""
from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import psycopg

from upms import authz, backup, credentials, delivery, history, reads, refsize, restore, restore_coverage, sessions
from upms.capture import ClassRun, capture_direct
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
        (proof, lower), = self.q(out["core"], "SELECT proof, lower(unproven_interval)"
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
                self.assertEqual(lines, [f"records committed after {start} may be missing, including deletions,"
                                         f" restrictive controls and objections (restore {rid})"])
                self.assertIn(lines[0], text)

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
        with mock.patch("builtins.input", return_value="yes"):
            out = restore.begin(self.validated(path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                                pg_bin=test_restore.PG_BIN, confirm=lambda info: True, credentials=self.places(),
                                surviving=log_path, replica_log=replica, owner=self.live_owner())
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
        self.assertEqual(lines, [f"records committed after {lower} may be missing, including deletions, restrictive"
                                 f" controls and objections (restore {rid})"])


class SurvivingLogAnswer(test_restore.RestoreCase):
    """BK-3 (i), (iv), (v), (viii) with Amendment 4's question (D4 §14.4 step 2), through the command's
    own staging step. The scratch cluster is this module's; the owner has re-authenticated before
    this step. ``CopiedLogCommand`` runs the whole command."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from upms.scope_controls import RestrictionTag

        text = b"Synthetic pre-cut fixture."
        cls.kept = capture_direct(cls.committer, cls.store, principal=cls.owner, scope=cls.ids["scope"],
                                  request_id=new_id(), text=text,
                                  input_modes=[ClassRun(0, len(text), "A")]).result["revision_id"]
        cls.path = cls.archive_cls()
        cls.cut_log = cls.local_log.raw()
        cls.ops.handlers["restriction_tag"] = RestrictionTag()
        changed = cls.ops.run(principal=cls.owner, request_id=new_id(), operation="restriction_tag",
                              args={"target": cls.kept, "tag": "embargo"})
        assert changed.outcome == "committed", changed.result
        cls.ahead = cls.local_log.raw()

    def stage(self, answer, *, log=None, replica=None, during=lambda path: None, nobody=False):
        from contextlib import contextmanager, redirect_stdout
        import io

        from upms import restore_command

        admin, core, data = self.fresh()
        places = self.places()
        path = os.path.join(self.dir("live"), "local.log")
        Path(path).write_bytes(self.ahead if log is None else log)
        cfg = SimpleNamespace(local_log=path, tenant=self.tenant)
        stage = SimpleNamespace(core_conninfo=lambda: core, data_dir=data, key_store=None, pg_bin=PG_BIN,
                                owner_dir=places.owner_dir, service_dir=places.service_dir)
        args = SimpleNamespace(replica_log=None, test=False, fault_class=None)
        terminal, asked = io.StringIO(), []
        owner = None if nobody else self.live_owner()
        self.staged = SimpleNamespace(admin=admin, data=data)

        def answered(prompt):
            asked.append((terminal.getvalue(), prompt))
            during(path)
            if answer is None:
                raise EOFError
            return answer

        @contextmanager
        def fixture_cluster(*_, **__):
            yield admin

        with (mock.patch.object(restore_command, "cluster", fixture_cluster), redirect_stdout(terminal),
              mock.patch.object(restore_command, "_replica_log", lambda _: replica),
              mock.patch("builtins.input", answered)):
            out = restore_command._stage_archive(cfg, stage, self.validated(self.path), self.dir("work"), args,
                                                 lambda _: None, in_place=True, gap_end=None, owner=owner)
        if nobody:
            self.assertEqual((asked, terminal.getvalue()), ([], ""), "a question to nobody")
            return {**out, "core": core}
        (shown, prompt), = asked
        frames = rl_frames(self.ahead if log is None else log)
        head = json.loads(shown)["surviving_local_log"]
        self.assertEqual((head["position"], head["head_digest"], head["log"]["first_digest"]),
                         (len(frames), hashlib.sha256(frames[-1]).hexdigest(), hashlib.sha256(frames[0]).hexdigest()))
        self.assertIsNotNone(datetime.fromisoformat(head["time"]).tzinfo)
        for words in ("uninterrupted log of the live writer", "never put back from a copied log or volume"):
            self.assertIn(words, prompt)
        return {**out, "core": core, "data": data, "places": places, "head": head}

    def state(self, out):
        return self.q(out["core"], "SELECT state, proof, log_source, log_head, fault_class FROM upms_meta.restore_state"
                                   " WHERE restore_id = %s", (out["restore_id"],))[0]

    def recorded(self, out):
        return self.q(out["core"], "SELECT proof, continuity FROM canonical.restore_record WHERE restore_id = %s",
                      (out["restore_id"],))[0]

    def tags(self, out):
        return self.q(out["core"], "SELECT restriction_tags FROM canonical.record WHERE revision_id = %s", (self.kept,))

    def complete(self, out):
        return restore._complete(core_conninfo=out["core"], places=restore.Places(out["data"]),
                                 restore_id=out["restore_id"], hook=lambda _: None)

    def test_BK3_i_only_the_owners_yes_makes_the_surviving_log_a_witness(self):
        out = self.stage(" yes ")
        self.assertEqual(self.state(out), ("replaying", "proven", "surviving_in_place", len(rl_frames(self.ahead)),
                                           "corruption"))
        self.assertEqual(self.complete(out)["proof"], "proven")
        self.assertEqual(self.recorded(out), ("proven", {"local_log": {**out["head"], "answer": "yes"}}))
        self.assertEqual(self.tags(out), [(["embargo"],)])

    def test_BK3_viii_without_a_re_authenticated_owner_nobody_is_asked_and_nothing_is_proven(self):
        out = self.stage("yes", nobody=True)
        self.assertEqual(self.state(out), ("closed_unproven", "unproven", "surviving_copy",
                                           len(rl_frames(self.ahead)), "corruption"))
        stored, = self.q(out["core"], "SELECT continuity_candidate FROM upms_meta.restore_state")[0]
        self.assertEqual(stored["local_log"]["answer"], "none")

    def test_BK3_viii_every_other_answer_withholds_the_proof_and_the_log_still_supplies_entries(self):
        for answer, kept in (("no", "no"), ("unknown", "unknown"), ("y", "invalid"), ("", "none"), (None, "none")):
            with self.subTest(answer=answer):
                out = self.stage(answer)
                self.assertEqual(out["state"], "restore_unproven")
                self.assertEqual(self.state(out), ("closed_unproven", "unproven", "surviving_copy",
                                                   len(rl_frames(self.ahead)), "corruption"))
                self.assertEqual(self.tags(out), [([],)], "the log's entries applied before the acknowledgment")
                with reads.read_snapshot(out["core"]) as conn:
                    shown = restore.status(conn, self.tenant)
                self.assertEqual(shown["restore_unproven"]["restore_id"], out["restore_id"])
                self.assertNotIn("continuity_candidate", shown)
                warnings = []
                opened = restore.acknowledge_unproven(
                    out["restore_id"], core_conninfo=out["core"], data_dir=out["data"],
                    confirm_warning=lambda line: warnings.append(line) or True, **self.entry(out))
                self.assertEqual((opened["proof"], len(warnings)), ("unproven_acknowledged", 1))
                self.assertEqual(self.recorded(out), ("unproven_acknowledged",
                                                      {"local_log": {**out["head"], "answer": kept}}))
                self.assertEqual(self.tags(out), [(["embargo"],)])
                self.assertEqual(self.q(out["core"], "SELECT DISTINCT containment FROM canonical.scope"),
                                 [(out["restore_id"],)])

    def test_BK3_iv_v_a_yes_does_not_waive_the_rules_on_heads(self):
        behind = rl_frames(self.cut_log)[:self.validated(self.path).manifest["log"]["last"] - 1]
        self.assertTrue(behind)
        for name, log, replica in (("behind the archive", b"".join(behind), None),
                                   ("behind the replica", self.cut_log, self.ahead)):
            with self.subTest(name):
                out = self.stage("yes", log=log, replica=replica)
                self.assertEqual(self.state(out)[:2], ("closed_unproven", "unproven"))
                with reads.read_snapshot(out["core"]) as conn:
                    offer = restore.status(conn, self.tenant).get("continuity_candidate")
                stored, = self.q(out["core"], "SELECT continuity_candidate FROM upms_meta.restore_state")[0]
                self.assertEqual(stored["local_log"], {**out["head"], "answer": "yes"})
                # The local answer is no attestation of the replica, and is not part of its offer.
                self.assertEqual(offer is None, replica is None)
                if offer is not None:
                    self.assertNotIn("local_log", offer)
                    del stored["local_log"]
                    self.assertEqual(offer, {**stored, "candidate_digest": restore.continuity_digest(stored)})

    def test_BK3_a_log_that_changed_after_it_was_shown_is_not_used(self):
        def appended(path):
            Path(path).write_bytes(self.ahead + b"\0")

        def put_back(path):
            again = path + ".again"
            Path(again).write_bytes(self.ahead)
            os.replace(again, path)

        for name, during in (("other bytes", appended), ("another file", put_back), ("removed", os.unlink)):
            with self.subTest(name):
                with self.assertRaises(UpmsError) as error:
                    self.stage("yes", during=during)
                self.assertEqual((error.exception.code, error.exception.fields["reason"]),
                                 ("restore_incomplete", "surviving_log_changed"))
                self.nothing_loaded(self.staged.admin, self.staged.data)

    def nothing_loaded(self, admin, data):
        self.assertFalse(os.path.exists(data))
        self.assertEqual(self.q(admin, "SELECT nspname FROM pg_namespace WHERE nspname IN ('canonical', 'upms_meta')"), [])

    def test_F_B9_02_the_restore_takes_no_proof_from_its_caller(self):
        """The two substitutions of the review, and credentials that are not the owner's: each ends the restore
        before anything is loaded, and without a question."""
        from upms import crypto

        path = os.path.join(self.dir("copied"), "local.log")
        Path(path).write_bytes(self.ahead)
        head = restore.log_head(restore._chain(test_backup.LOG_KEY, self.ahead, torn_tail_allowed=True))
        asked = []
        true = self.live_owner()
        foreign = crypto.LocalKeyStore(os.path.join(self.dir("foreign"), "kms.json"))
        foreign.put_secret(credentials.SERVER_KEY_SECRET, os.urandom(32))
        service = credentials.read_credential(self.credential_places.path("mcp"))
        cases = {"an answer": restore._Answer(self.owner, head, "yes"),
                 "an answer of a nameless owner": restore._Answer("", head, "yes"),
                 "a source head": restore._SourceHead(head["position"], head["head_digest"]),
                 "a wrong credential": replace(true, credential=os.urandom(32)),
                 "a service's credential": replace(true, credential=service),
                 "another tenant": replace(true, tenant_id="other"),
                 "another instance's server key": replace(true, instance=replace_kms(self, foreign))}
        for name, owner in cases.items():
            with self.subTest(name), mock.patch("builtins.input", side_effect=asked.append):
                admin, core, data = self.fresh()
                with self.assertRaises(UpmsError):
                    restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                                  pg_bin=PG_BIN, confirm=lambda info: True, credentials=self.places(),
                                  surviving=path, owner=owner)
                self.nothing_loaded(admin, data)
        self.assertEqual(asked, [])
        with mock.patch("builtins.input", side_effect=lambda prompt: asked.append(prompt) or "yes"):
            decided = restore._decide(new_id(), test_backup.LOG_KEY, tenant=self.tenant, surviving=path, owner=true)
        self.assertEqual((decided.proof.proven, len(asked)), (True, 1))
        for name, other in {"another restore's": decided, "a caller's": decided.proof}.items():
            with self.subTest(decision=name):
                _, core, data = self.fresh()
                with self.assertRaises(UpmsError):
                    restore._stage_loaded(core, restore.Places(data), new_id(), head["time"], other,
                                         fault_class="corruption")
                self.assertFalse(os.path.exists(data))

    def test_p29_a_saved_yes_cannot_answer_for_a_copied_file(self):
        from contextlib import redirect_stdout
        import io

        paths = [Path(self.dir(name), "local.log") for name in ("original", "copy")]
        for path in paths:
            path.write_bytes(self.ahead)
        owner = self.live_owner()
        with self.assertRaises(TypeError):
            restore.LiveOwner(owner.credential, self.tenant, owner.instance, ask=lambda _: "yes")
        terminal = io.StringIO()
        with redirect_stdout(terminal), mock.patch("builtins.input", side_effect=["yes", EOFError]) as prompt:
            original, copy = [restore._decide(new_id(), test_backup.LOG_KEY, tenant=self.tenant,
                                             surviving=path, owner=owner) for path in paths]
        self.assertEqual(prompt.call_count, 2)
        first, second = [json.loads(line)["surviving_local_log"] for line in terminal.getvalue().splitlines()]
        self.assertNotEqual(first["log"]["file"], second["log"]["file"])
        self.assertEqual(first["head_digest"], second["head_digest"])
        self.assertTrue(original.proof.proven)
        self.assertFalse(copy.proof.proven)
        self.assertEqual(copy.basis["local_log"]["answer"], "none")

    def test_BK3_the_physical_restore_asks_only_a_re_authenticated_owner(self):
        from upms import crypto, physical_restore

        out = self.stage("yes")
        entry = self.entry(out)
        owner, kms = entry["owner_credential"], entry["auth"]._kms
        cfg = SimpleNamespace(key_store=os.path.join(self.dir("nokeys"), "kms.json"), tenant=self.tenant)
        path = os.path.join(self.dir("copied"), "local.log")
        Path(path).write_bytes(self.ahead)
        without = SimpleNamespace(get_secret=lambda _: None)
        with psycopg.connect(out["core"], autocommit=True) as conn:
            def present(typed, kms=kms):
                with mock.patch.object(physical_restore.getpass, "getpass", side_effect=typed):
                    found = physical_restore._live_owner(conn, cfg, kms)
                with mock.patch("builtins.input", side_effect=["yes"]):
                    return found and restore._decide(new_id(), test_backup.LOG_KEY, tenant=self.tenant, surviving=path, owner=found).proof

            self.assertTrue(present([owner.hex()]).proven)
            self.assertFalse(present([""]))
            self.assertFalse(present([EOFError]))
            empty = os.path.join(self.dir("emptykeys"), "kms.json")
            crypto.LocalKeyStore(empty)
            stores = {"kms": cfg, "key": SimpleNamespace(key_store=empty, tenant=self.tenant)}
            for cause, cfg in stores.items():           # why nobody was asked (F-B33-08)
                with mock.patch("sys.stderr", new_callable=io.StringIO) as said:
                    self.assertFalse(present([owner.hex()], without), "no server key: nobody can authenticate")
                self.assertEqual(said.getvalue(), f"upms: live_owner_not_asked cause={cause}\n")
            for wrong in ("00" * 32, "not hex", credentials.read_credential(out["places"].path("mcp")).hex()):
                with self.subTest(wrong=len(wrong)), self.assertRaises(UpmsError) as error:
                    present([wrong])
                self.assertEqual(error.exception.fields["reason"], "reauthentication_required")


def replace_kms(case, kms):
    """The case's instance with another key store."""
    return test_restore.live_owner(case.super_dsn, kms, b"", case.tenant).instance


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
        refused = self.archive_command(source, "--reason", "fixture", input_text="yes\n" + owner + "\nyes\n")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("restore_incomplete step=cutover reason=live_instance_unreadable", refused.stderr)
        self.assertFalse(Path(self.product_cfg.pg_data).exists(), "a refused restore published an instance")
        self.assertTrue(log.read_bytes() == copied, "refused cutover changed the copied log")

    def replaced_log(self, answer):
        """The command over an existing instance whose log was put back from a copy of its volume."""
        with self.client() as client:
            self.held = self.capture(client)
            source = self.backup(client)
            (scope,), = self.sql_target("SELECT DISTINCT scope_id FROM canonical.permission_revision")
            changed = client.call("set_permissions", request_id=new_id(), scope_id=scope, expected_revision=1,
                                  entries=[{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}])
            self.assertEqual(changed["outcome"], "committed")
        owner = credentials.read_credential(self.places().path("owner")).hex()
        self.stop()
        log = Path(self.product_cfg.local_log)
        copied = log.with_name("volume-backup")
        shutil.copyfile(log, copied)
        os.replace(copied, log)
        out = self.archive_command(source, "--reason", "fixture", input_text="yes\n" + owner + "\n" + answer)
        self.assertIn('"surviving_local_log"', out.stdout)
        return self.result(out), scope

    def test_BK3_i_command_takes_the_live_writers_log_on_the_owners_yes(self):
        staged, scope = self.replaced_log("yes\n")
        self.assertEqual(staged["state"], "replaying")
        self.start()
        self.assertEqual(self.sql_target("SELECT proof, continuity->'local_log'->>'answer'"
                                         " FROM canonical.restore_record"), [("proven", "yes")])
        self.assertEqual(self.sql_target("SELECT max(revision_no) FROM canonical.permission_revision"
                                         " WHERE scope_id = %s", (scope,)), [(2,)])

    def unproven(self, answer):
        staged, scope = self.replaced_log(answer + "\n")
        self.assertEqual(staged["state"], "restore_unproven")
        rid = staged["restore_id"]
        self.start()
        with self.client() as client:
            status = client.call("status")
            self.assertEqual(status["restore_unproven"]["restore_id"], rid)
            self.assertTrue(status["restore_unproven"]["interval"])
            self.assertIn("deleted", status["acknowledgment_warning"])
            with self.assertRaises(UpmsError) as closed:
                client.call("capture_direct", request_id=new_id(), text="closed fixture")
            self.assertEqual(closed.exception.code, "restore_unproven")
            opened = client.call("restore_acknowledge", restore_id=rid, confirmed=True, **self.authorization())
            self.assertEqual(opened["proof"], "unproven_acknowledged")
            test_restore_assembly.loss_is_named(self, client, self.held, rid, status["restore_unproven"]["interval"][0])
        self.assertEqual(self.sql_target("SELECT proof, continuity->'local_log'->>'answer'"
                                         " FROM canonical.restore_record WHERE restore_id = %s", (rid,)),
                         [("unproven_acknowledged", answer)])
        self.assertEqual(self.sql_target("SELECT DISTINCT containment FROM canonical.scope"), [(rid,)])
        # The log that is no witness still supplied its entries.
        self.assertEqual(self.sql_target("SELECT max(revision_no) FROM canonical.permission_revision"
                                         " WHERE scope_id = %s", (scope,)), [(2,)])

    def test_BK3_viii_command_with_no_is_closed_and_then_contained(self):
        self.unproven("no")

    def test_BK3_viii_command_with_unknown_is_closed_and_then_contained(self):
        self.unproven("unknown")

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
            sentence = test_restore_assembly.loss_is_named(self, client, kept, rid, start)
            self.assertEqual(lines, [sentence], "search omitted the restore interval")
            self.assertFalse(lost in json.dumps(result), "search returned a post-cut record")
            # Scope provenance is independent of E1. A targeted read proves
            # the archived record survived even before an exact rebuild.
            archived = client.call("expand", revision=kept, detail="full")
            self.assertTrue(args["query_text"] in archived.get("content", ""), "the archived record was not readable")
            lines = test_restore_assembly.released(client, archived)["coverage"]["restore"]
            self.assertEqual(lines, [sentence], "expand omitted the restore interval")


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
        self.assertFalse(owner_two == earlier["owner"], "the owner's credential was kept")
        for name in services:
            self.assertTrue(Path(credentials.pending_name(places.path(name), rid)).is_file(), name)
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.restore_record"), [(0,)])
        self.proc.kill()                                  # the actual stop, mid-rename
        self.proc.wait(30)
        self.proc.stdin.close()
        self.stop()
        self.assertTrue(credentials.read_credential(places.path("owner")) == owner_two, "the stop changed the owner's file")
        self._start_with_environment_probe()
        for name in services:
            self.assertFalse(Path(credentials.pending_name(places.path(name), rid)).exists(), name)
        self.assertTrue(credentials.read_credential(places.path("owner")) == owner_two,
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
        return self.writer().protection(self.committer._connection(), now=now)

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
        self.assertEqual(p["l0_line"], "Backup: no verified off-machine archive; last archive attempt failed; see upms backup status")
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
overview.datetime = daemon.datetime = FixtureDateTime
backup_worker.Remote.put = corrupt_first
native_maintenance = daemon.Daemon._maintenance
daemon.Daemon._maintenance = lambda self, observe=False: native_maintenance(self, observe) if observe else None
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
            for _ in range(32):
                reply = client.call("get_overview", **fields)
                envelope = json.loads(reply["envelope"])
                self.assertIsNone(envelope["error"], "the backup warning blocked L0")
                body = test_restore_assembly.released(client, reply)
                size = sizer.count(reply["result"] or "") + sizer.count(reply["content"] or "")
                self.assertLessEqual(size, budget, "the warning page exceeded its L0 budget")
                self.assertEqual(size, envelope["sizes"]["content_ref"])
                self.assertTrue(isinstance(body, dict) and "lines" in body, "L0 content did not fit its budget")
                self.assertEqual(body.get("backup_warning"), line, "an L0 page did not carry exactly the expected warning")
                self.assertEqual([reply[part].count("see upms backup status") for part in ("result", "content")],
                                 [int(line is not None)] * 2)
                self.assertTrue(line is None or line in reply["content"], "warning missing from rendered L0")
                if body["continuation_token"] is None:
                    break
                fields["continuation_token"] = body["continuation_token"]
            else:
                self.fail("L0 paging failed to finish")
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
                               "Backup: no verified off-machine archive; last archive attempt failed; see upms backup status")
            self.assertIsNone(failed["newest_verified_off_machine"])
            self.assertTrue(failed["targets"][0]["configured"])
            self.assertFalse(failed["targets"][0]["effective"])
            [good] = client.call("backup_run", target=target)["outcomes"]
            self.assertEqual(good["state"], "current")
            from time import monotonic, sleep

            deadline = monotonic() + 10
            while monotonic() < deadline:
                checked = client.call("backup_status")["newest_verified_off_machine"]
                if checked and checked["name"] == good["name"]:
                    break
                sleep(0.02)
            healthy = witnesses(client, known, [], None)
            # A failure after a verified success (F-S16CM2-05): only the attempt warning shows, the
            # verified copy stays newest and effective, and reads and captures still work.
            (self.root / "corrupt-next").touch()
            [after] = client.call("backup_run", target=target)["outcomes"]
            self.assertEqual((after["state"], after["failure"]), ("failed", "verification_failed"))
            later = witnesses(client, known, ["last_attempt_failed"],
                              "Backup: last archive attempt failed; see upms backup status")
            self.assertEqual(later["newest_verified_off_machine"]["name"], healthy["newest_verified_off_machine"]["name"])
            self.assertTrue(later["targets"][0]["effective"] and later["targets"][0]["verified_off_machine"])
            [good] = client.call("backup_run", target=target)["outcomes"]
            self.assertEqual(good["state"], "current")
            from time import monotonic, sleep

            deadline = monotonic() + 10
            while monotonic() < deadline:
                checked = client.call("backup_status")["newest_verified_off_machine"]
                if checked and checked["name"] == good["name"]:
                    break
                sleep(0.02)
            healthy = witnesses(client, known, [], None)
            cut = datetime.fromisoformat(healthy["newest_verified_off_machine"]["cut_at"])
            boundary = cut + timedelta(hours=2 * healthy["targets"][0]["period_hours"])
            set_clock(boundary)
            witnesses(client, known, [], None)
            set_clock(boundary + timedelta(seconds=1))
            stale = witnesses(client, known, ["newest_off_machine_copy_too_old"],
                              "Backup: newest off-machine copy is old; see upms backup status")
            self.assertTrue(stale["targets"][0]["verified_off_machine"] and stale["targets"][0]["effective"])
