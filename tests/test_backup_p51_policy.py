"""Small publication and retention oracles with isolated storage and log boundaries."""
import datetime as dt
import os
import tempfile
import unittest
from contextlib import nullcontext
from types import SimpleNamespace
from unittest import mock

from upms import backup, crypto, upgrade_in_place
from upms.errors import UpmsError


AT = dt.datetime(2026, 12, 25, tzinfo=dt.timezone.utc)
TENANT = "p51-fixture"
TARGET = "a" * 26
DIGEST = "0" * 64
BINDING = {"principal": "recovery", "request_ref": "ref", "request_digest": "digest"}


class ProviderAnswers(unittest.TestCase):
    def test_p70r_unclear_metadata_is_not_a_mismatch_or_missing_file(self):
        target = object.__new__(backup.RcloneTarget)
        row = {"Name": "final", "Size": 9}
        for listing in ([row, row], [{**row, "Size": None}], [{**row, "Hashes": {"sha256": "invalid"}}]):
            with self.subTest(listing=listing):
                target._listing = mock.Mock(return_value=listing)
                self.assertEqual(target.verification("final", 9, DIGEST), "target_unavailable")
        target._listing.return_value = []
        self.assertEqual(target.verification("final", 9, DIGEST), "missing")
        target._listing.return_value = [row]
        self.assertEqual(target.verification("final", 10, DIGEST), "mismatch")
        target._listing.side_effect = [[row], [row, row]]
        target._read_digest = mock.Mock(return_value=("stream", "1" * 64))
        self.assertEqual(target.verification("final", 9, DIGEST), "target_unavailable")


def copy(i, *, exit_basis=None):
    at = AT + dt.timedelta(seconds=i)
    return {"backup_id": str(i), "archive_id": f"{i:032x}", "target_id": TARGET,
            "name": f"backup-{i}", "cut": i, "cut_at": at.isoformat(), "current_at": at, "off_machine": False,
            "state": "current" if exit_basis is None else "removed", "exit_basis": exit_basis,
            "closure": {"closure": "closed"}}


def settings(keep=1):
    return backup._check_target({"target_id": TARGET, "class": "local",
                                 "policy": "single" if keep == 1 else "dated", "keep_latest": keep,
                                 "locator": {"path": os.path.abspath("scratch")}})


class Rows(list):
    def fetchall(self):
        return self


class ProofFixture:
    def __init__(self, copies, *, replica=False, seal=True, decisions=True):
        self.entries, self.bound, self.results = [], [], {}
        self.configs = [(0, replica)]
        for c in copies:
            position = len(self.entries) + 1
            bid = c["backup_id"]
            state = {**c, "state": "current", "attempt": "succeeded", "time": c["current_at"].isoformat(),
                     "publication": {"size": 1, "sha256": DIGEST}}
            self.entries.append(SimpleNamespace(position=position, digest=f"operation-{bid}", body={
                "kind": "archive_copy", "request_binding": BINDING, "preconditions": {"prior_state": "verified"},
                "replayable_state": state}))
            if decisions:
                self.entries.append(SimpleNamespace(position=position + 1, digest=f"decision-{bid}", body={
                    "kind": "commit", "decides": position, "canonical_position": position, "result_ref": f"r-{bid}"}))
            if seal:
                self.bound.append((position, position, f"r-{bid}", *BINDING.values(), DIGEST))
                self.results[f"r-{bid}"] = {"backup_id": bid, "state": "current"}
        self.conn = mock.Mock()
        self.conn.execute.side_effect = lambda sql, _: Rows(self.configs if "backup_config" in sql else self.bound)
        self.reader = mock.Mock()
        self.reader.open_result.side_effect = lambda _conn, result, **_: self.results[result]

    def proved(self, copies, *, head=None, second=0):
        return backup.publications(self.conn, TENANT, copies, self.entries, self.reader,
                                   local_head=len(self.entries) if head is None else head, replica_head=second)


