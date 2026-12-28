"""Private image envelope and pinned schema-44 capture on disposable data."""

from contextlib import ExitStack, contextmanager
from dataclasses import replace
from hashlib import sha256
import inspect
from io import BytesIO
import os
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

import psycopg
from psycopg.types.json import Jsonb

from upms import archive, backup, canonical, credentials, crypto, daemon, recovery_log, restore, upgrade, upgrade_capture
from upms import upgrade_image, upgrade_log, upgrade_roles
from upms.committer import Committer, derive_request_key
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore, ObjectUnavailable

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

    def test_image_opener_refuses_before_exceeding_plaintext_limit(self):
        self.seal()
        scratch = BytesIO()
        with self.assertRaises(UpmsError):
            upgrade_image.open_verified(self.directory, "test.upmsimg", scratch, binding=self.binding,
                                        kit=self.kit, seal=self.sealed, maximum_bytes=200000,
                                        maximum_plaintext_bytes=8, expected_names={"example"})
        self.assertLessEqual(len(scratch.getvalue()), 8)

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
        raw = final.read_bytes()
        self.sealed = upgrade_image.Seal(sha256(raw[len(upgrade_image.MAGIC):-96]).hexdigest(),
                                         raw[-96:-64].hex(), len(raw))
        with self.assertRaises(UpmsError):
            self.verify()
        self.assertTrue(partial.samefile(final))
        partial.unlink()
        self.assertEqual(self.verify()[0].keys(), {"example"})

    def test_hard_link_elsewhere_refuses(self):
        self.seal()
        (self.path / "unregistered").hardlink_to(self.path / "test.upmsimg")
        with self.assertRaises(UpmsError) as error:
            self.verify()
        self.assertEqual(error.exception.fields["check"], "image_framing")

    def test_empty_component_has_no_final_name(self):
        with self.assertRaises(UpmsError) as error:
            upgrade_image.seal(self.directory, "empty.upmsimg", [("example", BytesIO())],
                               binding=self.binding, kit=self.kit, signing_private=self.signer,
                               maximum_bytes=200000, before_publish=lambda: None, hit=lambda _: None)
        self.assertFalse((self.path / "empty.upmsimg").exists())
        self.assertEqual(error.exception.fields["check"], "image_encryption")


class ImageOutage(unittest.TestCase):
    def test_p42_the_capture_and_the_verification_of_an_image_name_what_stopped_them(self):
        """D4 §15 (F-B33-08, F-B33-09): the fault is the last call before the server answers, and before the image is
        read. Everything around it is a stand-in. An object that does not match has no cause."""
        attempt, objects = new_id(), tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, objects)
        cfg = SimpleNamespace(tenant="t", objects=objects, local_log="log")
        cluster = {"system_identifier": "1"}
        record = {"attempt": attempt, "image": f"upgrade-{attempt}.upmsimg", "phase": "prepared", "cluster": cluster,
                  "tenant": "t", "enrollment": "e", "profile": "p"}
        kit, selected = SimpleNamespace(instance="i"), mock.Mock(archive_id="a")
        binding = {"oracle": upgrade_capture.ORACLE, "attempt": attempt, "enrollment": "e", "profile": "p",
                   "source_cluster": cluster, "tenant": "t", "instance": "i", "cut": {"archive_id": "a"},
                   "ordinary_archive_name": "n", "ordinary_archive_digest": selected.file_binding.digest,
                   "ordinary_archive_target": "target"}
        anchor = mock.Mock()
        anchor.execute.return_value.fetchone.return_value = (5,)

        def capture(fault):
            server = mock.Mock(cfg=cfg)
            server.capture_cluster_identity.return_value = cluster
            server.await_ready.side_effect = fault
            inspect.unwrap(upgrade_capture.capture_prepared)(
                server, record, anchor=anchor, selected=selected, archive_name="n", store=SimpleNamespace(root=objects),
                reader=SimpleNamespace(tenant_id="t", kms=None), kit=kit, attested_source_build="2" * 64,
                maximum_bytes=1, hit=None)

        def verify(fault):
            inspect.unwrap(upgrade_capture.verify_prepared)(
                cfg, record, SimpleNamespace(binding=binding), kit=kit, scratch=None, stage=SimpleNamespace(autocommit=True),
                anchor=anchor, selected=selected, archive_name="n", stage_keys="", maximum_bytes=1,
                stage_store=mock.Mock(recovery_inventory=mock.Mock(side_effect=fault)))

        with mock.patch.object(upgrade, "_require_image_prepared"), mock.patch.object(upgrade_capture, "_log", return_value=(b"", [])), \
                mock.patch.object(upgrade_capture, "_selected_archive_target", return_value="target"):
            for check, act in (("image_capture", capture), ("image_verify_load", verify)):
                for fault, cause in ((crypto.KmsUnavailable(), "kms"), (OSError(5, "private path"), "io_error"),
                                     (crypto.ScopeKeyAbsent("private reference"), "key"),
                                     (ObjectUnavailable("unit", "digest_mismatch"), None)):
                    with self.subTest(check, cause=cause), self.assertRaises(UpmsError) as refused:
                        act(fault)
                    self.assertEqual(refused.exception.fields, {"reason": "recovery_profile_unavailable", "check": check,
                                                                **({"cause": cause} if cause else {})})


