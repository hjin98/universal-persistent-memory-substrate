"""Private image envelope and pinned schema-44 capture on disposable data."""

from contextlib import ExitStack
from io import BytesIO
import os
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest

import psycopg

from upms import archive, credentials, crypto, daemon, recovery_log, restore, upgrade, upgrade_capture
from upms import upgrade_image, upgrade_log
from upms.committer import Committer, derive_request_key
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore

from . import base
from .pgcluster import Cluster
from .test_backup import LOG_KEY, PG_BIN
from .test_upgrade_source import _StartingCutFixture


class ImageWire(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        self.directory = os.open(self.path, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, self.directory)
        self.kit, self.signer = archive.generate_kit("test-instance")
        self.binding = {"instance": "test-instance", "attempt": new_id(), "cut": 23}

    def seal(self, hit=lambda _: None):
        self.sealed = upgrade_image.seal(
            self.directory, "test.upmsimg", [("example", BytesIO(b"protected bytes"))],
            binding=self.binding, kit=self.kit, signing_private=self.signer, maximum_bytes=200000,
            before_publish=lambda: None, hit=hit)
        return self.sealed

    def verify(self, *, binding=None, kit=None, names=frozenset({"example"})):
        scratch = BytesIO()
        ranges = upgrade_image.open_verified(self.directory, "test.upmsimg", scratch,
                                             binding=binding or self.binding, kit=kit or self.kit,
                                             seal=self.sealed, maximum_bytes=200000, expected_names=names)
        return ranges, scratch

    def test_authenticated_image_and_ordinary_archive_separation(self):
        sealed = self.seal()
        ranges, scratch = self.verify()
        self.assertEqual(archive._Range(scratch, *ranges["example"]).read(), b"protected bytes")
        file = self.path / "test.upmsimg"
        self.assertEqual(file.stat().st_size, sealed.size)
        self.assertNotIn(b"protected bytes", file.read_bytes())
        with self.assertRaises(UpmsError) as error:
            archive.verify_signature(file, self.kit)
        self.assertEqual(error.exception.fields["reason"], "framing")

    def test_wrong_attempt_recipient_and_unknown_component_refuse(self):
        self.seal()
        another, _ = archive.generate_kit("test-instance")
        with self.assertRaises(UpmsError):
            self.verify(binding={**self.binding, "attempt": new_id()})
        with self.assertRaises(UpmsError):
            self.verify(kit=archive.Kit(self.kit.instance, another.recovery_identity, self.kit.signing_public_key))
        with self.assertRaises(UpmsError):
            self.verify(names={"other"})

    def test_second_valid_signature_does_not_replace_the_admitted_seal(self):
        original = self.seal()
        (self.path / "test.upmsimg").unlink()
        other = self.seal()
        self.assertNotEqual(original.ciphertext_digest, other.ciphertext_digest)
        self.sealed = original
        with self.assertRaises(UpmsError) as error:
            self.verify()
        self.assertEqual(error.exception.fields["check"], "image_binding")

    def test_wrong_ciphertext_refuses_before_plaintext_write(self):
        self.seal()
        path = self.path / "test.upmsimg"
        contents = bytearray(path.read_bytes())
        contents[len(upgrade_image.MAGIC) + 30] ^= 1
        path.write_bytes(contents)
        scratch = BytesIO()
        with self.assertRaises(UpmsError):
            upgrade_image.open_verified(self.directory, "test.upmsimg", scratch,
                                        binding=self.binding, kit=self.kit, seal=self.sealed, maximum_bytes=200000,
                                        expected_names={"example"})
        self.assertEqual(scratch.getvalue(), b"")

    def test_interrupted_seal_preserves_the_registered_partial(self):
        def hit(point):
            if point == "image.after_ciphertext_sync":
                raise InterruptedError

        with self.assertRaises(InterruptedError):
            self.seal(hit=hit)
        partial = self.path / "test.upmsimg.partial"
        self.assertTrue(partial.is_file())
        saved = partial.read_bytes()
        self.assertFalse((self.path / "test.upmsimg").exists())
        with self.assertRaises(FileExistsError):
            self.seal()
        self.assertEqual(partial.read_bytes(), saved)

    def test_interruption_after_link_keeps_both_names_and_blocks_open(self):
        def hit(point):
            if point == "image.after_seal_link":
                raise InterruptedError

        with self.assertRaises(InterruptedError):
            self.seal(hit=hit)
        partial = self.path / "test.upmsimg.partial"
        final = self.path / "test.upmsimg"
        self.assertTrue(partial.samefile(final))
        self.sealed = upgrade_image.Seal("0" * 64, "0" * 64, final.stat().st_size)
        with self.assertRaises(UpmsError):
            self.verify()
        self.assertTrue(partial.samefile(final))


class ImageCaptureCase(_StartingCutFixture):
    def test_pinned_capture_round_trips_database_log_keys_and_payloads(self):
        self.committer.close()
        self.kms.put_secret(restore.LOG_KEY_SECRET, LOG_KEY)
        original = base.cluster()
        staged = Cluster().start()
        self.addCleanup(staged.stop)
        staged.create_database("anchor")
        anchor_dsn = staged.conninfo("anchor")
        self.assertTrue(archive.test_restore(self.selected, scratch_conninfo=anchor_dsn, pg_bin=PG_BIN)["ok"])
        original.halt()
        root = Path(self.tmp) / "instance"
        root.mkdir(mode=0o700)
        data = root / "pg"
        os.rename(original.data, data)
        self.addCleanup(original.resume)
        self.addCleanup(os.rename, data, original.data)
        cfg = SimpleNamespace(data_dir=str(root), pg_data=str(data), tenant=self.tenant, database=self.dbname,
                              pg_bin=PG_BIN, objects=self.store.root, local_log=self.local_log.path,
                              socket=str(Path(self.tmp) / "runtime" / "sock"))
        hit = lambda _: None
        with ExitStack() as stack:
            stack.enter_context(upgrade.child_reaping())
            lease = upgrade.take_upgrade_lease(cfg, stack)
            stack.enter_context(upgrade.libpq_defaults_cleared())
            server = upgrade.Server(cfg, lease)
            stack.callback(server.close)
            server.admit()
            record = upgrade._prepare_image_attempt(cfg, server, profile_digest="1" * 64, hit=hit)
            reader = Committer(self.super_dsn, self.tenant, self.kms, derive_request_key(LOG_KEY))
            stack.callback(reader.close)
            with psycopg.connect(anchor_dsn) as anchor:
                anchor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                anchor.execute("SET LOCAL TIME ZONE 'UTC'")
                captured = upgrade_capture.capture_prepared(
                    server, record, anchor=anchor, selected=self.selected, archive_name=Path(self.archive_path).name,
                    archive_digest=archive._sha256_file(self.archive_path), store=self.store, reader=reader,
                    kit=self.kit, source_build="2" * 64, maximum_bytes=16 << 20, hit=hit)
            self.assertTrue(server.stop())
            self.assertEqual(daemon.read_launch_record(cfg), record)
            scratch = BytesIO()  # bounded synthetic fixture; no plaintext transport file
            keys = str(Path(self.tmp) / "independent-keys.json")
            stage_store = ObjectStore(str(Path(self.tmp) / "independent-objects"))
            self.addCleanup(stage_store.close)
            staged.create_database("verification")
            with psycopg.connect(staged.conninfo("verification"), autocommit=True) as stage, \
                    psycopg.connect(anchor_dsn) as anchor:
                anchor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                anchor.execute("SET LOCAL TIME ZONE 'UTC'")
                upgrade_capture.verify_prepared(
                    cfg, record, captured, kit=self.kit, scratch=scratch, stage=stage, anchor=anchor,
                    selected=self.selected, archive_name=Path(self.archive_path).name, stage_keys=keys,
                    stage_store=stage_store, maximum_bytes=16 << 20)
                self.assertEqual(stage.execute("SELECT last_position FROM upms_meta.tenant").fetchone(),
                                 (self.selected.manifest["cut"] + 3,))
                with self.assertRaises(UpmsError) as error:
                    upgrade_capture.verify_prepared(
                        cfg, record, captured, kit=self.kit, scratch=BytesIO(), stage=stage, anchor=anchor,
                        selected=self.selected, archive_name=Path(self.archive_path).name, stage_keys=keys,
                        stage_store=stage_store, maximum_bytes=16 << 20)
                self.assertEqual(error.exception.fields["check"], "image_verification_binding")
            fresh = crypto.LocalKeyStore(keys, create=False)
            self.assertIsNone(fresh.get_secret(credentials.SERVER_KEY_SECRET))
            self.assertIsNone(fresh.get_secret(archive.SIGNING_SECRET))

    def test_authenticated_branch_with_unclassified_content_refuses(self):
        raw = self.local_log.raw()
        frames, _ = recovery_log.read_frames(raw)
        entries = recovery_log.authenticated_prefix(LOG_KEY, frames)
        with psycopg.connect(self.super_dsn) as conn:
            upgrade_log.verify_contents(conn, self.tenant, LOG_KEY, raw)
            for field in ("outer", "state"):
                previous = recovery_log.GENESIS
                edited = []
                for i, entry in enumerate(entries):
                    body = {**entry.body, "previous_digest": previous}
                    if i == 0:
                        if field == "outer":
                            body["unexpected"] = "synthetic erased text"
                        else:
                            body["replayable_state"] = {**body["replayable_state"], "unexpected": "synthetic erased text"}
                    frame = recovery_log.frame(LOG_KEY, body)
                    edited.append(frame.framed)
                    previous = frame.digest
                with self.assertRaises(UpmsError) as error:
                    upgrade_log.verify_contents(conn, self.tenant, LOG_KEY, b"".join(edited))
                self.assertEqual(error.exception.fields["check"], "log_content")
