"""Optional backup, increment 5 (D4 0.48 §14.5, §14.4 step 1, §15; evidence 1.50 BK-1, BK-2,
BK-6, BK-8, BK-9 and BK-10 (b), (d), in the parts this increment builds)."""
from __future__ import annotations

import gc
import base64
import contextlib
import datetime as dt
import hashlib
import io
import json
import os
import shutil
import stat
import tarfile
import tempfile
import threading
import time
import unittest
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from unittest import mock

import psycopg
import pyrage
import zstandard
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from pyrage import x25519

from upms import archive, archive_ops, backup, crypto, recovery_log as rl
from upms.capture import capture_direct, parse_payload_ref
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations, PermissionRevision
from upms.objectstore import ObjectStore

from .base import TenantCase, cluster
from .test_recovery_log import failing_open, local_fault

PG_BIN = os.environ.get("UPMS_PG_BIN", "")
LOG_KEY = b"K" * 32
MARKER = "zebra-marker-7731 Project Nightjar"


class Crash(Exception):
    """A simulated process failure at a named point."""


def crash_at(point: str):
    def hook(p: str) -> None:
        if p == point:
            raise Crash(point)
    return hook


def off_machine_stand_in():
    """The tests have no provider. Where a test needs an off-machine copy, a remote target stands
    in for one here, and only here: in production a remote whose bytes resolve to this machine is
    not off-machine (F-I5U-03)."""
    return mock.patch.object(backup, "off_machine", lambda t, dump: t["class"] == "remote")


class FixtureWriter(backup.Writer):
    def protection(self, conn, *, now=None):
        from contextlib import suppress
        from types import SimpleNamespace

        from upms import archive_looks, archive_ops

        at = now or backup._now()
        tenant, dsn = self.tenant_id, self.ops.committer.conninfo
        cfg = backup.current_config(conn, tenant) or {}
        work = archive_ops.ArchiveOperations(SimpleNamespace(cfg=SimpleNamespace(tenant=tenant)),
                                             self.principal, log=mock.Mock())
        dump = backup.rclone_config_dump(self.rclone_config, self.rclone)
        for settings in cfg.get("targets", []):
            rows = backup.archive_copies(conn, tenant, settings["target_id"])
            proved = list(self.proved(conn, rows).values())
            for kind in ("list", "read"):
                with archive_looks.transaction(dsn, tenant) as txn, mock.patch.object(backup, "_now", return_value=at):
                    look = work._enter_look(txn, settings, kind, proved)
                if look is None:
                    continue
                key, name, witness, expected_place = look
                outcome = {"error": "target_unavailable"}
                with suppress(OSError, UpmsError):
                    target = backup.open_target(settings, rclone_config=self.rclone_config, rclone=self.rclone)
                    place = list(backup.physical_place(settings, dump))
                    if target.remote:
                        outcome = ({"place": place, "listing": target.look_listing()} if name is None else
                                   {"place": place, "status": target.look_read(name, **witness)})
                    else:
                        observed = target.look(name, witness, expected_place)
                        outcome = {**observed, "place": list(observed["place"])} if observed.get("place") else observed
                with archive_looks.transaction(dsn, tenant) as txn:
                    archive_looks.close(txn, tenant, key, outcome, at)
        return backup.protection(conn, tenant, now=at, writer=self)