class _ImageCaptureFixture(_StartingCutFixture):
    @contextmanager
    def _prepared_source(self):
        self.committer.close()
        self.kms.put_secret(restore.LOG_KEY_SECRET, LOG_KEY)
        original = base.cluster()
        staged = Cluster().start()
        self.addCleanup(staged.stop)
        staged.create_database("anchor")
        anchor_dsn = staged.conninfo("anchor")
        self.load_anchor(anchor_dsn)
        original._run("pg_ctl", "-D", original.data, "-w", "-m", "fast", "stop")
        root = Path(tempfile.mkdtemp(prefix="i", dir=self.tmp))
        data = root / "pg"
        os.rename(original.data, data)
        self.addCleanup(original.resume)
        self.addCleanup(os.rename, data, original.data)
        socket_path = Path(tempfile.gettempdir()) / Path(self.tmp).name / root.name / "runtime" / "sock"
        cfg = SimpleNamespace(data_dir=str(root), pg_data=str(data), tenant=self.tenant, database=self.dbname,
                              pg_bin=PG_BIN, objects=self.store.root, local_log=self.local_log.path,
                              socket=str(socket_path))
        with ExitStack() as stack:
            stack.enter_context(upgrade.child_reaping())
            lease = upgrade.take_upgrade_lease(cfg, stack)
            stack.enter_context(upgrade.libpq_defaults_cleared())
            server = upgrade.Server(cfg, lease)
            stack.callback(server.close)
            server.admit()

            def hit(point):
                if point == "image.after_ciphertext_sync":
                    server.require_clean_image_source()

            record = upgrade._prepare_image_attempt(cfg, server, profile_digest="1" * 64, hit=hit)
            reader = Committer(self.super_dsn, self.tenant, self.kms, derive_request_key(LOG_KEY))
            stack.callback(reader.close)
            yield cfg, server, record, reader, staged, anchor_dsn, hit

    def _capture(self, server, record, reader, anchor_dsn, hit, *, selected=None):
        with psycopg.connect(anchor_dsn) as anchor:
            anchor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            anchor.execute("SET LOCAL TIME ZONE 'UTC'")
            return upgrade_capture.capture_prepared(
                server, record, anchor=anchor, selected=selected or self.selected,
                archive_name=Path(self.archive_path).name,
                store=self.store, reader=reader, kit=self.kit, attested_source_build="2" * 64,
                maximum_bytes=16 << 20, hit=hit)

    @contextmanager
    def _verification_stage(self, anchor_dsn, *, cluster=None):
        if cluster is None:
            cluster = Cluster().start()
            self.addCleanup(cluster.stop)
            # Provision schema-44 global roles without touching the load database.
            migrate.migrate(cluster.conninfo(), restore._source_stage_registry())
        cluster.create_database("verification")
        scratch = BytesIO()
        root = Path(tempfile.mkdtemp(prefix="verify-", dir=self.tmp))
        keys = root / "independent-keys.json"
        store = ObjectStore(str(root / "independent-objects"))
        self.addCleanup(store.close)
        with psycopg.connect(cluster.conninfo("verification"), autocommit=True) as stage, \
                psycopg.connect(anchor_dsn) as anchor:
            anchor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            anchor.execute("SET LOCAL TIME ZONE 'UTC'")
            yield dict(kit=self.kit, scratch=scratch, stage=stage, anchor=anchor,
                       selected=self.selected, archive_name=Path(self.archive_path).name, stage_keys=str(keys),
                       stage_store=store, maximum_bytes=16 << 20)

    def _foreign_archive(self):
        copy_dir = Path(tempfile.mkdtemp(prefix="a", dir=self.tmp))
        copy = copy_dir / Path(self.archive_path).name
        shutil.copyfile(self.archive_path, copy)
        selected = archive.validate(str(copy), self.kit, str(copy_dir / "selection"), pg_bin=PG_BIN, bind_file=True)
        self.assertEqual(selected.file_binding.digest, self.selected.file_binding.digest)
        selected.file_binding.require_current(copy.name)
        return copy, selected

    def _change_anchor_target(self, anchor_dsn, *, locator_path=None, target_id=None):
        with psycopg.connect(anchor_dsn) as anchor:
            config = backup.current_config(anchor, self.tenant)
            target, = config["targets"]
            if locator_path is not None:
                target["locator"]["path"] = locator_path
            if target_id is not None:
                target["target_id"] = target_id
            anchor.execute("UPDATE canonical.backup_config SET targets = %s"
                           " WHERE tenant_id = %s AND revision_no = %s",
                           (Jsonb([target]), self.tenant, config["revision_no"]))

    def _cloned_source_anchor(self, cfg, record):
        clone = Cluster()
        self.addCleanup(clone.stop)
        shutil.copytree(cfg.pg_data, clone.data)
        clone.resume()
        clone.create_database("cloned_anchor")
        dsn = clone.conninfo("cloned_anchor")
        self.load_anchor(dsn)
        [(system_id,)] = self.sql("SELECT system_identifier FROM pg_catalog.pg_control_system()", dsn=dsn)
        self.assertEqual(str(system_id % (1 << 64)), record["cluster"]["system_identifier"])
        return dsn

    def _assert_no_import(self, target):
        self.assertEqual(len(target["scratch"].getvalue()), 0)
        self.assertFalse(Path(target["stage_keys"]).exists())
        self.assertFalse(target["stage_store"].recovery_inventory())
        self.assertEqual(target["stage"].execute("SELECT to_regnamespace('canonical')").fetchone(), (None,))

    def _mutate_archive(self):
        path = Path(self.archive_path)
        size = path.stat().st_size

        def restore_selection():
            os.truncate(path, size)
            # Restore the class fixture for later tests, including its changed ctime.
            restored = archive.FileBinding.measure(str(path))
            self.assertEqual(restored.digest, self.selected.file_binding.digest)
            type(self).selected = replace(self.selected, file_binding=restored)

        self.addCleanup(restore_selection)
        with path.open("ab") as stream:
            stream.write(b"changed under the prepared fence")

    def _assert_no_image(self, cfg, record):
        path = Path(cfg.data_dir).parent / record["image"]
        self.assertFalse(path.exists())
        self.assertFalse(path.with_suffix(".upmsimg.partial").exists())


