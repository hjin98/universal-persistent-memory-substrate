"""Restore from an archive, increment 6 (D4 0.48 §14.4 steps 1 to 4, §14.2 (d), §14.6; evidence 1.50
BK-1 (restore), BK-3 (i), (iv), BK-4 (in part), BK-10 (c) and RETRY-1 (c), in the parts this
increment builds)."""
from __future__ import annotations

import hashlib
import os
import shutil
import threading
import unittest
from unittest import mock

import psycopg

from upms import archive, authz, backup, credentials, crypto, recovery_log as rl, restore, sessions
from upms.capture import capture_direct, parse_payload_ref
from upms.committer import Committer, derive_request_key
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations
from upms.objectstore import ObjectStore

from .base import cluster
from .test_backup import LOG_KEY, MARKER, PG_BIN, BackupCase, Crash

COMPARED = ("event", "span", "record", "control", "permission_revision", "scope_config", "key_inventory",
            "result_record", "idempotency", "backup_config", "principal")


def perm_args(scope: str, expected: int, other: str) -> dict:
    return {"scope_id": scope, "expected_revision": expected,
            "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": other}]}


class RestoreCase(BackupCase):
    """A source instance whose request key is derived from its log key, as a restored instance's is."""

    fixed_request_key = derive_request_key(LOG_KEY)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.target = {"target_id": new_id(), "class": "local", "policy": "dated", "keep_latest": 9,
                      "locator": {"path": os.path.join(cls.tmp, "target")}}
        os.mkdir(cls.target["locator"]["path"], 0o700)
        cls.kit = cls.enable_cls([cls.target])

    @classmethod
    def archive_cls(cls) -> str:
        out = cls.writer(cls).run()
        assert [o.state for o in out] == ["current"], out
        return os.path.join(cls.target["locator"]["path"], out[0].name)

    def validated(self, path: str) -> archive.Validated:
        return archive.validate(path, self.kit, os.path.join(self.dir("work"), "v"), pg_bin=PG_BIN)

    def fresh(self) -> tuple[str, str, str]:
        name = "restored_" + new_id()[:10]
        cluster().create_database(name)
        return cluster().conninfo(name), cluster().conninfo(name, "upms_core"), \
            os.path.join(self.tmp, "instance-" + new_id()[:6])

    def places(self) -> credentials.CredentialPlaces:
        """The credential places of a new machine (§14.7): where ``upms init`` would put them."""
        d = os.path.join(self.tmp, "machine-" + new_id()[:8])
        return credentials.CredentialPlaces(os.path.join(d, "owner"), os.path.join(d, "services"))

    def entry_at(self, core: str, data: str, places, place: str = "owner") -> dict:
        """Re-authenticated direct entry on a restored instance (reading R-25, §14.7): its start-up
        gate and the credential ``upms`` reads from ``place``."""
        auth = credentials.Authenticator(core, crypto.LocalKeyStore(restore.Places(data).keys))
        auth.start(places)
        return {"auth": auth, "owner_credential": credentials.read_credential(places.path(place))}

    def entry(self, out, place: str = "owner") -> dict:
        return self.entry_at(out["core"], out["data"], out["places"], place)

    def restore(self, path: str, *, surviving: bytes | None = None, in_place: bool = False,
                acknowledge: bool = True, hook=lambda p: None, places=None, trace=None):
        admin, core, data = self.fresh()
        log_path = None
        if surviving is not None:
            log_path = os.path.join(self.dir("surviving"), "local.log")
            with open(log_path, "wb") as f:
                f.write(surviving)
        places = places or self.places()
        out = restore.begin(self.validated(path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                            pg_bin=PG_BIN, confirm=lambda info: True, credentials=places, surviving_log=log_path,
                            surviving_log_in_place=in_place, hook=hook, trace=trace)
        if out["state"] == "restore_unproven" and acknowledge:
            first = out
            out = restore.acknowledge_unproven(out["restore_id"], core_conninfo=core, data_dir=data,
                                               confirm_warning=lambda w: True, hook=hook,
                                               **self.entry_at(core, data, places))
            out["first"] = first
        out.update(admin=admin, core=core, data=data, places=places)
        return out

    def opened(self, out):
        """The restored instance as ``upmsd`` would open it: committer, log and operations."""
        c, kms, log, ops = restore.instance(out["core"], out["data"], self.tenant)
        self.addCleanup(c.close)
        return c, kms, log, ops

    def q(self, dsn: str, query: str, params=()):
        with psycopg.connect(dsn, autocommit=True) as c:
            return c.execute(query, params).fetchall()

    def digest(self, dsn: str, table: str, cut: int, exclude: tuple = ()) -> tuple:
        cols = [r[0] for r in self.q(self.super_dsn,
                "SELECT column_name FROM information_schema.columns WHERE table_schema = 'canonical'"
                " AND table_name = %s ORDER BY ordinal_position", (table,)) if r[0] not in exclude]
        sel = ", ".join(f'"{c}"' for c in cols)
        where = "WHERE commit_position <= %s" if "commit_position" in cols else ""
        params = (cut,) if where else ()
        return tuple(self.q(dsn, f"SELECT count(*), md5(coalesce(string_agg(h, '' ORDER BY h), ''))"
                                 f" FROM (SELECT md5(row({sel})::text) h FROM canonical.\"{table}\" {where}) s",
                            params)[0])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class SourceVersionStage(RestoreCase):
    """A real archive and authenticated suffix, both produced on schema 44."""

    source_registry = tuple(step for step in migrate.MIGRATIONS if step.version <= 44)

    @classmethod
    def prepare_schema(cls):
        migrate.migrate(cls.super_dsn, cls.source_registry)

    @classmethod
    def setUpClass(cls):
        # This fixture uses the current fixture drivers on schema 44. Override
        # their default registry guard only while creating the source evidence.
        require_current = migrate.require_current
        with mock.patch.object(migrate, "require_current",
                               lambda conn: require_current(conn, cls.source_registry)):
            super().setUpClass()
            cls.scope = cls.ids["scope"]
            opened = cls.ops.run(principal=cls.owner, request_id=new_id(), operation="permission_revision",
                                 args=perm_args(cls.scope, 2, "r---"))
            assert opened.outcome == "committed", opened.result
            cls.path = cls.archive_cls()
            restricted = cls.ops.run(principal=cls.owner, request_id=new_id(), operation="permission_revision",
                                     args=perm_args(cls.scope, 3, "----"))
            assert restricted.outcome == "committed", restricted.result
        cls.surviving = cls.local_log.raw()
        cls.head = cls.log.head
        cls.head_digest = hashlib.sha256(cls.local_log.frames()[-1]).hexdigest()

    def stage(self, target, *, validated=None, surviving=None, head=None, digest=None, hook=lambda _: None):
        admin, core, data = target
        with mock.patch.object(restore, "restore_remote", side_effect=AssertionError("remote discovery")), \
                mock.patch.object(restore, "_bind_restore_copy", side_effect=AssertionError("remote binding")):
            return restore._stage_archive_at_source(
                validated or self.validated(self.path), admin_conninfo=admin, core_conninfo=core,
                data_dir=data, pg_bin=PG_BIN, surviving=self.surviving if surviving is None else surviving,
                expected_head=self.head if head is None else head,
                expected_head_digest=self.head_digest if digest is None else digest, hook=hook)

    def permission(self, dsn):
        return self.q(dsn, "SELECT revision_no, entries FROM canonical.permission_revision WHERE scope_id = %s"
                           " ORDER BY revision_no DESC LIMIT 1", (self.scope,))

    def test_finalizes_proven_replay_at_source_before_corrected_migration(self):
        target = self.fresh()
        admin, core, data = target
        observed = {}

        def observe(point):
            if point in {"restore.before_log_apply", "restore.after_replay", "restore.after_purge"}:
                with psycopg.connect(admin) as c:
                    version = migrate.current_version(c)
                observed[point] = version, self.permission(core)[0][0]

        out = self.stage(target, hook=observe)
        self.assertEqual(out["state"], "open")
        self.assertEqual(out["proof"], "proven")
        with open(os.path.join(data, restore.SOURCE_STAGE_MARKER), encoding="ascii") as marker:
            self.assertEqual(marker.read(), out["restore_id"])
        self.assertEqual(observed, {"restore.before_log_apply": (44, 3), "restore.after_replay": (44, 4),
                                    "restore.after_purge": (44, 4)})
        self.assertEqual(self.permission(core), self.permission(self.core_dsn))
        custody = ("SELECT backup_id, archive_id, state, covered_positions, claimed_names,"
                   " closure, may_exist, off_machine FROM canonical.backup_inventory ORDER BY backup_id")
        expected_custody = self.q(self.core_dsn, custody)
        self.assertTrue(any(row[2] == "current" for row in expected_custody))
        self.assertEqual(self.q(core, custody), expected_custody)
        self.assertEqual(self.q(core, "SELECT state, proof, log_head FROM upms_meta.restore_state"),
                         [("open", "proven", self.head)])
        self.assertEqual(self.q(core, "SELECT proof FROM canonical.restore_record WHERE restore_id = %s",
                                (out["restore_id"],)), [("proven",)])
        self.assertEqual(self.q(core, "SELECT state FROM canonical.unresolved_copy WHERE restore_id = %s",
                                (out["restore_id"],)), [("open",)])
        local = rl.FileLogCopy.open_local(restore.Places(data).log)
        frames = local.frames()
        self.assertGreater(len(frames), self.head)
        self.assertEqual(b"".join(frames[:self.head]), self.surviving)
        self.assertEqual(self.local_log.raw(), self.surviving)
        staged = credentials.CredentialPlaces(os.path.join(data, "restore-owner"), os.path.join(data, "credentials"))
        for name in staged.places():
            self.assertFalse(os.path.lexists(staged.path(name)))
            self.assertTrue(os.path.isfile(credentials.pending_name(staged.path(name), out["restore_id"])))
        with self.assertRaises(UpmsError) as refused:
            migrate.serve(core)
        self.assertEqual(refused.exception.fields["reason"], "migration_pending")
        self.assertEqual(migrate.migrate(admin).applied, [45])
        with migrate.serve(core):
            pass
        with self.assertRaises(UpmsError) as private:
            restore.require_no_source_stage(data)
        self.assertEqual(private.exception.fields["reason"], "maintenance")
        self.assertEqual(self.permission(core), self.permission(self.core_dsn))

    def test_refuses_unbound_head_and_nonexact_registry_before_schema_install(self):
        for bad in ("head_digest", "head_position", "registry"):
            with self.subTest(bad=bad):
                target = self.fresh()
                v = self.validated(self.path)
                if bad == "registry":
                    v.manifest["schema"].pop(1)
                with self.assertRaises(UpmsError) as refused:
                    self.stage(target, validated=v, digest="0" * 64 if bad == "head_digest" else None,
                               head=self.head - 1 if bad == "head_position" else None)
                self.assertEqual(refused.exception.fields["reason"],
                                 "recovery_profile_unavailable" if bad == "registry" else "source_head_mismatch")
                self.assertEqual(self.q(target[0], "SELECT to_regnamespace('upms_migration') IS NULL"),
                                 [(True,)])

    def test_refuses_authenticated_suffix_that_could_require_offsite(self):
        for mode in ({"replica_enabled": True}, {"replica_enabled": None}, {}):
            with self.subTest(mode=mode):
                target = self.fresh()
                local, log = self.copied_log()
                body = next(e.body for e in log.entries() if e.body["kind"] == "backup_config")
                state = {k: v for k, v in body["replayable_state"].items() if k != "replica_enabled"}
                entry = log.append({**body, "replayable_state": {**state, **mode}})
                with self.assertRaises(UpmsError) as refused:
                    self.stage(target, surviving=local.raw(), head=entry.position,
                               digest=hashlib.sha256(entry.framed).hexdigest())
                self.assertEqual(refused.exception.fields["reason"], "stage_requires_offsite")
                self.assertEqual(self.q(target[1], "SELECT state FROM upms_meta.restore_state"), [("replaying",)])
                self.assertEqual(self.permission(target[1])[0][0], 3)
                self.assertEqual(self.local_log.raw(), self.surviving)

    def copied_log(self):
        path = os.path.join(self.dir("suffix"), "log.bin")
        local = rl.FileLogCopy(path)
        local.replace_from(1, self.local_log.frames())
        return local, rl.RecoveryLog(LOG_KEY, local, None)

    def test_unresolved_suffix_refuses_before_the_restore_record(self):
        target = self.fresh()
        local, log = self.copied_log()
        body = next(e.body for e in reversed(log.entries()) if e.body["kind"] == "permission_revision")
        args = perm_args(self.scope, 4, "r---")
        entry = log.append({**body, "request_binding": self.committer.binding(
            self.owner, new_id(), "permission_revision", args)})
        with self.assertRaises(UpmsError) as refused:
            self.stage(target, surviving=local.raw(), head=entry.position,
                       digest=hashlib.sha256(entry.framed).hexdigest())
        self.assertEqual(refused.exception.fields["reason"], "source_state_unproved")
        self.assertEqual(self.q(target[1], "SELECT state FROM upms_meta.restore_state"), [("replaying",)])
        self.assertEqual(self.q(target[1], "SELECT count(*) FROM canonical.restore_record"), [(0,)])
        self.assertEqual(self.local_log.raw(), self.surviving)

    def test_conflicting_archived_outcome_refuses_before_the_restore_record(self):
        target = self.fresh()
        logged = next(e for e in self.log.entries() if e.body["kind"] == "permission_revision")

        def conflicting_row(point):
            if point == "restore.after_load":
                with psycopg.connect(target[0]) as conn:
                    updated = conn.execute("UPDATE canonical.idempotency SET outcome = 'void'"
                                           " WHERE tenant_id = %s AND log_position = %s",
                                           (self.tenant, logged.position)).rowcount
                self.assertEqual(updated, 1)

        with self.assertRaises(UpmsError) as refused:
            self.stage(target, hook=conflicting_row)
        self.assertEqual(refused.exception.fields["reason"], "source_state_unproved")
        self.assertEqual(self.q(target[1], "SELECT count(*) FROM canonical.restore_record"), [(0,)])

    def test_committed_entry_with_missing_reference_refuses_before_the_restore_record(self):
        target = self.fresh()
        local, log = self.copied_log()
        prior = next(e for e in reversed(log.entries()) if e.body["kind"] == "permission_revision")
        decision = log.resolved()[prior.position]
        args = perm_args(self.scope, 4, "----")
        binding = self.committer.binding(self.owner, new_id(), "permission_revision", args)
        entry = log.append({**prior.body, "request_binding": binding, "needed_refs": [new_id()]})
        end = log.append({**decision.body, "decides": entry.position, "result_ref": new_id()})
        with self.assertRaises(UpmsError) as refused:
            self.stage(target, surviving=local.raw(), head=end.position, digest=hashlib.sha256(end.framed).hexdigest())
        self.assertEqual(refused.exception.fields["reason"], "source_state_unproved")
        self.assertEqual(self.q(target[1], "SELECT count(*) FROM canonical.restore_record"), [(0,)])

    def test_archived_replica_configuration_refuses_before_replay(self):
        target = self.fresh()

        def enabled_replica(point):
            if point == "restore.after_load":
                with psycopg.connect(target[0]) as conn:
                    updated = conn.execute("UPDATE canonical.backup_config SET replica_enabled = true"
                                           " WHERE tenant_id = %s", (self.tenant,)).rowcount
                self.assertEqual(updated, 1)

        with self.assertRaises(UpmsError) as refused:
            self.stage(target, hook=enabled_replica)
        self.assertEqual(refused.exception.fields["reason"], "stage_requires_offsite")
        self.assertEqual(self.permission(target[1])[0][0], 3)

    def test_interruption_after_private_restore_record_leaves_source_and_credentials_intact(self):
        target = self.fresh()
        _admin, core, data = target
        old_token = credentials.read_credential(self.credential_places.path("owner"))
        old_permission = self.permission(self.core_dsn)

        def interrupt(point):
            if point == "restore.after_record":
                raise Crash(point)

        with self.assertRaisesRegex(Crash, "restore.after_record"):
            self.stage(target, hook=interrupt)
        [(rid, state)] = self.q(core, "SELECT restore_id, state FROM upms_meta.restore_state")
        self.assertEqual(state, "replaying")
        self.assertEqual(self.q(core, "SELECT proof FROM canonical.restore_record WHERE restore_id = %s", (rid,)),
                         [("proven",)])
        staged = credentials.CredentialPlaces(os.path.join(data, "restore-owner"), os.path.join(data, "credentials"))
        self.assertFalse(os.path.lexists(staged.path("owner")))
        self.assertTrue(os.path.isfile(credentials.pending_name(staged.path("owner"), rid)))
        self.assertEqual(self.local_log.raw(), self.surviving)
        self.assertEqual(credentials.read_credential(self.credential_places.path("owner")), old_token)
        self.assertEqual(self.permission(self.core_dsn), old_permission)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ArchiveOnly(RestoreCase):
    """BK-1's restore and BK-3's unproven branch: the machine and the local log are lost."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.path = cls.archive_cls()
        cls.cut = archive.validate(cls.path, cls.kit, os.path.join(cls.tmp, "cutv"), pg_bin=PG_BIN).manifest["cut"]

    def test_unproven_restore_stays_closed_until_acknowledged(self):
        admin, core, data = self.fresh()
        places = self.places()
        out = restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                            pg_bin=PG_BIN, confirm=lambda info: True, credentials=places)
        self.assertEqual(out["state"], "restore_unproven")
        self.assertEqual(out["log_source"], "archive")
        # Closed: no committer serves it, and the status says why.
        c = Committer(core, self.tenant, crypto.LocalKeyStore(restore.Places(data).keys), os.urandom(32))
        with self.assertRaises(UpmsError) as e:
            c.acquire()
        self.assertEqual(e.exception.code, "restore_unproven")
        self.assertEqual(e.exception.fields["restore_id"], out["restore_id"])
        with psycopg.connect(core, autocommit=True) as conn:
            st = restore.status(conn, self.tenant)
        self.assertEqual(st["restore_unproven"]["restore_id"], out["restore_id"])
        # Declining the warning changes nothing.
        again = restore.acknowledge_unproven(out["restore_id"], core_conninfo=core, data_dir=data,
                                             confirm_warning=lambda w: False, **self.entry_at(core, data, places))
        self.assertEqual(again["state"], "restore_unproven")
        shown = []
        done = restore.acknowledge_unproven(out["restore_id"], core_conninfo=core, data_dir=data,
                                            confirm_warning=lambda w: shown.append(w) or True,
                                            **self.entry_at(core, data, places))
        self.assertIn("deleted content may return", shown[0])
        self.assertEqual(done["state"], "open")
        self.assertEqual(done["proof"], "unproven_acknowledged")

    def test_declined_confirmation_writes_nothing(self):
        admin, core, data = self.fresh()
        shown = []
        out = restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                            pg_bin=PG_BIN, confirm=lambda info: shown.append(info) or False,
                            credentials=self.places())
        self.assertEqual(out["state"], "not_confirmed")
        self.assertEqual(set(shown[0]), {"archive_id", "cut", "cut_at", "created_at"})
        self.assertFalse(os.path.exists(data))
        self.assertEqual(self.q(admin, "SELECT to_regnamespace('upms_migration') IS NULL")[0][0], True)

    def test_restore_matches_the_cut_record_for_record_and_payloads_decrypt(self):
        out = self.restore(self.path)
        self.assertEqual(out["state"], "open")
        for t in COMPARED:
            # §14.7: every principal's credential hash is replaced; every other field is the archive's.
            ex = ("credential_hmac",) if t == "principal" else ()
            self.assertEqual(self.digest(out["core"], t, self.cut, ex), self.digest(self.super_dsn, t, self.cut, ex),
                             t)
        c, kms, log, ops = self.opened(out)
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        src = {r[0]: r[1] for r in self.sql("SELECT revision_id, payload_ref FROM canonical.event"
                                            " WHERE tenant_id = %s", (self.tenant,))}
        for rev, ref in src.items():
            unit, digest, _ = parse_payload_ref(ref)
            data = store.get(unit, digest)
            self.assertEqual(data, self.store.get(unit, digest))
            key_id, ver, wrapped, sref = self.q(out["core"], "SELECT key_id, key_version, wrapped_key, scope_key_ref"
                                               " FROM canonical.key_inventory WHERE subject_ref = %s"
                                               " AND key_kind = 'unit_data'", (unit,))[0]
            key = c.unwrap(key_id, ver, unit, bytes(wrapped), sref)
            self.assertIn(MARKER.encode(), crypto.open_sealed(key, self.tenant, unit, "payload", data))

    def test_acknowledged_restore_opens_under_containment(self):
        out = self.restore(self.path)
        rid = out["restore_id"]
        rows = self.q(out["core"], "SELECT containment FROM canonical.scope WHERE tenant_id = %s", (self.tenant,))
        self.assertTrue(rows and all(r[0] == rid for r in rows))
        rec = self.q(out["core"], "SELECT proof, fault_class, archive_id, backup_position, unresolved_entries"
                                  " FROM canonical.restore_record WHERE restore_id = %s", (rid,))[0]
        self.assertEqual(rec[:2], ("unproven_acknowledged", "machine_loss"))
        self.assertEqual(rec[3], self.cut)
        self.assertEqual(self.q(out["core"], "SELECT state FROM canonical.unresolved_copy WHERE restore_id = %s",
                                (rid,)), [("open",)])
        c, kms, log, ops = self.opened(out)
        with psycopg.connect(out["core"], autocommit=True) as conn:
            st = restore.status(conn, self.tenant, ops)
        self.assertIn(f"(restore {rid})", st["restore_lines"][0])
        self.assertEqual(st["serving_plane"], "not_built")
        # The owner's direct entry captures; tagging is deferred, so nothing is processed.
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        r = capture_direct(c, store, principal=self.owner, request_id=new_id(), scope=self.ids["scope"],
                           text=b"after the restore, plainly English text")
        self.assertEqual(r.outcome, "committed", r.result)
        self.assertEqual(r.result["language_tags"], "deferred_contained")
        langs = self.q(out["core"], "SELECT language FROM canonical.span WHERE revision_id = %s",
                       (r.result["revision_id"],))
        self.assertEqual({l for (l,) in langs}, {"und"})

    def test_a_restore_never_writes_over_a_live_instance_or_data_directory(self):
        admin, core, data = self.fresh()
        os.mkdir(data)
        with self.assertRaises(UpmsError) as e:
            restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                          pg_bin=PG_BIN, confirm=lambda info: True, credentials=self.places())
        self.assertEqual(e.exception.code, "unsupported_in_slice")
        with self.assertRaises(UpmsError) as e:
            restore.begin(self.validated(self.path), admin_conninfo=self.super_dsn, core_conninfo=self.core_dsn,
                          data_dir=os.path.join(self.tmp, "x-" + new_id()[:5]), pg_bin=PG_BIN,
                          confirm=lambda info: True, credentials=self.places())
        self.assertEqual(e.exception.fields["reason"], "restore_over_live_instance")

    def test_an_interrupted_restore_is_never_served(self):
        for point in ("restore.after_load", "restore.after_proof", "restore.after_replay"):
            def hook(p, point=point):
                if p == point:
                    raise Crash(point)
            admin, core, data = self.fresh()
            places = self.places()
            with self.assertRaises(Crash):
                out = restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core,
                                    data_dir=data, pg_bin=PG_BIN, confirm=lambda info: True, credentials=places,
                                    hook=hook)
                restore.acknowledge_unproven(out["restore_id"], core_conninfo=core, data_dir=data,
                                             confirm_warning=lambda w: True, hook=hook,
                                             **self.entry_at(core, data, places))
            c = Committer(core, self.tenant, crypto.LocalKeyStore(restore.Places(data).keys), os.urandom(32))
            with self.assertRaises(UpmsError) as e:
                c.acquire()
            self.assertIn(e.exception.code, ("restore_incomplete", "restore_unproven"), point)

    def extended(self, bodies: list[dict]) -> bytes:
        """The source log followed by authenticated entries with these bodies."""
        raw = self.local_log.raw()
        chain = rl.authenticated_prefix(LOG_KEY, rl.read_frames(raw)[0])
        prev, pos, out = chain[-1].digest, len(chain), raw
        for b in bodies:
            pos += 1
            e = rl.frame(LOG_KEY, {**b, "position": pos, "previous_digest": prev, "time": "2026-11-19T00:00:00+00:00"})
            out, prev = out + e.framed, e.digest
        return out

    def test_r06_a_damaged_frame_after_the_archive_head_is_refused_not_read_as_proof(self):
        v = self.validated(self.path)
        archive_log = open(v.part("log/log.bin"), "rb").read()
        good = self.extended([{"kind": "commit", "decides": 1, "canonical_position": 1, "result_ref": new_id(),
                               "created": []}] * 2)
        frames, _ = rl.read_frames(good)
        bad = bytearray(frames[-2]); bad[-1] ^= 1           # frame P+1 fails, P+2 is complete
        damaged = b"".join(frames[:-2]) + bytes(bad) + frames[-1]
        with self.assertRaises(restore.DamagedLog):
            restore.prove(LOG_KEY, archive_log, damaged, True, archive_last=v.manifest["log"]["last"])
        with self.assertRaises(restore.DamagedLog):
            restore.prove(LOG_KEY, archive_log + b"\x00\x01", None, False, archive_last=v.manifest["log"]["last"])
        with self.assertRaises(restore.DamagedLog):     # an archive log longer than its manifest says
            restore.prove(LOG_KEY, b"".join(frames[:v.manifest["log"]["last"] + 1]), None, False,
                          archive_last=v.manifest["log"]["last"])
        torn = restore.prove(LOG_KEY, archive_log, good + frames[-1][:9], True,
                             archive_last=v.manifest["log"]["last"])
        self.assertTrue(torn.proven)                      # a torn tail is the supported case
        self.assertTrue(restore.prove(LOG_KEY, archive_log, good + b"\x00\x00", True,
                                      archive_last=v.manifest["log"]["last"]).proven)   # a torn header
        # F-R6R-01: a complete, impossible length header after the archive head is damage.
        n = v.manifest["log"]["last"]
        oversized = (rl.MAX_ENTRY_BYTES + 1).to_bytes(4, "big")
        header_damaged = b"".join(frames[:n]) + oversized + frames[n][4:] + b"".join(frames[n + 1:])
        with self.assertRaises(restore.DamagedLog):
            restore.prove(LOG_KEY, archive_log, header_damaged, True, archive_last=n)
        # And begin refuses before writing anything.
        admin, core, data = self.fresh()
        path = os.path.join(self.dir("damaged"), "local.log")
        with open(path, "wb") as f:
            f.write(damaged)
        with self.assertRaises(restore.DamagedLog):
            restore.begin(v, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=PG_BIN,
                          confirm=lambda info: True, credentials=self.places(), surviving_log=path, surviving_log_in_place=True)
        self.assertFalse(os.path.exists(data))

    def test_r08_a_decided_entry_this_slice_cannot_apply_refuses_the_restore(self):
        binding = {"principal": self.owner, "request_ref": "a" * 64, "request_digest": "b" * 64}
        n = len(rl.authenticated_prefix(LOG_KEY, rl.read_frames(self.local_log.raw())[0]))
        log = self.extended([
            {"kind": "tombstone", "request_binding": binding, "allocated_ids": [], "needed_refs": [],
             "replayable_state": {"scope_id": self.ids["scope"]}, "preconditions": {},
             "result_scope": self.ids["scope"], "result_id": new_id()},
            {"kind": "commit", "decides": n + 1, "canonical_position": 1, "result_ref": new_id(), "created": []}])
        admin, core, data = self.fresh()
        path = os.path.join(self.dir("unapplied"), "local.log")
        with open(path, "wb") as f:
            f.write(log)
        with self.assertRaises(UpmsError) as e:
            restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                          pg_bin=PG_BIN, confirm=lambda info: True, credentials=self.places(), surviving_log=path, surviving_log_in_place=True)
        self.assertEqual(e.exception.fields["reason"], "replay_cannot_apply")
        c = Committer(core, self.tenant, crypto.LocalKeyStore(restore.Places(data).keys), os.urandom(32))
        with self.assertRaises(UpmsError) as e:
            c.acquire()
        self.assertEqual(e.exception.code, "restore_incomplete")


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class SurvivingLog(RestoreCase):
    """BK-3 (i) and (iv), BK-10 (c), RETRY-1 (c) and §14.2 (d): commits after the archive, and an
    operation entry the crash left without a canonical commit."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.path = cls.archive_cls()
        cls.scope = cls.ids["scope"]
        cur = cls.sql_cls("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                          (cls.scope,))[0][0]
        # After the archive: one committed permission revision (its commit decision is in the log only).
        cls.after_rid = new_id()
        r = cls.ops.run(principal=cls.owner, request_id=cls.after_rid, operation="permission_revision",
                        args=perm_args(cls.scope, cur, "r---"))
        assert r.outcome == "committed", r.result
        cls.after_result = r.result
        # Then a crash after the local append and before the canonical commit (BK-10 (c)).
        cls.pending_rid = new_id()
        with mock.patch.object(cls.committer, "commit_bound", side_effect=Crash("before_commit")):
            try:
                cls.ops.run(principal=cls.owner, request_id=cls.pending_rid, operation="permission_revision",
                            args=perm_args(cls.scope, cur + 1, "rw--"))
            except Crash:
                pass
        cls.pending_position = cls.log.head
        cls.surviving = cls.local_log.raw()
        # A scope-less kind left pending the same way (F-R6A-01): a backup configuration change.
        # Resolve the permission entry first in the source, so this log holds only the new one.
        cls.ops.resolve_unresolved()
        with psycopg.connect(cls.super_dsn, autocommit=True) as conn:
            cfg = backup.current_config(conn, cls.tenant)
        cls.config_rid = new_id()
        cls.config_args = {"replica_enabled": False, "targets": cfg["targets"],
                           "recovery_public_key": cfg["recovery_public_key"],
                           "signing_public_key": cfg["signing_public_key"]}
        with mock.patch.object(cls.committer, "commit_bound", side_effect=Crash("before_commit")):
            try:
                backup.set_config(cls.ops, owner=cls.owner, request_id=cls.config_rid, **cls.config_args)
            except Crash:
                pass
        cls.config_position = cls.log.head
        cls.surviving_config = cls.local_log.raw()

    @classmethod
    def sql_cls(cls, query, params=()):
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            return c.execute(query, params).fetchall()

    def test_the_live_log_in_place_proves_and_replays_later_commits(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        self.assertEqual(out["state"], "open")
        self.assertEqual(out["proof"], "proven")
        self.assertNotIn("first", out)                     # never closed
        # The revision committed after the archive is re-established from its log entry.
        rev = self.after_result["revision_no"]
        self.assertEqual(self.q(out["core"], "SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                                             " AND revision_no = %s", (self.scope, rev))[0][0][0]["rights"], "r---")
        # The pending entry has no decision and no row: unresolved, its scope contained.
        self.assertEqual(out["unresolved_entries"], [self.pending_position])
        self.assertEqual(out["contained_scopes"], [self.scope])
        rows = self.q(out["core"], "SELECT containment FROM canonical.scope WHERE scope_id = %s", (self.scope,))
        self.assertIsNone(rows[0][0])                      # proven: no §14.6 containment

    def test_a_copy_of_the_log_does_not_prove(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=False)
        self.assertEqual(out["first"]["state"], "restore_unproven")
        self.assertEqual(out["first"]["log_source"], "surviving_copy")
        self.assertEqual(out["proof"], "unproven_acknowledged")
        rev = self.after_result["revision_no"]           # the latest available log is still applied
        self.assertEqual(len(self.q(out["core"], "SELECT 1 FROM canonical.permission_revision WHERE scope_id = %s"
                                                 " AND revision_no = %s", (self.scope, rev))), 1)

    def test_an_altered_log_is_refused(self):
        frames, _ = rl.read_frames(self.surviving)
        other = rl.frame(LOG_KEY, {**rl.parse(LOG_KEY, frames[0]).body, "time": "2000-01-01T00:00:00+00:00"})
        with self.assertRaises(rl.LogError):         # a conflicting entry, or a chain it breaks
            restore.prove(LOG_KEY, b"".join(frames[:2]), other.framed + b"".join(frames[1:]), True)
        with self.assertRaises(rl.PositionConflict):  # two authenticated chains that disagree
            restore.prove(LOG_KEY, b"".join(frames[:2]), other.framed, True)

    def test_retry_after_restore_returns_the_result_or_its_receipt(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        # While the scope is restore_unresolved nothing is served on it, retries included.
        with self.assertRaises(UpmsError) as e:
            ops.run(principal=self.owner, request_id=self.after_rid, operation="permission_revision",
                    args=perm_args(self.scope, self.after_result["revision_no"] - 1, "r---"))
        self.assertEqual(e.exception.code, "restore_unresolved")
        restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside")
        # Committed after the archive: its result record did not survive; the receipt comes back.
        cur = self.after_result["revision_no"] - 1
        r = ops.run(principal=self.owner, request_id=self.after_rid, operation="permission_revision",
                    args=perm_args(self.scope, cur, "r---"))
        self.assertTrue(r.replayed)
        self.assertEqual(r.result["outcome"], "committed")
        self.assertEqual(r.result["result_missing_since_restore"], out["restore_id"])
        with self.assertRaises(UpmsError) as e:             # other arguments under the same request
            ops.run(principal=self.owner, request_id=self.after_rid, operation="permission_revision",
                    args=perm_args(self.scope, cur, "----"))
        self.assertEqual(e.exception.code, "idempotency_conflict")

    def test_startup_never_decides_a_restore_unresolved_entry(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        self.assertEqual(ops.unresolved, {self.pending_position})
        head = log.head
        self.assertEqual(ops.resolve_unresolved(), [(self.pending_position, "restore_unresolved")])
        self.assertEqual(log.head, head)                   # nothing decided, nothing appended
        with self.assertRaises(UpmsError) as e:
            ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                    args=perm_args(self.scope, self.after_result["revision_no"], "r---"))
        self.assertEqual(e.exception.code, "restore_unresolved")

    def test_set_aside_dispositions_without_a_historical_outcome(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        r = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside")
        self.assertEqual(r["resolution"].outcome, "committed")
        d = [e.body for e in log.entries() if e.body["kind"] == "disposition"]
        self.assertEqual(len(d), 1)
        self.assertEqual(d[0]["decides"], self.pending_position)
        self.assertNotIn(self.pending_position, {e.body["decides"] for e in log.entries()
                                                 if e.body["kind"] in ("commit", "void")})
        self.assertEqual(ops.contained, {})
        # A retry of the old request returns its receipt, never success.
        old = ops.run(principal=self.owner, request_id=self.pending_rid, operation="permission_revision",
                      args=perm_args(self.scope, self.after_result["revision_no"], "rw--"))
        self.assertEqual(old.outcome, "dispositioned")
        self.assertEqual(old.result["error"], "unresolved_historical")
        # A repeated resolution returns the first disposition and logs nothing.
        head = log.head
        again = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue")
        self.assertTrue(again["repeated"])
        self.assertEqual(log.head, head)
        # Rebuilt as at a restart, nothing is contained any more.
        ops.reload_restore_state()
        self.assertEqual(ops.unresolved, set())

    def test_reissue_runs_a_new_request_through_the_ordinary_path(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        r = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue")
        self.assertEqual(r["reissue"].outcome, "committed", r["reissue"].result)
        latest = self.q(out["core"], "SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                                     " ORDER BY revision_no DESC LIMIT 1", (self.scope,))[0][0]
        self.assertEqual({e["who"]: e["rights"] for e in latest}["other"], "rw--")
        # F-R6R-02: an identical retry of R returns R's result and N's, without rebuilding N.
        again = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue")
        self.assertTrue(again["resolution"].replayed)
        self.assertEqual(again["reissue"].result, r["reissue"].result)
        conn = c._connection()
        cur = conn.execute("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                           (self.scope,)).fetchone()[0]
        ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                args=perm_args(self.scope, cur, "r---"))                   # an intervening change
        third = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue")
        self.assertEqual(third["reissue"].outcome, "committed")
        # The new request is a different request: the old one still returns only its receipt.
        old = ops.run(principal=self.owner, request_id=self.pending_rid, operation="permission_revision",
                      args=perm_args(self.scope, self.after_result["revision_no"], "rw--"))
        self.assertEqual(old.outcome, "dispositioned")

    def test_a_later_restore_keeps_the_unresolved_entry_and_its_disposition(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside")
        # The restored instance archives with the same kit; restoring that archive keeps the disposition.
        tgt = {"target_id": new_id(), "class": "local", "policy": "single",
               "locator": {"path": self.dir("t2")}}
        conn = c._connection()
        cfg = conn.execute("SELECT revision_no, recovery_public_key, signing_public_key FROM canonical.backup_config"
                           " ORDER BY revision_no DESC LIMIT 1").fetchone()
        backup.set_config(ops, owner=self.owner, replica_enabled=False, targets=[tgt],
                          recovery_public_key=cfg[1], signing_public_key=cfg[2])
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        staging = os.path.join(out["data"], "staging")
        os.mkdir(staging, 0o700)
        w = backup.Writer(ops=ops, store=store, kms=kms, log_key=LOG_KEY, instance=self.instance,
                          data_dir=out["data"], staging_root=staging, pg_bin=PG_BIN,
                          recovery_principal=self.recovery)
        res = w.run()
        self.assertEqual([o.state for o in res], ["current"], res)
        c.close()
        second = self.restore(os.path.join(tgt["locator"]["path"], res[0].name))
        self.assertEqual(second["state"], "open")
        self.assertEqual(second["unresolved_entries"], [])
        c2, _, _, ops2 = self.opened(second)
        self.assertEqual(ops2.unresolved, set())
        self.assertEqual(self.q(second["core"], "SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                (self.pending_position,)), [("dispositioned",)])

    # ---------------------------------------------------------------- repairs of Astra's review

    def test_r01_a_retry_of_an_unresolved_entry_without_a_scope_is_never_executed(self):
        out = self.restore(self.path, surviving=self.surviving_config, in_place=True)
        c, kms, log, ops = self.opened(out)
        self.assertIn(self.config_position, ops.unresolved)
        head = log.head
        with self.assertRaises(UpmsError) as e:
            backup.set_config(ops, owner=self.owner, request_id=self.config_rid, **self.config_args)
        self.assertEqual(e.exception.code, "restore_unresolved")
        self.assertEqual(log.head, head)                   # neither executed nor decided
        # A new request of the same scope-less kind is refused while its result scope is contained.
        with self.assertRaises(UpmsError) as e:
            backup.set_config(ops, owner=self.owner, request_id=new_id(), **self.config_args)
        self.assertEqual(e.exception.code, "restore_unresolved")
        self.assertEqual(log.head, head)

    def test_r02_a_resolution_interrupted_before_its_disposition_completes_on_retry_and_at_startup(self):
        for path in ("retry", "startup"):
            out = self.restore(self.path, surviving=self.surviving, in_place=True)
            c, kms, log, ops = self.opened(out)
            handler = ops.handlers["restore_resolution"]
            with mock.patch.object(handler, "after_commit", side_effect=Crash("before_disposition")):
                with self.assertRaises(Crash):
                    restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside",
                                    request_id="r-" + path)
            self.assertNotIn(self.pending_position, {e.body["decides"] for e in log.entries()
                                                     if e.body["kind"] == "disposition"})
            if path == "retry":
                restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside",
                                request_id="r-" + path)
            else:
                c.close()
                c, kms, log, ops = self.opened(out)          # restart
                self.assertIn(self.pending_position, ops.unresolved)
                ops.resolve_unresolved()
            self.assertIn(self.pending_position, {e.body["decides"] for e in log.entries()
                                                  if e.body["kind"] == "disposition"}, path)
            self.assertEqual(ops.contained, {}, path)

    def test_r03_a_repeated_resolution_keeps_authorization_and_request_identity(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside",
                        request_id="r1")
        with self.assertRaises(UpmsError) as e:              # the same request identity, another meaning
            restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                            request_id="r1")
        self.assertEqual(e.exception.code, "idempotency_conflict")
        with self.assertRaises(UpmsError) as e:              # a service learns nothing
            restore.resolve(ops, **self.entry(out, "mcp"), position=self.pending_position,
                            choice="set_aside")
        self.assertEqual(e.exception.code, "forbidden")

    def test_the_backup_writer_keeps_running_while_a_scope_is_restore_unresolved(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        self.assertTrue(ops.contained)
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        staging = os.path.join(out["data"], "staging")
        os.mkdir(staging, 0o700)
        w = backup.Writer(ops=ops, store=store, kms=kms, log_key=LOG_KEY, instance=self.instance,
                          data_dir=out["data"], staging_root=staging, pg_bin=PG_BIN,
                          recovery_principal=self.recovery, prefix_deadline_s=0.5)
        res = w.run()
        self.assertEqual([o.state for o in res], ["current"], res)
        self.assertEqual(ops.unresolved, {self.pending_position})      # still unresolved
        # The unresolved entry has no decision to wait for: the prefix stays open to its deadline
        # and the archive records it undecided, so a restore of it contains the scope again.
        closure = self.q(out["core"], "SELECT closure FROM canonical.backup_inventory WHERE name = %s",
                         (res[0].name,))[0][0]
        self.assertEqual(closure, {"closure": "undecided", "positions": [self.pending_position]})

    def test_r6s01_a_reissue_interrupted_after_its_commit_or_before_it_completes_on_retry(self):
        for where in ("before_decision", "before_commit"):
            out = self.restore(self.path, surviving=self.surviving, in_place=True)
            c, kms, log, ops = self.opened(out)
            target = ops._decide if where == "before_decision" else c.commit_bound
            real = target

            def crash(*a, **kw):
                kind = (a[0]["kind"] if a else None) if where == "before_decision" else kw.get("operation")
                if kind == "permission_revision":
                    raise Crash(where)
                return real(*a, **kw)
            name = "_decide" if where == "before_decision" else "commit_bound"
            with mock.patch.object(ops if where == "before_decision" else c, name, side_effect=crash):
                with self.assertRaises(Crash):
                    restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                                    request_id="r-" + where)
            n = [e.body for e in log.entries() if e.body["kind"] == "permission_revision"][-1]
            self.assertNotIn(n["position"], log.resolved())
            r = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                                request_id="r-" + where)
            self.assertEqual(r["reissue"].outcome, "committed", where)
            self.assertEqual(log.resolved()[n["position"]].body["kind"], "commit", where)   # durable first
            c.close()

    def test_r6t01_a_reissue_refused_before_logging_returns_its_result_on_retry(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        refused = UpmsError("revision_conflict", current_revision="9")   # an interleaved revision
        with mock.patch.object(ops.handlers["permission_revision"], "prepare", side_effect=refused):
            first = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                                    request_id="r-unlogged")
        self.assertEqual(first["reissue"].outcome, "void")
        n_rows = self.q(out["core"], "SELECT log_position FROM canonical.idempotency WHERE result_ref = %s",
                        (first["reissue"].result_id,))
        self.assertEqual(n_rows, [(None,)])                               # stored, never logged
        cur = c._connection().execute("SELECT max(revision_no) FROM canonical.permission_revision"
                                      " WHERE scope_id = %s", (self.scope,)).fetchone()[0]
        ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                args=perm_args(self.scope, cur, "r---"))                  # the revision moves on
        again = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                                request_id="r-unlogged")
        self.assertTrue(again["resolution"].replayed)
        self.assertEqual(again["reissue"].outcome, "void")
        self.assertEqual(again["reissue"].result_id, first["reissue"].result_id)

    def test_r6u01_overlapping_resolutions_deliver_the_reissue_once(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        real, results, errors, state = restore._reissue, {}, [], {"n": 0}
        lock, at_lock = ops.resolution_lock, threading.Event()

        class Observed:                      # the real lock, with B's arrival at it made visible
            def __enter__(self):
                if threading.current_thread().name == "B":
                    at_lock.set()
                return lock.__enter__()

            def __exit__(self, *exc):
                return lock.__exit__(*exc)
        ops.resolution_lock = Observed()

        def call(name):
            try:
                results[name] = restore.resolve(ops, **self.entry(out), position=self.pending_position,
                                                choice="reissue", request_id="r-overlap")
            except Exception as e:           # recorded, then asserted absent
                errors.append((name, e))

        def paused(*a):
            state["n"] += 1
            if state["n"] == 1:              # A has classified N as absent: B arrives meanwhile
                b = threading.Thread(target=call, args=("B",), name="B")
                b.start()
                self.assertTrue(at_lock.wait(10), "B never reached the resolution lock")
                b.join(0.5)
                state["b_waiting"] = b.is_alive()     # B is held at the lock while A is paused
                state["b"] = b
            return real(*a)
        with mock.patch.object(restore, "_reissue", side_effect=paused):
            call("A")
            state["b"].join(30)
        self.assertTrue(state["b_waiting"], "B was not held while A delivered N")
        self.assertFalse(state["b"].is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(results["A"]["reissue"].result_id, results["B"]["reissue"].result_id)
        self.assertEqual(results["B"]["reissue"].outcome, "committed")
        n = [e.body for e in log.entries() if e.body["kind"] == "permission_revision"][-1]
        self.assertEqual(log.resolved()[n["position"]].body["kind"], "commit")

    def test_r6r03_a_resolution_restored_as_a_receipt_retries_without_its_result(self):
        first = self.restore(self.path, surviving=self.surviving, in_place=True)
        c1, kms1, log1, ops1 = self.opened(first)
        restore.resolve(ops1, **self.entry(first), position=self.pending_position, choice="reissue",
                        request_id="r-receipt")
        later_log = log1.local.raw()
        c1.close()
        # The archive predates the resolution; the surviving log holds R, its disposition and N.
        second = self.restore(self.path, surviving=later_log, in_place=True)
        self.assertEqual(second["unresolved_entries"], [])
        c2, kms2, log2, ops2 = self.opened(second)
        r = restore.resolve(ops2, **self.entry(second), position=self.pending_position, choice="reissue",
                            request_id="r-receipt")
        self.assertEqual(r["resolution"].result["result_missing_since_restore"], second["restore_id"])
        self.assertEqual(r["reissue"].outcome, "committed")
        self.assertEqual(r["reissue"].result["result_missing_since_restore"], second["restore_id"])

    def test_r6r04_a_committed_row_without_a_handler_refuses_the_restore(self):
        binding = {"principal": self.owner, "request_ref": "c" * 64, "request_digest": "d" * 64}
        raw = self.surviving
        chain = rl.authenticated_prefix(LOG_KEY, rl.read_frames(raw)[0])
        e = rl.frame(LOG_KEY, {"kind": "tombstone", "request_binding": binding, "allocated_ids": [],
                               "needed_refs": [], "replayable_state": {"scope_id": self.scope},
                               "preconditions": {}, "result_scope": self.scope, "result_id": new_id(),
                               "position": len(chain) + 1, "previous_digest": chain[-1].digest,
                               "time": "2026-11-19T00:00:00+00:00"})
        position = len(chain) + 1

        def plant(point):                  # the restored state holds E's committed row (as archived)
            if point != "restore.after_proof":
                return
            rid = new_id()
            with psycopg.connect(admin, autocommit=True) as conn:
                conn.execute("INSERT INTO canonical.result_record (result_id, tenant_id, commit_position,"
                             " committed_at, operation, outcome, sealed) VALUES (%s, %s, 1, now(), 'tombstone',"
                             " 'committed', NULL)", (rid, self.tenant))
                conn.execute("INSERT INTO canonical.idempotency (tenant_id, principal, request_ref, commit_position,"
                             " committed_at, operation, request_digest, outcome, result_ref, log_position)"
                             " VALUES (%s, %s, %s, 1, now(), 'tombstone', %s, 'committed', %s, %s)",
                             (self.tenant, self.owner, b"c" * 32, b"d" * 32, rid, position))
        admin, core, data = self.fresh()
        path = os.path.join(self.dir("planted"), "local.log")
        with open(path, "wb") as f:
            f.write(raw + e.framed)
        with self.assertRaises(UpmsError) as ex:
            restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                          pg_bin=PG_BIN, confirm=lambda info: True, credentials=self.places(), surviving_log=path,
                          surviving_log_in_place=True, hook=plant)
        self.assertEqual(ex.exception.fields["reason"], "replay_cannot_apply")


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class Containment(RestoreCase):
    """BK-4 in part: who is served while a scope is contained, and the restore review (§14.6)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.before_session = sessions.session_open(
            cls.committer, owner=cls.owner, transmitter=cls.ids["services"]["mcp"], request_id=new_id(),
            integration_name="codex", integration_build="t", binding="conservative").result["session_id"]
        cls.keyed = sessions.session_open(
            cls.committer, owner=cls.owner, transmitter=cls.ids["services"]["mcp"], request_id=new_id(),
            integration_name="codex", integration_build="t", binding="per_session",
            session_key="stable-key-K").result["session_id"]
        cls.path = cls.archive_cls()
        cls.note = cls.sql_cls("SELECT revision_id FROM canonical.event WHERE tenant_id = %s LIMIT 1",
                               (cls.tenant,))[0][0]

    @classmethod
    def sql_cls(cls, query, params=()):
        with psycopg.connect(cls.super_dsn, autocommit=True) as conn:
            return conn.execute(query, params).fetchall()

    def session(self, c) -> str:
        return sessions.session_open(c, owner=self.owner, transmitter=self.ids["services"]["mcp"],
                                     request_id=new_id(), integration_name="codex", integration_build="t",
                                     binding="conservative").result["session_id"]

    def refusal(self, conn, caller, rev) -> str:
        try:
            authz.require(conn, caller, rev, "r")
        except UpmsError as e:
            return e.code
        return "served"

    def test_who_is_served_and_the_review(self):
        out = self.restore(self.path)
        rid = out["restore_id"]
        c, kms, log, ops = self.opened(out)
        conn = c._connection()
        during = self.session(c)
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner), self.note), "served")       # direct entry
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, during), self.note), "scope_contained")
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, during), new_id()),
                         "not_found_or_unauthorized")    # an absent identity: indistinguishable
        # Every session that existed before the restore is ended.
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, self.before_session), self.note),
                         "not_found_or_unauthorized")
        items = restore.review_items(conn, self.ids["scope"])
        self.assertEqual(items["restore_id"], rid)
        self.assertIn("may be missing", items["warning"])
        r = restore.review(ops, **self.entry(out), scope_id=self.ids["scope"], restore_id=rid,
                           eligible_processors=items["eligible_processors"],
                           entries=items["permission_entries"], default_session_grant=items["default_session_grant"])
        self.assertEqual(r.outcome, "committed", r.result)
        self.assertIsNone(conn.execute("SELECT containment FROM canonical.scope WHERE scope_id = %s",
                                       (self.ids["scope"],)).fetchone()[0])
        refs = conn.execute("SELECT restore_ref FROM canonical.scope_config WHERE scope_id = %s"
                            " ORDER BY revision_no DESC LIMIT 1", (self.ids["scope"],)).fetchone()
        self.assertEqual(refs[0], rid)
        # A session from before the review keeps getting scope_contained; a later one is served.
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, during), self.note), "scope_contained")
        after = self.session(c)
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, after), self.note), "served")
        self.assertEqual([e.body["kind"] for e in log.entries()][-1], "commit")
        self.assertIn("restore_review", [e.body["kind"] for e in log.entries()])

    def test_an_agent_session_cannot_review(self):
        out = self.restore(self.path)
        c, kms, log, ops = self.opened(out)
        items = restore.review_items(c._connection(), self.ids["scope"])
        r = ops.run(principal=self.ids["services"]["mcp"], request_id=new_id(), operation="restore_review",
                    args={"scope_id": self.ids["scope"], "restore_id": out["restore_id"],
                          "eligible_processors": items["eligible_processors"],
                          "entries": items["permission_entries"],
                          "default_session_grant": items["default_session_grant"]})
        self.assertEqual(r.outcome, "void")
        self.assertIn(r.result["error"], ("forbidden", "not_found_or_unauthorized"))

    def test_r04_a_review_refuses_content_and_mistyped_grants_before_logging(self):
        out = self.restore(self.path)
        c, kms, log, ops = self.opened(out)
        head = log.head
        base = restore.review_items(c._connection(), self.ids["scope"])
        for grant, procs in (({"read": "false", "notes": "private payload text"}, base["eligible_processors"]),
                             ({**base["default_session_grant"], "read": "false"}, base["eligible_processors"]),
                             ({**base["default_session_grant"], "extra": True}, base["eligible_processors"]),
                             (base["default_session_grant"], ["some.other.processor"])):
            r = restore.review(ops, **self.entry(out), scope_id=self.ids["scope"], restore_id=out["restore_id"],
                               eligible_processors=procs, entries=base["permission_entries"],
                               default_session_grant=grant, request_id=new_id())
            self.assertEqual(r.outcome, "void")
            self.assertEqual(r.result["error"], "plan_invalid")
        self.assertEqual(log.head, head)
        self.assertNotIn(b"private payload text", log.local.raw())

    def test_r05_a_stable_session_key_reconnects_after_its_session_was_ended(self):
        out = self.restore(self.path)
        c, kms, log, ops = self.opened(out)
        r = sessions.session_open(c, owner=self.owner, transmitter=self.ids["services"]["mcp"], request_id=new_id(),
                                  integration_name="codex", integration_build="t", binding="per_session",
                                  session_key="stable-key-K")
        self.assertEqual(r.outcome, "committed", r.result)
        self.assertFalse(r.result["resumed"])
        self.assertNotEqual(r.result["session_id"], self.keyed)
        again = sessions.session_open(c, owner=self.owner, transmitter=self.ids["services"]["mcp"],
                                      request_id=new_id(), integration_name="codex", integration_build="t",
                                      binding="per_session", session_key="stable-key-K")
        self.assertEqual(again.result["session_id"], r.result["session_id"])   # the new one resumes

    def test_r07_containment_is_not_disclosed_to_a_write_only_session(self):
        out = self.restore(self.path)
        c, kms, log, ops = self.opened(out)
        s = self.session(c)
        with psycopg.connect(out["admin"], autocommit=True) as conn:   # a grant without read
            conn.execute("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                         " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                         " SELECT scope_id, revision_no + 1, tenant_id, commit_position, committed_at,"
                         " eligible_processors, narrative_language, quota_bytes,"
                         " default_session_grant || '{\"read\": false}'::jsonb FROM canonical.scope_config"
                         " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (self.ids["scope"],))
        conn = c._connection()
        codes = []
        for scope in (self.ids["scope"], new_id()):
            try:
                authz.require_scope(conn, authz.Caller(self.owner, s), scope, "w")
                codes.append("served")
            except UpmsError as e:
                codes.append(e.code)
        self.assertEqual(codes, ["not_found_or_unauthorized", "not_found_or_unauthorized"])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ReplayDecisions(RestoreCase):
    """BK-10 (a) and an undecided prefix: a void decided after the archive, and an entry committed
    at the cut whose decision the archive's log does not hold (§14.4 step 3, §14.5 step 4)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        scope = cls.ids["scope"]
        cur = cls.current(scope)
        # A crash after the canonical commit and before the commit decision (RL-1 (g)).
        cls.undecided_rid = new_id()
        real = cls.ops._decide
        state = {"n": 0}

        def crash_once(entry, result, request_id):
            if state["n"] == 0 and entry["kind"] == "permission_revision":
                state["n"] = 1
                raise Crash("before_decision")
            return real(entry, result, request_id)
        with mock.patch.object(cls.ops, "_decide", side_effect=crash_once):
            try:
                cls.ops.run(principal=cls.owner, request_id=cls.undecided_rid, operation="permission_revision",
                            args=perm_args(scope, cur, "r---"))
            except Crash:
                pass
        cls.undecided_position = cls.log.head
        out = cls.writer(cls, prefix_deadline_s=0.2).run()      # the prefix cannot close: undecided
        assert [o.state for o in out] == ["current"], out
        cls.path = os.path.join(cls.target["locator"]["path"], out[0].name)
        # After the archive: an entry appended, then voided at step 3 because the revision it
        # expected changed in between (a revision written directly stands in for that change).
        cur = cls.current(scope)
        cls.void_rid = new_id()
        with mock.patch.object(cls.committer, "commit_bound", side_effect=Crash("before_commit")):
            try:
                cls.ops.run(principal=cls.owner, request_id=cls.void_rid, operation="permission_revision",
                            args=perm_args(scope, cur, "rw--"))
            except Crash:
                pass
        cls.void_position = cls.log.head
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            c.execute("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id, commit_position,"
                      " committed_at, entries) SELECT scope_id, revision_no + 1, tenant_id, commit_position,"
                      " committed_at, entries FROM canonical.permission_revision WHERE scope_id = %s"
                      " AND revision_no = %s", (scope, cur))
        decided = cls.ops.resolve_unresolved()
        assert (cls.void_position, "void") in decided, decided
        cls.surviving = cls.local_log.raw()

    @classmethod
    def current(cls, scope):
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            return c.execute("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                             (scope,)).fetchone()[0]

    def test_an_entry_committed_at_the_cut_without_its_decision_is_decided_by_its_row(self):
        v = self.validated(self.path)
        self.assertEqual(v.manifest["closure"], {"closure": "undecided", "positions": [self.undecided_position]})
        out = self.restore(self.path)
        self.assertEqual(out["state"], "open")
        self.assertEqual(out["unresolved_entries"], [])
        c, kms, log, ops = self.opened(out)
        decisions = [e.body for e in log.entries() if e.body.get("decides") == self.undecided_position]
        self.assertEqual([d["kind"] for d in decisions], ["commit"])

    def test_a_void_decided_after_the_archive_is_not_applied_and_its_receipt_returns(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        self.assertEqual(out["proof"], "proven")
        self.assertEqual(out["unresolved_entries"], [])
        rows = self.q(out["core"], "SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                      (self.void_position,))
        self.assertEqual(rows, [("void",)])
        rights = {e["who"]: e["rights"] for e in self.q(
            out["core"], "SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                         " ORDER BY revision_no DESC LIMIT 1", (self.ids["scope"],))[0][0]}
        self.assertNotEqual(rights["other"], "rw--")            # the voided revision was never applied
        c, kms, log, ops = self.opened(out)
        cur = self.current(self.ids["scope"]) - 1               # the revision the request expected
        r = ops.run(principal=self.owner, request_id=self.void_rid, operation="permission_revision",
                    args=perm_args(self.ids["scope"], cur, "rw--"))
        self.assertEqual(r.outcome, "void")
        self.assertEqual(r.result["error"], "revision_conflict")
        self.assertEqual(r.result["result_missing_since_restore"], out["restore_id"])



@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class InventoryUnresolved(RestoreCase):
    """F-R6S-02: a backup run while an inventory transition is restore-unresolved."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.path = cls.archive_cls()
        real = cls.committer.commit_bound

        def crash(**kw):
            if kw["operation"] == "archive_copy":
                raise Crash("before_commit")
            return real(**kw)
        with mock.patch.object(cls.committer, "commit_bound", side_effect=crash):
            try:
                cls.writer(cls).run()
            except Crash:
                pass
        cls.position = cls.log.head
        cls.surviving = cls.local_log.raw()

    def test_no_backup_run_touches_targets_or_copies_while_a_transition_is_unresolved(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        self.assertIn(self.position, ops.unresolved)
        listing = sorted(os.listdir(self.target["locator"]["path"]))
        rows = self.q(out["core"], "SELECT backup_id, state, attempt FROM canonical.backup_inventory ORDER BY backup_id")
        head = log.head
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        staging = os.path.join(out["data"], "staging")
        os.mkdir(staging, 0o700)
        w = backup.Writer(ops=ops, store=store, kms=kms, log_key=LOG_KEY, instance=self.instance,
                          data_dir=out["data"], staging_root=staging, pg_bin=PG_BIN,
                          recovery_principal=self.recovery, prefix_deadline_s=0.5)
        with self.assertRaises(UpmsError) as e:
            w.run()
        self.assertEqual(e.exception.code, "restore_unresolved")
        self.assertEqual(sorted(os.listdir(self.target["locator"]["path"])), listing)
        self.assertEqual(self.q(out["core"], "SELECT backup_id, state, attempt FROM canonical.backup_inventory"
                                             " ORDER BY backup_id"), rows)
        self.assertEqual(log.head, head)
