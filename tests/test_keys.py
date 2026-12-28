"""Scope-key rotation and destruction, increment 7 (D4 0.51 §15, §5.2; R11; evidence 1.53 BK-1's rotation,
KMS-1 in the parts this increment builds, and profile 0.60 §6 P-8's scope-key operations)."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

import psycopg

from psycopg.types.range import Range

from upms import archive, crypto, keys, restore
from upms.capture import capture_direct, parse_payload_ref
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore

from .key_cache_build import snapshot
from .base import TenantCase, second_tenant
from .test_backup import MARKER, PG_BIN
from .test_restore import RestoreCase


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ScopeKeys(RestoreCase):
    """One tenant with archives enabled on one single-copy target, so each archive written replaces
    and removes the one before it; each test rotates the scope's key forward from where the last left it."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.target = {"target_id": new_id(), "class": "local", "policy": "single",
                      "locator": {"path": os.path.join(cls.tmp, "single")}}
        os.mkdir(cls.target["locator"]["path"], 0o700)
        cls.kit = cls.enable_cls([cls.target])

    def scope(self) -> str:
        return self.ids["scope"]

    def note(self, text: str = "rotation note", request_id: str | None = None) -> str:
        r = capture_direct(self.committer, self.store, principal=self.owner, request_id=request_id or new_id(),
                           scope=self.scope(), text=f"{MARKER} {text}".encode())
        self.assertEqual(r.outcome, "committed", r.result)
        return r.result["revision_id"]

    def current_ref(self) -> str:
        return self.sql("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s", (self.scope(),))[0][0]

    def inventory(self) -> list[tuple]:
        return self.sql("SELECT key_id, key_version, subject_ref, wrapped_key, scope_key_ref, copies"
                        " FROM canonical.key_inventory WHERE tenant_id = %s ORDER BY key_id", (self.tenant,))

    def test_a_retired_version_stays_while_a_copy_on_the_secondary_node_may_hold_it(self):
        self.note("held by a physical base")
        old = self.current_ref()
        copies = {kind: new_id() for kind in ("base", "key_inventory_snapshot")}

        def write(txn):
            for kind, copy in copies.items():
                txn.insert("backup_inventory", {
                    "backup_id": copy, "kind": kind, "location": f"fixture/{kind}.age", "target": "secondary",
                    "state": "current", "covered_positions": Range(txn.position, txn.position + 1), "may_exist": True,
                    "state_at": txn.committed_at, "current_at": txn.committed_at, "cut_at": txn.committed_at,
                    "key_rewrite_position": txn.position})
        self.committer.internal(write)
        keys.rotate_scope_key(self.committer, self.scope())
        for copy in copies.values():                    # until the last of them has its exit
            out = keys.destroy_scope_key(self.committer, old)
            self.assertEqual(out["state"], "retired")
            self.assertIn("physical_copies", out["deferred"])
            keys.reclaim_scope_wrappers(self.committer)
            self.assertTrue(self.kms.has_scope_key(old))
            self.sql("UPDATE canonical.backup_inventory SET may_exist = false, state = 'removed',"
                     " exit_basis = 'verified_removal' WHERE backup_id = %s", (copy,))
        # An archive that another test of this class left can still hold it.
        self.assertNotIn("physical_copies", keys.destroy_scope_key(self.committer, old).get("deferred", []))

    def decrypt_all(self, dsn: str, committer, store: ObjectStore) -> int:
        """Every event payload opens under its data key, unwrapped through the committer."""
        n = 0
        for rev, ref in self.q(dsn, "SELECT revision_id, payload_ref FROM canonical.event WHERE tenant_id = %s",
                               (self.tenant,)):
            unit, digest, _ = parse_payload_ref(ref)
            key_id, ver, wrapped, sref = self.q(dsn, "SELECT key_id, key_version, wrapped_key, scope_key_ref"
                                                " FROM canonical.key_inventory WHERE subject_ref = %s"
                                                " AND key_kind = 'unit_data'", (unit,))[0]
            committer.key_cache = crypto.KeyCache()      # unwrap through the KMS, not a cached copy
            key = committer.unwrap(key_id, ver, unit, bytes(wrapped), sref)
            self.assertIn(MARKER.encode(), crypto.open_sealed(key, self.tenant, unit, "payload",
                                                              store.get(unit, digest)))
            n += 1
        return n

    def retire_archives(self):
        """Make every earlier archive copy exit: the single-copy target replaces and removes it."""
        out = self.writer().run()
        self.assertEqual([o.state for o in out], ["current"])
        return out[0]

    def path_of(self, copy) -> str:
        return os.path.join(self.target["locator"]["path"], copy.name)

    # ---------------------------------------------------------------- the version record

    def test_every_scope_has_its_version_one(self):
        rows = keys.versions(psycopg.connect(self.core_dsn, autocommit=True), self.tenant)
        self.assertTrue(rows)
        live = [r for r in rows if r["state"] == "live"]
        self.assertEqual(len(live), 1)
        self.assertEqual(live[0]["scope_key_ref"], self.current_ref())

    # ---------------------------------------------------------------- rotation

    def test_rotation_rewraps_every_key_version_and_every_payload_still_opens(self):
        for i in range(3):
            self.note(f"before {i}")
        old = self.current_ref()
        before = {r[0]: r for r in self.inventory()}
        out = keys.rotate_scope_key(self.committer, self.scope())
        self.assertEqual(out["retired"], old)
        new = out["live"]
        self.assertNotEqual(new, old)
        self.assertEqual(self.current_ref(), new)
        after = {r[0]: r for r in self.inventory()}
        self.assertEqual(set(after), set(before))
        self.assertEqual(out["rewrapped"], sum(1 for r in before.values() if r[4] == old))
        for kid, row in after.items():
            self.assertEqual(row[4], new, kid)                          # nothing cites the old version
            self.assertNotEqual(bytes(row[3]), bytes(before[kid][3]))  # a new wrapped form
            kms_entries = [e for e in row[5] if e.get("wrapper") == "kms"]
            self.assertEqual(kms_entries[-1], {"wrapper": "kms", "identity": new, "since": out["position"]})
            self.assertTrue(any(e["identity"] == old and e.get("until") == out["position"] for e in kms_entries))
        vs = {v["scope_key_ref"]: v for v in keys.versions(psycopg.connect(self.core_dsn, autocommit=True),
                                                           self.tenant, self.scope())}
        self.assertEqual((vs[old]["state"], vs[old]["retired_position"]), ("retired", out["position"]))
        self.assertEqual((vs[new]["state"], vs[new]["version"]), ("live", vs[old]["version"] + 1))
        self.assertGreater(self.decrypt_all(self.super_dsn, self.committer, self.store), 0)
        # A capture after the rotation wraps under the new version.
        rev = self.note("after")
        self.assertEqual(self.sql("SELECT scope_key_ref FROM canonical.key_inventory WHERE subject_ref = %s",
                                  (rev,))[0][0], new)

    def test_a_capture_wrapped_before_a_rotation_commits_under_the_new_version(self):
        old = self.current_ref()
        real = self.kms.wrap
        rotated: dict = {}

        def wrap(ref, key, context):
            out = real(ref, key, context)
            if not rotated and ref == old:
                rotated.update(keys.rotate_scope_key(self.committer, self.scope()))   # between wrap and commit
            return out

        with mock.patch.object(self.kms, "wrap", side_effect=wrap):
            rev = self.note("raced")
        self.assertTrue(rotated)
        self.assertEqual(self.sql("SELECT scope_key_ref FROM canonical.key_inventory WHERE subject_ref = %s",
                                  (rev,))[0][0], rotated["live"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.key_inventory WHERE scope_key_ref = %s",
                                  (old,))[0][0], 0)
        self.assertGreater(self.decrypt_all(self.super_dsn, self.committer, self.store), 0)

    def test_p37_a_capture_whose_scope_key_is_destroyed_before_its_commit_can_be_sent_again(self):
        """F-B19-02: the capture let its key go before the file was staged, and asks for it at the commit."""
        old, real, rotated = self.current_ref(), self.kms.wrap, []

        def wrap(ref, key, context):
            out = real(ref, key, context)
            if not rotated and ref == old:
                rotated.append(keys.rotate_scope_key(self.committer, self.scope()))
                self.kms.destroy_scope_key(old)
            return out

        with mock.patch.object(self.kms, "wrap", side_effect=wrap):
            with self.assertRaises(Exception) as refused:
                self.note("raced", request_id=(request := new_id()))
            self.assertEqual((getattr(refused.exception, "code", None), getattr(refused.exception, "fields", None)),
                             ("payload_unavailable", {"reason": "key"}))
            self.note("raced", request_id=request)
        self.assertGreater(self.decrypt_all(self.super_dsn, self.committer, self.store), 0)

    def test_rotation_with_the_kms_unavailable_changes_nothing(self):
        self.note()
        state = (self.current_ref(), self.inventory(),
                 self.sql("SELECT * FROM canonical.scope_key_version ORDER BY scope_key_ref"))
        self.kms.available = False
        try:
            with self.assertRaises(crypto.KmsUnavailable):
                keys.rotate_scope_key(self.committer, self.scope())
        finally:
            self.kms.available = True
        self.assertEqual((self.current_ref(), self.inventory(),
                          self.sql("SELECT * FROM canonical.scope_key_version ORDER BY scope_key_ref")), state)
        # Unavailable during the rewrap: no key or scope changes; the candidate is abandoned and is
        # not in the KMS.
        with mock.patch.object(self.kms, "unwrap", side_effect=crypto.KmsUnavailable("x")):
            with self.assertRaises(crypto.KmsUnavailable):
                keys.rotate_scope_key(self.committer, self.scope())
        self.assertEqual((self.current_ref(), self.inventory()), state[:2])
        added = [v for v in self.versions() if v["scope_key_ref"] not in {r[0] for r in state[2]}]
        self.assertEqual([v["state"] for v in added], ["abandoned"])
        self.assertFalse(self.kms.has_scope_key(added[0]["scope_key_ref"]))

    def versions(self) -> list[dict]:
        with psycopg.connect(self.core_dsn, autocommit=True) as c:
            return keys.versions(c, self.tenant, self.scope())

    def copies_of(self, rev: str, **kw) -> list[dict]:
        kid, ver = self.sql("SELECT key_id, key_version FROM canonical.key_inventory WHERE subject_ref = %s",
                            (rev,))[0]
        with psycopg.connect(self.core_dsn, autocommit=True) as c:
            return keys.inventory_copies(c, self.tenant, kid, ver, **kw)

    def test_an_aborted_rotation_leaves_no_usable_candidate_and_lists_it(self):
        revs = [self.note(f"abort {i}") for i in range(3)]
        old, inv = self.current_ref(), self.inventory()
        before = {v["scope_key_ref"] for v in self.versions()}
        calls: list[str] = []

        def hook(point):
            calls.append(point)
            raise RuntimeError("stopped after the first rewrite")     # a row was rewritten, then aborted

        with self.assertRaises(RuntimeError):
            keys.rotate_scope_key(self.committer, self.scope(), hook=hook)
        self.assertEqual(calls, ["rotation.after_update"])
        self.assertEqual((self.current_ref(), self.inventory()), (old, inv))
        cand = [v for v in self.versions() if v["scope_key_ref"] not in before]
        self.assertEqual([v["state"] for v in cand], ["abandoned"])
        ref = cand[0]["scope_key_ref"]
        self.assertFalse(self.kms.has_scope_key(ref))     # the aborted forms can no longer be unwrapped
        listed = [x for x in self.copies_of(revs[0], kms=self.kms) if x["kind"] == "candidate"]
        self.assertEqual(listed, [{"kind": "candidate", "identity": ref, "state": "abandoned", "recoverable": False}])
        self.assertEqual(keys.complete_destructions(self.committer), [])
        self.assertGreater(self.decrypt_all(self.super_dsn, self.committer, self.store), 0)
        out = keys.rotate_scope_key(self.committer, self.scope())          # a later rotation succeeds
        self.assertEqual(out["version"], cand[0]["version"] + 1)

    def test_a_candidate_left_pending_is_listed_refused_and_completed(self):
        rev = self.note("pending")
        before = {v["scope_key_ref"] for v in self.versions()}
        # The rotation fails and so does its abandonment (its session lost, say).
        with mock.patch.object(keys, "_abandon", side_effect=RuntimeError("lost")), \
                mock.patch.object(self.kms, "unwrap", side_effect=crypto.KmsUnavailable("x")):
            with self.assertRaises(crypto.KmsUnavailable):
                keys.rotate_scope_key(self.committer, self.scope())
        cand = [v for v in self.versions() if v["scope_key_ref"] not in before]
        self.assertEqual([v["state"] for v in cand], ["pending"])
        ref = cand[0]["scope_key_ref"]
        self.assertTrue(self.kms.has_scope_key(ref))
        self.assertIn({"kind": "candidate", "identity": ref, "state": "pending", "recoverable": True},
                      self.copies_of(rev, kms=self.kms))
        self.assertIn("rotation_pending", keys.destroy_scope_key(self.committer, ref)["deferred"])
        with self.assertRaises(UpmsError) as e:
            keys.rotate_scope_key(self.committer, self.scope())
        self.assertEqual(e.exception.fields.get("reason"), "rotation_pending")
        self.assertEqual(keys.complete_destructions(self.committer), [ref])
        self.assertEqual({v["scope_key_ref"]: v["state"] for v in self.versions()}[ref], "abandoned")
        self.assertFalse(self.kms.has_scope_key(ref))
        self.assertNotEqual(keys.rotate_scope_key(self.committer, self.scope())["live"], ref)

    def test_rotation_of_an_unknown_scope_is_refused(self):
        with self.assertRaises(UpmsError) as e:
            keys.rotate_scope_key(self.committer, new_id())
        self.assertEqual(e.exception.code, "not_found_or_unauthorized")

    def test_p37r2_a_store_that_cannot_be_read_or_written_is_unavailable_and_an_absent_key_is_not(self):
        """D4 §15, core §13 (F-B26-01): every failure of the store is one typed error at its boundary."""
        root = tempfile.mkdtemp(prefix="store")
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        store = crypto.LocalKeyStore(os.path.join(root, "kms.json"))
        ref = store.create_scope_key()
        store.put_secret("a/secret", b"s")
        wrapped = store.wrap(ref, b"k" * 32, b"context")
        with open(store._path) as f:
            good = json.load(f)
        reads = {"wrap": lambda: store.wrap(ref, b"k" * 32, b"context"), "unwrap": lambda: store.unwrap(ref, wrapped, b"context"),
                 "export": lambda: store.export_scope_keys([ref])}
        whole = {**reads, "has": lambda: store.has_scope_key(ref), "secret": lambda: store.get_secret("a/secret"),
                 "create": store.create_scope_key,
                 "destroy": lambda: store.destroy_scope_key(ref), "put": lambda: store.put_secret("b/secret", b"s"),
                 "import": lambda: store.import_scope_keys({ref: "00" * 32})}

        def unavailable(act):
            with self.assertRaises(UpmsError) as caught:
                act()
            self.assertIsInstance(caught.exception, crypto.KmsUnavailable)
            self.assertEqual(caught.exception.to_dict(), {"error": "payload_unavailable", "reason": "kms"})

        damaged = [(None, whole), ("", whole), ("{", whole), ("[]", whole), ("[" * 100000, whole)]
        damaged += [(json.dumps({**good, ref: value}), reads) for value in (None, 5, "xyz", "00" * 5)]
        for content, calls in damaged:
            for name, act in calls.items():
                with self.subTest(name, content=content and content[:80]):
                    os.unlink(store._path)
                    if content is not None:
                        with open(store._path, "w") as f:
                            f.write(content)
                    try:
                        unavailable(act)
                    finally:
                        with open(store._path, "w") as f:
                            json.dump(good, f)
        for name in ("create", "destroy", "put"):
            with self.subTest(name, content="full"), mock.patch.object(os, "replace", side_effect=OSError(28, "full")):
                unavailable(whole[name])
        self.assertEqual(store.unwrap(ref, wrapped, b"context"), b"k" * 32)
        with self.assertRaises(crypto.ScopeKeyAbsent) as absent:
            store.wrap(new_id(), b"k" * 32, b"context")
        self.assertEqual(absent.exception.to_dict(), {"error": "payload_unavailable", "reason": "key"})
        self.assertNotIsInstance(absent.exception, crypto.KmsUnavailable)

    # ---------------------------------------------------------------- destruction

    def test_destruction_waits_for_every_holder_then_removes_the_key(self):
        self.note("held")
        live = self.current_ref()
        out = keys.destroy_scope_key(self.committer, live)
        self.assertEqual(out["state"], "live")
        self.assertIn("live", out["deferred"])
        self.assertTrue(self.kms.has_scope_key(live))
        # An archive cut while the version is in use holds it.
        self.writer().run()
        r = keys.rotate_scope_key(self.committer, self.scope())
        old = r["retired"]
        out = keys.destroy_scope_key(self.committer, old)
        self.assertEqual(out["deferred"], ["archive_copies"])
        self.assertTrue(out["archive_copies"])
        self.assertTrue(self.kms.has_scope_key(old))
        # An archive cut after the rotation does not hold it, and it replaced the copy that did.
        self.retire_archives()
        out = keys.destroy_scope_key(self.committer, old)
        self.assertEqual((out["state"], out.get("kms_removed")), ("destroyed", True), out)
        self.assertFalse(self.kms.has_scope_key(old))
        self.assertEqual(self.sql("SELECT state, destroyed_position FROM canonical.scope_key_version"
                                  " WHERE scope_key_ref = %s", (old,))[0], ("destroyed", out["position"]))
        with self.assertRaises(crypto.ScopeKeyAbsent):
            self.kms.wrap(old, os.urandom(32), b"x")
        self.assertEqual(keys.destroy_scope_key(self.committer, old)["already"], True)
        self.assertGreater(self.decrypt_all(self.super_dsn, self.committer, self.store), 0)
        # A later archive verifies with every key it needs.
        later = self.retire_archives()
        report = archive.test_restore(self.validated(self.path_of(later)), scratch_conninfo=self.scratch_db(),
                                      pg_bin=PG_BIN)
        self.assertEqual(report["scope_keys_missing"], [])

    def test_destruction_is_deferred_while_a_key_version_is_wrapped_under_it(self):
        self.note()
        r = keys.rotate_scope_key(self.committer, self.scope())
        self.retire_archives()
        # A key version still wrapped under the retired version (a rotation that missed it).
        kid = self.inventory()[0][0]
        self.sql("UPDATE canonical.key_inventory SET scope_key_ref = %s WHERE key_id = %s", (r["retired"], kid))
        try:
            out = keys.destroy_scope_key(self.committer, r["retired"])
            self.assertIn("protects_key_versions", out["deferred"])
            self.assertTrue(self.kms.has_scope_key(r["retired"]))
        finally:
            self.sql("UPDATE canonical.key_inventory SET scope_key_ref = %s WHERE key_id = %s", (r["live"], kid))

    def test_destruction_is_deferred_while_an_archive_build_pins_the_keys(self):
        self.note()
        r = keys.rotate_scope_key(self.committer, self.scope())
        self.retire_archives()
        with mock.patch.object(archive, "pinned", return_value=True):
            out = keys.destroy_scope_key(self.committer, r["retired"])
        self.assertEqual(out["deferred"], ["archive_pin"])
        self.assertTrue(self.kms.has_scope_key(r["retired"]))

    def test_a_real_pin_defers_destruction_during_a_build(self):
        self.note()
        r = keys.rotate_scope_key(self.committer, self.scope())
        self.retire_archives()
        seen: dict = {}

        def hook(point):
            if point == "archive.after_snapshot" and not seen:
                seen.update(keys.destroy_scope_key(self.committer, r["retired"]))

        self.writer(hook=hook).run()
        self.assertEqual(seen["deferred"], ["archive_pin", "archive_staging"])

    def test_an_archive_between_its_build_and_its_publication_holds_the_version(self):
        from upms import backup
        rev = self.note("staging")
        keys.rotate_scope_key(self.committer, self.scope())
        self.retire_archives()                         # the target's copy is cut under this version
        held = keys.rotate_scope_key(self.committer, self.scope())["live"]  # in use by no archive yet
        seen: dict = {}
        real = backup.Writer.publish

        def publish(writer, built, t, tgt):
            if not seen:                               # built, not yet published (F-I7P-02)
                keys.rotate_scope_key(self.committer, self.scope())
                seen["destroy"] = keys.destroy_scope_key(self.committer, held)
                seen["copies"] = [x for x in self.copies_of(rev) if x["kind"] == "staging"]
                seen["cut"] = built.cut
            return real(writer, built, t, tgt)

        with mock.patch.object(backup.Writer, "publish", publish):
            copy = self.retire_archives()
        self.assertEqual(seen["destroy"]["deferred"], ["archive_staging"])
        self.assertEqual([x["cut"] for x in seen["copies"]], [seen["cut"]])
        self.assertEqual(self.sql("SELECT count(*) FROM upms_meta.archive_staging"), [(0,)])
        # Published, the copy itself holds the version.
        out = keys.destroy_scope_key(self.committer, held)
        self.assertEqual(out["deferred"], ["archive_copies"])
        self.assertIn(copy.name, {x.get("name") for x in self.copies_of(rev)})

    def crashed_staging(self, root: str) -> str:
        """What a writer killed after its build leaves: its staging directory and its record."""
        aid = archive.new_archive_id()
        path = os.path.join(os.path.realpath(root), aid)
        os.makedirs(path, 0o700)
        archive.backup_work.mark_directory(path, "archive")
        with open(os.path.join(path, "archive.age"), "wb") as f:
            f.write(b"staged key part")
        self.sql("INSERT INTO upms_meta.archive_staging (archive_id, tenant_id, staging_dir)"
                 " VALUES (%s, %s, %s)", (aid, self.tenant, path))
        return path

    def test_staging_a_crashed_writer_left_holds_until_the_next_run_clears_it(self):
        self.note("crashed staging")
        keys.rotate_scope_key(self.committer, self.scope())
        self.retire_archives()
        mid = keys.rotate_scope_key(self.committer, self.scope())["live"]
        keys.rotate_scope_key(self.committer, self.scope())    # mid: retired, cut into no archive
        left = self.crashed_staging(self.staging)
        self.assertEqual(keys.destroy_scope_key(self.committer, mid)["deferred"], ["archive_staging"])
        self.retire_archives()                                   # the next run clears it
        self.assertFalse(os.path.lexists(left))
        self.assertEqual(keys.destroy_scope_key(self.committer, mid)["state"], "destroyed")

    def test_unrecorded_backup_work_holds_scope_key_destruction(self):
        mid = keys.rotate_scope_key(self.committer, self.scope())["live"]
        keys.rotate_scope_key(self.committer, self.scope())
        work = os.path.join(os.path.realpath(self.tmp), "payload-repair-" + new_id())
        os.mkdir(work, 0o700)
        self.addCleanup(shutil.rmtree, work, ignore_errors=True)
        archive.backup_work.mark_directory(work, "restore")
        with open(os.path.join(work, "source.upmsarc"), "wb") as file:
            file.write(b"synthetic interrupted recovery download")
        with mock.patch.object(self.committer, "data_dir", self.tmp):
            self.assertEqual(keys.destroy_scope_key(self.committer, mid).get("deferred"), ["archive_staging"])
            archive.backup_work.remove_tree(work, "restore")
            self.assertEqual(keys.destroy_scope_key(self.committer, mid)["state"], "destroyed")

    def test_staging_left_under_another_staging_root_is_removed_before_its_record(self):
        # F-I7R-01: a successor writer with another admitted staging root.
        self.note("staging elsewhere")
        keys.rotate_scope_key(self.committer, self.scope())
        self.retire_archives()
        mid = keys.rotate_scope_key(self.committer, self.scope())["live"]
        keys.rotate_scope_key(self.committer, self.scope())
        left = self.crashed_staging(self.staging)
        other = os.path.join(self.tmp, "staging-other")
        os.makedirs(other, 0o700, exist_ok=True)
        out = self.writer(staging_root=other).run()
        self.assertEqual([o.state for o in out], ["current"])
        self.assertFalse(os.path.lexists(left))              # the record's own directory, removed
        self.assertEqual(self.sql("SELECT count(*) FROM upms_meta.archive_staging"), [(0,)])
        self.assertEqual(keys.destroy_scope_key(self.committer, mid)["state"], "destroyed")

    def test_staging_that_cannot_be_inspected_is_kept_and_refuses(self):
        # F-I7S-01: a permission error is not absence.
        self.note("staging out of reach")
        keys.rotate_scope_key(self.committer, self.scope())
        self.retire_archives()
        mid = keys.rotate_scope_key(self.committer, self.scope())["live"]
        keys.rotate_scope_key(self.committer, self.scope())
        locked = os.path.join(self.tmp, "staging-locked")
        os.makedirs(locked, 0o700, exist_ok=True)
        left = self.crashed_staging(locked)
        os.chmod(locked, 0)
        try:
            with self.assertRaises(UpmsError) as e:
                self.writer().run()
            self.assertEqual(e.exception.fields.get("detail"), "staging_not_cleared")
            self.assertEqual(self.sql("SELECT staging_dir FROM upms_meta.archive_staging"), [(left,)])
            self.assertEqual(keys.destroy_scope_key(self.committer, mid)["deferred"], ["archive_staging"])
        finally:
            os.chmod(locked, 0o700)
        self.assertTrue(os.path.lexists(left))
        self.retire_archives()                                  # access restored: cleared, then destroyed
        self.assertFalse(os.path.lexists(left))
        self.assertEqual(keys.destroy_scope_key(self.committer, mid)["state"], "destroyed")

    def test_a_writer_that_cannot_inspect_its_own_staging_keeps_its_record(self):
        # F-I7S-01, the writer's own final check.
        from upms import backup
        self.note("final check")
        real_publish, published = backup.Writer.publish, []

        def publish(writer, *a):
            published.append(True)
            return real_publish(writer, *a)

        def lstat(path, **options):
            if published and str(path).startswith(self.staging + os.sep):
                raise PermissionError("staging out of reach")
            return os.lstat(path, **options)

        with mock.patch.object(backup.Writer, "publish", publish), \
                mock.patch.object(backup, "os", SimpleNamespace(**{**vars(os), "lstat": lstat})):
            out = self.writer().run()
        self.assertEqual([o.state for o in out], ["current"])
        rows = self.sql("SELECT staging_dir FROM upms_meta.archive_staging")
        self.assertEqual(len(rows), 1)                  # kept, though its directory is in fact gone
        self.assertFalse(os.path.lexists(rows[0][0]))
        self.retire_archives()                          # the next run confirms it gone and clears it
        self.assertEqual(self.sql("SELECT count(*) FROM upms_meta.archive_staging"), [(0,)])

    def test_an_interrupted_removal_completes_later(self):
        self.note()
        r = keys.rotate_scope_key(self.committer, self.scope())
        self.retire_archives()
        with mock.patch.object(self.kms, "destroy_scope_key", side_effect=crypto.KmsUnavailable("x")):
            out = keys.destroy_scope_key(self.committer, r["retired"])
        self.assertEqual((out["state"], out["kms_removed"]), ("destroyed", False))
        self.assertTrue(self.kms.has_scope_key(r["retired"]))
        self.assertEqual(keys.complete_destructions(self.committer), [r["retired"]])
        self.assertFalse(self.kms.has_scope_key(r["retired"]))
        self.assertEqual(keys.complete_destructions(self.committer), [])

    def test_destroying_a_named_secret_is_refused(self):
        with self.assertRaises(ValueError):
            self.kms.destroy_scope_key("upms/server_key")
        self.assertIsNotNone(self.kms.get_secret("upms/server_key"))

    def test_destroying_an_unknown_version_is_refused(self):
        with self.assertRaises(UpmsError) as e:
            keys.destroy_scope_key(self.committer, new_id())
        self.assertEqual(e.exception.code, "not_found_or_unauthorized")

    # ---------------------------------------------------------------- unavailable KMS (KMS-1 in part)

    def test_reads_are_denied_while_the_kms_is_down_and_barriers_still_commit(self):
        from upms import release
        self.note("down")
        self.committer.key_cache = crypto.KeyCache()
        row = self.inventory()[0]
        self.kms.available = False
        try:
            with self.assertRaises(UpmsError) as e:
                self.committer.unwrap(row[0], row[1], row[2], bytes(row[3]), row[4])
            self.assertEqual((e.exception.code, e.exception.fields), ("payload_unavailable", {"reason": "kms"}))
            held = release.hold(self.committer, scopes=[self.scope()], connection_id="c", process_id="p")
            before = self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s", (self.scope(),))[0][0]
            fenced = release._internal(self.committer, lambda t: release.fence(t, [self.scope()])).fenced
            self.assertIn(held.right_id, fenced)
            self.assertEqual(self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s",
                                      (self.scope(),))[0][0], before + 1)
            self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s",
                                      (held.right_id,))[0][0], "fenced")
        finally:
            self.kms.available = True

    # ---------------------------------------------------------------- the inventory's copies

    def test_copies_list_every_wrapped_form_the_cache_and_each_archive(self):
        rev = self.note("copies")
        kid, ver = self.sql("SELECT key_id, key_version FROM canonical.key_inventory WHERE subject_ref = %s",
                            (rev,))[0]
        first = self.current_ref()
        a1 = self.retire_archives()
        r = keys.rotate_scope_key(self.committer, self.scope())
        with psycopg.connect(self.core_dsn, autocommit=True) as c:
            before = {x["name"]: x for x in keys.inventory_copies(c, self.tenant, kid, ver) if x["kind"] == "archive"}
        self.assertEqual(before[a1.name]["wrapper"], first)           # cut before the rotation
        a2 = self.retire_archives()                                    # replaces a1
        cache = crypto.KeyCache()
        self.committer.key_cache = cache
        row = self.sql("SELECT wrapped_key, scope_key_ref FROM canonical.key_inventory WHERE key_id = %s", (kid,))[0]
        self.committer.unwrap(kid, ver, rev, bytes(row[0]), row[1])
        with psycopg.connect(self.core_dsn, autocommit=True) as c:
            copies = keys.inventory_copies(c, self.tenant, kid, ver)
        wrapped = [x for x in copies if x["kind"] == "wrapped"]
        self.assertEqual([(w["identity"], w["current"]) for w in wrapped], [(first, False), (r["live"], True)])
        self.assertEqual([(item["kind"], item["key_id"], item["version"])
                          for item in snapshot(cache, {(kid, ver): "unit_data"})], [("unit_data", kid, ver)])
        self.assertEqual([w["wrapper_state"] for w in wrapped], ["retired", "live"])
        by_name = {x["name"]: x for x in copies if x["kind"] == "archive"}
        self.assertNotIn(a1.name, by_name)                             # removed: it may no longer exist
        self.assertEqual(by_name[a2.name]["wrapper"], r["live"])
        # No copy of a key version is listed in an archive cut before it existed.
        with psycopg.connect(self.core_dsn, autocommit=True) as c:
            later = self.note("later")
            kid2, ver2 = self.sql("SELECT key_id, key_version FROM canonical.key_inventory WHERE subject_ref = %s",
                                  (later,))[0]
            self.assertNotIn(a2.name, {x.get("name") for x in keys.inventory_copies(c, self.tenant, kid2, ver2)})

    def test_an_expired_cached_copy_is_listed_until_removed(self):
        rev = self.note("expired")
        now = [1000.0]
        cache = crypto.KeyCache(clock=lambda: now[0])
        self.committer.key_cache = cache
        kid, ver, wrapped, sref = self.sql("SELECT key_id, key_version, wrapped_key, scope_key_ref"
                                           " FROM canonical.key_inventory WHERE subject_ref = %s", (rev,))[0]
        self.committer.unwrap(kid, ver, rev, bytes(wrapped), sref)
        now[0] += crypto.KEY_CACHE_SECONDS + 1                   # expired: never served, still held
        kinds = {(kid, ver): "unit_data"}
        observation, = snapshot(cache, kinds)
        self.assertGreaterEqual(now[0], cache.expires_at(observation["unwrapped_at"]))
        cache.purge_expired()
        self.assertEqual(snapshot(cache, kinds), [])

    # ---------------------------------------------------------------- restore after rotation

    def test_an_archive_after_rotation_restores_and_every_payload_opens(self):
        self.note("restore")
        keys.rotate_scope_key(self.committer, self.scope())
        self.note("restore after")
        restored = self.restore(self.path_of(self.retire_archives()))
        self.assertEqual(restored["state"], "open")
        c, kms, log, ops = self.opened(restored)
        store = ObjectStore(restore.Places(restored["data"]).objects)
        self.addCleanup(store.close)
        self.assertEqual(self.decrypt_all(restored["core"], c, store),
                         self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id = %s", (self.tenant,))[0][0])
        src = self.sql("SELECT scope_key_ref, scope_id, version, state FROM canonical.scope_key_version"
                       " WHERE tenant_id = %s ORDER BY 1", (self.tenant,))
        self.assertEqual(self.q(restored["core"], "SELECT scope_key_ref, scope_id, version, state"
                                " FROM canonical.scope_key_version WHERE tenant_id = %s ORDER BY 1", (self.tenant,)),
                         src)


if __name__ == "__main__":
    unittest.main()