class BackupCase(TenantCase):
    """One tenant in mode ``archive``: a local-only recovery log (no off-site copy)."""

    seed_log = True          # write one logged operation in the fixture

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tmp = os.path.realpath(tempfile.mkdtemp(prefix="upmsbk"))
        cls.store = ObjectStore(os.path.join(cls.tmp, "objects"))
        cls.local_log = rl.FileLogCopy(os.path.join(cls.tmp, "local.log"))
        cls.log = rl.RecoveryLog(LOG_KEY, cls.local_log, None)
        cls.ops = LoggedOperations(cls.committer, cls.log,
                                   {**backup.handlers(cls.tenant), "permission_revision": PermissionRevision()})
        cls.staging = os.path.join(cls.tmp, "staging")
        os.mkdir(cls.staging, 0o700)
        cls.instance = "inst-" + new_id()[:8]
        cls.owner = cls.ids["owner"]
        cls.recovery = cls.ids["services"]["recovery"]
        for i in range(3):
            r = capture_direct(cls.committer, cls.store, principal=cls.owner, request_id=new_id(),
                               scope=cls.ids["scope"], text=f"{MARKER} note {i}".encode())
            assert r.outcome == "committed", r.result
        if cls.seed_log:
            r = cls.ops.run(principal=cls.owner, request_id=new_id(), operation="permission_revision",
                            args={"scope_id": cls.ids["scope"], "expected_revision": 1,
                                  "entries": [{"who": "owner", "rights": "rwcm"},
                                              {"who": "other", "rights": "----"}]})
            assert r.outcome == "committed", r.result

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()                             # close first (F-11B-R4-04)
        shutil.rmtree(cls.tmp, ignore_errors=True)          # then the store, logs, staging and targets

    def dir(self, name: str) -> str:
        d = os.path.join(self.tmp, name + "-" + new_id()[:6])
        os.mkdir(d, 0o700)
        return d

    def local_target(self, policy="single", keep=None, klass="local") -> dict:
        t = {"target_id": new_id(), "class": klass, "policy": policy,
             "locator": {"path": self.dir("target")}}
        if keep is not None:
            t["keep_latest"] = keep
        return t

    @classmethod
    def enable_cls(cls, targets: list[dict]) -> archive.Kit:
        """Offer a kit and activate it with the code the owner reads from it (F-I5B-04)."""
        offer = backup.offer_kit(cls.kms, cls.instance)
        offer.activate(cls.ops, owner=cls.owner, typed_code=offer.code, targets=targets)
        return offer.kit

    def enable(self, targets: list[dict]) -> archive.Kit:
        return self.enable_cls(targets)

    def writer(self, **kw) -> backup.Writer:
        args = dict(ops=self.ops, store=self.store, kms=self.kms, log_key=LOG_KEY, instance=self.instance,
                    data_dir=self.tmp, staging_root=self.staging, pg_bin=PG_BIN,
                    recovery_principal=self.recovery,
                    # A class that configures remotes keeps its rclone configuration for every run:
                    # without it, its remotes are unresolved and refuse every target (F-I5T-03).
                    rclone_config=getattr(self, "rclone_conf", None))
        args.update(kw)
        return FixtureWriter(**args)

    def flip_log(self):
        """Damage the first entry of the real log. A second call repairs it."""
        path = Path(self.local_log.path)
        raw = bytearray(path.read_bytes())
        raw[len(self.local_log.frames()[0]) - 1] ^= 1
        path.write_bytes(raw)

    def state_of(self, target_id: str) -> list[tuple[str, str]]:
        return [(c["name"], c["state"]) for c in self.writer().copies(target_id)]

    def scratch_db(self) -> str:
        name = "scratch_" + new_id()[:10]
        cluster().create_database(name)
        return cluster().conninfo(name)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ContainedSwitch(BackupCase):
    def test_RL1_disable_only_while_the_receipt_scope_is_contained(self):
        # §14.5. Exercise the real log, authorization, configuration and decision
        # in process. Stand in only for the unavailable replica's mode control.
        replica = mock.Mock(active=True, log_conflicted=False, configuration_pending=False, startup_pending=False)
        replica.disable.side_effect = lambda kms: setattr(replica, "active", False)
        self.ops.replica = replica
        self.ops.contained[self.ids["scope"]] = self.log.head
        args = dict(owner=self.owner, targets=[], recovery_public_key=None, signing_public_key=None)
        # The switch alone is permitted: not the other mode, and no other setting with it (F-RP9-02).
        offer = backup.offer_kit(self.kms, self.instance)
        keys = dict(recovery_public_key=offer.kit.recovery_recipient, signing_public_key=offer.kit.signing_public_key)
        for change in (dict(replica_enabled=True), dict(replica_enabled=False, **keys),
                       dict(replica_enabled=False, targets=[self.local_target()], **keys)):
            with self.subTest(change=sorted(change)), self.assertRaises(UpmsError) as denied:
                backup.set_config(self.ops, **{**args, **change})
            self.assertEqual(denied.exception.code, "restore_unresolved")
        request = dict(principal=self.owner, request_id=new_id(), operation="backup_config", args={
            "expected_revision": 0, "replica_enabled": False, "targets": [], "recovery_public_key": None,
            "signing_public_key": None})
        result = self.ops.run(**request)
        self.assertEqual(result.outcome, "committed")
        self.assertFalse(replica.active)
        # §6.2: the exact repeat returns the first result, although the scope is still contained (F-RP9-01).
        try:
            again = self.ops.run(**request)
            again = again.outcome, again.replayed, again.result
        except UpmsError as error:
            again = error.code
        self.assertEqual(again, ("committed", True, result.result))
        # Restore left this very entry unresolved: no rule decides it, so its repeat stays refused.
        binding = self.ops.committer.binding(self.owner, request["request_id"], "backup_config", request["args"])
        entry = self.ops.committer.stored(self.ops.committer._connection(), binding)[4]
        with mock.patch.object(self.ops, "unresolved", {entry}), self.assertRaises(UpmsError) as denied:
            self.ops.run(**request)
        self.assertEqual(denied.exception.code, "restore_unresolved")
        self.assertIn(self.ids["scope"], self.ops.contained)
        with self.assertRaises(UpmsError) as denied:
            backup.set_config(self.ops, replica_enabled=False, **args)
        self.assertEqual(denied.exception.code, "restore_unresolved")


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class KitAndBuild(BackupCase):
    """BK-1 (build, validation, test restore), BK-8 (the kit), T174."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.target = {"target_id": new_id(), "class": "local", "policy": "dated", "keep_latest": 5,
                      "locator": {"path": tempfile.mkdtemp(prefix="upmstgt", dir=cls.tmp)}}
        cls.kit = cls.enable_cls([cls.target])
        out = cls.writer(cls).run()
        assert [o.state for o in out] == ["current"], out
        cls.name = out[0].name
        cls.path = os.path.join(cls.target["locator"]["path"], cls.name)

    def test_kit_round_trip_and_no_private_key_stored(self):
        kit = archive.Kit.parse(self.kit.dumps())
        self.assertEqual(kit, self.kit)
        self.assertTrue(kit.recovery_identity.startswith("AGE-SECRET-KEY-1"))
        # BK-8: the recovery private key appears nowhere UPMS writes: key store, log, data, staging.
        ident = self.kit.recovery_identity
        # The key's text, lower-cased, and hex and base64 encodings of it (BK-8: "and its encodings").
        needles = [ident.encode(), ident.lower().encode(), ident.encode().hex().encode(),
                   ident.lower().encode().hex().encode(), base64.b64encode(ident.encode())[:40]]
        for root in (self.keydir, self.tmp):
            for d, _, files in os.walk(root):
                for f in files:
                    with open(os.path.join(d, f), "rb") as fh:
                        data = fh.read()
                    for n in needles:
                        self.assertNotIn(n, data, os.path.join(d, f))
        rows = self.sql("SELECT recovery_public_key, signing_public_key FROM canonical.backup_config"
                        " WHERE tenant_id = %s ORDER BY revision_no DESC LIMIT 1", (self.tenant,))
        self.assertEqual(rows[0], (self.kit.recovery_recipient, self.kit.signing_public_key))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_config WHERE recovery_public_key"
                                  " LIKE 'AGE-SECRET%%'")[0][0], 0)

    def test_name_carries_only_instance_time_and_identity(self):
        m = archive.NAME.fullmatch(self.name)
        self.assertIsNotNone(m)
        self.assertEqual(m["instance"], self.instance)
        # BK-7 (part): the target's bytes and names carry no marker text, scope or title.
        with open(self.path, "rb") as f:
            data = f.read()
        for needle in (MARKER.encode(), b"Nightjar", self.ids["scope"].encode()):
            self.assertNotIn(needle, data)
            self.assertNotIn(needle.decode(), " ".join(os.listdir(self.target["locator"]["path"])))

    def test_validate_and_test_restore_match_the_cut(self):
        work = os.path.join(self.dir("work"), "v")
        v = archive.validate(self.path, self.kit, work, pg_bin=PG_BIN)
        m = v.manifest
        self.assertEqual(m["instance"], self.instance)
        self.assertEqual(m["payloads"], 3)
        self.assertEqual(m["closure"], {"closure": "closed"})
        self.assertNotIn("serving", json.dumps(m["row_counts"]))
        self.assertEqual(m["cut"], self.sql("SELECT lower(covered_positions) FROM canonical.backup_inventory"
                                            " WHERE name = %s", (self.name,))[0][0])
        before = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s", (self.tenant,))
        report = archive.test_restore(v, scratch_conninfo=self.scratch_db(), pg_bin=PG_BIN)
        self.assertTrue(report["ok"], report)
        self.assertTrue(report["signing_key_matches_kit"])
        self.assertEqual(report["payloads"]["mismatched"], 0)
        # The live instance is unchanged by the test restore.
        self.assertEqual(self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                  (self.tenant,)), before)

    def test_payloads_decrypt_with_the_archived_keys(self):
        work = os.path.join(self.dir("work"), "v")
        v = archive.validate(self.path, self.kit, work, pg_bin=PG_BIN)
        keys = v.keys()
        self.assertEqual(bytes.fromhex(keys["log_key"]), LOG_KEY)
        ref = self.sql("SELECT payload_ref FROM canonical.event WHERE tenant_id = %s LIMIT 1", (self.tenant,))[0][0]
        unit, digest, _ = parse_payload_ref(ref)
        with open(v.part(f"payloads/{unit}"), "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), digest)
        self.assertIn(self.ids["scope_key_ref"], keys["scope_keys"])

    # -------------------------------------------------- BK-1 negatives (a) to (e)

    def test_a_another_recovery_key(self):
        other = archive.Kit(self.instance, str(x25519.Identity.generate()), self.kit.signing_public_key)
        with self.assertRaises(UpmsError) as e:
            archive.validate(self.path, other, os.path.join(self.dir("w"), "v"), pg_bin=PG_BIN)
        self.assertEqual(e.exception.code, "recovery_key_mismatch")

    def test_b_kit_with_another_signing_key(self):
        other_pub = archive.signing_public_hex(Ed25519PrivateKey.generate().private_bytes_raw())
        other = archive.Kit(self.instance, self.kit.recovery_identity, other_pub)
        with self.assertRaises(UpmsError) as e:
            archive.validate(self.path, other, os.path.join(self.dir("w"), "v"), pg_bin=PG_BIN)
        self.assertEqual(e.exception.code, "archive_signature_invalid")

    def test_c_one_flipped_ciphertext_byte(self):
        bad = os.path.join(self.dir("w"), "bad.upmsarc")
        shutil.copyfile(self.path, bad)
        _, start, end, _ = archive.read_header(bad)
        with open(bad, "r+b") as f:
            f.seek((start + end) // 2)
            b = f.read(1)
            f.seek((start + end) // 2)
            f.write(bytes([b[0] ^ 1]))
        with self.assertRaises(UpmsError) as e:
            archive.validate(bad, self.kit, os.path.join(self.dir("w"), "v"), pg_bin=PG_BIN)
        self.assertEqual(e.exception.code, "archive_signature_invalid")

    def test_d_part_digest_differs_in_a_resigned_archive(self):
        bad = repack(self.path, self.kit, self.kms, os.path.join(self.dir("w"), "bad.upmsarc"),
                     tamper_part="config/instance.json")
        with self.assertRaises(UpmsError) as e:
            archive.validate(bad, self.kit, os.path.join(self.dir("w"), "v"), pg_bin=PG_BIN)
        self.assertEqual(e.exception.code, "archive_failed")
        self.assertEqual(e.exception.fields["part"], "config/instance.json")

    def test_e_manifest_instance_differs_from_kit(self):
        other = archive.Kit("someone-else", self.kit.recovery_identity, self.kit.signing_public_key)
        with self.assertRaises(UpmsError) as e:
            archive.validate(self.path, other, os.path.join(self.dir("w"), "v"), pg_bin=PG_BIN)
        self.assertEqual(e.exception.code, "archive_identity_mismatch")

    def test_forensic_purpose_refuses_even_with_a_valid_service_archive_signature(self):
        work = self.dir("forensic")
        path = repack(self.path, self.kit, self.kms, os.path.join(work, "forensic.upmsarc"),
                      manifest_patch={"purpose": "forensic_only"})
        self.assertEqual(archive.verify_signature(path, self.kit),
                         archive.verify_signature(self.path, self.kit))
        with self.assertRaises(UpmsError) as refused:
            archive.validate(path, self.kit, os.path.join(work, "verify"), pg_bin=PG_BIN)
        self.assertEqual(refused.exception.code, "archive_failed")
        self.assertEqual(refused.exception.fields, {"reason": "forensic_only", "part": "manifest"})

    def test_missing_payload_fails_the_build_and_publishes_nothing(self):
        ref = self.sql("SELECT payload_ref FROM canonical.event WHERE tenant_id = %s ORDER BY revision_id"
                       " LIMIT 1", (self.tenant,))[0][0]
        unit, _, _ = parse_payload_ref(ref)
        path = self.store._committed_path(unit)
        saved = open(path, "rb").read()

        def hook(point):
            if point == "archive.before_payloads":
                os.unlink(path)               # removed despite the pin, during the build
        before = set(os.listdir(self.target["locator"]["path"]))
        try:
            with self.assertRaises(UpmsError) as e:
                self.writer(hook=hook).run()
            self.assertEqual(e.exception.fields.get("reason"), "incomplete")
        finally:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            os.write(fd, saved)
            os.close(fd)
        self.assertEqual(set(os.listdir(self.target["locator"]["path"])), before)
        last = self.sql("SELECT state, failure FROM canonical.backup_inventory WHERE target = %s"
                        " ORDER BY state_at DESC LIMIT 1", (self.target["target_id"],))[0]
        self.assertEqual(last, ("failed", "incomplete"))

    def test_loss_after_pin_closes_the_session_before_snapshot(self):
        from contextlib import contextmanager
        from upms.db.serving import ServingDSN

        stopped = False
        seen = []

        @contextmanager
        def admit():
            if stopped:
                raise UpmsError("fenced")
            yield

        def hook(point):
            nonlocal stopped
            seen.append(point)
            if point == "archive.after_pin":
                stopped = True

        with mock.patch.object(self.committer, "conninfo", ServingDSN(self.committer.conninfo, admit)), \
                self.assertRaises(UpmsError) as refusal:
            self.writer(hook=hook).run()
        self.assertEqual(refusal.exception.code, "fenced")
        self.assertIn("archive.after_pin", seen)
        self.assertNotIn("archive.after_export", seen)
        self.assertFalse(archive.pinned(self.committer._connection(), self.tenant))

    def test_pin_is_held_during_the_build_only(self):
        seen = []

        def hook(point):
            if point == "archive.after_snapshot":
                seen.append(archive.pinned(self.committer._connection(), self.tenant))
        self.writer(hook=hook).run()
        self.assertEqual(seen, [True])
        self.assertFalse(archive.pinned(self.committer._connection(), self.tenant))

    def test_new_recovery_key_keeps_the_signing_key(self):
        new_kit = self.enable([self.target])
        self.assertNotEqual(new_kit.recovery_identity, self.kit.recovery_identity)
        self.assertEqual(new_kit.signing_public_key, self.kit.signing_public_key)
        out = self.writer().run()
        later = os.path.join(self.target["locator"]["path"], out[0].name)
        with self.assertRaises(UpmsError) as e:
            archive.validate(later, self.kit, os.path.join(self.dir("w"), "v"), pg_bin=PG_BIN)
        self.assertEqual(e.exception.code, "recovery_key_mismatch")
        archive.validate(later, new_kit, os.path.join(self.dir("w"), "v2"), pg_bin=PG_BIN)
        archive.validate(self.path, self.kit, os.path.join(self.dir("w"), "v3"), pg_bin=PG_BIN)   # the earlier one still opens
        # Restore the original configuration's key for the other tests of this class.
        backup.set_config(self.ops, owner=self.owner, replica_enabled=False, targets=[self.target],
                          recovery_public_key=self.kit.recovery_recipient,
                          signing_public_key=self.kit.signing_public_key)

    def test_only_the_owner_changes_the_configuration(self):
        r = backup.set_config(self.ops, owner=self.recovery, replica_enabled=False, targets=[self.target],
                              recovery_public_key=self.kit.recovery_recipient,
                              signing_public_key=self.kit.signing_public_key)
        self.assertEqual((r.outcome, r.result["error"]), ("void", "forbidden"))


def repack(path: str, kit: archive.Kit, kms, out: str, *, tamper_part: str | None = None,
           manifest_patch: dict | None = None, drop_part: str | None = None,
           keys_patch=None, manifest_drop: str | None = None) -> str:
    """Re-encrypt and re-sign an archive with one change (a test-only forgery with the
    instance's own signing key, so only the inner checks can catch it). ``tamper_part``
    changes a part's bytes but not its digest; ``drop_part`` removes a member and its digest
    entry; ``keys_patch`` rewrites the decrypted key part and updates its digest, as a
    producer bug would."""
    work = tempfile.mkdtemp(prefix="repack")
    v = archive.validate(path, kit, os.path.join(work, "v"), pg_bin=PG_BIN)
    m = dict(v.manifest)
    files = list(v.files)
    if tamper_part:
        with open(v.part(tamper_part), "ab") as f:
            f.write(b" ")
    if drop_part:
        os.unlink(v.part(drop_part))
        files.remove(drop_part)
        m["parts"] = {k: d for k, d in m["parts"].items() if k != drop_part}
    if keys_patch:
        keys = keys_patch(v.keys())
        data = pyrage.encrypt(json.dumps(keys, sort_keys=True).encode(),
                              [x25519.Recipient.from_str(kit.recovery_recipient)])
        with open(v.part(archive.KEYS_PART), "wb") as f:
            f.write(data)
        m["parts"] = dict(m["parts"], **{archive.KEYS_PART: hashlib.sha256(data).hexdigest()})
    if manifest_patch:
        m.update(manifest_patch)
    if manifest_drop:
        m.pop(manifest_drop)
    with open(v.part("manifest.json"), "wb") as f:
        f.write(json.dumps(m, sort_keys=True).encode())
    buf = io.BytesIO()
    with zstandard.ZstdCompressor().stream_writer(buf, closefd=False) as z:
        with tarfile.open(fileobj=z, mode="w|") as tar:
            for f in ["manifest.json"] + files:
                tar.add(v.part(f), arcname=f)
    cipher = pyrage.encrypt(buf.getvalue(), [x25519.Recipient.from_str(kit.recovery_recipient)])
    signing = Ed25519PrivateKey.from_private_bytes(kms.get_secret(archive.SIGNING_SECRET))
    sig = signing.sign(archive._sign_message(v.archive_id, hashlib.sha256(cipher).digest()))
    header = json.dumps({"format": 1, "archive_id": v.archive_id}, sort_keys=True).encode()
    with open(out, "wb") as f:
        f.write(archive.MAGIC + header + b"\n" + cipher + sig + archive.TRAILER)
    shutil.rmtree(work)
    return out


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class Publication(BackupCase):
    """BK-2: the publication protocol and the copy policies (T175)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.kit = None

    def setUp(self):
        self.t = self.local_target()
        self.kit = self.enable([self.t])
        self.tdir = self.t["locator"]["path"]

    def files(self) -> list[str]:
        return sorted(os.listdir(self.tdir))

    def current(self) -> list[str]:
        return [n for n, s in self.state_of(self.t["target_id"]) if s == "current"]

    def test_first_publication_crashes_leave_nothing_current(self):
        for point in ("archive.after_partial", "archive.after_move"):
            with self.subTest(point=point):
                with self.assertRaises(Crash):
                    self.writer(hook=crash_at(point)).run()
                self.assertEqual(self.current(), [])
                p = self.writer().protection(self.committer._connection())
                entry = next(x for x in p["targets"] if x["target_id"] == self.t["target_id"])
                self.assertIsNone(entry["last_verified_success"])
        out = self.writer().run()                    # a retry publishes one
        self.assertEqual(out[0].state, "current")
        self.assertEqual(self.files(), [out[0].name])
        self.assertEqual(self.current(), [out[0].name])
        self.assertNotIn("staged", [s for _, s in self.state_of(self.t["target_id"])])

    def test_p37r3_a_damaged_or_missing_key_store_costs_no_copy_and_leaves_a_failed_attempt(self):
        """BK-2, BK-6 and A14: a failed attempt can be recorded only with a usable result key."""
        path, scope, signer = self.kms._path, self.ids["scope_key_ref"], archive.SIGNING_SECRET
        with open(path) as f:
            good = json.load(f)
        kms = {"reason": "incomplete", "detail": "KmsUnavailable"}
        signing = {"reason": "incomplete", "part": "signing_key"}
        missing = {"reason": "incomplete", "part": "keys", "kind": "scope_key", "key_id": scope}

        def copies():
            return {c["backup_id"]: c for c in self.writer().copies(self.t["target_id"])}

        def refused(name, content, cause, sealed_receipts=False):
            with self.subTest(name):
                head, known = self.log.head, copies()
                kept, = self.current()
                os.unlink(path)
                if content is not None:
                    with open(path, "w") as f:
                        f.write(content if isinstance(content, str) else json.dumps(content))
                try:
                    with self.assertRaises(UpmsError) as caught:
                        self.writer(prefix_deadline_s=0.3, poll_s=0.05).run()
                    if name in ("lost scope key", "another scope key"):
                        self.assertEqual(self.ops.resolve_unresolved(), [],
                                         "startup resolution still needs the damaged archive key")
                finally:
                    with open(path, "w") as f:
                        json.dump(good, f)
                self.assertEqual((self.files(), self.current()), ([kept], [kept]))
                added = self.log.entries()[head:]
                if not sealed_receipts:
                    self.assertEqual(caught.exception.code, "payload_unavailable")
                    self.assertEqual(copies(), known)
                    self.assertEqual(added, [], "an unusable result key was discovered after log admission")
                    self.assertEqual(self.ops.resolve_unresolved(), [])
                    return
                self.assertEqual(caught.exception.code, "archive_failed")
                for field, value in cause.items():
                    self.assertEqual(caught.exception.fields[field], value)
                attempt, = [c for ref, c in copies().items() if ref not in known]
                self.assertEqual((attempt["state"], attempt["attempt"], attempt["failure"], attempt["may_exist"]),
                                 ("failed", "failed", "incomplete", False))
                self.assertIn("last_attempt_failed", self.writer().protection(self.committer._connection())["warnings"])
                self.assertEqual([e.body["kind"] for e in added], ["archive_copy", "commit"] * 2)
                refs = [e.body["result_ref"] for e in added[1::2]]
                rows = self.sql("SELECT sealed, deletion_receipt FROM canonical.result_record WHERE result_id = ANY(%s)"
                                " ORDER BY commit_position", (refs,))
                for ref, (sealed, clear), state in zip(refs, rows, ("staged", "failed"), strict=True):
                    self.assertIsNotNone(sealed)
                    self.assertIsNone(clear)
                    expected = {"backup_id": attempt["backup_id"], "state": state}
                    self.assertEqual(self.committer.open_result(self.committer._connection(), ref), expected)

        self.assertEqual(self.writer().run()[0].state, "current")
        for case in (("missing", None, kms), ("cut", json.dumps(good)[:40], kms), ("empty", "{}", signing),
                     ("short scope key", {**good, scope: "00"}, kms),
                     ("lost scope key", {k: v for k, v in good.items() if k != scope}, missing),
                     ("short signing key", {**good, signer: "00"}, signing, True),
                     ("another signing key", {**good, signer: "ab" * 32}, signing, True),
                     ("another scope key", {**good, scope: "ab" * 32}, {"reason": "incomplete", "part": "keys"})):
            refused(*case)
        second, = self.writer().run()
        self.assertEqual((second.state, self.files()), ("current", [second.name]))
        checked = archive.validate(os.path.join(self.tdir, second.name), self.kit, os.path.join(self.dir("work"), "v"),
                                   pg_bin=PG_BIN)
        self.assertTrue(archive.test_restore(checked, scratch_conninfo=self.scratch_db(), pg_bin=PG_BIN)["ok"])

    def assert_build_failed(self, caught, reason):
        """D4 §18 with Amendment 19 (D-230): a fault of a run answers with the run's refusal."""
        refusal = caught.exception.to_dict()
        self.assertEqual((refusal["error"], refusal.get("reason")), ("archive_failed", reason))

    def assert_failed_record(self, error, fields):
        reply = error.fields.copy()
        outcome, = reply.pop("outcomes")
        self.assertEqual(reply, fields)
        copy = next(c for c in self.writer().copies() if c["backup_id"] == outcome["backup_id"])
        self.assertEqual((outcome["target_id"], outcome["name"], outcome["state"], outcome["failure"]),
                         (copy["target_id"], copy["name"], "failed", copy["failure"]))
        self.assertEqual(copy["attempt"], "failed")

    def assert_restorable(self, name, kit=None):
        v = archive.validate(os.path.join(self.tdir, name), kit or self.kit, os.path.join(self.dir("work"), "v"),
                             pg_bin=PG_BIN)
        report = archive.test_restore(v, scratch_conninfo=self.scratch_db(), pg_bin=PG_BIN)
        self.assertTrue(report["ok"], report)
        self.assertTrue(report["cut_matches"])
        self.assertEqual(report["signature"], "valid")
        self.assertEqual(report["log"]["authenticated"], v.manifest["log"]["last"])

    def test_p41r_a_damaged_wrap_refuses_the_build_and_names_the_key(self):
        """BK-1/2: intact sibling wraps cannot qualify the copy containing a damaged required wrap."""
        good, = self.writer().run()
        (row, version, kind, wrapped), = self.sql(
            "SELECT key_id, key_version, key_kind, wrapped_key FROM canonical.key_inventory WHERE scope_key_ref = %s"
            " ORDER BY commit_position, key_id LIMIT 1", (self.ids["scope_key_ref"],))
        change = "UPDATE canonical.key_inventory SET wrapped_key = %s WHERE key_id = %s"
        for damaged in (b"", b"?" + bytes(wrapped)[1:], bytes(wrapped)[:-1] + bytes([wrapped[-1] ^ 1])):
            with self.subTest(format=damaged[:1]):
                self.sql(change, (damaged, row))
                try:
                    with self.assertRaises(UpmsError) as caught:
                        self.writer().run()
                    self.assert_failed_record(caught.exception, {"reason": "incomplete", "part": "keys",
                                                                 "kind": kind, "key_id": row, "key_version": version})
                    self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))
                finally:
                    self.sql(change, (wrapped, row))
        self.assert_restorable(good.name)
        retry, = self.writer().run()
        self.assertEqual((self.files(), self.current()), ([retry.name], [retry.name]))
        self.assert_restorable(retry.name)

    def test_p41_open_every_payload_and_sealed_result_before_retention(self):
        good, = self.writer().run()
        real = archive.crypto.open_sealed
        events = self.sql("SELECT payload_ref FROM canonical.event ORDER BY revision_id")
        last_unit = archive.parse_payload_ref(events[-1][0])[0]
        (last_result,), = self.sql("SELECT result_id FROM canonical.result_record WHERE sealed IS NOT NULL"
                                   " ORDER BY result_id DESC LIMIT 1")
        for want_kind, want_subject, part in (("payload", last_unit, "payloads"),
                                               ("result", last_result, "sealed_records")):
            def refuse_one(key, tenant, subject, kind, sealed):
                if (kind, subject) == (want_kind, want_subject):
                    raise ValueError("wrong data key")
                return real(key, tenant, subject, kind, sealed)

            with self.subTest(part=part), mock.patch.object(archive.crypto, "open_sealed", refuse_one):
                with self.assertRaises(UpmsError) as caught:
                    self.writer().run()
                fields = {"reason": "incomplete", "part": part}
                if want_kind == "result":
                    fields.update(kind="result", result_id=last_result)
                self.assert_failed_record(caught.exception, fields)
                self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))
        retry, = self.writer().run()
        self.assertEqual((self.files(), self.current()), ([retry.name], [retry.name]))
        self.assert_restorable(retry.name)

    def test_p41r_cut_reads_sealed_results_in_bounded_server_batches(self):
        self.writer().run()
        portal, observed = [], []
        cursor = archive.psycopg.Connection.cursor
        open_sealed = archive.crypto.open_sealed

        def watch_cursor(conn, *args, **kwargs):
            opened = cursor(conn, *args, **kwargs)
            if kwargs.get("name") == "archive_cut_results":
                portal.append(opened)
            return opened

        def check_batch(key, tenant, subject, purpose, sealed):
            if purpose == "result" and portal and not portal[0].closed:
                cut, = portal
                active, = cut.connection.execute(
                    "SELECT count(*) FROM pg_cursors WHERE name = %s", (cut.name,)).fetchone()
                observed.append((cut.itersize, active))
            return open_sealed(key, tenant, subject, purpose, sealed)

        with mock.patch.object(archive.psycopg.Connection, "cursor", watch_cursor), \
                mock.patch.object(archive.crypto, "open_sealed", check_batch):
            self.assertEqual(self.writer().run()[0].state, "current")
        self.assertEqual(len(portal), 1, "the cut must use a server cursor")
        cut = portal[0]
        self.assertTrue(observed)
        self.assertTrue(all(0 < batch <= 64 and active == 1 for batch, active in observed))
        self.assertTrue(cut.closed)

    def test_p41r_failed_attempt_seals_both_receipts_with_working_key(self):
        head = self.log.head
        with mock.patch.object(backup.Writer, "transfer_session", side_effect=OSError("transfer setup")):
            with self.assertRaises(UpmsError) as caught:
                self.writer().run()
            self.assert_build_failed(caught, "target_unavailable")
        refs = [e.body["result_ref"] for e in self.log.entries()[head:] if e.body["kind"] == "commit"]
        rows = self.sql("SELECT result_id, sealed, deletion_receipt FROM canonical.result_record"
                        " WHERE result_id = ANY(%s) ORDER BY commit_position", (refs,))
        copy, = self.writer().copies(self.t["target_id"])
        self.assertEqual(copy["attempt"], "failed")
        self.assertEqual(len(rows), 2)
        for (ref, sealed, clear), state in zip(rows, ("staged", "failed"), strict=True):
            self.assertIsNotNone(sealed)
            self.assertIsNone(clear)
            expected = {"backup_id": copy["backup_id"], "state": state}
            self.assertEqual(self.committer.open_result(self.committer._connection(), ref), expected)

    def test_p41_retired_derived_wrap_needs_a_recorded_removal(self):
        key_id = new_id()
        self.sql("INSERT INTO canonical.key_inventory"
                 " (key_id, key_version, tenant_id, commit_position, committed_at, key_kind, subject_ref,"
                 "  wrapped_key, scope_key_ref, state, wrapped_removed_position)"
                 " SELECT %s, 1, tenant_id, commit_position, committed_at, 'segment', %s, ''::bytea,"
                 " scope_key_ref, 'retired', commit_position FROM canonical.scope WHERE scope_id = %s",
                 (key_id, new_id(), self.ids["scope"]))
        try:
            good, = self.writer().run()
            self.assertEqual(good.state, "current")
            self.assert_restorable(good.name)
            self.sql("UPDATE canonical.key_inventory SET wrapped_removed_position = NULL WHERE key_id = %s", (key_id,))
            with self.assertRaises(UpmsError) as caught:
                self.writer().run()
            self.assert_failed_record(caught.exception, {"reason": "incomplete", "part": "keys",
                                                         "kind": "segment", "key_id": key_id, "key_version": 1})
            self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))
        finally:
            self.sql("DELETE FROM canonical.key_inventory WHERE key_id = %s", (key_id,))

    def test_p41_legacy_sealed_receipt_is_neither_rewritten_nor_ignored(self):
        good, = self.writer().run()
        receipt = {"backup_id": new_id(), "state": "failed"}
        key_file = self.kms._path
        with open(key_file) as f:
            keys = json.load(f)
        try:
            with open(key_file, "w") as f:
                json.dump({**keys, self.ids["scope_key_ref"]: "5a" * 32}, f)
            # Seed the historical sealed artifact directly. Today's archive
            # writer refuses the replaced key before writing inventory.
            old = self.committer.commit(principal=self.recovery, request_id=new_id(), operation="archive_copy",
                                        logical_args={}, result_scope=self.ids["scope"],
                                        authorize=lambda txn: None, apply=lambda txn: receipt)
        finally:
            with open(key_file, "w") as f:
                json.dump(keys, f)
        rid = old.result_id

        def remove_fixture_damage():
            self.sql("DELETE FROM canonical.idempotency WHERE result_ref = %s", (rid,))
            self.sql("DELETE FROM canonical.key_inventory WHERE subject_ref = %s", (rid,))
            self.sql("DELETE FROM canonical.result_record WHERE result_id = %s", (rid,))

        self.addCleanup(remove_fixture_damage)
        before = self.sql("SELECT sealed, deletion_receipt FROM canonical.result_record WHERE result_id = %s", (rid,))
        (key_id,), = self.sql("SELECT key_id FROM canonical.key_inventory WHERE subject_ref = %s", (rid,))
        with self.assertRaises(UpmsError) as caught:
            self.writer().run()
        self.assert_failed_record(caught.exception, {"reason": "incomplete", "part": "keys",
                                                     "kind": "unit_data", "key_id": key_id, "key_version": 1})
        self.assertEqual(self.sql("SELECT sealed, deletion_receipt FROM canonical.result_record WHERE result_id = %s",
                                  (rid,)), before)
        self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))
        self.assert_restorable(good.name)

    def test_RP47_result_key_is_rechecked_after_archive_admission(self):
        aid, now = archive.new_archive_id(), backup._now()
        ref = self.ids["scope_key_ref"]
        unwrap = self.kms.unwrap
        admitted = False

        def hook(point):
            nonlocal admitted
            if point == "log.after_local_append":
                admitted = True

        def unavailable(key, wrapped, context):
            if admitted and key == ref:
                raise crypto.ScopeKeyAbsent()
            return unwrap(key, wrapped, context)

        arguments = dict(archive_id=aid, target_id=self.t["target_id"],
                         name=archive.archive_name(self.instance, now, aid), cut=0,
                         cut_at=now.isoformat(), closure={"closure": "unknown"}, state="staged",
                         prior_state=None, may_exist=False, claimed=[], off_machine=False)
        head = self.log.head
        admitted = True
        with mock.patch.object(self.kms, "unwrap", side_effect=unavailable), self.assertRaises(UpmsError) as early:
            self.writer().record(**arguments)
        self.assertEqual(early.exception.to_dict(), {"error": "payload_unavailable", "reason": "key"})
        self.assertEqual(self.log.head, head)
        admitted = False
        with (mock.patch.object(self.log, "hook", side_effect=hook),
              mock.patch.object(self.kms, "unwrap", side_effect=unavailable),
              self.assertRaises(UpmsError) as blocked):
            self.writer().record(**arguments)
        self.assertIs(blocked.exception.fields.get("pending"), True)
        self.assertNotIn(aid, {row["archive_id"] for row in self.writer().copies()})
        position = self.log.head
        self.assertNotIn(position, self.log.resolved())
        self.ops.resolve_unresolved()
        self.assertEqual(self.log.resolved()[position].body["kind"], "commit")

    def test_p41_packaged_log_is_authenticated_before_retention(self):
        good, = self.writer().run()
        real = archive._write_file

        def damaged(path, data):
            if path.endswith(os.path.join("log", "log.bin")):
                data = data[:-1] + bytes([data[-1] ^ 1])
            return real(path, data)

        with mock.patch.object(archive, "_write_file", damaged):
            with self.assertRaises(UpmsError) as caught:
                self.writer().run()
        self.assertEqual(caught.exception.fields["part"], "log/log.bin")
        with self.assertRaises(UpmsError) as caught:
            self.writer(log_key=b"L" * 32).run()
        self.assert_failed_record(caught.exception, {"reason": "incomplete", "part": "log"})
        self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))
        retry, = self.writer().run()
        self.assert_restorable(retry.name)

    def test_p41_configuration_must_match_at_cut_and_promotion(self):
        good, = self.writer().run()
        for point in ("archive.after_pin", "archive.after_move"):
            with self.subTest(point=point):
                kit = None

                def react(stimulus):
                    nonlocal kit
                    if stimulus == point:
                        kit = self.enable([self.t])

                writer = self.writer(hook=react)
                if point == "archive.after_pin":
                    with self.assertRaises(UpmsError) as caught:
                        writer.run()
                    self.assertEqual(caught.exception.fields["reason"], "configuration_changed")
                else:
                    refused, = writer.run()
                    self.assertEqual((refused.state, refused.failure), ("failed", "configuration_changed"))
                self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))
                self.assertIsNotNone(kit)
        self.assert_restorable(good.name)
        retry, = self.writer().run()
        self.assertEqual((self.files(), self.current()), ([retry.name], [retry.name]))
        self.assert_restorable(retry.name, kit)

    def test_p41_final_name_must_still_hold_the_verified_bytes(self):
        good, = self.writer().run()
        for corrupt in (False, True):
            def lose_final(point):
                if point == "archive.after_move":
                    new, = set(self.files()) - {good.name}
                    path = os.path.join(self.tdir, new)
                    if corrupt:
                        with open(path, "r+b") as f:
                            f.seek(-1, os.SEEK_END)
                            f.write(b"?")
                    else:
                        os.unlink(path)

            with self.subTest(corrupt=corrupt):
                refused, = self.writer(hook=lose_final).run()
                self.assertEqual((refused.state, refused.failure), ("failed", "verification_failed"))
                self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))
        retry, = self.writer().run()
        self.assertEqual((self.files(), self.current()), ([retry.name], [retry.name]))
        self.assert_restorable(retry.name)

    def test_p41_recovery_and_return_require_the_committed_bytes(self):
        good, = self.writer().run()
        with self.assertRaises(Crash):
            self.writer(hook=crash_at("archive.after_record")).run()
        writer = self.writer()
        target = backup.LocalTarget(self.t["target_id"], self.tdir)
        later, = set(self.current()) - {good.name}
        path = os.path.join(self.tdir, later)
        with open(path, "rb") as f:
            sound = f.read()
        with open(path, "wb") as f:
            f.write(sound[:-1] + b"?")
        with self.assertRaises(UpmsError) as refused:
            writer.recover(self.t, target)
        self.assertEqual(refused.exception.fields["reason"], "retention_verification_failed")
        self.assertIn(good.name, self.files())
        writer.mark_unreachable(self.t["target_id"], {good.name})
        writer.verify_returns(self.t["target_id"], target, {good.name, later})
        self.assertEqual(self.current(), [good.name])
        with open(path, "wb") as f:
            f.write(sound)
        writer.verify_returns(self.t["target_id"], target, {good.name, later})
        self.assertIn(later, self.current())
        self.assertEqual(writer.recover(self.t, target), [good.name])
        self.assert_restorable(later)

    def test_p41r_a_witnessless_local_copy_returns_and_dated_prunes(self):
        target_cfg = self.local_target(policy="dated", keep=2)
        self.enable([target_cfg])
        writer = self.writer()
        older, newer = [writer.run()[0] for _ in range(2)]
        path = target_cfg["locator"]["path"]
        target = backup.LocalTarget(target_cfg["target_id"], path)
        witnesses = os.path.join(self.tmp, ".archive-publications")
        shutil.rmtree(witnesses, ignore_errors=True)  # legacy or restored inventory
        newer_path = os.path.join(path, newer.name)
        with open(newer_path, "rb") as f:
            genuine = f.read()
        writer.mark_unreachable(target.target_id, {older.name})
        shutil.copyfile(os.path.join(path, older.name), newer_path)  # valid signature, wrong identity
        writer.verify_returns(target.target_id, target, target.names())
        self.assertIn((newer.name, "unreachable"), self.state_of(target.target_id))
        with open(newer_path, "wb") as f:
            f.write(genuine)
        writer.verify_returns(target.target_id, target, target.names())
        self.assertIn((newer.name, "current"), self.state_of(target.target_id))
        retry, = writer.run()
        self.assertCountEqual(target.names(), [newer.name, retry.name])
        self.assertFalse(os.path.exists(witnesses))

    def test_p41r_crashed_staging_is_cleared_before_estimate_admission(self):
        good, = self.writer().run()
        writer = self.writer(hook=crash_at("archive.after_partial"))
        with mock.patch.object(backup.backup_work, "remove_tree"), self.assertRaises(Crash):
            writer.run()
        interrupted, _, name, _ = writer.active_run
        left = os.path.join(self.staging, interrupted)
        prior = next(c for c in writer.copies(self.t["target_id"]) if c["archive_id"] == interrupted)
        self.assertTrue(os.path.isdir(left))
        self.assertTrue(os.path.isfile(left + ".attempt"))

        with mock.patch.object(archive.Admission, "headroom",
                               lambda _: 0 if os.path.isdir(left) else 1 << 30):
            retry, = self.writer().run()
        self.assertEqual((retry.state, self.files()), ("current", [retry.name]))
        self.assertNotEqual(retry.name, good.name)
        ended, = [c for c in self.writer().copies(self.t["target_id"]) if c["archive_id"] == interrupted]
        self.assertEqual((ended["backup_id"], ended["name"], ended["attempt"], ended["failure"]),
                         (prior["backup_id"], name, "failed", "interrupted"))
        self.assertFalse(os.path.lexists(left))
        self.assertFalse(os.path.lexists(left + ".attempt"))

    def test_p41r_transfer_setup_refusal_still_reclaims_crashed_staging(self):
        self.writer().run()
        writer = self.writer(hook=crash_at("archive.after_partial"))
        with mock.patch.object(backup.backup_work, "remove_tree"), self.assertRaises(Crash):
            writer.run()
        archive_id = writer.active_run[0]
        left = os.path.join(self.staging, archive_id)
        self.assertTrue(os.path.isdir(left))
        with mock.patch.object(backup.Writer, "transfer_session", side_effect=OSError("setup")):
            with self.assertRaises(UpmsError) as caught:
                self.writer().run()
            self.assert_build_failed(caught, "target_unavailable")
        self.assertFalse(os.path.lexists(left))
        self.assertFalse(os.path.lexists(left + ".attempt"))
        ended, = [c for c in self.writer().copies(self.t["target_id"]) if c["archive_id"] == archive_id]
        self.assertEqual((ended["attempt"], ended["failure"]), ("failed", "interrupted"))

    def test_p41_admitted_failures_record_one_end(self):
        good, = self.writer().run()

        def check(known):
            new, = [c for c in self.writer().copies() if c["backup_id"] not in known]
            self.assertEqual((new["state"], new["attempt"]), ("failed", "failed"))
            self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))

        def identities():
            return {c["backup_id"] for c in self.writer().copies()}

        names = backup.LocalTarget.names
        calls = 0

        def listing(target):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("publication listing failed")
            return names(target)

        staging = backup.Writer._staging

        def update_cut(writer, statement, params):
            if statement.startswith("UPDATE"):
                raise OSError("staging metadata failed")
            return staging(writer, statement, params)

        before = identities()
        with mock.patch.object(backup.LocalTarget, "names", listing):
            failed, = self.writer().run()
        self.assertEqual((failed.state, failed.failure), ("failed", "target_unavailable"))
        check(before)
        before = identities()
        with mock.patch.object(backup.Writer, "_staging", update_cut), self.assertRaises(UpmsError) as caught:
            self.writer().run()
        self.assert_build_failed(caught, "incomplete")
        check(before)
        for cls, method, reason in ((backup.Writer, "_clear_staging", "incomplete"), (backup.Writer, "_staging", "incomplete"),
                                    (backup.Writer, "transfer_session", "target_unavailable")):
            with self.subTest(fault=method):
                before = identities()
                with mock.patch.object(cls, method, side_effect=OSError(method)), \
                        self.assertRaises(UpmsError) as caught:
                    self.writer().run()
                self.assert_build_failed(caught, reason)
                check(before)
        for method in ("put", "move"):
            with self.subTest(method=method):
                before = identities()
                with mock.patch.object(backup.LocalTarget, method, side_effect=OSError(method)):
                    refused, = self.writer().run()
                self.assertEqual(refused.state, "failed")
                check(before)

    def test_p41_reconcile_empty_attempt_without_a_successful_build(self):
        self.writer().run()
        writer = self.writer()
        start = {c["backup_id"] for c in writer.copies()}
        record = writer.record

        def interrupted(**fields):
            if fields["state"] == "failed":
                raise Crash("between attempt records")
            return record(**fields)

        with mock.patch.object(writer, "record", interrupted), \
                mock.patch.object(backup.Writer, "transfer_session", side_effect=OSError("transfer setup")):
            with self.assertRaises(Crash):
                writer.run()
        prior, = [c for c in writer.copies() if c["backup_id"] not in start]
        self.assertEqual((prior["state"], prior["attempt"], prior["may_exist"]), ("staged", None, False))
        with mock.patch.object(backup.Writer, "transfer_session", side_effect=OSError("transfer setup")):
            with self.assertRaises(UpmsError) as caught:
                writer.run()
            self.assert_build_failed(caught, "target_unavailable")
        ended, = [c for c in writer.copies() if c["backup_id"] == prior["backup_id"]]
        self.assertEqual((ended["state"], ended["attempt"], ended["may_exist"]), ("failed", "failed", False))
        newest = max(writer.copies(self.t["target_id"]), key=lambda c: c["state_at"])
        self.assertEqual(newest["failure"], "target_unavailable")

    def test_p41_pending_staged_write_reconciles_before_booking_failure(self):
        good, = self.writer().run()
        writer = self.writer()
        real = self.log.flush_pending
        injected = False

        def lose_reply():
            nonlocal injected
            entry = self.log.entries()[-1].body
            state = entry.get("replayable_state", {})
            if not injected and entry["kind"] == "archive_copy" and state["state"] == "staged":
                injected = True
                raise rl.CopyUnavailable(copy="local", reason="io_error")
            return real()

        with (mock.patch.object(self.log, "flush_pending", lose_reply),
              self.assertRaises(UpmsError) as caught):
            writer.run()
        self.assertEqual(caught.exception.code, "recovery_log_unavailable")
        self.assertTrue(injected)
        aid = writer.active_run[0]
        copy, = [c for c in writer.copies() if c["archive_id"] == aid]
        self.assertEqual((copy["state"], copy["attempt"]), ("failed", "failed"))
        decided = self.log.resolved()
        entries = [e for e in self.log.entries() if e.body.get("replayable_state", {}).get("archive_id") == aid]
        self.assertEqual([e.body["replayable_state"]["state"] for e in entries], ["staged", "failed"])
        self.assertTrue(all(decided[e.position].body["kind"] == "commit" for e in entries))
        self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))

    def test_p41_pending_current_write_keeps_the_published_bytes(self):
        self.check_pending_current(in_log=True)

    def test_p54l_a_fault_beside_the_log_keeps_the_published_bytes_and_its_name(self):
        """F-B48-06: the fault met the inventory write after its commit. No log failed, and no target did."""
        self.check_pending_current(in_log=False)

    def check_pending_current(self, *, in_log):
        good, = self.writer().run()
        writer = self.writer()
        injected = False
        append = self.log.append

        def is_current():
            return self.log.entries()[-1].body.get("replayable_state", {}).get("state") == "current"

        def lose_decision(body, **options):
            nonlocal injected
            if body["kind"] == "commit" and not injected and is_current():
                injected = True
                raise rl.CopyUnavailable(copy="local", reason="io_error")
            return append(body, **options)

        def fault(point):
            nonlocal injected
            if point == "commit.before_decision" and not injected and is_current():
                injected = True
                raise OSError("fixture payload disk")

        with (mock.patch.object(*((self.log, "append", lose_decision) if in_log else (self.ops, "hook", fault))),
              self.assertRaises(UpmsError) as caught):
            writer.run()
        if in_log:
            self.assertEqual(caught.exception.code, "recovery_log_unavailable")
        else:
            self.assert_build_failed(caught, "incomplete")
        self.assertTrue(injected)
        later = writer.active_run[2]
        self.assertCountEqual(self.files(), [good.name, later])
        self.assertCountEqual(self.current(), [good.name, later])
        self.assertEqual(self.log.unresolved_positions(), [])
        self.assert_restorable(later)
        target = backup.LocalTarget(self.t["target_id"], self.tdir)
        self.assertEqual(writer.recover(self.t, target), [good.name])
        self.assertEqual(self.files(), [later])

    def test_p54l_a_build_that_cannot_read_the_live_log_names_it_and_books_the_attempt(self):
        """F-B48-06, D4 §14.2: the disk fails at one read of the log prefix after the other, inside the build."""
        good, = self.writer().run()
        build, number = archive.build, 0

        def one_read_fails(**kw):
            with failing_open(number) as seen:
                try:
                    return build(**kw)
                finally:
                    reads.append(len(seen))

        with mock.patch.object(archive, "build", one_read_fails):
            while True:
                number, reads, writer = number + 1, [], self.writer()
                try:
                    built, = writer.run()
                    break
                except UpmsError as error:
                    self.assertEqual(error.code, "recovery_log_unavailable")
                    self.assert_failed_record(error, {})
                self.assertEqual(reads, [number])
                attempt, = [c for c in writer.copies() if c["archive_id"] == writer.active_run[0]]
                self.assertEqual((attempt["state"], attempt["attempt"], attempt["failure"]), ("failed", "failed", "incomplete"))
                self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))
        self.assertGreater(number, 2)
        self.assertEqual(self.files(), [built.name])

    def test_p54m_a_clean_up_that_fails_as_well_does_not_take_the_name_of_the_first_failure(self):
        """F-B55-06, D4 §14.2: the first required step that is blocked. Without one, the clean-up is the failure (§18)."""
        for fault, expected, state in (
                (local_fault(), {"error": "recovery_log_unavailable"}, "failed"),
                (None, {"error": "archive_failed", "reason": "incomplete", "detail": "staging_not_cleared"}, "current")):
            writer, build = self.writer(), archive.build
            with self.subTest(state), mock.patch.object(archive, "build", side_effect=fault or build), \
                    mock.patch.object(writer, "_finish_staging", side_effect=OSError(5, "raw diagnostic")), \
                    self.assertRaises(UpmsError) as caught:
                writer.run()
            answer = caught.exception.to_dict()                  # what is recorded stands beside it (§14.5 step 4)
            self.assertEqual([out["state"] for out in answer.pop("outcomes")], [state])
            self.assertEqual(answer, expected)
            attempt, = [c for c in writer.copies() if c["archive_id"] == writer.active_run[0]]
            self.assertEqual(attempt["state"], state)
            self.assertEqual([aid for aid, _ in writer._staged_paths()], [writer.active_run[0]])     # for the next run
            self.assertEqual([out.state for out in self.writer().run()], ["current"])
            self.assertEqual(list(writer._staged_paths()), [])

    def test_p54l_a_size_estimate_that_fails_answers_as_the_build_it_belongs_to(self):
        """F-B48-07, D4 §18 with Amendment 19 (D-230)."""
        good, = self.writer().run()
        writer = self.writer()
        with mock.patch.object(archive, "staging_estimate", side_effect=OSError(5, "raw diagnostic", "/raw/path")), \
                self.assertRaises(UpmsError) as caught:
            writer.run()
        self.assert_build_failed(caught, "incomplete")
        self.assertNotIn("raw", str(caught.exception.to_dict()))
        attempt, = [c for c in writer.copies() if c["archive_id"] == writer.active_run[0]]
        self.assertEqual((attempt["attempt"], attempt["failure"]), ("failed", "incomplete"))
        self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))

    def test_p54l_a_rotation_without_its_proof_keeps_the_older_copy_and_names_the_log(self):
        """F-B48-06, D4 §14.5: "If the check fails, keep the older copy and report why." The new copy stays in force
        (§18). A status only says that it has no proof."""
        good, = self.writer().run()
        writer, proved = self.writer(), backup.Writer.proved

        def unreadable(*args, **kw):
            with failing_open():
                return proved(*args, **kw)

        with mock.patch.object(backup.Writer, "proved", unreadable):
            out, = writer.run()
            with writer._conn() as conn:
                self.assertEqual(writer.proved(conn, writer.copies()), {})
        # §14.5 step 4: the failure of the retention stands beside the recorded publication (F-B59-07).
        self.assertEqual((out.state, out.retention_failure), ("current", {"error": "recovery_log_unavailable"}))
        both = [good.name, out.name]
        self.assertCountEqual(self.files(), both)
        self.assertCountEqual(self.current(), both)
        self.assertFalse(self.writer().retry_retention([self.t["target_id"]]))
        self.assertEqual((self.files(), self.current()), (both[1:], both[1:]))

    def test_p54m_a_rotation_whose_log_is_damaged_keeps_the_older_copy_and_names_the_log(self):
        """F-B55-06, D4 §14.5 and Amendment 14: a proved damage keeps its own refusal; it is no lack of publications."""
        good, = self.writer().run()
        writer = self.writer(hook=lambda point: point == "archive.after_record" and self.flip_log())
        out, = writer.run()
        damaged = {"error": "recovery_log_unavailable", "reason": "invalid_chain"}
        self.assertEqual((out.state, out.retention_failure), ("current", damaged))
        both = [good.name, out.name]
        self.assertCountEqual(self.files(), both)
        self.assertCountEqual(self.current(), both)
        with writer._conn() as conn:
            self.assertEqual(writer.proved(conn, writer.copies()), {})       # a status only has no proof
        for run in (writer.run, lambda: writer.retry_retention([self.t["target_id"]])):
            with self.assertRaises(UpmsError) as caught:                     # a run needs the log at its start (F-B59-03)
                run()
            self.assertEqual(caught.exception.to_dict(), damaged)
        self.assertCountEqual(self.files(), both)
        self.flip_log()
        self.assertFalse(self.writer().retry_retention([self.t["target_id"]]))
        self.assertEqual((self.files(), self.current()), (both[1:], both[1:]))

    def test_p41_interruption_at_transfer_start_keeps_attempt_identity(self):
        good, = self.writer().run()
        writer = self.writer()
        with mock.patch.object(writer, "transfer_session", side_effect=Crash("transfer setup")):
            with self.assertRaises(Crash):
                writer.run()
        aid, _, name, _ = writer.active_run
        self.assertFalse(any(c["archive_id"] == aid for c in writer.copies()))
        with mock.patch.object(backup.Writer, "transfer_session", side_effect=OSError("transfer setup")):
            with self.assertRaises(UpmsError) as caught:
                self.writer().run()
            self.assert_build_failed(caught, "target_unavailable")
        recovered, = [c for c in writer.copies() if c["archive_id"] == aid]
        self.assertEqual((recovered["name"], recovered["state"], recovered["attempt"], recovered["failure"]),
                         (name, "failed", "failed", "interrupted"))
        self.assertEqual((self.files(), self.current()), ([good.name], [good.name]))

    def test_seeded_single_target_survives_every_crash_point(self):
        first = self.writer().run()[0].name
        for point in ("archive.after_partial", "archive.after_verify", "archive.after_move",
                      "archive.after_record", "archive.before_old_delete"):
            with self.subTest(point=point):
                with self.assertRaises(Crash):
                    self.writer(hook=crash_at(point)).run()
                cur = self.current()
                self.assertGreaterEqual(len(cur), 1)
                for n in cur:                         # every recorded current copy is complete
                    self.assertIn(n, self.files())
                best, _ = backup.discover(backup.LocalTarget(self.t["target_id"], self.tdir), self.kit,
                                          self.dir("disc"), pg_bin=PG_BIN)
                self.assertIsNotNone(best)
                self.assertIn(best.name, self.files())
        out = self.writer().run()[0]
        self.assertEqual(self.current(), [out.name])
        self.assertEqual(self.files(), [out.name])     # single: one copy remains, no partial
        states = dict(self.state_of(self.t["target_id"]))
        self.assertEqual(states[first], "replaced")

    def test_old_copy_deleted_only_after_new_current_record(self):
        self.writer().run()
        order = []
        real = self.writer()
        orig_record = real.record

        def record(**kw):
            order.append(("record", kw["state"]))
            return orig_record(**kw)
        real.record = record
        with mock.patch.object(backup.LocalTarget, "delete", autospec=True,
                               side_effect=lambda self_, n: (order.append(("delete", n.endswith(".partial"))),
                                                             os.unlink(os.path.join(self_.path, n)))):
            real.run()
        deletes = [i for i, o in enumerate(order) if o == ("delete", False)]
        currents = [i for i, o in enumerate(order) if o == ("record", "current")]
        self.assertTrue(deletes and currents and currents[-1] < deletes[0], order)

    def test_verification_failure_is_never_current(self):
        self.writer().run()
        before = self.current()
        verify = backup.LocalTarget.verify

        def partial_fails(target, name, *proof):
            return not name.endswith(".partial") and verify(target, name, *proof)

        # Amendment 19, §14.5 step 2: a failed check of the written partial
        # stops publication before any move, even if the final bytes would pass.
        with mock.patch.object(backup.LocalTarget, "verify", autospec=True, side_effect=partial_fails), \
                mock.patch.object(backup.LocalTarget, "move", autospec=True, side_effect=backup.LocalTarget.move) as move:
            out = self.writer().run()[0]
        move.assert_not_called()
        self.assertEqual((out.state, out.failure), ("failed", "verification_failed"))
        self.assertEqual(self.current(), before)
        self.assertNotIn(out.name, self.files())
        self.assertNotIn(out.name + ".partial", self.files())

    def test_no_name_is_written_over(self):
        out = self.writer().run()[0]
        t = backup.LocalTarget(self.t["target_id"], self.tdir)
        src = os.path.join(self.tdir, out.name)
        with self.assertRaises(FileExistsError):
            t.put(src, out.name)
        shutil.copyfile(src, src + ".x")
        with self.assertRaises(FileExistsError):
            t.move(out.name + ".x", out.name)

    def test_dated_keeps_the_latest_three(self):
        self.t = self.local_target(policy="dated", keep=3)
        self.kit = self.enable([self.t])
        self.tdir = self.t["locator"]["path"]
        names = [self.writer().run()[0].name for _ in range(4)]
        self.assertEqual(self.files(), sorted(names[-3:]))
        with mock.patch.object(backup.LocalTarget, "verify", return_value=False):
            self.assertEqual(self.writer().run()[0].state, "failed")
        self.assertEqual(self.files(), sorted(names[-3:]))
        self.assertEqual(sorted(self.current()), sorted(names[-3:]))
        self.assertEqual(dict(self.state_of(self.t["target_id"]))[names[0]], "removed")

    def test_disk_reserve_changes_no_record(self):
        before = self.sql("SELECT count(*), max(commit_position) FROM canonical.backup_inventory")
        head = self.log.head
        with self.assertRaises(UpmsError) as e:
            self.writer(allocation_bytes=1 << 20).run()   # an allocation already below its reserve
        self.assertEqual(e.exception.fields.get("reason"), "disk_reserve")
        self.assertEqual(self.sql("SELECT count(*), max(commit_position) FROM canonical.backup_inventory"), before)
        self.assertEqual(self.log.head, head)
        self.assertEqual(os.listdir(self.staging), [])

    def test_discovery_rejects_a_bad_digest_and_offers_the_older(self):
        o = self.writer().run()[0].name
        newer = archive.archive_name(self.instance, dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1),
                                     archive.new_archive_id())
        repack(os.path.join(self.tdir, o), self.kit, self.kms, os.path.join(self.tdir, "tmp-n"),
               tamper_part="config/backup_config.json")
        os.rename(os.path.join(self.tdir, "tmp-n"), os.path.join(self.tdir, newer))
        best, seen = backup.discover(backup.LocalTarget(self.t["target_id"], self.tdir), self.kit,
                                     self.dir("disc"), pg_bin=PG_BIN)
        self.assertEqual(best.name, o)
        self.assertEqual([(d.name, d.rejected) for d in seen if d.rejected],
                         [(newer, "archive_failed")])


    def test_p81_restore_from_a_folder_offers_the_newest_valid_archive_before_the_confirmation(self):
        """D4 §14.5, Discovery: every candidate is validated; the newest valid one is offered with its cut and time."""
        from upms import restore_command
        from .test_daemon import make_config

        self.enterContext(mock.patch.object(type(self), "instance", self.tenant))     # as ``upms init`` names it
        self.t = self.local_target("dated", keep=9)
        self.kit = self.enable([self.t])
        self.tdir = self.t["locator"]["path"]
        oldest, older, newest = (self.writer().run()[0].name for _ in range(3))
        later = [archive.archive_name(self.instance, dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=hours),
                                      archive.new_archive_id()) for hours in (1, 2)]
        repack(os.path.join(self.tdir, newest), self.kit, self.kms, os.path.join(self.tdir, "tmp-n"),
               tamper_part="config/backup_config.json")
        os.rename(os.path.join(self.tdir, "tmp-n"), os.path.join(self.tdir, later[0]))
        Path(self.tdir, later[1]).write_bytes(b"no archive")
        Path(self.tdir, "notes.txt").write_bytes(b"no archive's name")
        kit = Path(self.dir("kit")) / "kit.txt"
        kit.write_text(self.kit.dumps())
        destination = self.enterContext(tempfile.TemporaryDirectory(prefix="lost-"))
        cfg = replace(make_config(destination, self.instance), pg_bin=PG_BIN)
        opened, validate = [], archive.validate

        def watched(path, kit, work, **options):
            # An archive that is not offered leaves none of its opened files to the next.
            opened.append(sum(1 for name in os.listdir(os.path.dirname(work)) if name.startswith("candidate-")
                              and os.path.isdir(os.path.join(os.path.dirname(work), name))))
            return validate(path, kit, work, **options)

        def ask(folder):
            shown = io.StringIO()
            prompts = []
            with (mock.patch("builtins.input", lambda prompt: prompts.append(shown.getvalue()) or "no"),
                  mock.patch.object(archive, "validate", watched), contextlib.redirect_stdout(shown)):
                code = restore_command.main(cfg, ["--archive", folder, "--kit", str(kit)])
            return code, [json.loads(line) for line in shown.getvalue().splitlines()], prompts

        first, manifest = (archive.validate(os.path.join(self.tdir, name), self.kit, os.path.join(self.dir("v"), "v"),
                                            pg_bin=PG_BIN).manifest for name in (older, newest))
        code, lines, prompts = ask(self.tdir + "/")
        self.assertEqual(code, 0)
        self.assertEqual(lines[0]["archive"], os.path.join(self.tdir, newest))
        self.assertEqual(set(lines[0]["rejected"]), set(later))
        self.assertEqual((lines[1]["archive_id"], lines[1]["cut"]), (manifest["archive_id"], manifest["cut"]))
        self.assertEqual(dt.datetime.fromisoformat(lines[1]["created_at"]),
                         dt.datetime.fromisoformat(manifest["created_at"]))
        self.assertEqual(lines[2:], [{"state": "not_confirmed"}])
        self.assertEqual([len(prompt.splitlines()) for prompt in prompts], [2])     # one question, after the offer
        self.assertEqual(opened, [0, 0, 0, 1, 1, 0])    # two bad ones, three good ones, the offer once more
        self.assertFalse(os.path.exists(cfg.data_dir))

        places = [self.tdir]
        if shutil.which("rclone"):
            conf = Path(cfg.owner_dir, "backup")
            conf.mkdir(parents=True, mode=0o700)
            archive._write_file(str(conf / "rclone.conf"), b"[fixture]\ntype = local\n")
            places.append("fixture:" + self.tdir)
            code, lines, prompts = ask(places[1])
            self.assertEqual((code, len(prompts)), (0, 1))
            self.assertEqual((lines[0]["archive"], set(lines[0]["rejected"])), (f"{places[1]}/{newest}", set(later)))
            self.assertEqual(lines[1]["archive_id"], manifest["archive_id"])
        for place in places:                        # an archive that the owner names is the one that is offered
            code, lines, prompts = ask(f"{place}/{older}")
            self.assertEqual((code, len(prompts), len(lines)), (0, 1, 2))
            self.assertEqual(lines[0]["archive_id"], first["archive_id"])

        for name in (oldest, older, newest):
            os.unlink(os.path.join(self.tdir, name))
        for place in places:
            code, lines, prompts = ask(place)
            self.assertEqual((code, prompts), (1, []))
            self.assertEqual([(line.get("state"), line["archive"], set(line["rejected"])) for line in lines],
                             [("no_valid_archive", None, set(later))])