class ImageCaptureCase(_ImageCaptureFixture):
    def test_pinned_capture_round_trips_database_log_keys_and_payloads(self):
        # The source's private command line forces 0 while anchor and stage run
        # at 4. Their explicit file assignment is identical.
        assignment = "ALTER SYSTEM SET max_logical_replication_workers = 4"
        self.sql(assignment)
        self.addCleanup(self.sql, "ALTER SYSTEM RESET max_logical_replication_workers")
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            self.sql(assignment, dsn=anchor_dsn)

            def check_private_override(point):
                if point == "image.after_source_launch":
                    with server.connect(read_only=True) as source:
                        self.assertEqual(source.execute("SHOW max_logical_replication_workers").fetchone(), ("0",))
                hit(point)

            captured = self._capture(server, record, reader, anchor_dsn, check_private_override)
            self.assertTrue(server.stop())
            self.assertEqual(daemon.read_launch_record(cfg), record)
            with self._verification_stage(anchor_dsn) as target:
                stage = target["stage"]
                keys = target["stage_keys"]
                anchor_id, = target["anchor"].execute(
                    "SELECT system_identifier FROM pg_catalog.pg_control_system()").fetchone()
                stage_id, = stage.execute("SELECT system_identifier FROM pg_catalog.pg_control_system()").fetchone()
                self.assertNotEqual(stage_id, anchor_id)
                self.assertEqual(stage.execute("SHOW max_logical_replication_workers").fetchone(), ("4",))
                stage.execute(assignment)
                with self.assertRaises(UpmsError) as error:
                    wrong_pg = replace(captured, binding={**captured.binding, "pg_version": "150001"})
                    upgrade_capture.verify_prepared(cfg, record, wrong_pg, **target)
                self.assertEqual(error.exception.fields["check"], "image_verification_target")
                self._assert_no_import(target)
                stage.execute("ALTER ROLE upms_worker SET lock_timeout = '500ms'")
                with self.assertRaises(UpmsError) as error:
                    upgrade_capture.verify_prepared(cfg, record, captured, **target)
                self.assertEqual(error.exception.fields["check"], "image_role_database")
                self._assert_no_import(target)
                stage.execute("ALTER ROLE upms_worker RESET lock_timeout")
                upgrade_capture.verify_prepared(cfg, record, captured, **target)
                self.assertEqual(stage.execute("SELECT last_position FROM upms_meta.tenant").fetchone(),
                                 (self.selected.manifest["cut"] + 3,))
                with self.assertRaises(UpmsError) as error:
                    upgrade_capture.verify_prepared(cfg, record, captured, **{**target, "scratch": BytesIO()})
                self.assertEqual(error.exception.fields["check"], "image_verification_binding")
            fresh = crypto.LocalKeyStore(keys, create=False)
            self.assertIsNone(fresh.get_secret(credentials.SERVER_KEY_SECRET))
            self.assertIsNone(fresh.get_secret(archive.SIGNING_SECRET))

    def test_archive_opener_limits_expanded_bytes_and_members(self):
        for cap, members, reason in ((128, 20000, "decompressed_size"), (16 << 20, 1, "member_count")):
            directory = tempfile.mkdtemp(prefix="limit-", dir=self.tmp)
            with self.subTest(reason=reason), self.assertRaises(UpmsError) as refused:
                archive.validate(self.archive_path, self.kit, os.path.join(directory, "selection"), pg_bin=PG_BIN,
                                 maximum_decompressed_bytes=cap, maximum_members=members)
            self.assertEqual(refused.exception.fields["part"], reason)

    def test_capture_admits_catalog_before_reading_cut(self):
        self.sql("CREATE FUNCTION public.fixture_spill_settings() RETURNS integer LANGUAGE sql"
                 " SET work_mem = '8MB' AS $$ SELECT 1 $$")
        self.addCleanup(self.sql, "DROP FUNCTION public.fixture_spill_settings()")
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            # Isolate capture's own admission from the helper connection check.
            with self.assertRaises(UpmsError) as refused:
                self._capture(server, record, reader, anchor_dsn, hit)
            self.assertEqual(refused.exception.fields["check"], "b3_source_catalog_settings_present")
            self._assert_no_image(cfg, record)

    def test_unknown_source_function_refuses_before_creating_image(self):
        with psycopg.connect(self.super_dsn) as source:
            source.execute("CREATE FUNCTION public.unclassified() RETURNS text LANGUAGE sql"
                           " AS $$ SELECT 'synthetic retired text'::text $$")
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, hit)
            self.assertEqual(error.exception.fields["check"], "image_catalog")
            server.require_clean_image_source()
            self.assertEqual(daemon.read_launch_record(cfg), record)
            for name in (record["image"], record["image"] + ".partial"):
                self.assertFalse((Path(cfg.data_dir).parent / name).exists())

    def test_scope_key_projection_refuses_destroyed_reference_and_excludes_unused_retired(self):
        with psycopg.connect(self.super_dsn) as source:
            active, scope = source.execute(
                "SELECT scope_key_ref, scope_id FROM canonical.scope WHERE tenant_id = %s"
                " ORDER BY scope_id LIMIT 1", (self.tenant,)).fetchone()
            retired = new_id()
            source.execute(
                "INSERT INTO canonical.scope_key_version"
                " (scope_key_ref, tenant_id, commit_position, committed_at, scope_id, version, state, retired_position)"
                " VALUES (%s,%s,1,now(),%s,100,'retired',2)", (retired, self.tenant, scope))
            refs, _ = upgrade_capture._key_refs(source, self.tenant)
            self.assertIn(active, refs)
            self.assertNotIn(retired, refs)
            with self.assertRaises(UpmsError) as error, source.transaction():
                source.execute(
                    "UPDATE canonical.key_inventory SET state='destroyed'"
                    " WHERE tenant_id=%s AND state='live'", (self.tenant,))
                upgrade_capture._key_refs(source, self.tenant)
            self.assertEqual(error.exception.fields["check"], "image_destroyed_key")
            source.execute("UPDATE canonical.scope_key_version"
                           " SET state='destroyed', destroyed_position=commit_position+2,"
                           " retired_position=commit_position+1 WHERE scope_key_ref=%s", (active,))
            self.assertTrue(self.kms.has_scope_key(active))
            with self.assertRaises(UpmsError) as error:
                upgrade_capture._key_refs(source, self.tenant)
            self.assertEqual(error.exception.fields["check"], "image_key_scope")
            source.rollback()

    def test_unrecovered_crash_state_refuses_before_launch(self):
        original = Cluster().start()
        self.addCleanup(original.stop)
        original.halt()
        cfg = SimpleNamespace(pg_data=original.data, pg_bin=PG_BIN)
        server = upgrade.Server(cfg, lease=-1)
        self.addCleanup(server.close)
        server.pin_stopped_cluster()
        self.assertEqual(server._cluster_status(), "stopped")
        with self.assertRaises(UpmsError) as error:
            server.require_clean_image_source()
        self.assertEqual(error.exception.fields["reason"], "maintenance_profile")
        self.assertIsNone(server.child)

    def test_backup_label_and_tablespace_map_refuse_before_launch(self):
        original = Cluster().start()
        self.addCleanup(original.stop)
        original._run("pg_ctl", "-D", original.data, "-w", "-m", "fast", "stop")
        cfg = SimpleNamespace(pg_data=original.data, pg_bin=PG_BIN)
        server = upgrade.Server(cfg, lease=-1)
        self.addCleanup(server.close)
        server.pin_stopped_cluster()
        server.require_clean_image_source()
        for name in ("backup_label", "tablespace_map", "standby.signal", "recovery.signal"):
            with self.subTest(name=name):
                marker = Path(original.data) / name
                marker.touch()
                try:
                    with self.assertRaises(UpmsError) as error:
                        server.require_clean_image_source()
                    self.assertEqual(error.exception.fields["reason"], "maintenance_profile")
                    self.assertIsNone(server.child)
                finally:
                    marker.unlink()

    def test_foreign_byte_identical_archive_refuses_before_launch(self):
        _, selected = self._foreign_archive()
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, hit, selected=selected)
            self.assertEqual(error.exception.fields["part"], "selection")
            self.assertFalse(server._launch_attempted)
            self.assertEqual(daemon.read_launch_record(cfg), record)
            self._assert_no_image(cfg, record)

    def test_foreign_archive_with_forged_anchor_locator_refuses_at_projection(self):
        copy, selected = self._foreign_archive()
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            self._change_anchor_target(anchor_dsn, locator_path=str(copy.parent))
            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, hit, selected=selected)
            self.assertEqual(error.exception.fields["check"], "archive_projection")
            self.assertTrue(server._launch_attempted)
            server.require_clean_image_source()
            self.assertEqual(daemon.read_launch_record(cfg), record)
            self._assert_no_image(cfg, record)

    def test_inventoried_archive_mutation_refuses_before_launch(self):
        self._mutate_archive()
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, hit)
            self.assertEqual(error.exception.fields["part"], "selection")
            self.assertFalse(server._launch_attempted)
            self.assertEqual(daemon.read_launch_record(cfg), record)
            self._assert_no_image(cfg, record)

    def test_inventoried_archive_mutation_after_launch_refuses_publication(self):
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            def mutate(point):
                if point == "image.after_source_launch":
                    self.assertTrue(Path(cfg.pg_data, "postmaster.pid").is_file())
                    self._mutate_archive()
                hit(point)

            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, mutate)
            self.assertEqual(error.exception.fields["part"], "selection")
            server.require_clean_image_source()
            self.assertEqual(daemon.read_launch_record(cfg), record)
            image = Path(cfg.data_dir).parent / record["image"]
            self.assertFalse(image.exists())
            self.assertTrue(image.with_suffix(".upmsimg.partial").exists())

    def test_inventoried_archive_mutation_after_capture_refuses_before_import(self):
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            captured = self._capture(server, record, reader, anchor_dsn, hit)
            self._mutate_archive()
            with self._verification_stage(anchor_dsn) as target:
                with self.assertRaises(UpmsError) as error:
                    upgrade_capture.verify_prepared(cfg, record, captured, **target)
                self.assertEqual(error.exception.fields["part"], "selection")
                self._assert_no_import(target)
            self.assertEqual(daemon.read_launch_record(cfg), record)

    def test_changed_anchor_target_refuses_before_import(self):
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            captured = self._capture(server, record, reader, anchor_dsn, hit)
            self._change_anchor_target(anchor_dsn, target_id=new_id())
            with self._verification_stage(anchor_dsn) as target:
                with self.assertRaises(UpmsError) as error:
                    upgrade_capture.verify_prepared(cfg, record, captured, **target)
                self._assert_no_import(target)
                self.assertEqual(error.exception.fields["check"], "image_verification_binding")
            self.assertEqual(daemon.read_launch_record(cfg), record)

    def test_source_cluster_anchor_refuses_before_launch(self):
        with self._prepared_source() as (cfg, server, record, reader, _, _, hit):
            anchor_dsn = self._cloned_source_anchor(cfg, record)
            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, hit)
            self.assertEqual(error.exception.fields["check"], "image_anchor_cluster")
            self.assertFalse(server._launch_attempted)
            self._assert_no_image(cfg, record)
            self.assertEqual(daemon.read_launch_record(cfg), record)

    def test_source_cluster_anchor_refuses_before_import(self):
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            captured = self._capture(server, record, reader, anchor_dsn, hit)
            cloned_dsn = self._cloned_source_anchor(cfg, record)
            with self._verification_stage(cloned_dsn) as target:
                with self.assertRaises(UpmsError) as error:
                    upgrade_capture.verify_prepared(cfg, record, captured, **target)
                self._assert_no_import(target)
                self.assertEqual(error.exception.fields["check"], "image_anchor_cluster")
            self.assertEqual(daemon.read_launch_record(cfg), record)

    def test_tcp_listener_refuses_before_import(self):
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            captured = self._capture(server, record, reader, anchor_dsn, hit)
            with self._verification_stage(anchor_dsn) as target:
                stage = target["stage"]
                self.assertEqual(stage.execute("SHOW listen_addresses").fetchone(), ("",))
                execute = stage.execute

                def report_tcp_listener(query, *args, **kwargs):
                    if query == "SHOW listen_addresses":
                        return mock.Mock(fetchone=mock.Mock(return_value=("*",)))
                    return execute(query, *args, **kwargs)

                # Inject only the effective setting to keep this run socket-only.
                with mock.patch.object(stage, "execute", side_effect=report_tcp_listener), \
                        self.assertRaises(UpmsError) as error:
                    upgrade_capture.verify_prepared(cfg, record, captured, **target)
                self._assert_no_import(target)
                self.assertEqual(error.exception.fields["check"], "image_verification_target")
            self.assertEqual(daemon.read_launch_record(cfg), record)

    def test_stage_in_anchor_cluster_refuses_before_import(self):
        with self._prepared_source() as (cfg, server, record, reader, anchor_cluster, anchor_dsn, hit):
            captured = self._capture(server, record, reader, anchor_dsn, hit)
            with self._verification_stage(anchor_dsn, cluster=anchor_cluster) as target:
                with self.assertRaises(UpmsError) as error:
                    upgrade_capture.verify_prepared(cfg, record, captured, **target)
                self._assert_no_import(target)
                self.assertEqual(error.exception.fields["check"], "image_verification_target")
            self.assertEqual(daemon.read_launch_record(cfg), record)

    def test_lifecycle_stage_refuses_before_creating_image(self):
        revision = new_id()
        self.sql("INSERT INTO upms_meta.lifecycle_stage"
                 " (revision_id, tenant_id, commit_position, committed_at, key_id, scope_key_ref, wrapped_key, sealed)"
                 " VALUES (%s,%s,1,now(),%s,%s,%s,%s)",
                 (revision, self.tenant, new_id(), new_id(), b"synthetic wrapper", b"synthetic ciphertext"))
        self.addCleanup(self.sql, "DELETE FROM upms_meta.lifecycle_stage WHERE revision_id = %s", (revision,))
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, hit)
            self.assertEqual(error.exception.fields["check"], "image_key_transition")
            self._assert_no_image(cfg, record)

    def test_authenticated_branch_with_unclassified_content_refuses(self):
        raw = self.local_log.raw()
        frames, _ = recovery_log.read_frames(raw)
        entries = recovery_log.authenticated_prefix(LOG_KEY, frames)
        shadowed = {"permission_revision": "expected_revision", "backup_config": "expected_revision",
                    "archive_copy": "prior_state"}

        def auth(body):
            # Bypass the writer's validator to reach the capture reader.
            data = canonical.dumps(body)
            return recovery_log._LEN.pack(len(data)) + data + recovery_log._mac(LOG_KEY, data)

        self.assertEqual(raw, b"".join(auth(entry.body) for entry in entries))
        with psycopg.connect(self.super_dsn) as conn:
            upgrade_log.verify_contents(conn, self.tenant, LOG_KEY, raw)
            cases = [(field, 0) for field in ("outer", "state", "request_binding")]
            for kind in shadowed:
                cases.append(("shadowed", next(i for i, entry in enumerate(entries) if entry.body["kind"] == kind)))
            for field, target in cases:
                previous = recovery_log.GENESIS
                edited = []
                for i, entry in enumerate(entries):
                    body = {**entry.body, "previous_digest": previous}
                    if i == target:
                        if field == "outer":
                            body["unexpected"] = "synthetic erased text"
                        elif field == "shadowed":
                            state = body["replayable_state"]
                            body["replayable_state"] = {**state, shadowed[body["kind"]]: "synthetic erased text"}
                        else:
                            key = "replayable_state" if field == "state" else field
                            body[key] = {**body[key], "unexpected": "synthetic erased text"}
                    framed = auth(body)
                    edited.append(framed)
                    previous = sha256(framed).hexdigest()
                with self.subTest(field=field, kind=entries[target].body["kind"]):
                    with self.assertRaises(UpmsError) as error:
                        upgrade_log.verify_contents(conn, self.tenant, LOG_KEY, b"".join(edited))
                    self.assertEqual(error.exception.fields["check"], "log_content")