class Proof(unittest.TestCase):
    def test_local_publication_requires_seal_and_durable_decision(self):
        c = copy(1)
        for seal, decision in ((False, True), (True, False), (True, True)):
            fixture = ProofFixture([c], seal=seal, decisions=decision)
            self.assertEqual(bool(fixture.proved([c])), seal and decision)
        self.assertEqual(fixture.proved([c], head=1), {})
        fixture.results["r-1"] = {"backup_id": "other", "state": "current"}
        self.assertEqual(fixture.proved([c]), {})

    def test_replica_cut_requires_durable_second_log(self):
        c = copy(1)
        f = ProofFixture([c], replica=True)
        self.assertEqual(f.proved([c], head=1, second=1), {})
        self.assertEqual(f.proved([c], head=2, second=1), {})
        self.assertTrue(f.proved([c], head=2, second=2)["1"].eligible)

    def test_p55e_U11_a_late_look_at_a_publication_is_no_lack_of_one(self):
        """D4 §15 (Amendment 26, part A): "Reopen it or report `key_deadline`." What does not open in time is a lack."""
        c = copy(1)
        f = ProofFixture([c])
        writer = object.__new__(backup.Writer)
        writer.tenant_id, writer.ops = TENANT, mock.Mock(committer=f.reader)
        writer.ops.log.entries.return_value, writer.ops.log.durable_heads.return_value = f.entries, (2, 0)
        f.reader.open_result.side_effect = ValueError
        self.assertEqual(writer.proved(f.conn, [c], required=True), {})
        f.reader.open_result.side_effect = crypto.LeaseEnded("key_deadline")
        with self.assertRaises(UpmsError) as late:
            writer.proved(f.conn, [c], required=True)
        self.assertEqual(late.exception.to_dict(), {"error": "payload_unavailable", "reason": "key_deadline"})
        try:
            self.assertEqual(writer.proved(f.conn, [c]), {})    # a status look says that nothing is proved now
        except UpmsError as error:
            self.fail(f"the status ended with {error.to_dict()}")

    def test_exits_keep_history_but_leave_the_eligible_set(self):
        exited = copy(2, exit_basis="verified_removal")
        destroyed = {**copy(3), "state": "attested_destroyed", "exit_basis": "attested_destroyed"}
        older = copy(1)
        f = ProofFixture([older, exited, destroyed])
        proved = f.proved([older, exited, destroyed])
        self.assertEqual(set(proved), {"1", "2", "3"})
        self.assertEqual([p.copy["name"] for p in backup._kept_publications(settings(), proved)[1]], [older["name"]])

    def test_upgrade_chooses_proof_before_reachability_and_has_no_empty_fallback(self):
        older, newer = copy(1), {**copy(2), "state": "unreachable"}
        cfg = SimpleNamespace(tenant=TENANT)
        all_copies = [older, newer]
        f = ProofFixture(all_copies)
        with mock.patch.object(backup, "archive_copies", return_value=all_copies), \
                mock.patch("upms.reconcile.target_history", return_value={TARGET: settings()}):
            def selected():
                return upgrade_in_place.fallback_request(f.conn, cfg, f.entries, f.reader)

            self.assertEqual(selected()["archive"]["archive_id"], newer["archive_id"])
            newer["exit_basis"] = "verified_removal"
            self.assertEqual(selected()["archive"]["archive_id"], older["archive_id"])
            newer["exit_basis"] = None
            f.bound.pop()
            self.assertEqual(selected()["archive"]["archive_id"], older["archive_id"])
            f.bound.clear()
            with self.assertRaises(UpmsError) as refused:
                selected()
            self.assertEqual(refused.exception.fields["reason"], "no_verified_archive")