@unittest.skipUnless(PG_BIN and shutil.which("rclone"), "needs the PostgreSQL binaries and rclone")
class Remote(BackupCase):
    """BK-2 on a remote target (F-REMOTE stand-in: rclone's local backend), BK-5 (part)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.rclone_dir = tempfile.mkdtemp(prefix="upmsrclone")
        cls.rclone_conf = os.path.join(cls.rclone_dir, "rclone.conf")
        fd = os.open(cls.rclone_conf, os.O_WRONLY | os.O_CREAT, 0o600)
        os.write(fd, b"[fremote]\ntype = local\n")
        os.close(fd)

    def remote_target(self, policy="single", can_move=True) -> dict:
        return {"target_id": new_id(), "class": "remote", "policy": policy,
                "locator": {"remote": "fremote", "path": self.dir("remote"), "backend": "local",
                            "can_move": can_move}}

    @off_machine_stand_in()
    def test_single_on_remote_keeps_the_replaced_copy_provider_held(self):
        t = self.remote_target()
        kit = self.enable([t])
        w = self.writer(rclone_config=self.rclone_conf)
        a = w.run()[0]
        b = w.run()[0]
        self.assertEqual((a.state, b.state), ("current", "current"))
        self.assertEqual(sorted(os.listdir(t["locator"]["path"])), [b.name])
        states = dict(self.state_of(t["target_id"]))
        self.assertEqual(states, {a.name: "provider_held", b.name: "current"})
        best, _ = backup.discover(backup.open_target(t, rclone_config=self.rclone_conf), kit, self.dir("d"), pg_bin=PG_BIN)
        self.assertEqual(best.name, b.name)
        p = self.writer().protection(self.committer._connection())
        self.assertEqual(p["warnings"], [])
        self.assertEqual(p["newest_verified_off_machine"]["name"], b.name)

    @off_machine_stand_in()
    def test_old_off_machine_copy_warns(self):
        t = self.remote_target()
        self.enable([t])
        w = self.writer()
        self.assertEqual(w.run()[0].state, "current")
        conn = self.committer._connection()
        self.assertEqual(w.protection(conn)["warnings"], [])
        later = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=3)
        self.assertEqual(w.protection(conn, now=later)["warnings"], ["newest_off_machine_copy_too_old"])

    def test_target_that_cannot_move_receives_the_final_name(self):
        t = self.remote_target(can_move=False)
        self.enable([t])
        out = self.writer(rclone_config=self.rclone_conf).run()[0]
        self.assertEqual(out.state, "current")
        self.assertEqual(os.listdir(t["locator"]["path"]), [out.name])

    def test_corrupted_upload_fails_verification(self):
        t = self.remote_target()
        self.enable([t])
        real_put = backup.RcloneTarget.put

        def put(self_, src, name):
            real_put(self_, src, name)
            path = os.path.join(t["locator"]["path"], name)
            with open(path, "r+b") as f:
                f.seek(100)
                f.write(b"\x00\x01")
        with mock.patch.object(backup.RcloneTarget, "put", put):
            out = self.writer(rclone_config=self.rclone_conf).run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "verification_failed"))
        self.assertEqual(os.listdir(t["locator"]["path"]), [])

    def test_unreachable_target_is_a_failed_attempt(self):
        t = self.remote_target()
        self.enable([t])
        out = self.writer(rclone_config=self.rclone_conf + ".missing").run()[0]
        self.assertEqual(out.state, "failed")
        p = self.writer().protection(self.committer._connection())
        self.assertIn("last_attempt_failed", p["warnings"])
        self.assertIn("no_verified_off_machine_copy", p["warnings"])

    def test_p37r2_a_build_that_the_kms_stops_is_a_failed_attempt(self):
        """Core BK-6, I-24 (F-B26-01): the error's own code does not keep the attempt out of the protection status."""
        self.enable([self.remote_target()])
        with mock.patch.object(self.committer.kms, "export_scope_keys", side_effect=crypto.KmsUnavailable), \
                self.assertRaises(UpmsError) as caught:
            self.writer(rclone_config=self.rclone_conf).run()
        self.assertEqual((caught.exception.code, caught.exception.fields["reason"]), ("archive_failed", "incomplete"))
        self.assertIn("last_attempt_failed", self.writer().protection(self.committer._connection())["warnings"])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class HashlessProvider(BackupCase):
    """A provider namespace with no filesystem-backed target."""

    def test_p41r_hashless_provider_streams_final_once_and_prunes_without_a_local_path(self):
        config = os.path.join(self.dir("provider"), "fixture.conf")
        archive._write_file(config, b"# In-memory provider fixture.\n")
        settings = {"target_id": new_id(), "class": "remote", "policy": "dated", "keep_latest": 2,
                    "retention": "unknown", "locator": {"remote": "provider", "path": "archives",
                                                        "backend": "drive", "can_move": True}}
        self.enable([settings])
        objects, streams = {}, []
        has_digest = False

        def listing(_):
            return [{"Name": name, "Size": len(data),
                     "Hashes": {"sha256": hashlib.sha256(data).hexdigest()} if has_digest else {}}
                    for name, data in objects.items()]

        def put(_, src, name):
            with open(src, "rb") as f:
                objects[name] = f.read()

        def move(_, source, dest):
            objects[dest] = objects.pop(source)

        @contextmanager
        def cat(_, name):
            streams.append(name)
            yield type("Cat", (), {"stdout": io.BytesIO(objects[name]), "wait": lambda self: 0})()

        def stream(_, name, size):
            streams.append(name)
            data = objects[name]
            return ("stream", hashlib.sha256(data).hexdigest()) if len(data) == size else ("mismatch", None)

        # The whole provider namespace is in memory. Verification and publication
        # run through the real target, with no filesystem backing or fetch path.
        provider = backup.RcloneTarget
        with mock.patch.object(backup, "rclone_config_dump", return_value={"provider": {"type": "drive"}}), \
                mock.patch.multiple(provider, _listing=listing, put=put, move=move, _read_digest=stream,
                                    delete=lambda _, name: objects.pop(name), head=lambda _, name, n: objects[name][:n]), \
                mock.patch.object(provider, "_cat", cat, create=True), \
                mock.patch.object(provider, "fetch", side_effect=AssertionError("archive was materialized")):
            writer = self.writer(rclone_config=config)
            first, = writer.run()
            self.assertEqual((first.state, streams), ("current", [first.name + ".partial", first.name]), first.failure)
            for run in range(3):
                streams.clear()
                last, = writer.run()
                self.assertEqual(last.state, "current")
                self.assertEqual(streams.count(last.name), 1 if run == 0 else 2)
                self.assertLessEqual(len(objects), 2)
            self.assertEqual(len(objects), 2)
            self.assertFalse(os.path.exists(os.path.join(self.tmp, ".archive-publications")))

            # A witnessless remote copy also returns. A valid copy under the wrong
            # name cannot establish the returning identity.
            target = backup.open_target(settings, rclone_config=config)
            older, = set(objects) - {last.name}
            self.assertIsNone(backup._local_path(settings, {"provider": {"type": "drive"}}))
            writer.mark_unreachable(target.target_id, {older})
            genuine = objects[last.name]
            objects[last.name] = objects[older]
            writer.verify_returns(target.target_id, target, target.names())
            self.assertIn((last.name, "unreachable"), self.state_of(target.target_id))
            objects[last.name] = genuine
            writer.verify_returns(target.target_id, target, target.names())
            self.assertIn((last.name, "current"), self.state_of(target.target_id))

            settings["locator"]["can_move"] = False
            self.enable([settings])
            streams.clear()
            direct, = writer.run()
            self.assertEqual(direct.state, "current")
            self.assertEqual(streams.count(direct.name), 2)
            self.assertEqual(len(objects), 2)

            # F-RP41R-05: only the stream shows a final file of the right size with other bytes. The earlier ones stay.
            def alter(point):
                if point == "archive.after_move":
                    new, = set(objects) - kept
                    objects[new] = objects[new][:-1] + b"?"

            for settings["locator"]["can_move"] in (True, False):
                self.enable([settings])
                kept = set(objects)
                with self.subTest(can_move=settings["locator"]["can_move"]):
                    altered, = self.writer(rclone_config=config, hook=alter).run()
                    self.assertEqual((altered.state, altered.failure), ("failed", "verification_failed"))
                    self.assertEqual(set(objects), kept)

            has_digest = True
            streams.clear()
            digested, = writer.run()
            self.assertEqual(digested.state, "current")
            # An accepted provider SHA-256 proves the final name without another stream.
            self.assertEqual(streams.count(digested.name), 0)
            with writer._conn() as conn:
                proved = writer.proved(conn, writer.copies(target.target_id))
            self.assertTrue(proved[digested.backup_id].witness["sha256"])
            newer, = writer.run()
            self.assertEqual(newer.state, "current")
            self.assertEqual(streams.count(digested.name), 0)
            self.assertCountEqual(objects, [digested.name, newer.name])

            with self.assertRaises(Crash):
                self.writer(rclone_config=config, hook=crash_at("archive.after_record")).run()
            last, = [c for c in writer.copies(target.target_id) if c["name"] in set(objects) - {digested.name, newer.name}]
            objects[last["name"]] = objects[last["name"]][:-1] + b"?"
            with self.assertRaises(UpmsError) as refused:
                writer.recover(settings, target)
            self.assertEqual(refused.exception.fields["reason"], "retention_verification_failed")
            self.assertIn(digested.name, objects)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class Protection(BackupCase):
    """BK-6: the protection statement and its warnings (T178)."""

    def statement(self, now=None):
        return self.writer().protection(self.committer._connection(), now=now)

    def test_local_and_declared_targets_are_not_verified_off_machine(self):
        local, declared = self.local_target(), self.local_target(klass="declared_off_machine")
        self.enable([local, declared])
        self.writer().run()
        p = self.statement()
        self.assertEqual(p["mode"], "archive")
        self.assertIn("no_verified_off_machine_copy", p["warnings"])
        by = {t["target_id"]: t for t in p["targets"]}
        self.assertTrue(by[declared["target_id"]]["declared"])
        self.assertFalse(by[declared["target_id"]]["verified_off_machine"])
        self.assertTrue(by[local["target_id"]]["effective"])

    def test_configured_target_is_not_effective_before_its_first_archive(self):
        t = self.local_target()
        self.enable([t])
        entry = next(x for x in self.statement()["targets"] if x["target_id"] == t["target_id"])
        self.assertTrue(entry["configured"])
        self.assertFalse(entry["effective"])