class ImagePreArchiveCatalogCase(_ImageCaptureFixture):
    ddl = ("CREATE FUNCTION canonical.unclassified() RETURNS text LANGUAGE sql"
           " AS $$ SELECT 'synthetic retired text'::text $$")
    shared_ddl = None

    @classmethod
    def before_archive(cls):
        with psycopg.connect(cls.super_dsn) as source:
            if cls.shared_ddl is not None:
                source.execute(cls.shared_ddl)
            source.execute(cls.ddl)

    def test_pre_archive_ddl_differs_from_data_only_reference(self):
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            if self.shared_ddl is not None:
                self.sql(self.shared_ddl, dsn=anchor_dsn)
            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, hit)
            self.assertEqual(error.exception.fields["check"], "image_catalog")
            self._assert_no_image(cfg, record)


class ImagePreArchiveGrantCase(ImagePreArchiveCatalogCase):
    ddl = "GRANT SELECT ON canonical.key_inventory TO upms_worker"


class ImagePreArchiveOwnerCase(ImagePreArchiveCatalogCase):
    ddl = "ALTER TABLE canonical.key_inventory OWNER TO upms_core"


class ImagePreArchiveSchemaCase(ImagePreArchiveCatalogCase):
    ddl = "CREATE SCHEMA unclassified"