class Retention(unittest.TestCase):
    def retain(self, inventory, proofs, configured, remote, hook=lambda _: None, config=None):
        writer = object.__new__(backup.Writer)
        writer.tenant_id, writer.ops = TENANT, mock.Mock()
        writer.ops._operation_lock = nullcontext
        writer.ops.backup_config_lock = nullcontext()
        writer.ops.log.unresolved_positions.return_value = []
        writer.kept_results = {}
        writer._conn = nullcontext
        writer._reconcile_log = mock.Mock()
        writer._transition = mock.Mock(side_effect=lambda c, state, **kw: c.update(state=state, **kw))
        writer.proved = lambda _conn, _copies, **_: proofs
        writer.hook = hook
        remote.publication_place = None
        remote.verification = lambda *args: "stream" if remote.verify(*args) else "mismatch"
        remote.stamps.side_effect = lambda required: {name: [name] for name in remote.names() if name in required}
        with mock.patch.multiple(backup.archive_looks, transaction=lambda *_: nullcontext(), epoch=mock.DEFAULT,
                                 enter=mock.DEFAULT, close=mock.DEFAULT, register=mock.DEFAULT) as self.looks, \
                mock.patch.object(backup, "archive_copies", return_value=inventory), \
                mock.patch.object(backup, "current_config", side_effect=lambda *_: config() if config else {"targets": [configured]}):
            return writer._apply_policy(configured, remote)

    def test_distinct_full_count_and_every_required_name_must_verify(self):
        old, a, b, c = map(copy, range(1, 5))
        policy = settings(3)
        target = mock.Mock(remote=False)
        target.names.return_value = []
        for rows, bad in (([a, b], "insufficient_newer_publications"), ([a, b, c], "retention_verification_failed")):
            target.verify.side_effect = lambda name, *_: name != b["name"]
            with self.assertRaises(UpmsError) as error:
                self.retain([old, a, b, c], ProofFixture(rows).proved(rows), policy, target)
            self.assertEqual(error.exception.fields["reason"], bad)
            target.delete.assert_not_called()
        c["name"] = b["name"]
        rows = [a, b, c]
        with self.assertRaises(UpmsError) as error:
            self.retain([copy(0), old, *rows], ProofFixture(rows).proved(rows), policy, target)
        self.assertEqual(error.exception.fields["reason"], "insufficient_newer_publications")

    def test_second_old_name_requires_a_new_check(self):
        # The one kept copy goes, or stays under its name and no longer reads well, after the first removal.
        for gone in (True, False):
            with self.subTest(gone=gone):
                self.second_old_name(gone)

    def second_old_name(self, gone):
        a, b, c = map(copy, range(1, 4))
        names, damaged = [a["name"], b["name"], c["name"]], []
        target = mock.Mock(remote=False)
        target.names.side_effect = lambda: list(names)
        target.delete.side_effect = names.remove
        target.verify.side_effect = lambda name, *_: name in names and name not in damaged
        checks = 0

        def hook(_point):
            nonlocal checks
            checks += 1
            if checks == 2:
                names.remove(c["name"]) if gone else damaged.append(c["name"])

        with mock.patch.object(backup.archive, "ownership", return_value="ours"), self.assertRaises(UpmsError) as e:
            self.retain([a, b, c], ProofFixture([c]).proved([c]), settings(), target, hook)
        self.assertEqual(e.exception.fields["reason"], "retention_verification_failed")
        self.assertEqual(names, [b["name"]] + damaged)
        self.assertEqual(a["exit_basis"], "replaced")


class RemoteRead(unittest.TestCase):
    def test_p70_a_stream_that_breaks_off_is_no_wrong_file(self):
        """F-B62-08: only bytes that were read can be wrong."""
        remote = object.__new__(backup.RcloneTarget)
        remote._entry = mock.Mock(return_value={"Size": 1})
        for read, answer in ((("stream", DIGEST), "stream"), (("stream", "1" * 64), "mismatch"),
                             (("target_unavailable", None), "target_unavailable"), (("read_time_limit", None), "read_time_limit")):
            with self.subTest(read=read[0]):
                remote._read_digest = mock.Mock(return_value=read)
                self.assertEqual(remote.verification("final", 1, DIGEST), answer)
                self.assertEqual(remote.verify("final", 1, DIGEST), answer == "stream")


class Status(unittest.TestCase):
    def test_dated_status_keeps_the_history_of_a_recorded_exit(self):
        old = {**copy(1, exit_basis="verified_removal"), "claimed": [], "attempt": "succeeded",
               "attempt_at": AT, "failure": None}
        writer = mock.Mock()
        writer.proved.return_value = {}
        cfg = {"targets": [settings()], "replica_enabled": False}
        conn = mock.Mock(execute=mock.Mock(return_value=[]))
        with mock.patch.object(backup, "current_config", return_value=cfg), \
                mock.patch.object(backup, "archive_copies", return_value=[old]), \
                mock.patch.object(backup.archive_looks, "files", return_value={"1": {}}), \
                mock.patch.object(backup.archive_looks, "proved", return_value=ProofFixture([old]).proved([old])):
            state = backup.protection(conn, TENANT, now=AT, writer=writer)
        self.assertEqual(state["targets"][0]["last_verified_success"]["name"], old["name"])
        self.assertEqual(state["targets"][0]["current"], [])
        self.assertEqual(state["warnings"], ["no_verified_off_machine_copy"])

    def test_local_presence_cannot_use_bytes_of_an_unlinked_final(self):
        import hashlib
        from pathlib import Path

        with tempfile.TemporaryDirectory(dir=os.path.realpath(tempfile.gettempdir())) as work:
            path = Path(work, "final")
            path.write_bytes(b"synthetic archive bytes")
            read = hashlib.file_digest

            def read_then_unlink(*args):
                digest = read(*args)
                path.unlink()
                return digest

            target = backup.LocalTarget(TARGET, work)
            with mock.patch.object(backup.hashlib, "file_digest", side_effect=read_then_unlink):
                self.assertFalse(target.verify(path.name, len(b"synthetic archive bytes"),
                                               hashlib.sha256(b"synthetic archive bytes").hexdigest()))
    def test_remote_stream_requires_the_final_name_at_the_end(self):
        remote = object.__new__(backup.RcloneTarget)
        remote._entry = mock.Mock(side_effect=[{"Size": 1}, None])
        remote._read_digest = mock.Mock(return_value=("stream", DIGEST))
        self.assertFalse(remote.verify("final", 1, DIGEST))