@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ProtectionNone(BackupCase):
    """BK-6: mode ``none`` before any configuration."""

    def test_none_before_any_configuration(self):
        p = self.writer().protection(self.committer._connection())
        self.assertEqual(p["mode"], "none")
        self.assertEqual(p["warnings"], ["no_verified_off_machine_copy"])
        self.assertTrue(p["l0_line"].startswith("Backup: "))
        self.assertEqual(p["would_lose"], {"row": "none", "text": "No off-machine recovery established"})


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class Prefix(BackupCase):
    """BK-10 (b) and (d): the decision-closed prefix, its deadline and the closure."""

    def append_op(self) -> int:
        """A well-formed operation entry, left undecided; its preconditions fail, so whatever
        resolves it later decides it ``void``."""
        body = {"kind": "permission_revision", "time": "t", "request_binding": {
                    "principal": self.owner, "request_ref": os.urandom(32).hex(),
                    "request_digest": os.urandom(32).hex()},
                "allocated_ids": [new_id()], "result_id": new_id(),
                "replayable_state": {"scope_id": self.ids["scope"], "revision_no": 999,
                                     "entries": [{"who": "owner", "rights": "rwcm"}]},
                "needed_refs": [self.ids["scope"]], "preconditions": {"current_revision": -1},
                "result_scope": self.ids["scope"]}
        return self.log.append(body).position

    def decide(self, position: int) -> int:
        return self.log.append({"kind": "void", "decides": position, "time": "t",
                                "reason_class": "revision_changed",
                                "receipt": {"error": "revision_conflict", "result_ref": new_id(),
                                            "identities": {}}}).position

    def test_single_undecided_operation_at_the_head(self):
        o = self.append_op()
        p, undecided = archive.decision_closed_prefix(self.log, deadline_s=0.3, poll_s=0.05)
        self.assertEqual((p, undecided), (o, [o]))
        self.decide(o)

    def test_decision_arriving_while_waiting_extends_the_prefix(self):
        o = self.append_op()
        t = threading.Timer(0.2, lambda: self.decide(o))
        t.start()
        p, undecided = archive.decision_closed_prefix(self.log, deadline_s=5, poll_s=0.05)
        t.join()
        self.assertEqual(undecided, [])
        self.assertEqual(p, o + 1)

    def test_deadline_covers_every_extension(self):
        o = self.append_op()
        stop = threading.Event()

        def churn():
            # Each new operation is decided only after the next arrives, so every extension
            # adds a new undecided entry (continuous log-writing load).
            prev = o
            while not stop.is_set():
                time.sleep(0.05)
                nxt = self.append_op()
                self.decide(prev)
                prev = nxt
            self.decide(prev)
        th = threading.Thread(target=churn)
        th.start()
        t0 = time.monotonic()
        p, undecided = archive.decision_closed_prefix(self.log, deadline_s=0.6, poll_s=0.02)
        elapsed = time.monotonic() - t0
        stop.set()
        th.join()
        self.assertLess(elapsed, 2.0)
        self.assertTrue(undecided)
        self.assertTrue(all(u <= p for u in undecided))

    def test_undecided_build_records_its_closure(self):
        t = self.local_target()
        self.enable([t])
        o = self.append_op()
        out = self.writer(prefix_deadline_s=0.3, poll_s=0.05).run()[0]
        # The writer's own first inventory entry resolved O (void) before being appended (F-I2-04).
        self.assertEqual(self.log.resolved()[o].body["kind"], "void")
        row = self.sql("SELECT closure FROM canonical.backup_inventory WHERE name = %s", (out.name,))[0][0]
        self.assertEqual(row, {"closure": "undecided", "positions": [o]})
        entry = next(x for x in self.writer().protection(self.committer._connection())["targets"]
                     if x["target_id"] == t["target_id"])
        self.assertEqual(entry["current"][0]["closure"], {"closure": "undecided", "positions": [o]})
        # The archive_copy entries carry the closure too (§14.1).
        copies = [e.body for e in self.log.entries() if e.body["kind"] == "archive_copy"
                  and e.body["replayable_state"]["name"] == out.name]
        self.assertTrue(copies)
        self.assertTrue(all(c["replayable_state"]["closure"] == row for c in copies))


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class LogModeArchive(BackupCase):
    """BK-9 (part): in mode ``archive`` every entry is decided with local durability only."""

    seed_log = False         # this class's tests write the first log entries themselves

    def test_nothing_waits_for_an_offsite_copy(self):
        start = self.log.head
        self.enable([self.local_target()])
        self.writer().run()
        kinds = {e.body["kind"] for e in self.log.entries()[start:]}
        self.assertTrue({"backup_config", "archive_copy", "commit"} <= kinds, kinds)
        self.assertEqual(self.log.pending, [])
        decided = self.log.resolved()
        for e in self.log.entries():
            if e.body["kind"] in rl.OPERATION_KINDS:
                self.assertIn(e.position, decided)

    def test_reconcile_with_one_copy(self):
        rep = rl.reconcile(LOG_KEY, self.local_log, None)
        self.assertEqual(rep.head, self.log.head)
        self.assertEqual(rep.copied_to_offsite, [])


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(PG_BIN and shutil.which("rclone"), "needs the PostgreSQL binaries and rclone")
class Repairs(BackupCase):
    """The repairs of Astra's review of increment 5 (F-I5B-01 to F-I5B-12)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.rclone_conf = os.path.join(tempfile.mkdtemp(prefix="upmsrclone"), "rclone.conf")
        fd = os.open(cls.rclone_conf, os.O_WRONLY | os.O_CREAT, 0o600)
        os.write(fd, b"[fremote]\ntype = local\n")
        os.close(fd)

    def remote_target(self, can_move=True) -> dict:
        return {"target_id": new_id(), "class": "remote", "policy": "single",
                "locator": {"remote": "fremote", "path": self.dir("remote"), "backend": "local",
                            "can_move": can_move}}

    def row(self, name: str) -> tuple:
        return self.sql("SELECT state, may_exist, failure FROM canonical.backup_inventory WHERE name = %s"
                        " ORDER BY state_at DESC LIMIT 1", (name,))[0]

    # F-I5B-01
    def test_01_aliased_targets_are_refused_by_configuration(self):
        a = self.local_target()
        link = os.path.join(self.tmp, "alias-" + new_id()[:6])
        os.symlink(a["locator"]["path"], link)
        b = {"target_id": new_id(), "class": "local", "policy": "single", "locator": {"path": link}}
        offer = backup.offer_kit(self.kms, self.instance)
        with self.assertRaises(UpmsError) as e:
            offer.activate(self.ops, owner=self.owner, typed_code=offer.code, targets=[a, b])
        self.assertEqual(e.exception.fields.get("reason"), "target_alias")

    def test_01_an_alias_that_reached_the_configuration_never_deletes_the_other_copy(self):
        a = self.local_target()
        kit = self.enable([a])
        first = self.writer().run()[0]
        # An older configuration naming one directory twice, written past validation.
        b = dict(a, target_id=new_id())
        rev = self.sql("SELECT max(revision_no) FROM canonical.backup_config WHERE tenant_id = %s",
                       (self.tenant,))[0][0]
        self.sql("INSERT INTO canonical.backup_config (tenant_id, revision_no, commit_position, committed_at,"
                 " replica_enabled, targets, recovery_public_key, signing_public_key)"
                 " SELECT tenant_id, %s, commit_position, committed_at, false, %s, recovery_public_key,"
                 " signing_public_key FROM canonical.backup_config WHERE tenant_id = %s AND revision_no = %s",
                 (rev + 1, json.dumps([a, b]), self.tenant, rev))
        for _ in range(2):
            out = {o.target_id: o for o in self.writer().run()}
            # Both members of the alias are refused before anything is cleaned up or written there.
            for tid in (a["target_id"], b["target_id"]):
                self.assertEqual((out[tid].state, out[tid].failure), ("failed", "target_alias"))
        self.assertEqual(os.listdir(a["locator"]["path"]), [first.name])
        best, _ = backup.discover(backup.LocalTarget(a["target_id"], a["locator"]["path"]), kit, self.dir("d"), pg_bin=PG_BIN)
        self.assertEqual(best.name, first.name)

    # F-I5B-02
    def test_02_two_runs_are_serialized_by_the_archive_lock(self):
        t = self.local_target()
        self.enable([t])
        self.writer().run()
        inside, release, order = threading.Event(), threading.Event(), []

        def hook(point):
            if point == "archive.after_verify":
                order.append("a_verified")
                inside.set()
                release.wait(10)
        results = {}
        ta = threading.Thread(target=lambda: results.update(a=self.writer(hook=hook).run()))
        ta.start()
        inside.wait(10)
        tb = threading.Thread(target=lambda: (results.update(b=self.writer().run()), order.append("b_done")))
        tb.start()
        time.sleep(1.0)
        self.assertNotIn("b_done", order)          # B waits for A's lock; its recovery cannot interleave
        release.set()
        ta.join(30)
        tb.join(60)
        self.assertEqual(results["a"][0].state, "current")
        self.assertEqual(results["b"][0].state, "current")
        states = dict(self.state_of(t["target_id"]))
        self.assertEqual(sorted(os.listdir(t["locator"]["path"])), [results["b"][0].name])
        self.assertEqual(states[results["a"][0].name], "replaced")

    # F-I5B-03
    def test_03_staging_never_holds_an_unwrapped_key(self):
        t = self.local_target()
        self.enable([t])
        secrets = [bytes.fromhex(v) for v in self.kms.export_scope_keys([self.ids["scope_key_ref"]]).values()]
        secrets += [LOG_KEY, self.kms.get_secret(archive.SIGNING_SECRET)]
        needles = [s for k in secrets for s in (k, k.hex().encode())]
        found = []

        def hook(point):
            if point in ("archive.before_payloads", "archive.before_encrypt"):
                for d, _, files in os.walk(self.staging):     # what a process kill would leave
                    for f in files:
                        data = open(os.path.join(d, f), "rb").read()
                        found.extend(f for n in needles if n in data)
        self.writer(hook=hook).run()
        self.assertEqual(found, [])

    # F-I5B-04
    def test_04_an_offered_kit_is_not_in_force_until_confirmed(self):
        t = self.local_target()
        kit = self.enable([t])
        offer = backup.offer_kit(self.kms, self.instance)
        cfg = backup.current_config(self.committer._connection(), self.tenant)
        self.assertEqual(cfg["recovery_public_key"], kit.recovery_recipient)   # the old key stays
        with self.assertRaises(UpmsError) as e:
            offer.activate(self.ops, owner=self.owner, typed_code="0000-0000-0000", targets=[t])
        self.assertEqual(e.exception.fields.get("reason"), "kit_not_confirmed")
        self.assertIn(offer.code, offer.text())
        offer.activate(self.ops, owner=self.owner, typed_code=offer.code, targets=[t])
        rev = backup.current_config(self.committer._connection(), self.tenant)["revision_no"]
        self.assertIsNone(offer.activate(self.ops, owner=self.owner, typed_code=offer.code, targets=[t]))
        self.assertEqual(backup.current_config(self.committer._connection(), self.tenant)["revision_no"], rev)

    # F-I5B-05
    def test_05_a_failed_direct_upload_is_cleaned_up_or_kept_listed(self):
        t = self.remote_target(can_move=False)
        self.enable([t])
        unavailable = UpmsError("archive_failed", reason="target_unavailable")
        with mock.patch.object(backup.RcloneTarget, "verification", side_effect=unavailable), \
                mock.patch.object(backup.RcloneTarget, "delete", side_effect=unavailable):
            out = self.writer(rclone_config=self.rclone_conf).run()[0]
        self.assertEqual(out.state, "failed")
        self.assertEqual(os.listdir(t["locator"]["path"]), [out.name])        # bytes remain on the target
        self.assertEqual(self.row(out.name)[:2], ("failed", True))           # … and say so
        nxt = self.writer(rclone_config=self.rclone_conf).run()[0]           # recovery retries the deletion
        self.assertEqual(os.listdir(t["locator"]["path"]), [nxt.name])
        self.assertEqual(self.row(out.name)[:2], ("provider_held", True))

    def test_05_an_interrupted_remote_copy_becomes_provider_held(self):
        t = self.remote_target()
        self.enable([t])
        with self.assertRaises(Crash):
            self.writer(rclone_config=self.rclone_conf, hook=crash_at("archive.after_move")).run()
        names = [n for n, s in self.state_of(t["target_id"])]
        self.writer(rclone_config=self.rclone_conf).run()
        self.assertEqual(self.row(names[0])[0], "provider_held")

    # F-I5B-06
    @off_machine_stand_in()
    def test_06_loss_is_measured_from_the_cut_and_only_surviving_copies_count(self):
        t = self.remote_target()
        self.enable([t])

        def slow(point):
            if point == "archive.before_encrypt":
                time.sleep(1.2)
        out = self.writer(rclone_config=self.rclone_conf, hook=slow).run()[0]
        conn = self.committer._connection()
        with conn.transaction():
            conn.execute("SET LOCAL TIME ZONE 'America/Chicago'")
            p = self.writer().protection(conn)
        off = p["newest_verified_off_machine"]
        cut_at, current_at = self.sql("SELECT cut_at, current_at FROM canonical.backup_inventory WHERE name = %s",
                                      (out.name,))[0]
        rendered_cut = dt.datetime.fromisoformat(off["cut_at"])
        self.assertEqual(rendered_cut, cut_at)
        self.assertEqual(rendered_cut.utcoffset(), dt.timedelta(0))
        self.assertLess(cut_at, current_at - dt.timedelta(seconds=1))
        self.assertIn(cut_at.astimezone(dt.timezone.utc).isoformat(), p["would_lose"]["text"])
        self.assertEqual(off["closure"], {"closure": "closed"})
        self.assertIn("closure", p["targets"][0]["last_verified_success"])
        # A completed listing records the loss, with the publication still in history.
        os.unlink(os.path.join(t["locator"]["path"], out.name))
        p = self.writer().protection(self.committer._connection())
        self.assertIsNone(p["newest_verified_off_machine"])
        self.assertIn("no_verified_off_machine_copy", p["warnings"])
        self.assertIsNotNone(p["targets"][0]["last_verified_success"])

    def test_06_declared_only_is_unknown_to_upms(self):
        self.enable([self.local_target(klass="declared_off_machine")])
        self.writer().run()
        self.assertEqual(self.writer().protection(self.committer._connection())["would_lose"]["row"],
                         "declared_only")

    # F-I5B-07
    def test_07_reserve_after_an_interrupted_run_changes_no_record(self):
        t = self.local_target()
        self.enable([t])
        self.writer().run()
        with self.assertRaises(Crash):
            self.writer(hook=crash_at("archive.after_record")).run()       # two current copies now
        before = self.sql("SELECT backup_id, state, state_at FROM canonical.backup_inventory ORDER BY backup_id")
        files = sorted(os.listdir(t["locator"]["path"]))
        with self.assertRaises(UpmsError) as e:
            self.writer(allocation_bytes=archive.tree_size(self.tmp) + (1 << 20)).run()
        self.assertEqual(e.exception.fields.get("reason"), "disk_reserve")
        # A run refused at the reserve changes no record and no target: cleanup waits for a build
        # that succeeds (D4 §14.5 "Staging"; SC-I5S-01).
        self.assertEqual(self.sql("SELECT backup_id, state, state_at FROM canonical.backup_inventory"
                                  " ORDER BY backup_id"), before)
        self.assertEqual(sorted(os.listdir(t["locator"]["path"])), files)
        self.assertEqual(len([n for n, s in self.state_of(t["target_id"]) if s == "current"]), 2)
        self.writer().run()                                                  # the next run cleans up
        self.assertEqual(len([n for n, s in self.state_of(t["target_id"]) if s == "current"]), 1)

    # F-I5B-08
    def test_08_a_build_stops_before_its_pin_lapses(self):
        t = self.local_target()
        self.enable([t])

        def slow(point):
            if point == "archive.after_snapshot":
                time.sleep(1.0)
        with self.assertRaises(UpmsError) as e:
            self.writer(hook=slow, pin_seconds=archive.PIN_MARGIN_SECONDS + 0.5).run()
        self.assertEqual(e.exception.fields.get("reason"), "incomplete")
        self.assertFalse(archive.pinned(self.committer._connection(), self.tenant))

    def test_08_the_pin_records_the_snapshot_cut(self):
        t = self.local_target()
        self.enable([t])
        seen = []

        def hook(point):
            if point == "archive.after_pin":           # a commit between the pin and the snapshot
                capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                               scope=self.ids["scope"], text=b"between pin and snapshot")
            if point == "archive.after_snapshot":
                seen.append(self.sql("SELECT cut FROM upms_meta.archive_pin")[0][0])
        out = self.writer(hook=hook).run()[0]
        cut = self.sql("SELECT lower(covered_positions) FROM canonical.backup_inventory WHERE name = %s",
                       (out.name,))[0][0]
        self.assertEqual(seen, [cut])

    # F-I5B-09
    def test_09_closure_shapes_and_immutable_copy_fields(self):
        t = self.local_target()
        self.enable([t])
        w = self.writer()
        name = archive.archive_name(self.instance, dt.datetime.now(dt.timezone.utc), archive.new_archive_id())
        common = dict(archive_id="ab" * 16, target_id=t["target_id"], name=name, cut=1,
                      cut_at=dt.datetime.now(dt.timezone.utc).isoformat(), may_exist=True, claimed=[],
                      off_machine=False)
        for bad in ({"closure": "undecided", "positions": [17], "note": "x"},
                    {"closure": "undecided", "positions": ["17"]}, {"closure": "undecided", "positions": []},
                    {"closure": "closed", "positions": [1]}):
            with self.assertRaises(UpmsError):
                w.record(**common, closure=bad, state="staged", prior_state=None)
        bid = w.record(**common, closure={"closure": "undecided", "positions": [17]}, state="staged",
                       prior_state=None)
        with self.assertRaises(UpmsError):
            w.record(**common, closure={"closure": "closed"}, state="verified", prior_state="staged", backup_id=bid)
        with self.assertRaises(UpmsError):
            w.record(**dict(common, cut=2), closure={"closure": "undecided", "positions": [17]},
                     state="verified", prior_state="staged", backup_id=bid)
        entries = [e.body["replayable_state"] for e in self.log.entries()
                   if e.body["kind"] == "archive_copy" and e.body["replayable_state"]["name"] == name]
        self.assertEqual([e["closure"] for e in entries], [{"closure": "undecided", "positions": [17]}])

    # F-I5B-10 and F-I5B-11
    def test_10_an_impossible_date_does_not_stop_discovery(self):
        t = self.local_target()
        kit = self.enable([t])
        good = self.writer().run()[0].name
        bad = f"upms-{self.instance}-99999999T999999Z-01234567.upmsarc"
        open(os.path.join(t["locator"]["path"], bad), "wb").write(b"junk")
        best, seen = backup.discover(backup.LocalTarget(t["target_id"], t["locator"]["path"]), kit, self.dir("d"), pg_bin=PG_BIN)
        self.assertEqual(best.name, good)
        self.assertIn((bad, "archive_signature_invalid"), [(d.name, d.rejected) for d in seen])

    def test_11_a_missing_payload_member_is_refused(self):
        t = self.local_target()
        kit = self.enable([t])
        path = os.path.join(t["locator"]["path"], self.writer().run()[0].name)
        v = archive.validate(path, kit, os.path.join(self.dir("w"), "v"), pg_bin=PG_BIN)
        unit = v.manifest["payload_units"][0]
        bad = repack(path, kit, self.kms, os.path.join(self.dir("w"), "bad.upmsarc"),
                     drop_part=f"payloads/{unit}")
        with self.assertRaises(UpmsError) as e:
            archive.validate(bad, kit, os.path.join(self.dir("w"), "v2"), pg_bin=PG_BIN)
        self.assertEqual(e.exception.fields.get("part"), "payloads")

    # F-I5B-12
    def test_12_a_wrong_scope_key_fails_the_test_restore(self):
        t = self.local_target()
        kit = self.enable([t])
        path = os.path.join(t["locator"]["path"], self.writer().run()[0].name)
        good = archive.test_restore(archive.validate(path, kit, os.path.join(self.dir("w"), "v"), pg_bin=PG_BIN),
                                    scratch_conninfo=self.scratch_db(), pg_bin=PG_BIN)
        self.assertTrue(good["ok"], good)
        self.assertEqual(good["payloads"]["undecryptable"], 0)

        def wrong(keys):
            keys["scope_keys"] = {k: os.urandom(32).hex() for k in keys["scope_keys"]}
            return keys
        bad = repack(path, kit, self.kms, os.path.join(self.dir("w"), "bad.upmsarc"), keys_patch=wrong)
        report = archive.test_restore(archive.validate(bad, kit, os.path.join(self.dir("w"), "v2"), pg_bin=PG_BIN),
                                      scratch_conninfo=self.scratch_db(), pg_bin=PG_BIN)
        self.assertFalse(report["ok"])
        self.assertEqual(report["payloads"]["undecryptable"], report["payloads"]["referenced"])


@unittest.skipUnless(PG_BIN and shutil.which("rclone"), "needs the PostgreSQL binaries and rclone")
class SecondRepairs(BackupCase):
    """The repairs of Astra's review of the increment 5 repairs (SC-I5R-01, F-I5R-01 to F-I5R-10)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.rclone_conf = os.path.join(tempfile.mkdtemp(prefix="upmsrclone"), "rclone.conf")
        fd = os.open(cls.rclone_conf, os.O_WRONLY | os.O_CREAT, 0o600)
        os.write(fd, b"[fremote]\ntype = local\n")
        os.close(fd)

    def remote_target(self, can_move=True) -> dict:
        return {"target_id": new_id(), "class": "remote", "policy": "single",
                "locator": {"remote": "fremote", "path": self.dir("remote"), "backend": "local",
                            "can_move": can_move}}

    def row(self, name: str) -> tuple:
        return self.sql("SELECT state, may_exist, claimed_names, attempt FROM canonical.backup_inventory"
                        " WHERE name = %s ORDER BY state_at DESC LIMIT 1", (name,))[0]

    def fixed_name(self):
        """Make the next run's archive name predictable."""
        aid = archive.new_archive_id()
        at = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        return aid, at, archive.archive_name(self.instance, at, aid)

    def run_named(self, aid, at, **kw):
        with mock.patch.object(archive, "new_archive_id", return_value=aid), \
                mock.patch.object(backup, "_now", return_value=at):
            return self.writer(**kw).run()

    # F-I5R-01: a name found taken is never claimed or deleted, across failures and restarts.
    def test_r01_a_taken_final_name_survives_failed_cleanup_and_recovery(self):
        t = self.local_target()
        self.enable([t])
        aid, at, name = self.fixed_name()
        tdir = t["locator"]["path"]

        def hook(point):
            if point == "archive.after_verify":         # someone else takes the final name
                open(os.path.join(tdir, name), "wb").write(b"not ours")
        real_delete = backup.LocalTarget.delete
        with mock.patch.object(backup.LocalTarget, "delete",
                               side_effect=UpmsError("archive_failed", reason="target_unavailable")):
            out = self.run_named(aid, at, hook=hook)[0]
        self.assertEqual((out.state, out.failure), ("failed", "name_exists"))
        self.assertEqual(self.row(name)[:3], ("failed", True, [name + ".partial"]))
        self.writer().run()                              # recovery deletes the partial only
        self.assertEqual(open(os.path.join(tdir, name), "rb").read(), b"not ours")
        self.assertNotIn(name + ".partial", os.listdir(tdir))
        self.assertEqual(self.row(name)[:3], ("failed", False, []))

    def test_r01_a_name_taken_before_the_run_is_not_claimed(self):
        t = self.local_target()
        self.enable([t])
        aid, at, name = self.fixed_name()
        open(os.path.join(t["locator"]["path"], name + ".partial"), "wb").write(b"not ours")
        # Were the taken name claimed, a process dying before its write would leave the claim for
        # the next run's recovery to delete: the write itself dies here (F-I5R-01).
        with mock.patch.object(backup.LocalTarget, "put", side_effect=Crash("put")):
            out = self.run_named(aid, at)[0]
        self.assertEqual((out.state, out.failure), ("failed", "name_exists"))
        self.assertEqual(self.row(name)[2], [])
        self.writer().run()
        self.assertEqual(open(os.path.join(t["locator"]["path"], name + ".partial"), "rb").read(), b"not ours")

    # F-I5R-02: alias preflight before any cleanup, over every configured and historical target.
    def test_r02_a_stale_alias_row_never_deletes_another_targets_copy(self):
        a = self.local_target()
        self.enable([a])
        first = self.writer().run()[0]
        b = dict(a, target_id=new_id(), retention="unknown")          # as a stored configuration states it
        w = self.writer()
        c = next(c for c in w.copies(a["target_id"]) if c["name"] == first.name)
        # T2 holds a stale `verified` row claiming A's names, as an older defect could leave.
        w.record(archive_id=c["archive_id"], target_id=b["target_id"], name=c["name"], cut=c["cut"],
                 cut_at=c["cut_at"], closure=c["closure"], state="staged", prior_state=None,
                 may_exist=True, claimed=[c["name"]], off_machine=c["off_machine"])
        rev = self.sql("SELECT max(revision_no) FROM canonical.backup_config WHERE tenant_id = %s",
                       (self.tenant,))[0][0]
        self.sql("INSERT INTO canonical.backup_config (tenant_id, revision_no, commit_position, committed_at,"
                 " replica_enabled, targets, recovery_public_key, signing_public_key)"
                 " SELECT tenant_id, %s, commit_position, committed_at, false, %s, recovery_public_key,"
                 " signing_public_key FROM canonical.backup_config WHERE tenant_id = %s AND revision_no = %s",
                 (rev + 1, json.dumps([b, a]), self.tenant, rev))
        out = self.writer().run(targets=[b["target_id"]])[0]       # T2 only, and first in order
        self.assertEqual((out.state, out.failure), ("failed", "target_alias"))
        self.assertIn(first.name, os.listdir(a["locator"]["path"]))

    def test_r02_an_rclone_local_remote_aliases_a_local_target(self):
        a = self.local_target()
        r = {"target_id": new_id(), "class": "remote", "policy": "single",
             "locator": {"remote": "fremote", "path": a["locator"]["path"], "backend": "local"}}
        self.enable([a, r])
        out = {o.target_id: o.failure for o in self.writer(rclone_config=self.rclone_conf).run()}
        self.assertEqual(out, {a["target_id"]: "target_alias", r["target_id"]: "target_alias"})

    # F-I5R-03: an interrupted direct upload is reconciled, and remote bytes stay listed.
    def test_r03_an_interrupted_direct_upload_is_reconciled(self):
        t = self.remote_target(can_move=False)
        self.enable([t])
        aid, at, name = self.fixed_name()
        with self.assertRaises(Crash):
            self.run_named(aid, at, rclone_config=self.rclone_conf, hook=crash_at("archive.after_partial"))
        self.assertEqual(os.listdir(t["locator"]["path"]), [name])
        nxt = self.writer(rclone_config=self.rclone_conf).run()[0]
        self.assertEqual(os.listdir(t["locator"]["path"]), [nxt.name])
        self.assertEqual(self.row(name)[:2], ("provider_held", True))

    # F-I5R-04: effective from surviving copies; a failed remote attempt stays the last attempt.
    def test_r04_effective_and_last_attempt(self):
        t = self.remote_target()
        self.enable([t])
        ok = self.writer(rclone_config=self.rclone_conf).run()[0]
        with mock.patch.object(backup.RcloneTarget, "verification", return_value="mismatch"):
            bad = self.writer(rclone_config=self.rclone_conf).run()[0]
        self.assertEqual(self.row(bad.name)[0], "provider_held")
        p = self.writer().protection(self.committer._connection())
        entry = p["targets"][0]
        self.assertEqual(entry["last_attempt"]["outcome"], "failed")
        self.assertIn("last_attempt_failed", p["warnings"])
        self.assertTrue(entry["effective"])
        os.unlink(os.path.join(t["locator"]["path"], ok.name))
        self.assertFalse(self.writer().protection(self.committer._connection())["targets"][0]["effective"])

    # F-I5R-05: the loss boundary is read before the snapshot.
    def test_r05_a_commit_after_the_export_is_after_the_boundary(self):
        t = self.local_target()
        self.enable([t])
        late = {}

        def hook(point):
            if point == "archive.after_export":
                r = capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                   scope=self.ids["scope"], text=b"committed after the export")
                late["rev"] = r.result["revision_id"]
                late["at"] = dt.datetime.now(dt.timezone.utc)
        out = self.writer(hook=hook).run()[0]
        cut_at = self.sql("SELECT cut_at FROM canonical.backup_inventory WHERE name = %s", (out.name,))[0][0]
        v = archive.validate(os.path.join(t["locator"]["path"], out.name), self.kit_of(t), self.dir("v") + "/v",
                             pg_bin=PG_BIN)
        self.assertNotIn(late["rev"], v.manifest["payload_units"])     # missing from the archive …
        self.assertLess(cut_at, late["at"])                            # … and after the boundary

    def kit_of(self, t):
        return self._kits[t["target_id"]]

    def enable(self, targets):
        kit = super().enable(targets)
        self._kits = getattr(self, "_kits", {})
        for x in targets:
            self._kits[x["target_id"]] = kit
        return kit

    # F-I5R-06: the reserve is enforced during the build, and the attempt then records nothing.
    def test_r06_reserve_breached_mid_build(self):
        t = self.local_target()
        self.enable([t])
        before = self.sql("SELECT count(*) FROM canonical.backup_inventory")
        calls = {"n": 0}
        real = archive.Admission.headroom

        def headroom(self_):
            calls["n"] += 1
            return real(self_) if calls["n"] <= 3 else -1      # space vanishes during the build
        with mock.patch.object(archive.Admission, "headroom", headroom):
            with self.assertRaises(UpmsError) as e:
                self.writer().run()
        self.assertEqual(e.exception.fields.get("reason"), "disk_reserve")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory"), before)
        self.assertEqual(os.listdir(self.staging), [])

    # F-I5R-07: the pin lives exactly as long as its build.
    def test_r07_the_pin_holds_past_its_deadline_while_the_build_runs(self):
        t = self.local_target()
        self.enable([t])
        seen = []

        def hook(point):
            if point == "archive.before_payloads":
                self.sql("UPDATE upms_meta.archive_pin SET expires_at = clock_timestamp() - interval '1 hour'")
                seen.append(archive.pinned(self.committer._connection(), self.tenant))
        self.writer(hook=hook).run()
        self.assertEqual(seen, [True])
        # A crashed build's row, whose session (and lock) has ended, pins nothing.
        self.sql("INSERT INTO upms_meta.archive_pin (archive_id, tenant_id, cut, lock_key, expires_at)"
                 " VALUES (%s, %s, 0, 12345, clock_timestamp() + interval '1 hour')", ("cd" * 16, self.tenant))
        self.assertFalse(archive.pinned(self.committer._connection(), self.tenant))

    # F-I5R-08: a manifest missing a field is rejected without stopping discovery.
    def test_r08_a_malformed_manifest_is_isolated(self):
        t = self.local_target()
        kit = self.enable([t])
        good = self.writer().run()[0].name
        tdir = t["locator"]["path"]
        newer = archive.archive_name(self.instance, dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1),
                                     archive.new_archive_id())
        bad = repack(os.path.join(tdir, good), kit, self.kms, os.path.join(self.dir("w"), "bad"),
                     manifest_drop="cut")
        shutil.move(bad, os.path.join(tdir, newer))
        with self.assertRaises(UpmsError) as e:
            archive.validate(os.path.join(tdir, newer), kit, self.dir("w") + "/v", pg_bin=PG_BIN)
        self.assertEqual(e.exception.fields.get("part"), "manifest")
        best, seen = backup.discover(backup.LocalTarget(t["target_id"], tdir), kit, self.dir("d"), pg_bin=PG_BIN)
        self.assertEqual(best.name, good)

    # F-I5R-09: the payload set is checked against the database part itself.
    def test_r09_a_consistently_omitted_payload_is_refused(self):
        t = self.local_target()
        kit = self.enable([t])
        path = os.path.join(t["locator"]["path"], self.writer().run()[0].name)
        v = archive.validate(path, kit, self.dir("w") + "/v", pg_bin=PG_BIN)
        unit = v.manifest["payload_units"][0]
        units = [u for u in v.manifest["payload_units"] if u != unit]
        bad = repack(path, kit, self.kms, os.path.join(self.dir("w"), "bad"), drop_part=f"payloads/{unit}",
                     manifest_patch={"payload_units": units, "payloads": len(units)})
        with self.assertRaises(UpmsError) as e:
            archive.validate(bad, kit, self.dir("w") + "/v2", pg_bin=PG_BIN)
        self.assertEqual(e.exception.fields.get("part"), "payloads")

    # F-I5R-10: sealed database records open with the archived keys.
    def test_r10_sealed_result_records_open(self):
        t = self.local_target()
        kit = self.enable([t])
        path = os.path.join(t["locator"]["path"], self.writer().run()[0].name)
        good = archive.test_restore(archive.validate(path, kit, self.dir("w") + "/v", pg_bin=PG_BIN),
                                    scratch_conninfo=self.scratch_db(), pg_bin=PG_BIN)
        self.assertGreater(good["sealed_records"]["checked"], 0)
        self.assertEqual(good["sealed_records"]["undecryptable"], 0)

        def wrong(keys):
            keys["scope_keys"] = {k: os.urandom(32).hex() for k in keys["scope_keys"]}
            return keys
        bad = repack(path, kit, self.kms, os.path.join(self.dir("w"), "bad"), keys_patch=wrong)
        report = archive.test_restore(archive.validate(bad, kit, self.dir("w") + "/v2", pg_bin=PG_BIN),
                                      scratch_conninfo=self.scratch_db(), pg_bin=PG_BIN)
        self.assertEqual(report["sealed_records"]["undecryptable"], report["sealed_records"]["checked"])

    def test_p55_the_check_of_an_archive_holds_one_key_at_a_time(self):
        """D4 §15 (Amendment 15): every key of stored content is covered, in the check of an archive too. None waits
        for another file or record."""
        self.enable([self.local_target()])
        alive, most, reading = [0], [0], []
        unwrap, check = crypto.open_wrapped_key, archive._check_cut

        class Key(bytes):
            def __init__(self, _):
                alive[0] += 1
                most[0] = max(most[0], alive[0])

            def __del__(self):
                alive[0] -= 1

        def watched(conn, tenant, scope_keys, refs, payload, **options):
            def read(*args):
                reading.append(alive[0])
                return payload(*args)
            found = check(conn, tenant, scope_keys, refs, read, **options)
            for act in ("open_wrapped_key", "open_sealed"):     # the first key of all, then the text behind good keys
                with mock.patch.object(crypto, act, late(getattr(crypto, act))), self.assertRaises(UpmsError) as error:
                    check(conn, tenant, scope_keys, refs, payload)
                refused.append(error.exception.to_dict())
                del error                       # a kept refusal keeps the frames, and with them the key
                gc.collect()
            return found

        def late(act):                      # the time of a file ends between its key and its text
            def waits(*args):
                skew[0] += crypto.KEY_CACHE_SECONDS
                return act(*args)
            return waits

        skew, refused, clock = [0.0], [], crypto.KeyCache.__init__.__defaults__[0]
        with mock.patch.object(crypto, "open_wrapped_key", lambda *args: Key(unwrap(*args))), \
                mock.patch.object(crypto.KeyCache.__init__, "__defaults__", (lambda: clock() + skew[0],)), \
                mock.patch.object(archive, "_check_cut", watched):
            self.assertEqual(self.writer().run()[0].state, "current")
        self.assertEqual(refused, [{"error": "payload_unavailable", "reason": "key_deadline"}] * 2)
        self.assertGreater(len(reading), 1)
        self.assertEqual((set(reading), most, alive), ({0}, [1], [0]))

    def test_p55c_U11_the_check_of_an_archive_keeps_a_verdict_and_nothing_opened(self):
        """D4 §15 (Amendment 26, part A). The check takes 40 s for each item, so all of it takes longer than 60 s."""
        target = self.local_target()
        self.enable([target])
        opened, check, clock = crypto.open_sealed, archive._check_cut, crypto.KeyCache.__init__.__defaults__[0]
        unwrap = crypto.open_wrapped_key
        failure = {"error": "archive_failed", "reason": "verification_failed"}
        for case, expected in (("control", None), ("deleted", None), ("changed", failure),
                               ("withdrawn", {"error": "archive_failed", "reason": "incomplete", "detail": "pin_lost"}),
                               ("expired", {"error": "payload_unavailable", "reason": "key_deadline"}),
                               ("expired and damaged", {"error": "payload_unavailable", "reason": "key_deadline"}),
                               ("expired and malformed", {"error": "payload_unavailable", "reason": "key_deadline"})):
            alive, seen, items, skew, gone, keys, between = [0], [], [], [0.0], [], [0], []

            class Text(bytes):
                def __init__(self, _, alive=alive):
                    alive[0] += 1

                def __del__(self, alive=alive):
                    alive[0] -= 1

            class Key(bytes):
                def __init__(self, _, keys=keys):
                    keys[0] += 1

                def __del__(self, keys=keys):
                    keys[0] -= 1

            def slow(key, tenant, unit, purpose, sealed, case=case, seen=seen, items=items, skew=skew, alive=alive,
                     Text=Text):
                seen.append(alive[0])
                skew[0] += 60 if case.startswith("expired") and items else 40
                if case == "expired and damaged" and items:
                    raise InvalidTag()
                if case == "expired and malformed" and items:
                    raise ValueError("not a sealed copy")
                items.append(unit)
                return Text(opened(key, tenant, unit, purpose, sealed))

            def checked(conn, tenant, scope_keys, refs, payload, case=case, items=items, gone=gone, keys=keys,
                        between=between, Key=Key, **options):
                def read(unit, digest):
                    between.append(keys[0])
                    if items and case == "deleted" and not case_done:
                        self.assertTrue(self.store.remove(items[0]))
                        gone.append((items[0], hashlib.sha256(kept[items[0]]).hexdigest(), kept[items[0]]))
                        case_done.append(items[0])
                    elif items and case == "withdrawn" and not case_done:
                        self.sql("SELECT pg_terminate_backend(l.pid) FROM pg_locks l JOIN upms_meta.archive_pin p"
                                 " ON ((l.classid::bigint << 32) | l.objid::bigint) = p.lock_key"
                                 " WHERE l.locktype = 'advisory' AND l.objsubid = 1 AND p.tenant_id = %s", (self.tenant,))
                        case_done.append("pin")
                    kept[unit], good = payload(unit, digest)
                    return kept[unit], good

                def verdict(bad):
                    """What stays of the check: a count for each thing that it asks of an item."""
                    return {"payloads": {"referenced": len(units), "mismatched": bad, "undecryptable": bad},
                            "sealed_records": {"checked": len(results), "undecryptable": 0},
                            "scope_keys_missing": [], "wrapped_keys_invalid": 0}

                kept, case_done = {}, []
                units = [archive.parse_payload_ref(ref)[0] for ref in refs]
                results = [r for r, in conn.execute("SELECT result_id FROM canonical.result_record WHERE tenant_id = %s"
                                                    " AND sealed IS NOT NULL", (tenant,))]
                with mock.patch.object(crypto, "open_wrapped_key", lambda *args: Key(unwrap(*args))):
                    with mock.patch.object(crypto, "open_sealed", slow):
                        found = check(conn, tenant, scope_keys, refs, read, **options)
                    self.assertEqual((found, sorted(items)), (verdict(0), sorted(units + results)))
                    if case == "control":                       # the verdict is of these bytes, not of the item's name
                        def other(unit, digest):
                            data = kept[unit]
                            data = data[:-1] + bytes([data[-1] ^ 1]) if unit == units[0] else data
                            return data, hashlib.sha256(data).hexdigest() == digest
                        self.assertEqual(check(conn, tenant, scope_keys, refs, other), verdict(1))
                if case == "changed":
                    path, = Path(self.staging).rglob(f"payloads/{items[0]}")
                    path.write_bytes(kept[items[0]][:-1] + bytes([kept[items[0]][-1] ^ 1]))
                return found

            with self.subTest(case), \
                    mock.patch.object(crypto.KeyCache.__init__, "__defaults__",
                                      (lambda skew=skew: clock() + skew[0],)), \
                    mock.patch.object(archive, "_check_cut", checked):
                copies = "SELECT name FROM canonical.backup_inventory WHERE state = 'current'"
                before = set(self.sql(copies))
                try:
                    out = self.writer().run()[0].state
                except UpmsError as error:
                    out = error.to_dict()
                    self.assertEqual(out.pop("part", None), f"payloads/{items[0]}" if case == "changed" else None)
                for stored in gone:
                    self.store.put(*stored)
                if expected:                    # the failure of a target that was reached is named with it (F-B66-05)
                    named = [(o["target_id"], o["state"], o["failure"]) for o in out.pop("outcomes", ())]
                    reached = case in ("changed", "withdrawn")  # the time ends in the check, before any target
                    self.assertEqual(named, [(target["target_id"], "failed", expected["reason"])] * reached)
                self.assertEqual(out, expected or "current")
                self.assertEqual(bool(set(self.sql(copies)) - before), expected is None)
                self.assertEqual((set(seen), alive), ({0}, [0]), "an opened text waited for the next item")
                self.assertEqual((set(between), keys), ({0}, [0]), "an opened key waited for the next item")
                self.assertGreater(skew[0], 60)

    def test_T180_U5_a_check_that_time_ends_keeps_the_pin_of_its_archive(self):
        """§15: the covered act is refused and the pin stays until the build has ended. It protects the keys of the cut."""
        self.enable([self.local_target()])
        check, opened, skew, pins = archive._check_cut, crypto.open_wrapped_key, [0.0], []
        clock, remove, removed = crypto.KeyCache.__init__.__defaults__[0], archive.backup_work.remove_tree, []

        def slow(*args):
            skew[0] += wait
            return opened(*args)

        def pinned():
            with psycopg.connect(self.core_dsn) as conn:
                return archive.pinned(conn, self.tenant)

        def checked(*args, **options):
            try:
                return check(*args, **options)
            finally:
                pins.append(pinned())

        def cleared(path, kind, **options):
            """The failed build's own files. They hold what the pin protects, so it ends after them."""
            if kind == "archive":
                removed.append((pinned(), os.path.isdir(path)))
            remove(path, kind, **options)
            if kind == "archive":
                removed.append((pinned(), os.path.isdir(path)))

        for wait, expected in ((0, "current"), (60, {"error": "payload_unavailable", "reason": "key_deadline"})):
            with self.subTest(seconds=wait), mock.patch.object(crypto, "open_wrapped_key", slow), \
                    mock.patch.object(crypto.KeyCache.__init__, "__defaults__", (lambda: clock() + skew[0],)), \
                    mock.patch.object(archive, "_check_cut", checked), \
                    mock.patch.object(archive.backup_work, "remove_tree", cleared):
                pins.clear(), removed.clear()
                try:
                    out = self.writer().run()[0].state
                except UpmsError as error:
                    out = error.to_dict()
                    out.pop("part", None), out.pop("outcomes", None)
                self.assertEqual(out, expected)
                self.assertEqual(set(pins), {True})
                if wait:
                    self.assertEqual(removed, [(True, True), (True, False)], "the pin ended before the failed build")
                self.assertFalse(pinned())

    # F-I5R-02: a target that left the configuration still holds its copies' place.
    def test_r02_a_historical_target_still_holds_its_place(self):
        a = self.local_target()
        self.enable([a])
        first = self.writer().run()[0]
        b = dict(a, target_id=new_id(), retention="unknown")          # as a stored configuration states it
        w = self.writer()
        c = next(c for c in w.copies(a["target_id"]) if c["name"] == first.name)
        w.record(archive_id=c["archive_id"], target_id=b["target_id"], name=c["name"], cut=c["cut"],
                 cut_at=c["cut_at"], closure=c["closure"], state="staged", prior_state=None,
                 may_exist=True, claimed=[c["name"]], off_machine=c["off_machine"])
        rev = self.sql("SELECT max(revision_no) FROM canonical.backup_config WHERE tenant_id = %s",
                       (self.tenant,))[0][0]
        # A is no longer configured; only its copies' records keep the place.
        self.sql("INSERT INTO canonical.backup_config (tenant_id, revision_no, commit_position, committed_at,"
                 " replica_enabled, targets, recovery_public_key, signing_public_key)"
                 " SELECT tenant_id, %s, commit_position, committed_at, false, %s, recovery_public_key,"
                 " signing_public_key FROM canonical.backup_config WHERE tenant_id = %s AND revision_no = %s",
                 (rev + 1, json.dumps([b]), self.tenant, rev))
        out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_alias"))
        self.assertIn(first.name, os.listdir(a["locator"]["path"]))

    # F-I5R-06: the whole attempt is admitted before it starts, not only each write.
    def test_r06_the_attempt_is_admitted_whole_before_it_starts(self):
        t = self.local_target()
        self.enable([t])
        before = self.sql("SELECT count(*) FROM canonical.backup_inventory")
        with mock.patch.object(archive, "staging_estimate", return_value=1 << 60), \
                mock.patch.object(archive, "build", wraps=archive.build) as build:
            with self.assertRaises(UpmsError) as e:
                self.writer().run()
        self.assertEqual(e.exception.fields.get("reason"), "disk_reserve")
        build.assert_not_called()
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory"), before)

    # F-I5R-06: once the space is gone, no further payload is written.
    def test_r06_no_payload_is_written_after_the_space_is_gone(self):
        t = self.local_target()
        self.enable([t])
        self.assertGreater(self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id = %s",
                                    (self.tenant,))[0][0], 0)
        gone = {"v": False}
        late = []
        real_head, real_write = archive.Admission.headroom, archive._write_file

        def headroom(self_):
            return -1 if gone["v"] else real_head(self_)

        def write(path, data):
            if gone["v"]:
                late.append(path)
            return real_write(path, data)

        def hook(point):
            if point == "archive.before_payloads":
                gone["v"] = True
        with mock.patch.object(archive.Admission, "headroom", headroom), \
                mock.patch.object(archive, "_write_file", write):
            with self.assertRaises(UpmsError) as e:
                self.writer(hook=hook).run()
        self.assertEqual(e.exception.fields.get("reason"), "disk_reserve")
        self.assertEqual([p for p in late if os.sep + "payloads" + os.sep in p], [])

    # F-I5B-12: a payload that does not open fails the test restore even when every sealed record opens.
    def test_r12_an_unopenable_payload_alone_fails_the_test_restore(self):
        t = self.local_target()
        kit = self.enable([t])
        path = os.path.join(t["locator"]["path"], self.writer().run()[0].name)
        v = archive.validate(path, kit, self.dir("w") + "/v", pg_bin=PG_BIN)
        real = archive.crypto.open_sealed

        def open_sealed(key, tenant, subject, kind, data):
            if kind == "payload":
                raise ValueError("sealed under another data key")
            return real(key, tenant, subject, kind, data)
        with mock.patch.object(archive.crypto, "open_sealed", open_sealed):
            report = archive.test_restore(v, scratch_conninfo=self.scratch_db(), pg_bin=PG_BIN)
        self.assertGreater(report["payloads"]["referenced"], 0)
        self.assertEqual(report["payloads"]["undecryptable"], report["payloads"]["referenced"])
        self.assertEqual(report["sealed_records"]["undecryptable"], 0)
        self.assertFalse(report["ok"])

    # SC-I5R-01: a remote folder another writer uses is refused before anything is written.
    def test_sc_a_shared_remote_folder_is_refused(self):
        t = self.remote_target()
        self.enable([t])
        open(os.path.join(t["locator"]["path"], "holiday-photos.zip"), "wb").write(b"x")
        out = self.writer(rclone_config=self.rclone_conf).run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_not_exclusive"))
        self.assertEqual(os.listdir(t["locator"]["path"]), ["holiday-photos.zip"])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ScratchTargets(BackupCase):
    """A target on a scratch allocation fails alone (R13 r12 round A0, F-2)."""

    def setUp(self):
        super().setUp()
        paths = backup.gateb_entry._paths()
        self.slot = os.path.join(paths.mounts, "verify")
        os.makedirs(self.slot)
        self.addCleanup(shutil.rmtree, self.slot)
        info = os.path.join(paths.proc, "self/mountinfo")
        os.makedirs(os.path.dirname(info), exist_ok=True)
        self.assertFalse(os.path.exists(info))
        with open(info, "w") as f:
            f.write(f"101 9 253:1 / {self.slot} rw shared:1 - ext4 /dev/mapper/upms-verify rw\n")
        self.addCleanup(os.unlink, info)
        self.build = self.enterContext(mock.patch.object(archive, "build", side_effect=archive.build))

    def on_scratch(self) -> dict:
        t = self.local_target()
        t["locator"] = {"path": os.path.join(self.slot, new_id())}
        os.mkdir(t["locator"]["path"], 0o700)
        return t

    def outcomes(self) -> list[tuple]:
        return [(o.target_id, o.state, o.failure) for o in self.writer().run()]

    def test_U0_a_target_on_scratch_fails_alone_in_either_order(self):
        for scratch_first in (True, False):
            good, bad = self.local_target(), self.on_scratch()
            self.enable([bad, good] if scratch_first else [good, bad])
            self.build.reset_mock()
            with self.subTest(scratch_first=scratch_first):
                self.assertCountEqual(self.outcomes(), [
                    (good["target_id"], "current", None),
                    (bad["target_id"], "failed", "scratch_target_unadmitted")])
                self.build.assert_called_once()
                self.assertEqual([s for _, s in self.state_of(good["target_id"])], ["current"])
                self.assertEqual([(c["state"], c["may_exist"], c["failure"]) for c in
                                  self.writer().copies(bad["target_id"])],
                                 [("failed", False, "scratch_target_unadmitted")])
                self.assertEqual(os.listdir(bad["locator"]["path"]), [])

    def test_U0_scratch_targets_alone_are_recorded_without_a_build(self):
        bad = [self.on_scratch(), self.on_scratch()]
        self.enable(bad)
        slot = backup._now()

        def due():
            with self.writer()._conn() as conn, mock.patch.object(archive_ops, "daily_slot", return_value=slot):
                return [t["target_id"] for t in archive_ops.trigger_status(conn, self.tenant, backup._now())
                        if t["due"]]
        self.assertCountEqual(due(), [t["target_id"] for t in bad])
        self.assertEqual(self.outcomes(), [(t["target_id"], "failed", "scratch_target_unadmitted") for t in bad])
        self.build.assert_not_called()
        self.assertEqual(due(), [])                 # the recorded attempt covers this slot
        for t in bad:
            self.assertEqual([s for _, s in self.state_of(t["target_id"])], ["failed"])
            self.assertEqual(os.listdir(t["locator"]["path"]), [])

    def test_U0_unproved_targets_alone_are_recorded_without_a_build(self):
        unproved = [self.local_target(), self.local_target()]
        self.enable(unproved)
        with tempfile.TemporaryDirectory(prefix="upmsloop") as outside:
            loop = os.path.join(outside, "loop")
            os.symlink(loop, loop)
            for n, t in enumerate(unproved):
                t["locator"] = {"path": os.path.join(loop, str(n))}
            self.sql("UPDATE canonical.backup_config SET targets = %s WHERE tenant_id = %s",
                     (json.dumps(unproved), self.tenant))
            self.assertEqual(self.outcomes(), [(t["target_id"], "failed", "target_allocation_unproved")
                                               for t in unproved])
        self.build.assert_not_called()

    @unittest.skipUnless(shutil.which("rclone"), "needs rclone")
    def test_U0_a_remote_over_scratch_is_refused_before_the_build(self):
        outside = self.enterContext(tempfile.TemporaryDirectory(prefix="upmsremote"))
        conf = os.path.join(outside, "rclone.conf")
        with open(os.open(conf, os.O_WRONLY | os.O_CREAT, 0o600), "w") as f:
            f.write("[disk]\ntype = local\n")
        # The second name lies below the slot and resolves outside it. A mount would cover the name.
        os.mkdir(os.path.join(outside, "copies"), 0o700)
        os.symlink(os.path.join(outside, "copies"), os.path.join(self.slot, "outward"))
        for path in (os.path.join(self.slot, "copies"), os.path.join(self.slot, "outward")):
            t = {"target_id": new_id(), "class": "remote", "policy": "single",
                 "locator": {"remote": "disk", "path": path, "backend": "local", "can_move": True}}
            self.enable([t])
            with self.subTest(path=os.path.basename(path)):
                self.assertEqual([(o.state, o.failure) for o in self.writer(rclone_config=conf).run()],
                                 [("failed", "scratch_target_unadmitted")])
        self.build.assert_not_called()

    def test_U0_a_target_repointed_during_the_build_fails_alone(self):
        good, moved = self.local_target(), self.local_target()
        # Outside the data directory, whose own links are operands of every admission.
        folder = os.path.join(self.enterContext(tempfile.TemporaryDirectory(prefix="upmsmoved")), "target")
        os.mkdir(folder, 0o700)
        moved["locator"] = {"path": folder}
        self.enable([moved, good])

        def hook(point):
            if point == "archive.before_payloads":
                os.unlink(folder) if os.path.islink(folder) else os.rmdir(folder)
                os.symlink(self.slot, folder)
        for before in ("directory", "link"):
            if before == "link":
                os.unlink(folder)
                os.mkdir(folder + "-first", 0o700)
                os.symlink(folder + "-first", folder)
            with (self.subTest(before=before),
                  mock.patch.object(backup.Writer, "recover", autospec=True, side_effect=backup.Writer.recover) as recover):
                self.assertEqual([(o.state, o.failure) for o in self.writer(hook=hook).run()],
                                 [("failed", "scratch_target_unadmitted"), ("current", None)])
                # Refused by the check after the build, before the target is used.
                self.assertEqual([call.args[1]["target_id"] for call in recover.call_args_list], [good["target_id"]])
                self.assertEqual(os.listdir(self.slot), [])