class ImagePreArchiveDefaultPrivilegesCase(ImagePreArchiveCatalogCase):
    ddl = "ALTER DEFAULT PRIVILEGES IN SCHEMA canonical GRANT SELECT ON TABLES TO upms_worker"


class ImagePreArchiveEventTriggerCase(ImagePreArchiveCatalogCase):
    shared_ddl = ("CREATE FUNCTION canonical.fixture_event_trigger() RETURNS event_trigger"
                  " LANGUAGE plpgsql AS $$ BEGIN NULL; END; $$")
    ddl = ("CREATE EVENT TRIGGER fixture_event_trigger ON ddl_command_end WHEN TAG IN ('CREATE VIEW')"
           " EXECUTE FUNCTION canonical.fixture_event_trigger()")

    def test_shared_trigger_function_without_event_trigger_allows_capture(self):
        self.sql("DROP EVENT TRIGGER fixture_event_trigger")
        self.addCleanup(self.sql, self.ddl)
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            self.sql(self.shared_ddl, dsn=anchor_dsn)
            self._capture(server, record, reader, anchor_dsn, hit)
            self.assertTrue((Path(cfg.data_dir).parent / record["image"]).is_file())
            server.require_clean_image_source()


class ImageDestroyedKeyCase(_ImageCaptureFixture):
    @classmethod
    def before_archive(cls):
        cls.destroyed_ref = new_id()
        with psycopg.connect(cls.super_dsn) as source:
            scope, = source.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s"
                                    " ORDER BY scope_id LIMIT 1", (cls.tenant,)).fetchone()
            source.execute(
                "INSERT INTO canonical.scope_key_version"
                " (scope_key_ref, tenant_id, commit_position, committed_at, scope_id, version, state,"
                " retired_position, destroyed_position) VALUES (%s,%s,1,now(),%s,100,'destroyed',2,3)",
                (cls.destroyed_ref, cls.tenant, scope))

    def test_unreferenced_destroyed_wrapping_secret_refuses_capture(self):
        self.kms.create_scope_key(self.destroyed_ref)
        self.addCleanup(self.kms.destroy_scope_key, self.destroyed_ref)
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, hit)
            self.assertEqual(error.exception.fields["check"], "image_destroyed_key")
            self._assert_no_image(cfg, record)

    def test_unreferenced_destroyed_version_without_secret_allows_capture(self):
        self.kms.create_scope_key(self.destroyed_ref)
        self.assertTrue(self.kms.destroy_scope_key(self.destroyed_ref))
        self.assertFalse(self.kms.has_scope_key(self.destroyed_ref))
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            self._capture(server, record, reader, anchor_dsn, hit)
            self.assertTrue((Path(cfg.data_dir).parent / record["image"]).is_file())
            server.require_clean_image_source()