class ProtectionWarnings(unittest.TestCase):
    def protection(self, *, replica=False, synchronized=False, observed=None, declared=None, verified=None):
        fields = {"targets": [], "warnings": {"could_not_check" if observed else "no_verified_off_machine_copy"},
                  "archive_observation": observed, "newest_verified_off_machine": verified,
                  "newest_declared_off_machine": declared}
        with (mock.patch.object(backup, "current_config", return_value={"replica_enabled": replica, "targets": []}),
              mock.patch.object(backup, "_archive_status", return_value=fields)):
            return backup.protection(None, TENANT, now=AT, replica_synchronized=synchronized)

    def test_p94_protection_statement_rows_and_dated_looks(self):
        # Core 6.35 §12.7.
        verified = {"cut": 41, "cut_at": "2026-12-26T03:00:00+00:00", "closure": {"closure": "closed"},
                    "check_state": "verified", "read_at": "2026-12-26T03:01:00+00:00", "read_kind": "bytes",
                    "listed_at": "2026-12-27T12:00:00+00:00"}
        observed = {"check_state": "could_not_check", "listed_at": "2026-12-27T12:00:00+00:00"}
        for options, row, wording in (
                ({}, "none", "No off-machine recovery established"),
                ({"declared": copy(3)}, "declared_only", "Unknown to UPMS; shown as declared"),
                ({"declared": copy(3), "observed": observed}, "unknown", "Not known; its last looks are shown"),
                ({"verified": verified, "observed": verified, "declared": copy(3)}, "verified_off_machine",
                 "Saved point 2026-12-26T03:00:00+00:00 (cut 41). "
                 "A basis for an estimate, not a promise that a restore will work. "
                 "Changes after the saved point may be lost, including deletions, restrictive controls and objections. "
                 "More may be lost if the backup cannot be used "
                 "(read 2026-12-26T03:01:00+00:00, bytes; listed 2026-12-27T12:00:00+00:00)"),
                ({"replica": True, "synchronized": True, "verified": verified, "observed": verified},
                 "replica", "Nothing acknowledged")):
            with self.subTest(row=row):
                statement = self.protection(**options)
                loss = statement["would_lose"]
                self.assertEqual((loss["row"], loss["text"]), (row, wording))
                if "observed" in options:
                    self.assertEqual(statement["archive_observation"], options["observed"])

    def test_p51w_declared_folder_does_not_hide_uncertainty(self):
        state = self.protection(observed={"check_state": "could_not_check"}, declared=copy(1))
        self.assertEqual(state["would_lose"]["row"], "unknown")
        self.assertIn("protection could not be checked", state["l0_line"])

    def test_p51w_a_replica_that_does_not_count_suppresses_no_archive_warning(self):
        """Core §12.7 with Amendment 26 (D-237)."""
        for observed in (None, {"check_state": "could_not_check"}):
            with self.subTest(observed=observed):
                state = self.protection(replica=True, observed=observed)
                self.assertFalse(state["replica_synchronized"])
                self.assertEqual(state["warnings"], ["could_not_check" if observed else "no_verified_off_machine_copy"])
                self.assertIn("see upms backup status", state["l0_line"])

    def test_BK6_only_the_two_archive_warnings_wait_for_a_replica(self):
        """Core §12.7 with Amendment 26 (D-237): L0 omits these two for the replica's sake, and no other."""
        fields = {"targets": [], "warnings": {"no_verified_off_machine_copy", "last_attempt_failed"},
                  "archive_observation": None, "newest_verified_off_machine": None, "newest_declared_off_machine": None}
        with (mock.patch.object(backup, "current_config", return_value={"replica_enabled": True, "targets": []}),
              mock.patch.object(backup, "_archive_status", return_value=fields)):
            state = backup.protection(None, TENANT, now=AT, replica_counted_lately=True)
        self.assertEqual(state["warnings"], ["no_verified_off_machine_copy", "last_attempt_failed"])
        self.assertEqual(state["l0_line"], "Backup: last archive attempt failed; see upms backup status")