class _RepairHelpers:
    """Fixtures for the third to sixth repair tests: an rclone configuration with a local
    remote, alias remotes (``via`` over the bare local remote, ``via2`` over ``via``, and two
    whose roots end in ``/link/..``, and ``mv`` over a directory of its own), a wrapper remote, and WebDAV and Drive remotes that are
    never contacted."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        d = tempfile.mkdtemp(prefix="upmsrclone")
        cls.shared = tempfile.mkdtemp(prefix="upmsshared", dir=cls.tmp)
        cls.aliasdir = tempfile.mkdtemp(prefix="upmsalias", dir=cls.tmp)
        cls.wrapdir = tempfile.mkdtemp(prefix="upmswrap", dir=cls.tmp)
        # F-I5V-01: <dotbase>/link points at <dotother>/child, so <dotbase>/link/../backups is
        # <dotbase>/backups to rclone (a lexical join) and <dotother>/backups to the file system.
        cls.dotbase = tempfile.mkdtemp(prefix="upmsdotbase", dir=cls.tmp)
        cls.dotother = tempfile.mkdtemp(prefix="upmsdotother", dir=cls.tmp)
        cls.mvdir = tempfile.mkdtemp(prefix="upmsmv", dir=cls.tmp)       # F-I5W-01
        os.makedirs(os.path.join(cls.dotother, "child"))
        os.symlink(os.path.join(cls.dotother, "child"), os.path.join(cls.dotbase, "link"))
        for b in (cls.dotbase, cls.dotother):
            os.makedirs(os.path.join(b, "backups"))
        cls.rclone_conf = os.path.join(d, "rclone.conf")
        fd = os.open(cls.rclone_conf, os.O_WRONLY | os.O_CREAT, 0o600)
        os.write(fd, ("[fremote]\ntype = local\n"
                      f"[ra]\ntype = alias\nremote = {cls.shared}\n"
                      f"[rb]\ntype = alias\nremote = {cls.shared}\n"
                      f"[rl]\ntype = alias\nremote = {cls.aliasdir}\n"
                      f"[rk]\ntype = chunker\nremote = {cls.wrapdir}\n"
                      "[wa]\ntype = webdav\nurl = http://127.0.0.1:9/a\n"
                      "[wb]\ntype = webdav\nurl = http://127.0.0.1:9/b\n"
                      "[via]\ntype = alias\nremote = fremote:\n"
                      "[via2]\ntype = alias\nremote = via:sub\n"
                      "[gd]\ntype = drive\n"
                      f"[dotted]\ntype = alias\nremote = fremote:{cls.dotbase}/link/..\n"
                      f"[dottedplain]\ntype = alias\nremote = {cls.dotbase}/link/..\n"
                      f"[mv]\ntype = alias\nremote = {cls.mvdir}\n").encode())
        os.close(fd)

    def remote_target(self, remote="fremote", path=None) -> dict:
        return {"target_id": new_id(), "class": "remote", "policy": "single",
                "locator": {"remote": remote, "path": self.dir("remote") if path is None else path,
                            "backend": "local", "can_move": True}}

    def writer(self, **kw):
        return super().writer(**{"rclone_config": self.rclone_conf, **kw})

    def plain(self, path: str) -> dict:
        return {"target_id": new_id(), "class": "local", "policy": "single", "locator": {"path": path}}

    def fixed_name(self):
        aid = archive.new_archive_id()
        at = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        return aid, at, archive.archive_name(self.instance, at, aid)

    def run_named(self, aid, at, **kw):
        with mock.patch.object(archive, "new_archive_id", return_value=aid), \
                mock.patch.object(backup, "_now", return_value=at):
            return self.writer(**kw).run()

    def write_config(self, targets: list[dict]) -> None:
        """A configuration revision written past validation, as an older defect could leave."""
        rev = self.sql("SELECT max(revision_no) FROM canonical.backup_config WHERE tenant_id = %s",
                       (self.tenant,))[0][0]
        self.sql("INSERT INTO canonical.backup_config (tenant_id, revision_no, commit_position, committed_at,"
                 " replica_enabled, targets, recovery_public_key, signing_public_key)"
                 " SELECT tenant_id, %s, commit_position, committed_at, false, %s, recovery_public_key,"
                 " signing_public_key FROM canonical.backup_config WHERE tenant_id = %s AND revision_no = %s",
                 (rev + 1, json.dumps(targets), self.tenant, rev))

    def stale_row(self, holder: dict, copy: dict) -> None:
        self.writer().record(archive_id=copy["archive_id"], target_id=holder["target_id"], name=copy["name"],
                             cut=copy["cut"], cut_at=copy["cut_at"], closure=copy["closure"], state="staged",
                             prior_state=None, may_exist=True, claimed=[copy["name"]],
                             off_machine=copy["off_machine"])


@unittest.skipUnless(PG_BIN and shutil.which("rclone"), "needs the PostgreSQL binaries and rclone")
class ThirdRepairs(_RepairHelpers, BackupCase):
    """The repairs of Astra's review of the second repairs (SC-I5S-01, F-I5S-01 to F-I5S-05)."""

    # SC-I5S-01: a build refused at the reserve during staging has changed nothing either.
    def test_sc_a_reserve_refusal_during_the_build_changes_no_record(self):
        t = self.local_target()
        self.enable([t])
        self.writer().run()
        with self.assertRaises(Crash):
            self.writer(hook=crash_at("archive.after_record")).run()        # two current copies
        before = self.sql("SELECT backup_id, state, state_at FROM canonical.backup_inventory ORDER BY backup_id")
        files = sorted(os.listdir(t["locator"]["path"]))
        gone = {"v": False}
        real = archive.Admission.headroom

        def hook(point):
            if point == "archive.before_payloads":
                gone["v"] = True
        with mock.patch.object(archive.Admission, "headroom", lambda s_: -1 if gone["v"] else real(s_)):
            with self.assertRaises(UpmsError) as e:
                self.writer(hook=hook).run()
        self.assertEqual(e.exception.fields.get("reason"), "disk_reserve")
        self.assertEqual(self.sql("SELECT backup_id, state, state_at FROM canonical.backup_inventory"
                                  " ORDER BY backup_id"), before)
        self.assertEqual(sorted(os.listdir(t["locator"]["path"])), files)

    # F-I5S-01: a claimed name another writer took is not deleted after a crash.
    def _taken_after_claim(self, t: dict):
        self.enable([t])
        aid, at, name = self.fixed_name()
        tdir = t["locator"]["path"]

        def hook(point):
            if point == "archive.after_verify":          # both names claimed; another writer takes N
                with open(os.path.join(tdir, name), "wb") as f:
                    f.write(b"not ours")
                raise Crash(point)
        with self.assertRaises(Crash):
            self.run_named(aid, at, hook=hook)
        self.writer().run()                               # recovery after the crash
        names = os.listdir(tdir)
        self.assertNotIn(name + ".partial", names)        # ours: deleted
        with open(os.path.join(tdir, name), "rb") as f:
            self.assertEqual(f.read(), b"not ours")       # not ours: kept

    def test_01_a_name_taken_after_its_claim_survives_a_crash_local(self):
        self._taken_after_claim(self.local_target())

    def test_01_a_name_taken_after_its_claim_survives_a_crash_remote(self):
        self._taken_after_claim(self.remote_target())

    def test_01_a_name_too_short_to_prove_is_kept_and_reported(self):
        t = self.local_target()
        self.enable([t])
        aid, at, name = self.fixed_name()
        part = os.path.join(t["locator"]["path"], name + ".partial")

        def hook(point):
            if point == "archive.after_partial":          # as if the process died right after the create
                os.truncate(part, 0)
                raise Crash(point)
        with self.assertRaises(Crash):
            self.run_named(aid, at, hook=hook)
        for _ in range(2):
            self.writer().run()
            self.assertTrue(os.path.exists(part))
        p = self.writer().protection(self.committer._connection())
        self.assertEqual(p["targets"][0]["unproven_remnants"], [name + ".partial"])

    # F-I5S-02: a target identity is bound to its place for good.
    def test_02_configuration_refuses_rebinding_a_target(self):
        t = self.local_target()
        kit = self.enable([t])
        moved = dict(t, locator={"path": self.dir("elsewhere")})
        r = backup.set_config(self.ops, owner=self.owner, replica_enabled=False, targets=[moved],
                              recovery_public_key=kit.recovery_recipient,
                              signing_public_key=backup.current_config(self.committer._connection(),
                                                                       self.tenant)["signing_public_key"])
        self.assertNotEqual(r.outcome, "committed")
        self.assertIn("target_rebound", json.dumps(r.result))
        self.assertEqual(backup.current_config(self.committer._connection(), self.tenant)["targets"][0]["locator"],
                         t["locator"])

    def test_02_a_rebinding_written_past_validation_is_refused(self):
        t = self.local_target()
        self.enable([t])
        first = self.writer().run()[0]
        c = next(c for c in self.writer().copies(t["target_id"]) if c["name"] == first.name)
        aid, _, name = self.fixed_name()
        self.stale_row(t, dict(c, archive_id=aid, name=name))       # an interrupted copy at A
        b = self.dir("b")
        with open(os.path.join(b, name), "wb") as f:                 # an unrelated file of that name at B
            f.write(b"unrelated")
        self.write_config([dict(t, locator={"path": b})])
        out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_rebound"))
        with open(os.path.join(b, name), "rb") as f:
            self.assertEqual(f.read(), b"unrelated")
        p = self.writer().protection(self.committer._connection())
        self.assertEqual((p["targets"][0]["effective"], p["targets"][0]["rebound"]), (False, True))

    # F-I5S-03: one physical place model, over historical holders too.
    def test_03_a_historical_bind_mount_alias_is_refused(self):
        a = self.local_target()
        self.enable([a])
        first = self.writer().run()[0]
        c = next(c for c in self.writer().copies(a["target_id"]) if c["name"] == first.name)
        b = dict(a, target_id=new_id(), locator={"path": self.dir("bind")})
        self.stale_row(b, c)
        self.write_config([b])                                    # A only holds its copies now
        real = os.stat
        same = os.path.realpath(b["locator"]["path"])

        def stat(path, *args, **kw):                              # B is a bind mount of A
            return real(a["locator"]["path"] if os.path.realpath(path) == same else path, *args, **kw)
        with mock.patch.object(backup.os, "stat", stat):
            out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_alias"))
        self.assertIn(first.name, os.listdir(a["locator"]["path"]))

    def test_03_two_remotes_of_one_provider_type_are_refused(self):
        a, b = self.remote_target("wa", "x"), self.remote_target("wb", "x")     # never contacted
        self.enable([a])
        self.enable([a, b])
        out = {o.target_id: o for o in self.writer().run()}
        self.assertEqual((out[a["target_id"]].failure, out[b["target_id"]].failure), ("target_alias", "target_alias"))

    def test_03_an_unresolved_remote_is_refused(self):
        t = self.remote_target("nosuchremote", "x")
        self.enable([t])
        out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_unavailable"))

    # F-I5S-04: a local target inside the allocation is admitted before the copy is written.
    def test_04_local_publication_inside_the_allocation_is_admitted(self):
        t = self.local_target()
        self.enable([t])
        late = {"v": False}
        real_head, real_recover = archive.Admission.headroom, backup.Writer.recover

        def recover(self_, *a, **kw):
            late["v"] = True                                       # the build is done; space vanishes
            return real_recover(self_, *a, **kw)
        with mock.patch.object(archive.Admission, "headroom", lambda s_: -1 if late["v"] else real_head(s_)), \
                mock.patch.object(backup.Writer, "recover", recover):
            out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "disk_reserve"))
        self.assertEqual(os.listdir(t["locator"]["path"]), [])

    # F-I5S-05: a build whose session lost the pin stops before reading further.
    def test_05_a_build_stops_when_its_pin_session_is_lost(self):
        t = self.local_target()
        self.enable([t])

        def hook(point):
            if point == "archive.before_payloads":
                self.sql("SELECT pg_terminate_backend(l.pid) FROM pg_locks l JOIN upms_meta.archive_pin p"
                         " ON ((l.classid::bigint << 32) | l.objid::bigint) = p.lock_key"
                         " WHERE l.locktype = 'advisory' AND l.objsubid = 1 AND p.tenant_id = %s", (self.tenant,))
        with self.assertRaises(UpmsError) as e:
            self.writer(hook=hook).run()
        self.assertEqual((e.exception.fields.get("reason"), e.exception.fields.get("detail")),
                         ("incomplete", "pin_lost"))
        self.assertFalse(archive.pinned(self.committer._connection(), self.tenant))