class ImageRoleDatabaseCase(_ImageCaptureFixture):
    def test_source_role_settings_drift_refuses_before_capture(self):
        self._refuse_source_drift("ALTER ROLE upms_worker SET lock_timeout = '500ms'",
                                  "ALTER ROLE upms_worker RESET lock_timeout")

    def test_source_password_presence_refuses_before_capture(self):
        self._refuse_source_drift("ALTER ROLE upms_worker PASSWORD 'synthetic-fixture-only'",
                                  "ALTER ROLE upms_worker PASSWORD NULL")

    def test_source_file_setting_drift_refuses_before_capture(self):
        self._refuse_source_drift("ALTER SYSTEM SET lock_timeout = '500ms'",
                                  "ALTER SYSTEM RESET lock_timeout")

    def test_source_overridden_postmaster_setting_refuses_before_capture(self):
        self._refuse_source_drift("ALTER SYSTEM SET listen_addresses = '*'",
                                  "ALTER SYSTEM RESET listen_addresses")

    def _refuse_source_drift(self, change, reset):
        self.sql(change)
        self.addCleanup(self.sql, reset)
        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            with self.assertRaises(UpmsError) as error:
                self._capture(server, record, reader, anchor_dsn, hit)
            self.assertEqual(error.exception.fields["check"], "image_role_database")
            self._assert_no_image(cfg, record)

    def test_stage_role_drift_during_load_refuses_post_load_oracle(self):
        restore_database = upgrade_capture._restore_database

        def load_with_drift(stage, pg_bin, database):
            restore_database(stage, pg_bin, database)
            stage.execute("ALTER ROLE upms_worker SET lock_timeout = '500ms'")

        with self._prepared_source() as (cfg, server, record, reader, _, anchor_dsn, hit):
            captured = self._capture(server, record, reader, anchor_dsn, hit)
            with self._verification_stage(anchor_dsn) as target:
                with mock.patch.object(upgrade_capture, "_restore_database", side_effect=load_with_drift), \
                        self.assertRaises(UpmsError) as error:
                    upgrade_capture.verify_prepared(cfg, record, captured, **target)
                self.assertEqual(error.exception.fields["check"], "image_oracle")
                self.assertEqual(target["stage"].execute("SELECT last_position FROM upms_meta.tenant").fetchone(),
                                 (captured.binding["cut"]["position"],))
            self.assertEqual(daemon.read_launch_record(cfg), record)