@unittest.skipUnless(PG_BIN and shutil.which("rclone"), "needs the PostgreSQL binaries and rclone")
class FourthRepairs(_RepairHelpers, BackupCase):
    """The repairs of Astra's review of the third repairs (F-I5T-01 to F-I5T-07)."""

    def first_copy(self, t: dict) -> tuple[backup.Outcome, dict]:
        out = self.writer().run()[0]
        self.assertEqual(out.state, "current")
        return out, next(c for c in self.writer().copies(t["target_id"]) if c["name"] == out.name)

    # F-I5T-01: a local target folder is UPMS's alone, as a remote one is.
    def test_t01_a_local_folder_holding_a_foreign_name_is_refused(self):
        t = self.local_target()
        self.enable([t])
        first, _ = self.first_copy(t)
        path = t["locator"]["path"]
        with open(os.path.join(path, "notes.txt"), "wb") as f:
            f.write(b"someone else's")
        out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_not_exclusive"))
        self.assertEqual(sorted(os.listdir(path)), sorted([first.name, "notes.txt"]))

    # F-I5T-02: a claimed name not recognized as ours is kept, never counted as gone.
    def test_t02_a_copy_with_a_damaged_header_is_kept_and_reported(self):
        t = self.local_target()
        self.enable([t])
        aid, at, name = self.fixed_name()
        part = os.path.join(t["locator"]["path"], name + ".partial")

        def hook(point):
            if point == "archive.after_partial":
                with open(part, "r+b") as f:
                    f.write(b"X")                              # one byte of the magic
        out = self.run_named(aid, at, hook=hook)[0]
        self.assertEqual((out.state, out.failure), ("failed", "verification_failed"))
        self.assertTrue(os.path.exists(part))
        c = next(c for c in self.writer().copies(t["target_id"]) if c["archive_id"] == aid)
        self.assertEqual((c["state"], c["may_exist"], c["claimed"], c["failure"]),
                         ("failed", True, [name + ".partial"], "ownership_unproven"))
        self.writer().run()
        self.assertTrue(os.path.exists(part))                  # never deleted automatically
        p = self.writer().protection(self.committer._connection())
        self.assertEqual(p["targets"][0]["unproven_remnants"], [name + ".partial"])
        # F-I5T-07: leaving the configuration does not hide the remnant.
        self.enable([self.local_target()])
        p = self.writer().protection(self.committer._connection())
        self.assertIn({"target_id": t["target_id"], "name": name + ".partial"},
                      p["unconfigured_unproven_remnants"])

    # F-I5T-03: an unresolved holder could be anywhere, a local target's directory too.
    def test_t03_an_unresolved_historical_remote_refuses_a_local_target(self):
        t = self.local_target()
        self.enable([t])
        first, c = self.first_copy(t)
        gone = self.remote_target("gone", t["locator"]["path"])  # its rclone remote was since removed
        self.enable([t, gone])
        self.stale_row(gone, c)
        self.enable([t])
        try:
            out = self.writer().run()[0]
            self.assertEqual((out.state, out.failure), ("failed", "target_alias"))
            self.assertIn(first.name, os.listdir(t["locator"]["path"]))
        finally:                                               # later tests share the tenant
            for x in self.writer().copies(gone["target_id"]):
                self.writer()._transition(x, "failed", may_exist=False, claimed=[])

    def test_t03_an_alias_remote_and_a_local_target_on_one_directory_are_refused(self):
        r = self.remote_target("rl", "")                       # rl is an alias of aliasdir
        self.enable([r])
        first, c = self.first_copy(r)
        local = self.plain(self.aliasdir)
        self.stale_row(local, c)                               # a stale row claims r's archive
        self.enable([local])
        out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_alias"))
        self.assertIn(first.name, os.listdir(self.aliasdir))

    def test_t03_a_wrapper_remote_is_refused(self):
        local = self.plain(self.wrapdir)
        self.enable([local])
        first, _ = self.first_copy(local)
        w = self.remote_target("rk", "")                       # rk is a chunker over wrapdir
        dump = backup.rclone_config_dump(self.rclone_conf)
        self.assertEqual(backup.physical_place(w, dump)[0], "unresolved")
        self.enable([w])
        out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_unavailable"))
        self.assertIn(first.name, os.listdir(self.wrapdir))

    # F-I5T-04: the preflight's rebinding rule is configuration's.
    def test_t04_a_class_change_past_validation_is_refused(self):
        t = self.local_target()
        self.enable([t])
        self.first_copy(t)
        self.write_config([dict(t, **{"class": "declared_off_machine"})])
        out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_rebound"))

    # F-I5T-05: every copy written to local storage is admitted.
    def _late_refusal(self, attr: str, t: dict) -> backup.Outcome:
        self.enable([t])
        late = {"v": False}
        real, real_recover = getattr(archive.Admission, attr), backup.Writer.recover

        def recover(self_, *a, **kw):
            late["v"] = True                                   # the build is done; space vanishes
            return real_recover(self_, *a, **kw)
        with mock.patch.object(archive.Admission, attr, lambda s_: -1 if late["v"] else real(s_)), \
                mock.patch.object(backup.Writer, "recover", recover):
            return self.writer().run()[0]

    def test_t05_a_local_target_on_the_host_volume_is_admitted(self):
        outside = tempfile.mkdtemp(prefix="upmsvol")           # outside the allocation, same volume
        self.assertEqual(os.stat(outside).st_dev, os.stat(self.tmp).st_dev)
        out = self._late_refusal("volume_headroom", self.plain(outside))
        self.assertEqual((out.state, out.failure), ("failed", "disk_reserve"))
        self.assertEqual(os.listdir(outside), [])

    def test_t05_an_rclone_local_target_inside_the_allocation_is_admitted(self):
        path = self.dir("rclonelocal")
        out = self._late_refusal("headroom", self.remote_target("fremote", path))
        self.assertEqual((out.state, out.failure), ("failed", "disk_reserve"))
        self.assertEqual(os.listdir(path), [])

    # F-I5T-06: no step starts once the pin is lost, key export included.
    def test_t06_a_pin_lost_during_the_last_payload_stops_before_key_export(self):
        t = self.local_target()
        self.enable([t])
        n = len(self.sql("SELECT e.payload_ref FROM canonical.event e WHERE e.tenant_id = %s AND NOT EXISTS"
                         " (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = e.tenant_id"
                         "  AND t.logical_or_revision_id = e.revision_id)", (self.tenant,)))
        self.assertGreater(n, 0)
        calls = {"n": 0}
        real_get = self.store.get

        def get(unit, digest):
            data = real_get(unit, digest)
            calls["n"] += 1
            if calls["n"] == n:                                # during the last payload read
                self.sql("SELECT pg_terminate_backend(l.pid) FROM pg_locks l JOIN upms_meta.archive_pin p"
                         " ON ((l.classid::bigint << 32) | l.objid::bigint) = p.lock_key"
                         " WHERE l.locktype = 'advisory' AND l.objsubid = 1 AND p.tenant_id = %s",
                         (self.tenant,))
            return data
        exported = mock.Mock(side_effect=self.kms.export_scope_keys)
        with mock.patch.object(self.store, "get", get), \
                mock.patch.object(self.kms, "export_scope_keys", exported):
            with self.assertRaises(UpmsError) as e:
                self.writer().run()
        self.assertEqual((e.exception.fields.get("reason"), e.exception.fields.get("detail")),
                         ("incomplete", "pin_lost"))
        exported.assert_not_called()


@unittest.skipUnless(PG_BIN and shutil.which("rclone"), "needs the PostgreSQL binaries and rclone")
class FifthRepairs(_RepairHelpers, BackupCase):
    """The repairs of Astra's review of the fourth repairs (F-I5U-01 to F-I5U-05)."""

    # F-I5U-01: an alias over a bare local remote keeps rclone's relative path; it is never made
    # absolute, and a relative local path is unresolved.
    def test_u01_a_relative_path_through_an_alias_is_unresolved(self):
        dump = backup.rclone_config_dump(self.rclone_conf)
        rel = self.remote_target("via", "upms-relative-backups")
        self.assertEqual(backup.physical_place(rel, dump), ("unresolved", "via"))
        self.assertIsNone(backup.storage_dir(rel, dump))
        self.assertEqual(backup.physical_place(self.remote_target("via2", "x"), dump), ("unresolved", "via2"))
        self.assertEqual(backup.physical_place(self.remote_target("fremote", "rel"), dump),
                         ("unresolved", "fremote"))
        # An absolute path through the same alias is the local directory itself.
        d = self.dir("through-via")
        self.assertEqual(backup.physical_place(self.remote_target("via", d), dump),
                         backup.physical_place(self.plain(d), dump))
        self.assertEqual(backup.storage_dir(self.remote_target("via", d), dump), os.path.realpath(d))

    def test_u01_a_relative_alias_target_is_refused_and_writes_nothing(self):
        rel = "upms-relative-" + new_id()[:8]
        where = (os.path.join(os.getcwd(), rel), "/" + rel)
        self.enable([self.remote_target("via", rel)])
        try:
            out = self.writer().run()[0]
            self.assertEqual((out.state, out.failure), ("failed", "target_unavailable"))
            for w in where:
                self.assertFalse(os.path.exists(w), w)
        finally:                                   # a wrong resolution leaves nothing behind
            shutil.rmtree(where[0], ignore_errors=True)

    # F-I5U-02: the writer lock lasts as long as the run, not as long as its database session.
    def test_u02_a_lost_lock_session_does_not_let_a_second_writer_in(self):
        t = self.local_target()
        self.enable([t])
        self.writer().run()
        paused, resume, entered = threading.Event(), threading.Event(), threading.Event()
        results: dict[str, object] = {}

        def hold(point):
            if point == "archive.after_move":
                paused.set()
                resume.wait(30)

        def note(point):
            entered.set()

        def go(key, w):
            try:
                results[key] = w.run()
            except BaseException as e:      # noqa: BLE001 - reported by the assertions below
                results[key] = e
        a = threading.Thread(target=go, args=("a", self.writer(hook=hold)))
        a.start()
        self.assertTrue(paused.wait(60))
        self.sql("SELECT pg_terminate_backend(pid) FROM pg_locks WHERE locktype = 'advisory' AND objsubid = 1"
                 " AND ((classid::bigint << 32) | objid::bigint) = %s", (backup._lock_key(self.tenant),))
        b = threading.Thread(target=go, args=("b", self.writer(hook=note)))
        b.start()
        try:
            self.assertFalse(entered.wait(3), "a second writer started while the first could still act")
        finally:
            resume.set()
            a.join(60)
            b.join(120)
        self.assertEqual(results["a"][0].state, "current")
        self.assertEqual(results["b"][0].state, "current")
        current = [n for n, st in self.state_of(t["target_id"]) if st == "current"]
        self.assertEqual(current, [results["b"][0].name])
        self.assertEqual(os.listdir(t["locator"]["path"]), current)

    # F-I5U-03: off-machine is where the bytes resolve, never the transport label.
    def test_u03_a_local_backed_remote_is_not_off_machine(self):
        dump = backup.rclone_config_dump(self.rclone_conf)
        self.assertFalse(backup.off_machine(self.remote_target(), dump))
        self.assertFalse(backup.off_machine(self.remote_target("via", self.dir("v")), dump))
        self.assertTrue(backup.off_machine(self.remote_target("gd", "upms"), dump))
        self.assertFalse(backup.off_machine(self.remote_target("gd", "upms"), None))   # unresolved
        self.enable([self.remote_target()])
        self.assertEqual(self.writer().run()[0].state, "current")
        p = self.writer().protection(self.committer._connection())
        self.assertFalse(p["targets"][0]["verified_off_machine"])
        self.assertIsNone(p["newest_verified_off_machine"])
        self.assertIn("no_verified_off_machine_copy", p["warnings"])
        self.assertEqual(p["would_lose"], {"row": "none", "text": "No off-machine recovery established"})

    # F-I5U-04: with no provider hash, the copy is hashed as it streams back, not downloaded.
    def test_u04_verification_without_a_provider_hash_writes_nothing_locally(self):
        t = self.remote_target()
        self.enable([t])
        real = backup.RcloneTarget._listing

        def no_hashes(self_):
            return [{k: v for k, v in e.items() if k != "Hashes"} for e in real(self_)]
        streams = []
        read_digest = backup.RcloneTarget._read_digest

        def stream(self_, name, size):
            streams.append(name)
            return read_digest(self_, name, size)

        with mock.patch.object(backup.RcloneTarget, "_listing", no_hashes), \
                mock.patch.object(backup.RcloneTarget, "_read_digest", stream), \
                mock.patch.object(backup.RcloneTarget, "fetch", side_effect=AssertionError("downloaded")):
            out = self.writer().run()[0]
            self.assertEqual(out.state, "current")
            self.assertEqual(streams, [out.name + ".partial", out.name])
            size = os.path.getsize(os.path.join(t["locator"]["path"], out.name))
            tgt = backup.open_target(t, rclone_config=self.rclone_conf)
            self.assertFalse(tgt.verify(out.name, size, "0" * 64))
            self.assertFalse(tgt.verify(out.name, size + 1, "0" * 64))

    def test_u04_a_stalled_verification_stream_is_killed_and_unverified(self):
        t = self.remote_target()
        self.enable([t])
        out = self.writer().run()[0]
        fake = os.path.join(self.dir("bin"), "rclone")
        with open(fake, "w") as f:
            f.write(f'#!/bin/sh\ncase " $* " in *" cat "*) exec sleep 30;; esac\nexec {shutil.which("rclone")} "$@"\n')
        os.chmod(fake, 0o700)
        real = backup.RcloneTarget._listing

        def no_hashes(self_):
            return [{k: v for k, v in e.items() if k != "Hashes"} for e in real(self_)]
        tgt = backup.RcloneTarget(t["target_id"], t["locator"], self.rclone_conf, rclone=fake, timeout=1)
        path = os.path.join(t["locator"]["path"], out.name)
        with open(path, "rb") as f:
            good = hashlib.sha256(f.read()).hexdigest()       # the right hash: only the stall fails it
        start = time.monotonic()
        with mock.patch.object(backup.RcloneTarget, "_listing", no_hashes):
            self.assertFalse(tgt.verify(out.name, os.path.getsize(path), good))
        self.assertLess(time.monotonic() - start, 10)

    # F-I5U-05: a pin lost while the log part is written stops the build before step 5.
    def test_u05_a_pin_lost_during_the_log_write_stops_before_step_5(self):
        self.enable([self.local_target()])
        written = []
        real = archive._write_file

        def write(path, data):
            real(path, data)
            written.append(os.path.basename(path))
            if path.endswith("log.bin"):
                self.sql("SELECT pg_terminate_backend(l.pid) FROM pg_locks l JOIN upms_meta.archive_pin p"
                         " ON ((l.classid::bigint << 32) | l.objid::bigint) = p.lock_key"
                         " WHERE l.locktype = 'advisory' AND l.objsubid = 1 AND p.tenant_id = %s",
                         (self.tenant,))
        with mock.patch.object(archive, "_write_file", write):
            with self.assertRaises(UpmsError) as e:
                self.writer().run()
        self.assertEqual(e.exception.fields.get("detail"), "pin_lost")
        self.assertIn("log.bin", written)
        self.assertNotIn("backup_config.json", written)

    def test_u05_a_pin_lost_during_key_export_stops_before_the_key_part(self):
        self.enable([self.local_target()])
        written = []
        real_write, real_export = archive._write_file, self.kms.export_scope_keys

        def write(path, data):
            real_write(path, data)
            written.append(os.path.basename(path))

        def export(refs):
            keys = real_export(refs)
            self.sql("SELECT pg_terminate_backend(l.pid) FROM pg_locks l JOIN upms_meta.archive_pin p"
                     " ON ((l.classid::bigint << 32) | l.objid::bigint) = p.lock_key"
                     " WHERE l.locktype = 'advisory' AND l.objsubid = 1 AND p.tenant_id = %s", (self.tenant,))
            return keys
        with mock.patch.object(archive, "_write_file", write), \
                mock.patch.object(self.kms, "export_scope_keys", export):
            with self.assertRaises(UpmsError) as e:
                self.writer().run()
        self.assertEqual(e.exception.fields.get("detail"), "pin_lost")
        self.assertNotIn(os.path.basename(archive.KEYS_PART), written)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class SixthRepairs(_RepairHelpers, BackupCase):
    """The repairs of Astra's review of the fifth repairs (F-I5V-01 and F-I5V-02)."""

    # F-I5V-01: a path with a ``.`` or ``..`` part anywhere in an alias chain is unresolved, since
    # rclone cleans it lexically while the real path follows the symbolic link first.
    def test_v01_a_dotted_alias_root_is_unresolved_and_refused(self):
        dump = backup.rclone_config_dump(self.rclone_conf)
        for remote in ("dotted", "dottedplain"):
            t = self.remote_target(remote, "backups")
            self.assertEqual(backup.physical_place(t, dump), ("unresolved", remote))
            self.assertIsNone(backup.storage_dir(t, dump))
        d = self.dir("dot-direct")
        self.assertEqual(backup.physical_place(self.remote_target("fremote", d + "/./x"), dump),
                         ("unresolved", "fremote"))
        self.enable([self.remote_target("dotted", "backups")])
        out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_unavailable"))
        for b in (self.dotbase, self.dotother):
            self.assertEqual(os.listdir(os.path.join(b, "backups")), [])

    def changed_conf(self, remote: str, meaning: str) -> str:
        """A copy of the rclone configuration in which ``remote`` means something else."""
        lines, out, skip = open(self.rclone_conf).read().splitlines(), [], False
        for line in lines:
            if line.startswith("["):
                skip = line == f"[{remote}]"
            if not skip:
                out.append(line)
        path = os.path.join(self.dir("conf"), "rclone.conf")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT, 0o600)
        os.write(fd, ("\n".join(out) + f"\n[{remote}]\n{meaning}\n").encode())
        os.close(fd)
        return path

    # F-I5V-02: a copy's place on or off this machine is recorded when it is staged; a later
    # change of what the remote name means neither promotes it nor lets the target be reused.
    def test_v02_a_copy_written_here_is_not_promoted_by_a_changed_configuration(self):
        t = self.remote_target("via", self.dir("v02"))
        self.enable([t])
        first = self.writer().run()[0]
        self.assertEqual(first.state, "current")
        w = self.writer()
        (c,) = w.copies(t["target_id"])
        self.assertFalse(c["off_machine"])
        conf = self.changed_conf("via", "type = alias\nremote = gd:backups")
        self.assertTrue(backup.off_machine(t, backup.rclone_config_dump(conf)))
        p = self.writer().protection(self.committer._connection())
        self.assertFalse(p["targets"][0]["verified_off_machine"])
        self.assertIsNone(p["newest_verified_off_machine"])
        self.assertEqual(p["would_lose"], {"row": "none", "text": "No off-machine recovery established"})
        out = self.writer(rclone_config=conf).run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_rebound"))
        self.assertEqual(dict(self.state_of(t["target_id"]))[first.name], "current")
        # The recorded place is an immutable field of the copy.
        with self.assertRaises(UpmsError):
            w.record(archive_id=c["archive_id"], target_id=c["target_id"], name=c["name"], cut=c["cut"],
                     cut_at=c["cut_at"], closure=c["closure"], state="replaced", prior_state="current",
                     backup_id=c["backup_id"], may_exist=False, claimed=[], off_machine=True,
                     exit_basis="replaced")

    def test_v02_a_copy_recorded_off_machine_keeps_its_place(self):
        t = self.remote_target()
        self.enable([t])
        with off_machine_stand_in():
            first = self.writer().run()[0]
        (c,) = self.writer().copies(t["target_id"])
        self.assertTrue(c["off_machine"])
        with mock.patch.object(backup, "physical_place", return_value=("remote", "drive", "elsewhere", "archive")):
            p = self.writer().protection(self.committer._connection())
        self.assertIsNone(p["newest_verified_off_machine"])
        self.assertEqual(p["targets"][0]["last_verified_success"]["name"], first.name)
        out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("failed", "target_rebound"))