class ImageFileSettingsCase(unittest.TestCase):
    def test_file_projection_folds_names_and_validates_errors(self):
        cluster = Cluster().start()
        self.addCleanup(cluster.stop)
        cfg = SimpleNamespace(pg_bin=PG_BIN)
        path = Path(cluster.data) / "postgresql.auto.conf"
        original = path.read_text()
        with psycopg.connect(cluster.conninfo()) as conn:
            conn.execute("SET TRANSACTION READ ONLY")
            baseline = upgrade_roles.role_database_digest(conn, cfg)
            path.write_text(original + "\nArchive_Mode = off\n")
            self.assertEqual(upgrade_roles.role_database_digest(conn, cfg), baseline)
            path.write_text(original + "\nLoCk_TiMeOuT = '500ms'\n")
            assigned = upgrade_roles.role_database_digest(conn, cfg)
            self.assertNotEqual(assigned, baseline)
            path.write_text(original + "\nLOCK_TIMEOUT = '100ms'\nlock_timeout = '500ms'\n")
            self.assertEqual(upgrade_roles.role_database_digest(conn, cfg), assigned)
            path.write_text(original + "\nmax_connections = 101\n")
            self.assertNotEqual(conn.execute("SHOW max_connections").fetchone(), ("101",))
            self.assertNotEqual(upgrade_roles.role_database_digest(conn, cfg), baseline)
            for invalid in ("lock_timeout = 'invalid'", "max_connections = 'invalid'",
                            "upms_unknown_setting = on", "broken syntax starts here"):
                with self.subTest(invalid=invalid):
                    path.write_text(original + "\n" + invalid + "\n")
                    with self.assertRaisesRegex(ValueError, "invalid server configuration"):
                        upgrade_roles.role_database_digest(conn, cfg)

    def test_non_postmaster_error_refuses_even_if_startup_parser_accepts(self):
        cluster = Cluster().start()
        self.addCleanup(cluster.stop)
        cfg = SimpleNamespace(pg_bin=PG_BIN)
        path = Path(cluster.data) / "postgresql.auto.conf"
        path.write_text(path.read_text() + "\ndefault_text_search_config = 'pg_catalog.upms_fixture_missing'\n")
        with psycopg.connect(cluster.conninfo()) as conn:
            conn.execute("SET TRANSACTION READ ONLY")
            self.assertEqual(conn.execute(
                "SELECT f.error, s.context FROM pg_catalog.pg_file_settings f"
                " JOIN pg_catalog.pg_settings s USING (name) WHERE f.name = 'default_text_search_config'"
                " ORDER BY f.seqno DESC LIMIT 1").fetchone(), ("setting could not be applied", "user"))
            with self.assertRaisesRegex(ValueError, "invalid server configuration"):
                upgrade_roles.role_database_digest(conn, cfg)

    def test_specific_postmaster_error_refuses_even_if_startup_parser_accepts(self):
        cluster = Cluster().start()
        self.addCleanup(cluster.stop)
        cfg = SimpleNamespace(pg_bin=PG_BIN)
        path = Path(cluster.data) / "postgresql.auto.conf"
        path.write_text(path.read_text() + "\nmax_connections = 101\n")
        with psycopg.connect(cluster.conninfo()) as conn:
            conn.execute("SET TRANSACTION READ ONLY")
            execute = conn.execute

            def report_specific_error(query, *args, **kwargs):
                result = execute(query, *args, **kwargs)
                if "pg_catalog.pg_file_settings f" in query:
                    rows = result.fetchall()
                    row = ("max_connections", "101", "setting could not be applied", "postmaster")
                    self.assertIn(row, rows)
                    # Supply a specific view error while leaving the parser's file input valid.
                    rows[rows.index(row)] = (row[0], row[1], "synthetic specific error", row[3])
                    return mock.Mock(fetchall=mock.Mock(return_value=rows))
                return result

            with mock.patch.object(conn, "execute", side_effect=report_specific_error), \
                    self.assertRaisesRegex(ValueError, "invalid server configuration"):
                upgrade_roles.role_database_digest(conn, cfg)