class SeventhRepairs(_RepairHelpers, BackupCase):
    """The repairs of Astra's review of the sixth repairs (F-I5W-01 and F-I5W-02)."""

    # F-I5W-01: every target operation of a run reads one copy of the rclone configuration, so
    # a change to the owner's file during the build cannot move the destination.
    def test_w01_a_configuration_changed_during_the_build_does_not_move_the_destination(self):
        conf_dir = self.dir("w01conf")
        first, second = self.mvdir, self.dir("w01b")
        conf = os.path.join(conf_dir, "rclone.conf")
        before = open(self.rclone_conf).read()
        after = before.replace(f"[mv]\ntype = alias\nremote = {first}\n",
                               f"[mv]\ntype = alias\nremote = {second}\n")
        self.assertNotEqual(before, after)
        fd = os.open(conf, os.O_WRONLY | os.O_CREAT, 0o600)
        os.write(fd, before.encode())
        os.close(fd)
        t = self.remote_target("mv", "backups")
        self.enable([t])

        def repoint(point):
            if point == "archive.before_payloads":
                with open(conf, "w") as f:       # the owner's file, in place, still mode 0600
                    f.write(after)
        out = self.writer(rclone_config=conf, hook=repoint).run()[0]
        self.assertEqual(out.state, "current")
        self.assertEqual(os.listdir(os.path.join(first, "backups")), [out.name])
        self.assertFalse(os.path.exists(os.path.join(second, "backups")))
        # The run's copy is gone; the owner's file is untouched by the run.
        self.assertEqual(os.listdir(conf_dir), ["rclone.conf"])
        self.assertEqual(open(conf).read(), after)

    def test_w01_a_configuration_that_fails_its_check_is_not_copied(self):
        conf = os.path.join(self.dir("w01mode"), "rclone.conf")
        fd = os.open(conf, os.O_WRONLY | os.O_CREAT, 0o644)
        os.write(fd, b"[fremote]\ntype = local\n")
        os.close(fd)
        os.chmod(conf, 0o644)
        self.assertEqual(backup._snapshot_config(conf, self.tenant), (None, None))
        path, d = backup._snapshot_config(self.rclone_conf, self.tenant)
        try:
            self.assertEqual(stat.S_IMODE(os.stat(d).st_mode), 0o700)
            self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)
            self.assertEqual(open(path).read(), open(self.rclone_conf).read())
        finally:
            shutil.rmtree(d)

    # F-I5W-02: an attempt interrupted between its two records wrote nothing; its recorded
    # place is no evidence, and recovery closes it without touching the target.
    def test_w02_an_interrupted_empty_attempt_does_not_block_an_unchanged_target(self):
        t = self.remote_target()
        self.enable([t])
        real = backup.Writer.record

        def lost_second_record(w, **kw):
            if kw["state"] == "failed" and kw["prior_state"] == "staged" and not kw["may_exist"]:
                raise rl.CopyUnavailable(copy="local", reason="io_error")
            return real(w, **kw)
        with off_machine_stand_in(), \
                mock.patch.object(archive, "build",
                                  side_effect=UpmsError("archive_failed", reason="incomplete")), \
                mock.patch.object(backup.Writer, "record", lost_second_record):
            with self.assertRaises(UpmsError) as caught:             # the build failed first (F-B62-03)
                self.writer().run()
        self.assertEqual(caught.exception.to_dict(), {"error": "archive_failed", "reason": "incomplete"})
        (c,) = self.writer().copies(t["target_id"])
        self.assertEqual((c["state"], c["may_exist"], c["claimed"], c["off_machine"]),
                         ("staged", False, [], False))
        # Closing the empty attempt touches no target: a cleanup that would fail does not keep
        # it open, which would leave it *may exist* at its placeholder place.
        with off_machine_stand_in(), mock.patch.object(
                backup.Writer, "_remove_claimed",
                side_effect=UpmsError("archive_failed", reason="target_unavailable")):
            out = self.writer().run()[0]
        self.assertEqual((out.state, out.failure), ("current", None))
        rows = {x["name"]: x for x in self.writer().copies(t["target_id"])}
        self.assertEqual((rows[c["name"]]["state"], rows[c["name"]]["may_exist"]), ("failed", False))
        self.assertTrue(rows[out.name]["off_machine"])


class EighthRepairs(_RepairHelpers, BackupCase):
    """The repairs of Astra's review of the seventh repairs (F-I5X-01 to F-I5X-04): the run's
    copy of the rclone configuration is complete and checked, or there is none."""

    def own_conf(self, name: str, mode: int = 0o600) -> tuple[str, str]:
        d = self.dir(name)
        conf = os.path.join(d, "rclone.conf")
        fd = os.open(conf, os.O_WRONLY | os.O_CREAT, mode)
        os.write(fd, open(self.rclone_conf, "rb").read())
        os.close(fd)
        os.chmod(conf, mode)
        return d, conf

    def leftovers(self, d: str) -> list[str]:
        return [n for n in os.listdir(d) if n.startswith(backup._SNAPSHOT_PREFIX)]

    # F-I5X-01: a configuration that is missing or fails its check when the run copies it gives
    # the run no configuration, even if it becomes valid before the preflight.
    def test_x01_a_configuration_rejected_at_the_copy_stays_rejected(self):
        real = backup.Writer._preflight
        for case in ("mode", "missing"):
            d, conf = self.own_conf("x01" + case, 0o644)
            if case == "missing":
                os.rename(conf, conf + ".later")

            def repair_then_preflight(w, cfg, due, config, conf=conf, case=case):
                if case == "missing":
                    os.rename(conf + ".later", conf)
                os.chmod(conf, 0o600)          # valid from here on
                return real(w, cfg, due, config)
            t = self.remote_target("fremote", self.dir("x01dest" + case))
            self.enable([t])
            with off_machine_stand_in(), mock.patch.object(backup.Writer, "_preflight",
                                                           repair_then_preflight):
                out = self.writer(rclone_config=conf).run()[0]
            self.assertEqual((out.state, out.failure), ("failed", "target_unavailable"))
            self.assertEqual(os.listdir(t["locator"]["path"]), [])
            self.assertEqual(self.leftovers(d), [])

    # F-I5X-02: every byte is written; a short write is resumed, and a failed write gives no copy.
    def test_x02_a_short_write_is_resumed_and_a_failed_write_gives_no_copy(self):
        d, conf = self.own_conf("x02")
        real = os.write
        calls = []

        def short_first(fd, b):
            calls.append(len(b))
            return real(fd, bytes(b[:-1]) if len(calls) == 1 else b)
        with mock.patch.object(backup.os, "write", short_first):
            path, scratch = backup._snapshot_config(conf, self.tenant)
        try:
            self.assertGreater(len(calls), 1)
            self.assertEqual(open(path, "rb").read(), open(conf, "rb").read())
        finally:
            shutil.rmtree(scratch)

        def half_then_full(fd, b):
            if len(b) == len(open(conf, "rb").read()):
                return real(fd, bytes(b[: len(b) // 2]))
            raise OSError(28, "No space left on device")
        with mock.patch.object(backup.os, "write", half_then_full):
            self.assertEqual(backup._snapshot_config(conf, self.tenant), (None, None))
        self.assertEqual(self.leftovers(d), [])

    # F-I5X-03: a failure after the copy's directory exists removes it; what a killed run left is
    # removed by the tenant's next run.
    def test_x03_a_failed_copy_leaves_nothing_and_the_next_run_sweeps(self):
        d, conf = self.own_conf("x03")
        for target in ("fsync", "open"):
            if target == "fsync":
                patch = mock.patch.object(backup.os, "fsync", side_effect=OSError(5, "I/O error"))
            else:
                real_open = os.open

                def fail_create(path, flags, mode=0o777, *a, **k):
                    if flags & os.O_CREAT:
                        raise OSError(5, "I/O error")
                    return real_open(path, flags, mode, *a, **k)
                patch = mock.patch.object(backup.os, "open", fail_create)
            with patch:
                self.assertEqual(backup._snapshot_config(conf, self.tenant), (None, None))
            self.assertEqual(self.leftovers(d), [])
        left = os.path.join(d, f"{backup._SNAPSHOT_PREFIX}{self.tenant}-abcd_123")
        other = os.path.join(d, f"{backup._SNAPSHOT_PREFIX}{'b' * 26}-abcd_123")
        for x in (left, other):
            os.mkdir(x, 0o700)
            open(os.path.join(x, "rclone.conf"), "w").close()
        t = self.plain(self.dir("x03dest"))
        self.enable([t])
        self.writer(rclone_config=conf).run()
        self.assertEqual(self.leftovers(d), [os.path.basename(other)])   # another tenant's stays

    # F-I5X-04: a FIFO in the configuration's place is refused without waiting for a writer.
    def test_x04_a_fifo_configuration_does_not_hold_the_run(self):
        conf = os.path.join(self.dir("x04"), "rclone.conf")
        os.mkfifo(conf, 0o600)
        got = []
        th = threading.Thread(target=lambda: got.append(backup._snapshot_config(conf, self.tenant)),
                              daemon=True)
        th.start()
        th.join(10)
        self.assertFalse(th.is_alive())
        self.assertEqual(got, [(None, None)])


class NinthRepairs(_RepairHelpers, BackupCase):
    """The repairs of Astra's review of the eighth repairs (nonblocking F-I5Y-01, F-I5Y-02)."""

    own_conf = EighthRepairs.own_conf
    leftovers = EighthRepairs.leftovers

    # F-I5Y-01: a failed close of the original's descriptor gives no configuration, not an
    # exception, and nothing is left behind.
    def test_y01_a_failed_close_of_the_original_gives_no_configuration(self):
        d, conf = self.own_conf("y01")
        real_close = os.close
        calls = []

        def close_once_failing(fd):
            real_close(fd)
            calls.append(fd)
            if len(calls) == 1:                 # the first close is the original's descriptor
                raise OSError(5, "I/O error")
        with mock.patch.object(backup.os, "close", close_once_failing):
            self.assertEqual(backup._snapshot_config(conf, self.tenant), (None, None))
        self.assertEqual(len(calls), 1)
        self.assertEqual(self.leftovers(d), [])

    # F-I5Y-02: removal is attempted, not assured. A removal that fails silently leaves the
    # run's copy; the tenant's next run, with removal working, removes it and its own.
    def test_y02_a_failed_removal_leaves_the_copy_and_the_next_run_retries(self):
        d, conf = self.own_conf("y02")
        t = self.plain(self.dir("y02dest"))
        self.enable([t])
        real_rmtree = shutil.rmtree

        def keep_copies(path, *a, **k):
            if os.path.basename(path).startswith(backup._SNAPSHOT_PREFIX):
                return                          # as ignore_errors=True hides a failure
            return real_rmtree(path, *a, **k)
        with mock.patch.object(backup.shutil, "rmtree", keep_copies):
            self.writer(rclone_config=conf).run()
        self.assertEqual(len(self.leftovers(d)), 1)
        self.writer(rclone_config=conf).run()
        self.assertEqual(self.leftovers(d), [])
